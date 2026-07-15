#!/usr/bin/env python3
"""domain_pipeline.py.

Domain Project Generator CLI.

Orchestrates AI-assisted generation of Oracle schema DDL, seed data,
schema metadata, EARS functional requirements, and an APEX application
blueprint for one or more "domain" projects.

Each domain project lives under ``<base-dir>/<slug>/`` with the
following layout::

    projects/<slug>/
        project.json      # static project configuration
        dump.txt          # raw AI responses pasted in by the user
        prompts/           # generated *_prompt.txt files, ready to paste to an AI
        out/                # generated deliverables (DDL, seed data, docs, ...)

Style/example reference material shared across all projects (e.g. the
canonical ``order-entry`` DDL/seed/metadata examples the templates ask
the AI to imitate) lives in a separate, sibling ``references/``
directory so it is not duplicated per project.

No third-party dependencies are required; everything here is standard
library only, targeting Python 3.14.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
import textwrap
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

logger = logging.getLogger("domain_pipeline")

# ---------------------------------------------------------------------------
# Constants & shared vocabulary
# ---------------------------------------------------------------------------

TEMPLATE_VERSION = "4.0"

DEFAULT_SEMANTIC_TYPES: tuple[str, ...] = (
    "identifier", "name", "person_name", "email_address", "phone_number",
    "enumeration", "date_time", "date", "currency_amount", "quantity",
    "percentage", "binary_image", "mime_type", "file_name", "character_set",
    "url", "postal_address", "latitude", "longitude", "boolean_flag",
    "free_text", "long_text",
)

DEFAULT_PATTERNS: tuple[str, ...] = (
    "analytics-workspace", "parent-child", "smart-filter", "faceted-search",
    "calendar", "map/geo-workspace", "gallery/cards", "modal-form",
)

LANGUAGE_BY_SUFFIX: dict[str, str] = {
    ".sql": "sql", ".md": "markdown", ".txt": "text", ".json": "json",
    ".py": "python", ".yml": "yaml", ".yaml": "yaml", ".csv": "text",
}

OUTPUT_PROTOCOL = textwrap.dedent("""\
    FILE DELIVERY FORMAT (read carefully -- this keeps every deliverable
    intact when it's copied out of the chat window, so precision here
    matters more than usual):
    - Some chat interfaces aggressively re-render Markdown and quietly
      change spacing, quotes, or line breaks. To keep each deliverable
      byte-for-byte intact, return every file as a JSON object containing
      a single "content" key, inside a normal fenced code block.
    - Introduce each file with a plain header line and close it with a
      matching footer line, exactly like this:
      <OUTPUT_START file="EXACT_FILENAME">
      ```json
      {
        "content": "RAW_FILE_CONTENT_ESCAPED_AS_JSON_STRING"
      }
      ```
      <OUTPUT_END>
    - Use the EXACT filename given for each file below -- do not rename,
      do not add extra files, do not skip one.
    - Do not add commentary before, between, or after the file blocks.
""")

REFERENCE_NOTE = textwrap.dedent("""\
    A NOTE ON REFERENCE FILES: this prompt refers below to files as
    "attached". Some chat interfaces reject certain file types (e.g. .sql)
    as attachments, so instead those files may be embedded directly into
    this prompt's text, in a "REFERENCE FILES" section appearing above
    this point, each one clearly labeled with its filename in a fenced
    code block. If such a section is present, treat each embedded file
    exactly as if it had been attached under that filename -- read its
    full content from the fenced block rather than expecting a separate
    attachment.
""")

DEFAULT_ENTITIES_TEXT = textwrap.dedent("""\
    - Not supplied. Based on the DOMAIN description above, first design
      this yourself (5-9 tables is a reasonable range for a demo
      app) before proceeding to the rest of this prompt. State your
      choices explicitly at the top of your output as a comment block,
      then continue.\
""")

DEFAULT_RELS_TEXT = textwrap.dedent("""\
    - Not supplied. Based on the DOMAIN description above, first design
      this yourself (5-9 relationships is a reasonable range for a demo
      app) before proceeding to the rest of this prompt. State your
      choices explicitly at the top of your output as a comment block,
      then continue.\
""")

TEMPLATE_DDL = textwrap.dedent("""\
    You are generating TWO re-runnable Oracle Database DDL scripts in the
    EXACT structure and style of the attached example file. Match its section structure and
    conventions precisely in both. Use only long-stable, version-independent
    Oracle SQL/PLSQL syntax as the shared baseline (identity columns,
    EXECUTE IMMEDIATE drop-if-exists blocks, standard CREATE
    TABLE/CONSTRAINT/INDEX/COMMENT DDL).

    {{OUTPUT_PROTOCOL}}

    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SCHEMA PREFIX: {{PREFIX}}
    ENTITIES:
    {{ENTITIES}}
    RELATIONSHIPS:
    {{RELATIONSHIPS}}
    BUSINESS RULES:
    - Not supplied. Based on the DOMAIN description above, first design
      this yourself (5-9 business rules is a reasonable range for a demo
      app) before proceeding to the rest of this prompt. State your
      choices explicitly at the top of your output as a comment block,
      then continue.

    Produce, in this exact order, TWO complete files, each its own
    OUTPUT_START/OUTPUT_END block:

    BLOCK 1 -- file="{{SLUG}}-schema-19c.sql" -- Oracle 19c-compatible baseline.
    1. `Rem Copyright` header, `SET DEFINE OFF`, `WHENEVER SQLERROR EXIT SQL.SQLCODE`.
    2. A `====`-bannered header comment: script name, "Re-runnable" note, and
       a `Supports:` bullet list summarizing what the schema enables for a
       UI layer (map regions, image storage, dashboards, etc. -- only what's
       actually true of this domain).
    3. Drop-if-exists `BEGIN...EXCEPTION...END; /` blocks for every table, in
       CHILD-TO-PARENT order, catching only `SQLCODE = -942`.
    4. `CREATE TABLE` statements, PARENT-TO-CHILD order, each with:
       - identity PK: `NUMBER GENERATED BY DEFAULT ON NULL AS IDENTITY`
       - named constraints as `{{PREFIX}}_<TABLE_ABBR>_<PK|UK|FK|CK>`, or
         `{{PREFIX}}_<TABLE_ABBR>_<COL>_CK` for a single-column check
       - CHECK constraints that spell out literal enum value lists and
         literal conditional business-rule logic from BUSINESS RULES above
       - `ON DELETE CASCADE` only on tightly-owned child rows (line items,
         detail records) -- never on independent-entity FKs
    5. Indexes immediately after each table that needs them: one per FK
       column, plus composite indexes for any column pair you can tell (from
       ENTITIES/RELATIONSHIPS) will be filtered or sorted together on a
       dashboard/report.
    6. A final banner-commented `COMMENT ON TABLE` / `COMMENT ON COLUMN`
       section, ONE banner sub-section per table. Only comment a column when
       its display metadata is NOT already recoverable from the DDL
       structure itself (skip PK-ness, NOT NULL, FK targets, and
       CHECK-constrained value lists -- those are structural). For columns
       that need it, use ONLY this terse key:value DSL, comma-separated,
       matching these keys exactly: `display-label`,
       `primary-display-column`, `format-mask`, `display-in-form`,
       `display-in-report`, plus a short plain-sentence business-rule note
       where a value depends on another column (e.g. "Required for X only.").

    Hard rules for BLOCK 1:
    - Exactly one column per table gets `primary-display-column: true`
      (via comment).
    - Any BLOB/image column gets companion `*_MIME_TYPE`, `*_FILENAME`,
      `*_CHARSET`, `*_LAST_UPDATED` columns, each commented
      `display-in-form: false, display-in-report: false`.
    - Constraint names, table names, and column names here MUST exactly
      match whatever ENTITIES/RELATIONSHIPS/BUSINESS RULES specify above (or
      the choices you state explicitly, if they were not supplied) -- this
      file is the ground truth the metadata and requirements documents will
      be built from in later steps.

    BLOCK 2 -- file="{{SLUG}}-schema-26ai.sql" -- Oracle Database 26ai variant.
    Start from the IDENTICAL schema in Block 1 (same tables, columns,
    constraints, names -- nothing removed or renamed). Then, ONLY where it
    would add genuine, demonstrable value for THIS domain, layer in
    additive Oracle 26ai-only capabilities -- for example: a JSON
    relational duality view over an existing parent-child pair, or an AI
    vector-search column + vector index attached to a free-text/long-text
    column that plausibly benefits from semantic search. Do not add a
    26ai feature just to have one.
    - If no 26ai feature is genuinely warranted, Block 2 must be
      byte-identical to Block 1 except the header banner comment, which
      should instead read "No Oracle 26ai-specific enhancements applied
      for this domain."
    - Never alter or remove any 19c-compatible structure to make room for
      a 26ai feature -- 26ai additions are strictly additive.
    - Any 26ai addition must still get its own `COMMENT ON` entries
      following the same terse DSL as Block 1.

    Output only the two blocks -- no preamble, no explanation.
""")

TEMPLATE_SEED = textwrap.dedent("""\
    You are generating TWO re-runnable Oracle seed-data scripts in the EXACT
    structure and style of the attached example seed-data file. Match its
    header pragmas, DELETE-then-INSERT-ALL structure, and data-realism
    conventions precisely in both. Use only version-independent SQL
    (multitable `INSERT ALL ... SELECT * FROM dual`, `NUMTODSINTERVAL`,
    `SYSTIMESTAMP`, standard `ALTER TABLE ... IDENTITY` syntax) as the
    shared baseline.

    {{OUTPUT_PROTOCOL}}

    {{REFERENCE_NOTE}}

    SCHEMA: two DDL files from the previous step are attached.
    Each seed-data file must respect every table, column, constraint, and CHECK
    rule of its matching DDL file exactly. Do not seed a row that the matching
    DDL's own constraints would reject.

    ROW COUNTS: Not supplied -- choose reasonable demo-scale counts (dozens to
    low hundreds per table, proportioned the way the attached example scales
    customers > orders > order items).

    REALISM CONVENTIONS (apply identically in both blocks):
    - Person names: cycle through a wide set of real-world naming clusters
      in same-first-name/different-surname blocks (match the diversity of
      the attached example); emails as
      `firstname.lastname.NNN@{{SLUG}}-mail.example` (non-routable
      domain, zero-padded ID suffix).
    - Any brand/organization/place names: a small recurring set of
      fictional brands, each with multiple real-world locations if the
      domain has a "place" entity; addresses as
      `"<Neighborhood>, <City>, <Country>"` paired with the REAL lat/long of
      that neighborhood.
    - Any BLOB/image column: leave NULL, populate companion metadata
      columns as if an image existed, and add one inline comment explaining
      the omission.
    - Any date/time spread: use `SYSTIMESTAMP - NUMTODSINTERVAL(<random
      seconds>, 'SECOND')` for a naturalistic recent spread rather than
      fixed dates.
    - Any status/enum/conditional-FK column: distribute values realistically
      (e.g., skew toward a "successful/complete" terminal state) while never
      violating the DDL's CHECK constraints -- especially
      conditional-requirement CHECKs.
    - Any "price/value captured at time of transaction" column: copy the
      current reference value at insert time rather than leaving it to a
      live lookup.

    Produce, in this exact order, TWO complete files, each its own
    OUTPUT_START/OUTPUT_END block:

    BLOCK 1 -- file="{{SLUG}}-seed-data-19c.sql" -- seeds `{{SLUG}}-schema-19c.sql`.
    1. `Rem Copyright` header, `SET DEFINE OFF`, `SET VERIFY OFF`, `SET
       SERVEROUTPUT ON SIZE UNLIMITED`, `WHENEVER SQLERROR EXIT SQL.SQLCODE
       ROLLBACK`.
    2. A short comment block stating the realism conventions in force.
    3. `DELETE` statements for every table, CHILD-TO-PARENT order.
    4. `INSERT ALL ... SELECT * FROM dual` batches, one per table,
       PARENT-TO-CHILD order, using the ROW COUNTS and REALISM CONVENTIONS
       above. Respect every FK and CHECK constraint.
    5. `COMMIT`.
    6. One `ALTER TABLE <TABLE> MODIFY <PK_COLUMN> GENERATED BY DEFAULT ON
       NULL AS IDENTITY (START WITH LIMIT VALUE);` statement per table with
       an identity PK (substitute the real table/column name each time), so
       future application-created rows never collide with seeded IDs.

    BLOCK 2 -- file="{{SLUG}}-seed-data-26ai.sql" -- seeds `{{SLUG}}-schema-26ai.sql`.
    Same structure as Block 1. If the 26ai schema is byte-identical to the 19c
    schema (no 26ai-specific tables/columns were added), this block's INSERT
    data should match Block 1's row-for-row. If the 26ai schema added any table
    or column (e.g. a vector-embedding column, a duality-view-backed table),
    extend or add the INSERT statements needed to populate exactly those additions
    -- do not otherwise diverge from Block 1.

    Output only the two blocks -- no preamble, no explanation.
""")

TEMPLATE_METADATA = textwrap.dedent("""\
    You are generating a schema metadata document in the EXACT structure and
    style of the attached example file `order-entry-schema-metadata.md`.
    Match its section structure, key vocabulary, and level of detail
    precisely -- do not invent new attribute keys or section headings.

    {{OUTPUT_PROTOCOL}}

    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SOURCE: use the attached `{{SLUG}}-schema-19c.sql` from the earlier step as the
    ground truth for every table, column, datatype, constraint, and business
    rule -- the 19c baseline schema, not the 26ai variant, so this document
    stays valid regardless of which DDL file gets deployed. Derive as much
    as possible directly from the DDL structure (PK/UK/FK, NOT NULL ->
    value-required, CHECK-constrained enumerations -> the valid value
    list). Use the DDL's `COMMENT ON TABLE`/`COMMENT ON COLUMN` DSL hints
    for anything not recoverable from structure. Synthesize prose
    (`description`, `semantic-type` classification, full `ai-context`
    sentences, plural `display-label` on Table Attributes) only where the
    DDL doesn't already spell it out.

    Produce ONE file, in a single OUTPUT_START/OUTPUT_END block:

    BLOCK -- file="{{SLUG}}-schema-metadata.md"

    For EVERY table, produce, in this exact order:
    1. `# Table: <PREFIX>_<NAME>` with a `Comment:` line (one plain
       sentence).
    2. `## Columns:` -- `NAME - TYPE [NOT NULL] [pk|fk|uk]`, matching the
       DDL's datatypes exactly.
    3. `## Column Comments:` -- one business sentence per column.
    4. `## Column Display Attributes:` -- per column, ONLY these keys, only
       when applicable: description, display-label, semantic-type (pick
       from: {{SEMANTIC_TYPES}} -- extend only if genuinely needed, and say
       so explicitly), value-required, read-only, primary-display-column,
       format-mask, display-as-lov, display-in-form, display-in-report,
       ai-context (enumeration columns and cross-column conditional rules
       only).
    5. `## Constraints:` -- copied exactly from the DDL's constraint names.
    6. `## Table Attributes:` -- description (restate comment), display-label
       (plural, human-friendly).

    Hard rules:
    - Every table has exactly one primary-display-column.
    - Any BLOB/image column ships with companion `*_MIME_TYPE`,
      `*_FILENAME`, `*_CHARSET`, `*_LAST_UPDATED` columns, each
      display-in-form/report: false.
    - Any nullable FK or enumeration whose meaning depends on another
      column's value must carry that rule in ai-context.
    - Do not add tables/columns beyond what `{{SLUG}}-schema-19c.sql` defines.

    Output only the block -- no preamble, no explanation.
""")

TEMPLATE_FR = textwrap.dedent("""\
    You are generating a functional requirements document in EARS syntax, in
    the EXACT structure and numbering style of the attached example file
    `order-entry-functional-requirements.md`. Match its section skeleton,
    requirement-ID scheme, and level of granularity precisely.

    {{OUTPUT_PROTOCOL}}

    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SCHEMA: use ONLY the attached `{{SLUG}}-schema-metadata.md` from the earlier step
    -- every table, column, and business rule you reference must exist
    there. If the domain needs something the schema doesn't support, put it
    in Section 4 (Exclusions) with a one-line reason instead of inventing
    it.

    AVAILABLE PATTERNS (closed vocabulary -- use only these page-pattern
    names, matching the downstream blueprint generator's pattern table):
    {{PATTERNS}}

    ICON ALLOWLIST: only use icon names from the attached
    apex-fa-icons-allowlist.txt for any KPI/metric icon.

    PAGE LIST (in desired main-menu order): Not supplied -- design a sensible top-level menu (5-7 pages) from the DOMAIN description, favoring one analytics-workspace dashboard, one parent-child workbench, one calendar or map page if the domain has dates or locations, and one Management Hub launcher page.

    HUB-ONLY / MODAL PAGES: Not supplied -- put every plain CRUD/detail/faceted-search page behind the Management Hub rather than the top-level menu.

    Produce ONE file, in a single OUTPUT_START/OUTPUT_END block:

    BLOCK -- file="{{SLUG}}-functional-requirements.md"

    In this exact order:
    1. `## 1. Scope` -- REQ-1.x: in-scope tables (exact list), a hard "no
       invented tables/columns" rule, canonical derived-value formulas,
       which PK is authoritative wherever a naming ambiguity could arise,
       and any conditional-requirement rule.
    2. `## 2. Global navigation and interaction` -- REQ-2.x: main menu
       membership and order; hub-only page exposure; modal open/return
       behavior; parent-child context preservation; delete-guard behavior
       when a row has dependents; any global display-format override for a
       shared column.
    3. `## 3. Pages and UI patterns` -- one `### 3.N <Page Name>`
       subsection per page, each containing, as applicable: page existence +
       exact pattern name from AVAILABLE PATTERNS; menu exposure; explicit
       region layout; KPI cards (title, formula, icon, icon style); charts
       (title, type, source, grouping/time-window); reports/cards/map/
       calendar regions (exact column list, sort order with a deterministic
       tie-breaker, any derived/aliased display column with a worked example
       string and explicit separator rule); forms (field list, read-only/
       required rules, LOV source + display column, conditional requirement
       rules, prepopulation-from-context rules); navigation/actions.
    4. `## 4. Exclusions for this version` -- REQ-4.x: explicitly named
       out-of-scope features, each with a one-line reason tied to the
       schema or this version's boundaries.
    5. `## 5. Non-functional requirements` -- REQ-5.x: platform/
       consistency/determinism constraints.
    6. `## 6. Acceptance criteria` -- REQ-6.x: a compact rollup restating
       the load-bearing requirements from Section 3 as testable,
       cross-referenced assertions (exact counts, exact region sets,
       cross-cutting invariants).

    Numbering: `REQ-<section>.<subsection>.<sequence>`, e.g. `REQ-3.4.7`. If
    later asked to amend a specific requirement, insert a new lettered
    sub-requirement immediately after it (e.g. `REQ-3.4.7a`) rather than
    renumbering anything that already exists.

    Output only the block -- no preamble, no explanation.
""")

TEMPLATE_BLUEPRINT = textwrap.dedent("""\
    ## TASK

    Using the prompt and icon allowlist files:
    - references/blueprint-template.md
    - references/apex-fa-icons-allowlist.txt

    Generate an APEX Application Blueprint Document:
    - file="{{SLUG}}-blueprint.md"

    Using your generated metadata and functional requirements:
    - out/{{SLUG}}-functional-requirements.md
    - out/{{SLUG}}-schema-metadata.md

    {{OUTPUT_PROTOCOL}}

    Produce exactly one file:
    BLOCK 1 -- file="{{SLUG}}-blueprint.md"

    Don't read any other files unless directed by the prompt. Output nothing outside the markers.
""")

# ---------------------------------------------------------------------------
# Template filling
# ---------------------------------------------------------------------------

_PLACEHOLDER_RE = re.compile(r"\{\{(\w+)\}\}")


def fill_template(template: str, mapping: dict[str, str]) -> str:
    """Substitute every ``{{KEY}}`` placeholder in *template* from *mapping*.

    Unlike a naive chain of ``str.replace`` calls, this performs a single
    pass so replacement values can never accidentally contain (and get
    re-scanned for) another placeholder token. Unresolved placeholders are
    left in place and logged as a warning rather than silently ignored,
    since a stray ``{{TOKEN}}`` in a generated prompt is otherwise easy to
    miss.
    """

    def _substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in mapping:
            logger.warning("Unresolved template placeholder: {{%s}}", key)
            return match.group(0)
        return str(mapping[key])

    return _PLACEHOLDER_RE.sub(_substitute, template)


def format_semicolon_list(raw: str, default_text: str) -> str:
    """Turn a ``;``-separated string into a Markdown bullet list.

    Falls back to *default_text* (typically an instruction telling the AI
    to design the missing section itself) when *raw* has no usable items.
    """
    items = [item.strip() for item in raw.split(";") if item.strip()]
    if not items:
        return default_text
    return "\n".join(f"- {item}" for item in items)


# ---------------------------------------------------------------------------
# Reference-file embedding
# ---------------------------------------------------------------------------


def detect_language(path: Path) -> str:
    """Return a Markdown fence language for *path*, based on its suffix."""
    return LANGUAGE_BY_SUFFIX.get(path.suffix.lower(), "text")


def render_directory_tree(files: Sequence[Path]) -> str:
    """Render a compact ASCII tree grouping *files* by parent directory."""
    by_parent: dict[Path, list[Path]] = {}
    for file_path in files:
        by_parent.setdefault(file_path.parent, []).append(file_path)

    if not by_parent:
        return ""

    lines = ["."]
    parents = sorted(by_parent, key=str)
    for i, parent in enumerate(parents):
        is_last_parent = i == len(parents) - 1
        lines.append(f"{'└── ' if is_last_parent else '├── '}{parent.name}/")

        siblings = sorted(by_parent[parent], key=lambda p: p.name)
        indent = "    " if is_last_parent else "│   "
        for j, file_path in enumerate(siblings):
            is_last_file = j == len(siblings) - 1
            lines.append(f"{indent}{'└── ' if is_last_file else '├── '}{file_path.name}")

    return "\n".join(lines)


def embed_reference_files(prompt: str, files: Iterable[Path]) -> str:
    """Prepend a directory tree + fenced file contents section to *prompt*.

    Only files that actually exist on disk are embedded; this lets callers
    pass a stage's full dependency list without pre-filtering.
    """
    existing = [f for f in files if f.exists()]
    if not existing:
        return prompt

    blocks = [
        f"### File: {f.parent.name}/{f.name}\n"
        f"Language: {detect_language(f)}\n"
        f"```{detect_language(f)}\n"
        f"{f.read_text(encoding='utf-8')}\n"
        f"```"
        for f in existing
    ]

    tree_section = (
        "DIRECTORY TREE\n===============\n\n```text\n"
        f"{render_directory_tree(existing)}\n```\n\n"
    )
    files_section = "REFERENCE FILES\n===============\n\n" + "\n---\n".join(blocks)
    return f"{tree_section}{files_section}\n\n{prompt}"


# ---------------------------------------------------------------------------
# Project model
# ---------------------------------------------------------------------------


def slugify(name: str) -> str:
    """Normalize *name* into a filesystem- and URL-safe slug."""
    return re.sub(r"[^a-z0-9-]", "-", name.lower()).strip("-")


@dataclass(slots=True)
class ProjectManifest:
    """Static, user-supplied configuration for a domain project.

    Deliberately holds no "is stage X done" flags: completion is always
    derived live from what actually exists on disk (see ``Stage.is_complete``),
    so there is exactly one source of truth and it cannot drift out of sync.
    """

    domain: str
    slug: str
    description: str = ""
    prefix: str = ""
    entities: str = ""
    relationships: str = ""
    template_version: str = TEMPLATE_VERSION

    @classmethod
    def from_json(cls, text: str) -> ProjectManifest:
        """Deserialize a manifest from JSON text, ignoring unknown keys."""
        data = json.loads(text)
        known = {f.name for f in cls.__dataclass_fields__.values()}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in data.items() if k in known})

    def to_json(self) -> str:
        """Serialize this manifest to pretty-printed JSON."""
        return json.dumps(asdict(self), indent=2)


@dataclass(slots=True)
class DomainProject:
    """Filesystem layout and persistence for a single domain project."""

    slug: str
    base_dir: Path
    refs_dir: Path

    @classmethod
    def from_name(cls, name: str, base_dir: Path, refs_dir: Path) -> DomainProject:
        """Build a project handle from a free-form *name* (slugified)."""
        return cls(slug=slugify(name), base_dir=base_dir, refs_dir=refs_dir)

    @property
    def project_dir(self) -> Path:
        return self.base_dir / self.slug

    @property
    def prompts_dir(self) -> Path:
        return self.project_dir / "prompts"

    @property
    def out_dir(self) -> Path:
        return self.project_dir / "out"

    @property
    def dump_file(self) -> Path:
        return self.project_dir / "dump.txt"

    @property
    def manifest_file(self) -> Path:
        return self.project_dir / "project.json"

    def exists(self) -> bool:
        """Whether this project has already been initialized on disk."""
        return self.manifest_file.exists()

    def load_manifest(self) -> ProjectManifest | None:
        """Load this project's manifest, or ``None`` if missing/corrupt."""
        if not self.manifest_file.exists():
            return None
        try:
            return ProjectManifest.from_json(self.manifest_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, TypeError) as exc:
            logger.error("Corrupt project.json for '%s': %s", self.slug, exc)
            return None

    def save_manifest(self, manifest: ProjectManifest) -> None:
        """Persist *manifest* to ``project.json``."""
        self.manifest_file.write_text(manifest.to_json(), encoding="utf-8")

    def init_project(self, manifest: ProjectManifest) -> None:
        """Create the project's folder structure and write its manifest."""
        for directory in (self.prompts_dir, self.out_dir, self.refs_dir):
            directory.mkdir(parents=True, exist_ok=True)
        self.dump_file.touch(exist_ok=True)
        self.save_manifest(manifest)


def discover_projects(base_dir: Path) -> list[str]:
    """List slugs of all initialized projects under *base_dir*."""
    if not base_dir.exists():
        return []
    return sorted(
        p.name for p in base_dir.iterdir()
        if p.is_dir() and (p / "project.json").exists()
    )


# ---------------------------------------------------------------------------
# Pipeline stage table -- single source of truth for the whole pipeline
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Stage:
    """One step of the generation pipeline (DDL, seed data, docs, ...).

    A stage's dependencies double as the reference files embedded into its
    prompt, so there is one list per stage rather than two that could
    disagree with each other.
    """

    key: str
    label: str
    prompt_filename: str
    template: str
    output_filenames: tuple[str, ...]
    dependency_specs: tuple[tuple[str, str], ...]  # (root, filename-template)

    def dependencies(self, project: DomainProject) -> list[Path]:
        roots = {"out": project.out_dir, "refs": project.refs_dir}
        return [
            roots[root] / name.format(slug=project.slug)
            for root, name in self.dependency_specs
        ]

    def outputs(self, project: DomainProject) -> list[Path]:
        return [
            project.out_dir / name.format(slug=project.slug)
            for name in self.output_filenames
        ]

    def is_complete(self, project: DomainProject) -> bool:
        return all(path.exists() for path in self.outputs(project))

    def prompt_path(self, project: DomainProject) -> Path:
        return project.prompts_dir / self.prompt_filename

    def is_prompt_generated(self, project: DomainProject) -> bool:
        return self.prompt_path(project).exists()


STAGES: tuple[Stage, ...] = (
    Stage(
        key="ddl",
        label="Schema DDL",
        prompt_filename="01_ddl_prompt.txt",
        template=TEMPLATE_DDL,
        output_filenames=("{slug}-schema-19c.sql", "{slug}-schema-26ai.sql"),
        dependency_specs=(("refs", "order-entry-schema-19c.sql"),),
    ),
    Stage(
        key="seed_data",
        label="Seed Data",
        prompt_filename="02_seed_data_prompt.txt",
        template=TEMPLATE_SEED,
        output_filenames=("{slug}-seed-data-19c.sql", "{slug}-seed-data-26ai.sql"),
        dependency_specs=(
            ("out", "{slug}-schema-19c.sql"),
            ("refs", "order-entry-seed-data-19c.sql"),
        ),
    ),
    Stage(
        key="metadata",
        label="Schema Metadata",
        prompt_filename="03_schema_metadata_prompt.txt",
        template=TEMPLATE_METADATA,
        output_filenames=("{slug}-schema-metadata.md",),
        dependency_specs=(
            ("out", "{slug}-schema-19c.sql"),
            ("refs", "order-entry-schema-metadata.md"),
        ),
    ),
    Stage(
        key="functional_requirements",
        label="Functional Requirements",
        prompt_filename="04_functional_requirements_prompt.txt",
        template=TEMPLATE_FR,
        output_filenames=("{slug}-functional-requirements.md",),
        dependency_specs=(
            ("out", "{slug}-schema-metadata.md"),
            ("refs", "order-entry-functional-requirements.md"),
            ("refs", "apex-fa-icons-allowlist.txt"),
        ),
    ),
    Stage(
        key="blueprint",
        label="APEX Blueprint",
        prompt_filename="05_blueprint_prompt.txt",
        template=TEMPLATE_BLUEPRINT,
        output_filenames=("{slug}-blueprint.md",),
        dependency_specs=(
            ("out", "{slug}-schema-metadata.md"),
            ("out", "{slug}-functional-requirements.md"),
            ("refs", "blueprint-template.md"),
            ("refs", "apex-fa-icons-allowlist.txt"),
        ),
    ),
)


def build_template_mapping(manifest: ProjectManifest) -> dict[str, str]:
    """Build the ``{{KEY}}`` -> value mapping shared by every stage template.

    Each template only references the subset of keys it needs, so it is
    simpler and more DRY to compute one superset mapping here than to build
    a bespoke mapping per stage.
    """
    return {
        "DOMAIN": manifest.description,
        "PREFIX": manifest.prefix.upper(),
        "SLUG": manifest.slug,
        "ENTITIES": format_semicolon_list(manifest.entities, DEFAULT_ENTITIES_TEXT),
        "RELATIONSHIPS": format_semicolon_list(manifest.relationships, DEFAULT_RELS_TEXT),
        "SEMANTIC_TYPES": ", ".join(DEFAULT_SEMANTIC_TYPES),
        "PATTERNS": ", ".join(DEFAULT_PATTERNS),
        "OUTPUT_PROTOCOL": OUTPUT_PROTOCOL,
        "REFERENCE_NOTE": REFERENCE_NOTE,
    }


def generate_stage_prompt(stage: Stage, project: DomainProject, mapping: dict[str, str]) -> tuple[bool, str]:
    """Attempt to write *stage*'s prompt file.

    Returns ``(written, status_line)``. Regenerates unconditionally when
    dependencies are satisfied, so re-running after new reference material
    lands always refreshes the prompt.
    """
    deps = stage.dependencies(project)
    missing = [d.name for d in deps if not d.exists()]
    if missing:
        return False, f"  [-] {stage.prompt_filename} (waiting for: {', '.join(missing)})"

    content = embed_reference_files(fill_template(stage.template, mapping), deps)
    stage.prompt_path(project).write_text(content, encoding="utf-8")
    return True, f"  [\u2713] {stage.prompt_filename}"


# ---------------------------------------------------------------------------
# AI response dump parsing
# ---------------------------------------------------------------------------

_OUTPUT_BLOCK_RE = re.compile(
    r'<OUTPUT_START\s+file="([^"]+)">\n(.*?)\n<OUTPUT_END>', re.DOTALL
)
_JSON_FENCE_RE = re.compile(r"^```json\n|\n```$")


def _unwrap_block_content(raw: str) -> str:
    """Recover the intended file content from one ``<OUTPUT_START>`` block.

    AI responses are inconsistent about exactly how they wrap the required
    ``{"content": "..."}`` JSON object (stray language labels, code fences,
    literal ``\\n`` instead of real newlines), so this tries progressively
    looser interpretations and falls back to the raw text untouched.
    """
    text = raw.strip()
    if text.startswith("JSON\n"):
        text = text[len("JSON\n"):].strip()
    else:
        text = _JSON_FENCE_RE.sub("", text).strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return text

    if not (isinstance(parsed, dict) and "content" in parsed):
        return text

    content = parsed["content"]
    if "\\n" in content:
        content = content.replace("\\n", "\n")
    return content


def parse_dump_blocks(dump_text: str) -> dict[str, str]:
    """Extract ``{filename: content}`` pairs from a raw AI response dump."""
    return {
        match.group(1).strip(): _unwrap_block_content(match.group(2))
        for match in _OUTPUT_BLOCK_RE.finditer(dump_text)
    }


# ---------------------------------------------------------------------------
# CLI actions (pure-ish: take a project + I/O, return/print results)
# ---------------------------------------------------------------------------


def action_generate_prompts(project: DomainProject, manifest: ProjectManifest) -> None:
    """Generate every pipeline-stage prompt whose dependencies are ready."""
    mapping = build_template_mapping(manifest)
    print(f"\nEvaluating prompts for {project.slug}...")
    any_written = False
    for stage in STAGES:
        written, status_line = generate_stage_prompt(stage, project, mapping)
        print(status_line)
        any_written = any_written or written

    if any_written:
        print(
            "\nNext step: paste the generated prompt(s) into an AI, append "
            "its response to dump.txt, then use 'Split dump.txt'."
        )
    else:
        print(
            "\nNo new prompts generated -- split dump.txt to produce the "
            "missing dependencies, or check the 'waiting for' files above."
        )


def action_split_dump(project: DomainProject) -> None:
    """Split ``dump.txt`` into individual files under ``out/``."""
    if not project.dump_file.exists():
        print(f"[!] dump.txt not found at {project.dump_file}")
        return

    blocks = parse_dump_blocks(project.dump_file.read_text(encoding="utf-8"))
    if not blocks:
        print("[!] No <OUTPUT_START> blocks found in dump.txt.")
        return

    print(f"\nExtracting to {project.out_dir}:")
    for filename, content in blocks.items():
        (project.out_dir / filename).write_text(content, encoding="utf-8")
        print(f"  [\u2713] {filename}")

    all_outputs = {name.format(slug=project.slug) for stage in STAGES for name in stage.output_filenames}
    missing = sorted(
        name for name in all_outputs
        if name not in blocks and not (project.out_dir / name).exists()
    )
    if missing:
        print("\n[!] Still missing expected output files:")
        for name in missing:
            print(f"  - {name}")
    else:
        print("\nAll expected files present.")


def action_status(project: DomainProject, manifest: ProjectManifest) -> None:
    """Print prompt/output completion status for every pipeline stage."""
    print(f"\nPipeline status: {manifest.domain}  ({project.slug})")
    for stage in STAGES:
        prompt_mark = "\u2713" if stage.is_prompt_generated(project) else " "
        output_mark = "\u2713" if stage.is_complete(project) else " "
        print(f"  [{prompt_mark}] {stage.label:<24} prompt   [{output_mark}] output")


# ---------------------------------------------------------------------------
# Interactive input helpers
# ---------------------------------------------------------------------------


def prompt_new_manifest(name: str, slug: str) -> ProjectManifest:
    """Interactively collect the fields needed to initialize a new project."""
    description = input("Description (e.g. Short-term rental marketplace...):\n> ")
    prefix = input("Prefix (e.g. ABNB):\n> ")
    entities = input("Entities (semicolon separated) [blank = AI designs]:\n> ")
    relationships = input("Relationships (semicolon separated) [blank = AI designs]:\n> ")
    return ProjectManifest(
        domain=name, slug=slug, description=description, prefix=prefix,
        entities=entities, relationships=relationships,
    )


def choose_project(base_dir: Path, refs_dir: Path) -> tuple[DomainProject, ProjectManifest] | None:
    """Interactively select an existing project or create a new one.

    Listing known projects up front (rather than asking the user to
    remember and retype a slug) removes an easy source of typos and is the
    single point where the project used for the rest of the session is
    fixed, so later menu actions no longer need to ask for it again.
    """
    existing = discover_projects(base_dir)
    print("\nProjects:")
    for i, slug in enumerate(existing, start=1):
        print(f"  {i}. {slug}")
    print("  n. New project")
    print("  q. Quit")

    choice = input("\nSelect a project: ").strip().lower()
    if choice == "q":
        return None
    if choice == "n":
        name = input("Domain name:\n> ").strip()
        if not name:
            print("[!] Domain name is required.")
            return choose_project(base_dir, refs_dir)
        project = DomainProject.from_name(name, base_dir, refs_dir)
        if project.exists():
            print(f"[!] Project '{project.slug}' already exists -- loading it instead.")
            manifest = project.load_manifest()
        else:
            manifest = prompt_new_manifest(name, project.slug)
            project.init_project(manifest)
        assert manifest is not None
        return project, manifest

    try:
        slug = existing[int(choice) - 1]
    except (ValueError, IndexError):
        print("[!] Invalid selection.")
        return choose_project(base_dir, refs_dir)

    project = DomainProject(slug=slug, base_dir=base_dir, refs_dir=refs_dir)
    manifest = project.load_manifest()
    if manifest is None:
        print(f"[!] Could not load project '{slug}'.")
        return choose_project(base_dir, refs_dir)
    return project, manifest


def run_project_menu(project: DomainProject, manifest: ProjectManifest) -> None:
    """Run the action menu for a single, already-selected project."""
    while True:
        print(f"\n{'=' * 40}\n Project: {project.slug}\n{'=' * 40}")
        print("1. Generate/update prompts")
        print("2. Split AI dump.txt into output files")
        print("3. Show status")
        print("4. Back to project list")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            action_generate_prompts(project, manifest)
        elif choice == "2":
            action_split_dump(project)
        elif choice == "3":
            action_status(project, manifest)
        elif choice == "4":
            return
        else:
            print("Invalid choice.")


def run_interactive(base_dir: Path, refs_dir: Path) -> None:
    """Top-level interactive loop: pick a project, then act on it."""
    while True:
        selection = choose_project(base_dir, refs_dir)
        if selection is None:
            return
        run_project_menu(*selection)


# ---------------------------------------------------------------------------
# Non-interactive CLI (automation-friendly)
# ---------------------------------------------------------------------------


def _load_project_or_exit(args: argparse.Namespace) -> tuple[DomainProject, ProjectManifest]:
    project = DomainProject(slug=slugify(args.slug), base_dir=args.base_dir, refs_dir=args.refs_dir)
    manifest = project.load_manifest()
    if manifest is None:
        print(f"[!] No project found for '{args.slug}' under {args.base_dir}", file=sys.stderr)
        raise SystemExit(1)
    return project, manifest


def cli_create(args: argparse.Namespace) -> None:
    project = DomainProject.from_name(args.name, args.base_dir, args.refs_dir)
    if project.exists() and not args.force:
        print(f"[!] Project '{project.slug}' already exists (use --force to overwrite config).", file=sys.stderr)
        raise SystemExit(1)
    manifest = ProjectManifest(
        domain=args.name, slug=project.slug, description=args.description or "",
        prefix=args.prefix or "", entities=args.entities or "", relationships=args.relationships or "",
    )
    project.init_project(manifest)
    print(f"Initialized project '{project.slug}' at {project.project_dir}")
    action_generate_prompts(project, manifest)


def cli_generate(args: argparse.Namespace) -> None:
    action_generate_prompts(*_load_project_or_exit(args))


def cli_split(args: argparse.Namespace) -> None:
    action_split_dump(_load_project_or_exit(args)[0])


def cli_status(args: argparse.Namespace) -> None:
    action_status(*_load_project_or_exit(args))


def cli_list(args: argparse.Namespace) -> None:
    for slug in discover_projects(args.base_dir):
        print(slug)


def build_arg_parser() -> argparse.ArgumentParser:
    """Construct the top-level argument parser and its subcommands."""
    parser = argparse.ArgumentParser(
        prog="domain_pipeline",
        description="Domain Project Generator CLI -- orchestrates AI prompts, dumps, and project validation.",
    )
    parser.add_argument("--base-dir", type=Path, default=Path("projects"), help="Root folder for domain projects (default: ./projects)")
    parser.add_argument("--refs-dir", type=Path, default=Path("references"), help="Shared example/reference folder (default: ./references)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")

    subparsers = parser.add_subparsers(dest="command")

    create = subparsers.add_parser("create", help="Create a new project and generate its first prompts")
    create.add_argument("name", help="Domain name, e.g. 'Airbnb clone'")
    create.add_argument("--description", help="Domain description")
    create.add_argument("--prefix", help="Schema prefix, e.g. ABNB")
    create.add_argument("--entities", help="Semicolon-separated entity list")
    create.add_argument("--relationships", help="Semicolon-separated relationship list")
    create.add_argument("--force", action="store_true", help="Reinitialize even if the project already exists")
    create.set_defaults(func=cli_create)

    generate = subparsers.add_parser("generate", help="Generate/update prompts for an existing project")
    generate.add_argument("slug", help="Project slug")
    generate.set_defaults(func=cli_generate)

    split = subparsers.add_parser("split", help="Split dump.txt into output files")
    split.add_argument("slug", help="Project slug")
    split.set_defaults(func=cli_split)

    status = subparsers.add_parser("status", help="Show pipeline status for a project")
    status.add_argument("slug", help="Project slug")
    status.set_defaults(func=cli_status)

    subparsers.add_parser("list", help="List known projects").set_defaults(func=cli_list)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point. Runs a subcommand if given, else the interactive menu."""
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING, format="%(levelname)s: %(message)s")

    if getattr(args, "func", None) is None:
        run_interactive(args.base_dir, args.refs_dir)
        return 0

    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())