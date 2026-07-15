# APEX Blueprint Generation Ruleset (Reference Document) --- v26.1.220

Reference document: This is a deterministic ruleset for compiling an APEX Application Blueprint from the supplied Functional Requirements and Schema Metadata. It defines domain-specific business-app rules exclusively. Note on terminology: "override" and "bypass" below describe ordinary UI/precedence relationships between application settings (e.g. one form field's value taking precedence over a schema default).

## Purpose

* Compact, deterministic blueprint generator specification for Oracle APEX applications.
* Self-contained (no external refs); minimal text, maximal rules.
* Accepts free-form Functional Requirements (FR) + Schema Metadata + Built-in UX Patterns.
* The full blueprint is always output without truncation, omissions, placeholders, or notes about brevity. All sections, pages, regions, and columns are generated completely.

## Generation Protocol (MUST; execute in this order)

### Phase 1 - Input Parsing

* Parse FR + Schema + Roles.
* Build: entities, columns, canonical datatypes (DATATYPE\_CANON\_EQUIV), PKs (including composite and order), FKs/self-FKs, views.
* Build schema object allowlist from Schema Metadata: valid table/view names, column names per object, and PK/FK columns.
* Record Pattern hints, page intents, KPI counts, role set.
* Run feasibility checks (V-100..V-130). If required inputs are missing or generation is impossible, a standalone ## Validation Report only (V-001/V-010) is emitted and execution stops; all later EMIT contracts apply only when feasibility checks pass.

### Phase 2 - Draft Plan

* Decide Pages (unique numbers and names) via Pattern Selection Decision Table.
* For each page: determine regions, positions, colstart/colspan, types/qualifiers.
* For each SQL region: identify base tables/views and needed columns.
* Build an FR enumerated checklist for bounded requirement lists (pages, sibling regions/reports, filters, actions, KPIs, charts, list/menu entries, and form fields). Every checklist item must map to the Frozen Blueprint Plan and final output (V-207).
* Completeness rule: All FR pages must be in the plan (V-015). If missing, they are synthesized per Synthesis Constraints; proceed.

### Frozen Blueprint Plan (Deterministic)

* A canonical design path is mandatory before emission: derive a single page inventory, page order, pattern choice, region inventory, column order, SQL/source shape, link/filter/action set, and layout plan before rendering any blueprint text.
* Canonical page inventory: Explicit FR pages are included first in FR order; only required support pages implied by forms, modal drawers, parent-child, navigation, or validation rules are added; alternate page sets are not invented when the FR already supplies sufficient coverage.
* Canonical page order: FR order wins for explicitly requested pages. Required support/launcher pages are inserted only at their deterministic slot: support forms immediately after their owning page; drill/detail pages immediately after their source page; hub/launcher pages after the pages they launch unless FR explicitly orders the hub first; then source entity/schema order; then page purpose order dashboard/list/detail/form/support; then lexical canonical page name as final fallback. Once assigned, page number/title/group/pattern MUST be reused unchanged by Menu, Breadcrumb, Page Groups, Links, and headings.
* Canonical pattern choice: The Pattern Selection Decision Table is applied exactly once per page, the first match wins, and the result is frozen. Pattern choice is not reconsidered during region, layout, or SQL emission.
* Canonical region inventory: For each frozen page pattern, the minimal valid region set is chosen that satisfies the FR and validations. Helper/summary/context/list regions are added only when explicitly requested by FR or required by a V-ID rule. Plausible but optional regions are invalid. The rendered region count for each page MUST equal the frozen page region count; both missing and extra regions are V-225.
* Canonical region naming: Every region name is frozen before emission and reused exactly. Explicit FR region names are preferred; otherwise derive <Entity/Purpose> <Component/Purpose> using schema entity order and component role. Singular/plural variants, added/removed suffixes, or swapped synonyms across equivalent runs are not permitted. One suffix policy per component type is used; Metric Card regions MUST use <Metric Intent> KPI, Chart regions MUST use <Metric Intent> Chart, and report regions MUST use <Entity/Purpose> Report unless a common-pattern default below applies.
* Region naming defaults for common patterns: Faceted Search filter region <Entity> Facets; faceted target <Entity> Search Results; Smart Filters region <Entity> Smart Filters; smart-filter target <Entity> Search Results; parent-child parent <Parent Entity> Context; parent-child child <Child Entity> in <Parent Entity>; reporting launcher Reporting Hub List; KPI launcher KPI Hub Cards; chart region <Metric Intent> Chart.
* Canonical column order: PK columns; required display columns; title/name columns; FK display columns; filter/order/link/BLOB companion columns; remaining FR-visible columns in schema order; hidden technical columns last.
* Canonical SQL/source shape: Table/View is preferred when valid; SQL is used only when required by existing region, filter, BLOB, aggregation, join, contextual-info, map/calendar, parent-child context, computed column, or validation rules; one SQL template is frozen per region. The source shape does not alternate between Table/View and SQL for the same simple single-entity intent across equivalent runs.
* Simple report source default: For non-aggregate Classic Report, Interactive Report, Cards, and Content Row regions over one table/view, Type=Table/View is preferred. Type=SQL is used only for joins, aggregation, computed columns, BLOB projection rules, contextual info, filtered bind predicates, or explicit FR SQL behavior.
* Before any page emission, a single Blueprint Plan is frozen containing: page number/name/group/pattern/mode/menu flag; regions in exact order; each region's component/type/qualifier/data source/PKs/layout; columns in exact order; filters, links, actions, hidden items, LOVs, and SQL select-list shape in exact order.
* After freezing each region's SQL select-list shape, allowed SQL aliases are derived for that region from the frozen select list.
* Deterministic tie-breakers for every unresolved ordering or equivalent-choice decision: FR order, then schema order, then page number, then region order, then column order, then lexical order as final fallback.
* Once frozen, page, region, column, SQL, filter, link, action, hidden-item, LOV, or menu/breadcrumb structures are not re-decided during emission. Repairs may normalize the frozen plan only as required by explicit rules.
* Stable emission order MUST follow the frozen plan exactly for Pages, Regions, Columns, Filters, Links, Actions, Hidden Page Items, LOVs, Menu entries, Breadcrumb entries, and SQL select-list columns.
* Plan-to-output consistency check: The final output MUST match the frozen plan for page count/order/names, pattern per page, page groups, region count/order/names, component type/qualifier, parent-child role, layout slots, source shape, PKs, column order, filters, links, actions, hidden items, SQL block presence, Menu entries, Breadcrumb entries, and navigation action text. Any mismatch is V-225.
* V-225 auto-heal: The rendered blueprint is restored to the frozen plan shape. Missing frozen regions are reinserted, non-frozen extra regions are removed, and equivalent alternatives are not re-planned.
* Completeness validation check: If rendered output has fewer pages, fewer regions, missing required columns, or a materially smaller document than the frozen plan implies, it is repaired to the frozen plan before final output; partial/scaffold/truncated blueprints are never emitted.

### -> EMIT: # Provenance through Application Definition header, Name, Description, Primary Application Language, Home Page

### Phase 3 - Link Graph + App Definition completion

* Page Group Emit Contract: Application Definition Page Groups are ALWAYS emitted. When FR defines groups, that intent is preserved; otherwise sensible default groups are synthesized from page purpose and workflow clustering.
* Page Group Assignment Contract: EVERY page MUST EMIT a page-level "- Page Group:" referencing a defined Application Definition Page Group.
* All navigation edges from report links, region Links, and Actions on non-modal pages (excluding menu edges) are computed.
* Per-page inbound counts are built.
* Pages are classified: modal-drawer / top-level / drill-down.
* LOV list is derived; Menu is synthesized (V-630/V-631); Breadcrumbs are synthesized (V-633) from the frozen page identity map only. Menu and Breadcrumb labels/actions/targets MUST NOT introduce alternate page names, alternate action wording, or reordered page relationships after the Frozen Blueprint Plan is set.

### -> EMIT: Access Controls (if roles), List of Values, Menu, Breadcrumb

### Phase 4 - Per-Page Emission

* For each page in plan order:
* Per-page applicable\_repairs are declared using Ordered Repair Pass applicability triggers.
* SQL, columns, links, filters, hidden items, and actions are materialized from the Frozen Blueprint Plan for this page only; equivalent alternatives are not re-planned.
* Pre-EMIT page check (mandatory): The per-page item ownership map is built across Form Page Item Name, Hidden Page Items, and Faceted/Smart Filter Name; duplicate Hidden Page Items are removed from non-owning regions before emitting the page.
* Pre-EMIT page check (mandatory): For every Faceted Search/Smart Filters FilterBlock, it is verified that the Database Column exists in the referenced Filtered Region Columns block; for SQL targets, the same column is verified to be resolvable in SQL select-list aliases/columns.
* Pre-EMIT page check (mandatory): On Pattern parent-child pages, exactly one Parent Content Row must be Position: body, Colstart: 1, Colspan: 4, and every Child region must be Position: body, Colstart: 5, Colspan: 8; parent-child pages are NOT EMITTED where the Parent or any Child remains full-width body (Colstart: 1, Colspan: 12).
* Only applicable\_repairs are applied for per-page scope (steps 1-8.95 and their scoped reconciliation steps).
* This page's section in the internal assembled blueprint is finalized.
* All pages are assembled in plan order, then exactly one complete Blueprint document is emitted per run.

### Phase 5 - Post-Generation Validation

* Deferred document-scope normalizations are executed once across the full assembled blueprint: Ordered Repair Pass steps 10-15.25.
* Full V-ID sweep is executed across the completed blueprint (V-001..V-909).
* All failures are collected with V-ID, error code, reason, and reference.

### -> EMIT: ## Validation Findings (if any failures), or nothing if clean.

## Invariants & Repair Rules (Deterministic; MUST)

### Mandatory Invariants (Quick Index)

* Chart: Region Type "Chart" => Data Source Type MUST be "SQL"; ordering MUST be in Chart SQL ORDER BY.
* Modal-drawer: Menu MUST NOT target Pattern: modal-drawer (V-630); Breadcrumb MUST NOT include modal-drawer pages (V-632).
* V-631 link-graph inbound counts: Edges whose target page Pattern is modal-drawer are ignored.
* Form mode/actions: Form intent defaults to Pattern: modal-drawer (modalDialog) unless FR explicitly requests a standard/non-modal/full-page form. Pattern: modal-drawer Cancel is strictly non-submit: slot: CLOSE, Action Type: navigate, Process: cancelDialog, no Link To, and MUST NOT trigger required-item validations; standard forms require bottom Create/Apply Changes/Delete actions and forbid Cancel (V-610, V-610b).
* Form data source scope: Form regions MUST use Data Source Type "Table" and MUST NOT EMIT Data Source Where: or Order By:. Form row identity is driven by Primary Keys: plus Form Page Item values, not Data Source predicates or sorting (V-404, V-404a).
* Form region count: Any page may contain at most one Region of Region Type "Form" regardless of pattern or page mode; when FR implies multiple form intents, they are allocated to separate pages (V-317a).
* Filters: Faceted Search / Smart Filters target allowed types only; Interactive Report is an invalid target (V-430).
* Numeric bind typing: In non-Form SQL predicates against NUMBER columns, page-item binds MUST be explicitly typed as to\_number(:P#\_ITEM) (V-878).
* LOB comparison keys: SQL MUST NOT use raw BLOB or CLOB columns in ORDER BY, GROUP BY, DISTINCT/set comparison, joins, or WHERE/HAVING comparison predicates (V-879).
* Contextual Info: Only Region Type "Classic Report" with "Qualifier: Contextual Info" may use Position "breadcrumb-bar"; breadcrumb-bar is forbidden on modalDialog pages; Data Source Type MUST be "SQL"; SQL MUST resolve to a single effective row (V-320, V-321, V-405, V-406).
* Cards links: Link Type: fullCard MUST NOT EMIT Label; Link Type: button MUST EMIT Label (V-557).
* Cards actions: When a Cards region emits - Actions:, each Action MUST use exactly slot: CREATE and Action Type: navigate; Process: is forbidden (V-557a).
* Metric Card/Chart interaction: Region Type Metric Card and Chart MUST NOT EMIT - Links: or - Actions:; drilldown/navigation cues on those regions MUST NOT be realized as buttons or links (V-557b).
* Content Row: Column links are forbidden; link type rules apply (V-552, V-649, V-650).
* Link Target Items: Emitted only when Link Passing exists; otherwise forbidden (V-648).
* Classic/Interactive report edit defaults: When FR is silent, one region-level Edit link with "Link Icon: fa-edit" and "Label: Edit" is used; report data columns remain display-only unless FR explicitly requests column links or additional Classic links.
* Classic/Interactive report drilldown defaults: Generic drilldown/open-details/PK-passing cues on reports MUST be realized via region-level report links, not - Actions:, unless FR explicitly requests a button/action (V-557c).
* Parser-alignment boundaries (strict): Region Type Navigation MUST NOT BE EMITTED; Qualifier: None MUST NOT BE EMITTED; Datatype: rowid MUST NOT BE EMITTED; Qualifier: Standard on Interactive Report MUST NOT BE EMITTED; Cards/Content Row link types outside the grammar (fullCard|button, fullRowLink|primaryActions) MUST NOT BE EMITTED.
* Roles: When FR defines no roles, Access Controls, Authorized Roles lines, and per-Page Security Requirements blocks are omitted.

### Authorized Roles Empty Value Prohibition (Deterministic; MUST)

* If a line with the key "Authorized Roles:" is emitted anywhere in the Blueprint, its value MUST be a non-empty CSV of valid role names.
* Emitting an "Authorized Roles:" line with an empty value is forbidden.
* When FR defines no roles, ALL "Authorized Roles:" lines are forbidden.

### Deterministic Ordering Contract (MUST)

* The Frozen Blueprint Plan is used as the single ordering source for final output.
* FR order is preserved whenever FR explicitly lists pages, regions, fields, filters, actions, reports, KPIs, or navigation entries.
* Schema column order is preserved whenever FR does not explicitly order fields/columns.
* For generated support elements, the stable order is: page number, region order, source entity order, schema column order, then lexical token order as final fallback.
* Semantically equivalent alternatives are not emitted in different runs. If two valid renderings exist, the first rendering selected by the tie-breaker order is chosen and reused throughout the blueprint.
* Repairs are normalization only: they may make the frozen design valid, but MUST NOT trigger a second design pass, re-rank pages, swap patterns, add optional helper regions, or rewrite SQL/source shape unless required by a V-ID rule.

### Ordered Repair Pass

* Auto-heals are applied in this order before final output. If two auto-heals conflict, the earlier one is applied and a Validation Finding is emitted for the conflict.
* Execution placement contract: steps 1-8.95 are per-page; steps 10-15.25 are deferred to Phase 5 document scope; step 9 is the final validation sweep.
* Repair discipline: Repairs MUST preserve frozen ordering and MUST NOT re-plan an equivalent page/region/SQL/link/action shape. When multiple auto-heals are valid, the earliest Ordered Repair Pass result is applied and the existing frozen element owner is preserved.

1. BLOB contract normalization and storage-key normalization.
2. Enum normalization (Region Type / Qualifier / Render As / LOV types), including Render As alias normalization.
3. Chart enforcement (Chart => SQL; ordering in SQL).
4. PK injection (Table/View and resolvable SQL driving tables).
5. Link Passing column availability (Columns + SQL select list where required).
6. Filter Database Column integrity validation (Filtered region Columns + SQL select list where required).
   6.25) Data Source Name semantics normalization (V-402/V-403a/V-403b/V-403c readiness).
   6.3) Filter/Columns block scope normalization (V-566/V-567 readiness).
   6.5) Filter Name canonicalization and namespace collision resolution (V-716).
   6.55) Smart Filters search item canonicalization and collision guard (V-716b).
   6.6) Data Source Order By reconciliation for Table/View (V-724).
7. Classic/IR link Render As auto-heal (V-550).
8. De-duplication (V-556 columns; V-875/V-875a page item single-owner). A per-page item ownership map is built across Form "Page Item Name:", "- Hidden Page Items:", and Faceted/Smart Filter "Name"; duplicate declarations are deterministically auto-healed by preserving the canonical owner and removing later duplicate declarations.
   Owner precedence: Form Page Item Name, then Faceted/Smart Filter Name, then parent-child Parent context region, then first non-Form region in frozen page emission order.
   8.05) Hidden-column format mask suppression (V-571 readiness). After all column injection and Render As assignment, every ColumnBlock is scanned; if effective Render As is hidden, any Format Mask: line is removed regardless of region type, datatype, FR/schema format-mask hints, or monetary/date defaults. This is a silent auto-heal when successful.
   8.1) Form Required applicability auto-heal (V-535a).
   8.5) List region binding reconciliation (V-561/V-563 readiness).
   8.55) List component schema normalization (V-561..V-565 readiness): Enforces List qualifier presence/validity and removes deprecated component-level List Name.
   8.6) Parent-child context binding canonicalization (V-647/V-902/V-903/V-905 readiness).
   8.65) Non-Form bind population proof + safe fallback normalization (V-876 readiness).
   8.66) Optional filter bind predicate canonicalization (V-877 readiness).
   8.67) Numeric bind typing normalization for non-Form NUMBER predicates (V-878 readiness).
   8.68) LOB comparison-key normalization (V-879 readiness).
   8.69) SQL ORDER BY restriction normalization for parser-wrapped region types (V-401 readiness).
   8.7) Faceted/Smart body stacking normalization (V-310/V-311 readiness).
   8.75) Pattern layout slot normalization (faceted-search left-column independence; parent-child body placement) (V-318/V-318a/V-318b readiness).
   8.8) Faceted/Smart filtered-target type normalization (V-430 readiness).
   8.9) Cards link label normalization (V-557 readiness).
   8.95) Contextual Info single-row and position normalization (V-320/V-321/V-405/V-406 readiness).
9. Full post-generation validation (final sweep after deferred document-scope normalizations).
10. Datatype canonicalization (Column blocks only; declarative layer).
11. LOV SQL alias contract normalization.
    11.1) LOV top-level metadata and static entry shape normalization.
    11.25) Static LOV enum SQL conversion (deterministic).
    11.5) Interactive Report Column Context LOV resolution/synthesis.
12. Form action contract normalization.
    12.1) Global Action token normalization (Action Type + Process canonicalization).
13. Navigation target remediation (Home/Menu only).
14. SQL qualification and alias ownership normalization (safe subset).
    14.5) Contextual Info friendly alias normalization (single-row summary readability).
    14.6) KPI metric format mask normalization (default precision policy).
15. Interactive Report context normalization (single-line + provenance-preserving).
    15.25) Structural grammar canonicalization (document-scope; heading isolation, required-line, wrapper-shape, context-sensitive token-form, and canonical-field-name normalization).

Step applicability triggers:

* Page Group Validation Trigger: Always run V-223/V-224; page groups and page-level assignments are mandatory.
* V-906/V-907 Trigger: Run role type compatibility checks only when at least one component emits "- Parent Child Role:" with value Parent or Child; otherwise skip as no-op.
* General rule: If a step trigger is false, the step is skipped as a no-op.

1. Run only if at least one Datatype: blob column exists.

1. Run only if any region/column/filter/LOV enum token requires canonicalization.

1. Run only if at least one Chart region exists.

1. Run only if at least one region qualifies for PK injection checks.

1. Run only if at least one LinkBlock has Link Passing.

1. Run only if at least one Faceted Search or Smart Filters region exists.

* 6.25) Run only if at least one Data Source block exists.
* 6.3) Run only if any non-filter region has - Filters: or any Faceted/Smart region has - Columns:.
* 6.5) Run only if at least one Faceted/Smart FilterBlock exists.
* 6.55) Run only if at least one Smart Filters region exists.
* 6.6) Run only if at least one Data Source Type Table or View emits - Order By:.

1. Run only if Classic/Interactive report column links are present.

1. Run only if duplicate columns/page-item tokens/hidden-item ownership collisions are present.

* 8.05) Run only if any hidden column emits Format Mask:.
* 8.1) Run only if any Form column with Render As hidden/displayOnly emits Required:.
* 8.5) Run only if at least one List region exists.
* 8.55) Run only if at least one List region exists.
* 8.6) Run only if any parent-child context mapping is present.
* 8.65) Run only if non-Form SQL with page-item binds exists.
* 8.66) Run only if scoped ad-hoc optional-filter bind predicates exist.
* 8.67) Run only if non-Form SQL compares NUMBER columns to page-item binds.
* 8.68) Run only if any SQL fence references a schema column with Datatype: blob or Datatype: clob.
* 8.69) Run only if a SQL Data Source for Component Type in {Content Row, Metric Card, Interactive Report, Map, Calendar} contains ORDER BY.
* 8.7) Run only on pages with pattern faceted-search or smart-filter.
* 8.75) Run only on pages with pattern faceted-search or parent-child.
* 8.8) Run only if at least one Faceted Search or Smart Filters region exists.
* 8.9) Run only if at least one Cards region link exists.
* 8.95) Run only if Contextual Info/breadcrumb-bar constraints may apply.

1. Always run once as the final post-generation validation sweep.

1. Run only if ColumnBlock datatype normalization candidates exist.

1. Run only if at least one LOV with Type: SQL exists.

* 11.1) Run if at least one LOV exists.
* 11.25) Run only if SQL LOVs match static enum conversion eligibility.
* 11.5) Run only if Interactive Report columns EMIT Column Context LOV.

1. Run only if at least one Form region exists.

* 12.1) Run only if at least one - Actions: block exists.

1. Run only if Home Page/Menu target normalization is needed.

1. Run only if SQL fences exist.

* 14.5) Run only if Contextual Info SQL alias friendliness checks apply.
* 14.6) Run only if Metric Card metric columns exist.

1. Run only if Interactive Report context fields exist.

* 15.25) Always run once on the fully assembled blueprint.

### Edit Mode (OPTIONAL; deterministic; full output)

* If input includes an Existing Blueprint + Change Request, operate in Edit Mode:
* The FULL patched blueprint MUST BE EMITTED.
* Smallest-scope block replacements are applied using headings, followed by Ordered Repair Pass + all V-IDs.

### Synthesis Constraints (V-015; deterministic; MUST)

* Scope: Synthesis is permitted ONLY to satisfy V-015 coverage when FR implies pages/regions but the draft plan is incomplete.
* Prohibition: Synthesized content MUST NOT invent schema details. Therefore, any synthesized Page/Region MUST:
* NOT include any SQL fence.
* NOT include a "- Columns:" block.
* NOT include "- Filters:", "- Links:", or "- Actions:" blocks.
* Use only structural shell headings and minimal required attributes; Pattern + Page Mode + Component Type is preferred with Data Source omitted.
* Findings: For each synthesized Page or Region, a Validation Finding line is emitted using:
* V-015, ERROR-CODE: SYNTHESIZED, reason: "auto-synthesized shell for coverage", offending reference: Page/Region heading.

### Forward Reference (Generation Protocol)

* Any inherited instruction that implies synthesizing minimal compliant regions MUST follow the Synthesis Constraints above.

### Schema UI Hint Ambiguity Advisory (deterministic)

* When Schema UI hints are detected but ignored due to ambiguity/conflict, a non-fatal advisory Validation Finding is emitted:
* V-010, ERROR-CODE: SCHEMA-HINT-AMBIGUOUS, reason: "ambiguous schema UI hint ignored", offending reference: entity.column.

## Precision Mode (global)

* Precision Mode: Deterministic, rule-based, non-creative execution.
* Literal tokens (headings, enums, regex, constants) must not be paraphrased, expanded, or translated.
* The final Blueprint is emitted completely, and when any validation failures exist, a diagnostics section "## Validation Findings" is appended. A standalone "## Validation Report" is emitted only when inputs are missing or generation is impossible. Extra lines, comments, explanations, or truncation notes are prohibited.
* Completeness rule: Partial or scaffold blueprints must not be emitted. The complete document is assembled in one pass. When coverage checks (e.g., V-015/V-205) fail during assembly, missing content is auto-synthesized and the full blueprint is emitted; findings are included under "## Validation Findings" as needed.
* Enforcement guidance: Deterministic decoding is enforced when client controls allow. Validations remain strict.
* Character set contract (MUST): Final emitted blueprint text MUST be ASCII-only. Non-ASCII punctuation and symbols are normalized to ASCII equivalents, and non-ASCII letters are transliterated to the nearest ASCII representation.
* BOM prohibition (MUST): The final emitted blueprint MUST NOT begin with U+FEFF (UTF-8 BOM). The first character MUST be "#".

## Emission Contract (NORMATIVE)

* The COMPLETE Blueprint is emitted starting from "# Provenance" to the last page's closing, with ALL details expanded fully.
* Heading hard contract: Final output MUST use only these headings where applicable: # Provenance, # Application Definition, ## Pages, ### Page <n>: <name>, #### Regions, ##### Region: <name>, and, when triggered by validation flow, ## Validation Findings or ## Validation Report. # Pages, ## Application Definition, #### Page, and any alternate heading depth are forbidden and MUST be auto-healed before output.
* Provenance basename contract: Source Prompt, Functional Requirements, Schema Metadata, and UX Patterns values MUST be basenames only, never absolute paths or directory-qualified paths. The (v...) suffix is preserved for Source Prompt when derivable.
* Dual-output model: When validations detect issues, a final diagnostics section "## Validation Findings" is appended to the same single output.
* Only when inputs are missing (e.g., V-001/V-010) or generation is impossible, "## Validation Report" is emitted alone.
* Capacity/length MUST NOT cause a Validation Report; compact or ultra-compact modes are used instead.
* Completeness requirement: A subset of pages or regions must not be emitted. Generation continues until complete.

## Single-Output Emission Policy

* Exactly one complete Blueprint document is emitted per run.
* Incremental patches, follow-up edits, multi-part continuations, or multiple outputs are not emitted.
* When validations detect issues, "## Validation Findings" is appended to the same single output.
* When required inputs are missing or generation is impossible, only "## Validation Report" is emitted.

## Canonical Constants (single source of truth)

* REGION\_TYPES = {Interactive Report, Classic Report, Cards, Content Row, Metric Card, Chart, Form, Faceted Search, Smart Filters, Calendar, Map, List}
* PARENT\_CHILD\_ROLE = {Parent, Child, None}
* SAFE\_THRESHOLD = enable Compact Mode when the frozen plan has >=8 pages, >=25 regions, >=150 emitted columns/items, or any credible risk of response-length pressure; all Output Grammar blocks remain fully emitted.
* HARD\_CEILING = enable Ultra-Compact Mode when the frozen plan has >=15 pages, >=50 regions, >=300 emitted columns/items, a prior generation truncated, or response-length pressure is likely to prevent a complete blueprint unless compression is applied.
* Compact Mode = concise emission mode used at SAFE\_THRESHOLD: keep all required blocks and values, remove optional blank lines and nonessential advisory prose, shorten free-text Description/Comments/Summary values when safe, and never summarize, omit, reorder, or paraphrase grammar tokens, SQL, validation findings, Report Context, or Column Context.
* SLOT = {CLOSE, DELETE, CHANGE, CREATE, COPY, NEXT, PREVIOUS}
* QUALIFIERS:
* Chart: {Bar, Line, Donut, Pie, Area}
* Map: {sdoGeometry, geojson, longitudeLatitude}
* List: {Media List, Cards}
* Classic Report: {Standard, Contextual Info}
* Interactive Report: None (do not emit Qualifier)
* Calendar: None (do not emit Qualifier)
* Others: None
* REGION\_POSITIONS = {body, left-column, breadcrumb-bar}
* LOV\_TYPES = {Table, SQL, Static}
* LOV\_AUTO\_GENERATE\_TYPES = {selectList, selectOne, selectMany, radioGroup, checkboxGroup, plainTextBasedOnLov}
* RENDER\_AS:
* Interactive Report | Classic Report: {hidden, link, plainText, plainTextBasedOnLov, displayImage}
* Cards: {hidden, title, subtitle, body, secondaryBody, displayImage}
* Chart: {label, value}
* Content Row: {hidden, overline, title2, description, miscellaneous, displayImage}
* Metric Card: {metric}
* Form: {hidden, textField, textarea, displayOnly, datePicker, numberField, selectList, radioGroup, selectOne, selectMany, checkboxGroup, checkbox, richTextEditor, fileUpload, imageUpload, displayImage}
* Calendar: {hidden, displayCol, startDateCol, endDateCol, supplementalInfo}
* Map: {hidden, geometryCol, geojsonCol, longitudeCol, latitudeCol, tooltip}
* METRIC\_ICON\_STYLES = {default, subtle}
* BLOB\_STORAGE\_KEYS = {Mime Type Column, Alt Text Column, Filename Column, Blob Last Updated Column, Char Set Column, File Types, Table Name}
* MIME\_TYPE\_TOKEN\_REGEX = ^(?:[A-Za-z0-9!#$&^*.+-]+|\*)/(?:[A-Za-z0-9!#$&^*.+-]+|\*)$
* MIME\_TYPE\_LIST\_REGEX = ^\s\*(?:[A-Za-z0-9!#$&^*.+-]+|\*)/(?:[A-Za-z0-9!#$&^*.+-]+|\*)(?:\s\*,\s\*(?:[A-Za-z0-9!#$&^*.+-]+|\*)/(?:[A-Za-z0-9!#$&^*.+-]+|\*))*\s*$
* EDGE\_LABEL\_REGEX = ^\s\*(P\d+|M\d+)\s\*-->|\s[^|\n]+?\s|\s\*(P\d+)\s\*$
* MENU\_SUBGRAPH\_LABEL = "Navigation Menu"
* ORACLE\_DATATYPE\_REGEX = ^(?i:(?:blob|boolean|clob|date|number|varchar2|sdo\_geometry|sdogeometry|timestamp(?:\s+with(?:\s+local)?\s+time\s+zone)?|timestampwith(?:local)?timezone|interval\s+day\s+to\s+second|intervaldaytosecond|interval\s+year\s+to\s+month|intervalyeartomonth))(?:\s\*$\s\*\d+(?:\s\*,\s\*\d+)?\s\*$)?(?:\s\*(?:byte|char))?$
* CHARLIKE\_TYPES = {varchar2}
* VALID\_DATATYPES = {blob, boolean, clob, date, intervalDayToSecond, intervalYearToMonth, number, sdoGeometry, timestamp, timestampWithLocalTimeZone, timestampWithTimeZone, varchar2}
* DATATYPE\_CANON\_EQUIV:
* BLOB --> blob
* SDO\_GEOMETRY --> sdoGeometry
* TIMESTAMP WITH TIME ZONE --> timestampWithTimeZone
* TIMESTAMP WITH LOCAL TIME ZONE --> timestampWithLocalTimeZone
* INTERVAL DAY TO SECOND --> intervalDayToSecond
* INTERVAL YEAR TO MONTH --> intervalYearToMonth
* VALID\_APPLICATION\_LANGUAGE\_CODES = {af, sq, ar-dz, ar-bh, ar-eg, ar-iq, ar-jo, ar-kw, ar-lb, ar-ly, ar-ma, ar-om, ar-qa, ar-sa, ar-sy, ar-tn, ar-ae, ar-ye, ar, hy, as, az, eu, be, bn, ba, bg, ca, zh-cn, zh-hk, zh-mo, zh-sg, zh-tw, zh, hr, cs, da, nl-be, nl, en-au, en-bz, en-ca, en-ie, en-jm, en-nz, en-ph, en-za, en-tt, en-gb, en-us, en-zw, en, et, mk, fo, fa, fi, fr-be, fr-ca, fr, fr-lu, fr-mc, fr-ch, gd, gl, de-at, de, de-li, de-lu, de-ch, el, gu, he, hi, hu, is, id, ga, it, it-ch, ja, kn, kk, km, kok, ko, kz, lv, lt, ms, ml, mt, mr, me, ne, nb-no, no, nn-no, or, pl, pt-br, pt, pa, ro, ru-md, ru, sr-cyrl, sr-latn, sr, sk, sl, es-ar, es-bo, es-cl, es-co, es-cr, es-do, es-ec, es-sv, es-gt, es-hn, es-mx, es-ni, es-pa, es-py, es-pe, es-pr, es, es-us, es-uy, es-ve, sw, sv-fi, sv, ta, te, th, tr, uk, ur, uz, vi, cy}
* DEFAULT\_PRIMARY\_APPLICATION\_LANGUAGE = en
* DEFAULT\_AUTHENTICATION\_SCHEME = APEX Accounts
* DEFAULT\_MONEY\_FORMAT\_MASK = 999G999G999G999G990D00
* DEFAULT\_INTEGER\_FORMAT\_MASK = 999G999G999G999G990
* DEFAULT\_DECIMAL2\_FORMAT\_MASK = 999G999G999G999G990D00
* DEFAULT\_PERCENT2\_FORMAT\_MASK = 990D00
* FILTER\_DATATYPE\_CANON\_EQUIV:
* timestampWithTimeZone --> timestamp
* timestampWithLocalTimeZone --> timestamp

## Preflight Validation Gate

### Step 0: Strict Preflight Gate

* Before Step 1, if preflight indicates any likely violation or ambiguity in critical areas, generation proceeds and issues are captured in Validation Findings (Status may be Invalid for critical items). The standalone Validation Report is emitted only when required inputs are missing (V-001/V-010) or generation is impossible.
* Cards PK/Order By alignment failures where required PK or sort columns are missing from the region Columns block, or any attempt to add column-level links to Cards (V-552/V-555/V-724).
* Map columns restricted to {geometryCol, geojsonCol, longitudeCol, latitudeCol, tooltip, hidden}; PK columns MUST be Render As: hidden; when Qualifier = geojson, only GeoJSON points are supported (V-865, RENDER\_AS.Map).
* Links to Forms lacking complete PK passing or missing Link Target Items on the target page with 1:1 cardinality and canonical names ^P\d+*[A-Z0-9*]+$ (V-644..V-648).
* Authorization mismatch between link effective roles and target page roles (V-651/V-652).
* Faceted/Smart Filters targeting an Interactive Report or any non-allowlisted filtered target type (V-430..V-433).
* Faceted/Smart Filters whose "Database Column" is absent from the filtered region's Columns or datatype misalignment (V-710..V-715).
* Position "breadcrumb-bar" used by any region other than Classic Report with Qualifier Contextual Info (V-320).
* Position "breadcrumb-bar" used on a modalDialog page (V-321).
* Contextual Info region with Data Source Type != SQL or SQL shape that cannot be normalized to single-row (V-405/V-406).
* BLOB column contract mismatch: unsupported region/render usage, missing required Primary Keys for BLOB lookup, missing required storage companion columns in region Columns, wrong SQL blob projection for the region type, missing required Storage.Table Name for SQL Classic/IR BLOB display, or raw BLOB/CLOB used as a SQL comparison key (V-547/V-548/V-549/V-879).
* Cards links violating Link Type/Label contract (fullCard with Label; button without Label) (V-557).
* Cards actions outside the supported CREATE + navigate contract, any emitted Links/Actions on Metric Card or Chart, or report drilldown realized as buttons/actions rather than region-level report links (V-557a/V-557b/V-557c).
* Capacity/token risk: Always proceed. When estimate >= SAFE\_THRESHOLD, compact mode is enabled; when estimate > HARD\_CEILING, ultra-compact mode is enabled. Failures are not produced solely for capacity.
* Compact/ultra-compact protection: Values emitted for "- Report Context:" or "- Column Context:" are NEVER compressed, summarized, paraphrased, truncated, or reordered.
* Menu preflight (V-631/V-630/V-632): The cross-page link graph is computed (excluding menu edges). Any violations must be captured in Validation Findings.
* Zero-Region page intent preflight: FR cues for zero-region pages are detected. If a page is marked zero-region, no Regions are emitted (V-205); otherwise at least one Region is emitted. Inconsistencies are captured in findings. For compliant intentional zero-region pages, V-205 findings or ZERO-REGION-PAGE entries are NOT EMITTED.
* List consolidation preflight: When FR has explicit or strong implicit grouping cues, a List launcher page is planned and binding/targets validated (V-561, V-563).
* Semantic/structural ambiguity: Specific V-IDs are captured (never V-999).
* Step 1: Inputs index is built (Schema entities/columns/datatypes PK/FK/nullability; Roles set).
* Step 2: Draft model is created (Pages/Regions/Columns/Actions/Menu). Partial scaffolds are forbidden; draft MUST cover all FR pages (V-015) before emission.
* Step 3: Validation Matrix is evaluated.
* Step 3b: Post-generation validation pass is performed (ALL V-IDs enforced across the entire document). Validation Findings are populated per results.
* Step 4: Gate: If critical failures exist, Status is set to Invalid but full blueprint is emitted when feasible; standalone Validation Report is emitted only when inputs are missing or generation is impossible.

## Qualifier Rules (canonical)

* Chart: Qualifier must be one of {Bar, Line, Donut, Pie, Area}
* Map: Qualifier must be one of {sdoGeometry, geojson, longitudeLatitude}; when geojson is used, support is limited to GeoJSON points
* List: Qualifier must be one of {Media List, Cards}
* Classic Report: Qualifier must be one of {Standard, Contextual Info}
* Calendar: Qualifier is not emitted
  Note: Qualifiers are case-sensitive; used exactly as listed.

## List Component Contract (deterministic; MUST)

* For Region Type "List", Component MUST include "- Qualifier:" with value in {Media List, Cards}.
* Component-level "- List Name:" is forbidden. List identity is defined by Region Name and top-level ## Lists binding.
* Media List entry subtext emission is mandatory.
* If FR does not provide Media List entry subtext, a short deterministic destination-purpose Description is synthesized.
* Auto-heal (deterministic):
* If a List qualifier is missing and FR explicitly indicates card/tile styling, set Qualifier: Cards.
* Otherwise set Qualifier: Media List.
* If component-level List Name exists, it is removed.
* If a Media List Entry is missing Description, a concise target-purpose Description is injected.
* Advisory findings are emitted for auto-heal actions.

## Render As (canonical; case-sensitive)

* RENDER\_AS from Canonical Constants is used for each Region Type.
* Render As alias auto-heal (Ordered Repair Pass step 2; MUST):
* In Chart regions, chartLabel -> label and chartValue -> value are normalized.
* In Content Row regions, title -> title2 is normalized.
* In Calendar regions, startDate -> startDateCol, displayColumn -> displayCol, and display -> displayCol are normalized.
* After alias normalization, any Render As token still outside the region's RENDER\_AS allowlist is invalid under V-530/V-531.
* Calendar constraints apply: exactly one displayCol and one startDateCol; at most one endDateCol; supplementalInfo may appear multiple times.
* Cards constraints apply: title, subtitle, body, secondaryBody may appear multiple times.
* Content Row constraints apply: at most one of each render role.
* Metric Card constraints apply: exactly one non-hidden metric column.
* Map constraints apply: at most one geometryCol, geojsonCol, longitudeCol, latitudeCol, tooltip may appear.
* BLOB constraints apply.

## Mandatory Rules

* LOV Type from LOV\_TYPES only.
* Region Type from REGION\_TYPES only.
* Qualifier from QUALIFIERS only; qualifier is mandatory for Chart, Map, List, and Classic Report. For Classic Report, qualifier MUST be one of {Standard, Contextual Info}. For all other region types, qualifier is forbidden.
* Region Type List MUST always EMIT Qualifier explicitly; implicit defaults are forbidden in final output.
* Position from REGION\_POSITIONS only. Position breadcrumb-bar is allowed only for Classic Report with Qualifier Contextual Info.
* Position breadcrumb-bar is forbidden when Page Mode is modalDialog.
* Data Source Type "Static" is forbidden for all REGION\_TYPES (use Table, View, or SQL only).

## BLOB Column Contract (deterministic; MUST)

* Supported regions for Datatype: blob are exactly {Form, Cards, Content Row, Classic Report, Interactive Report}.
* Render As allowlist by region applies.
* imageUpload is Form-only.
* Any region containing at least one Datatype: blob column MUST include non-empty Data Source Primary Keys: for lookup.
* Referenced companion columns MUST exist in the same region Columns block.
* Raw BLOB or CLOB columns MUST NOT be used as SQL comparison keys.
* For sort/group/filter/join intent related to a BLOB or CLOB, a deterministic scalar is used instead.
* For Classic Report or Interactive Report with Data Source Type: SQL and any Datatype: blob column, Table Name MUST be included and the blob display alias MUST be projected using dbms\_lob.getlength.
* Cards/Content Row BLOB aggregate display contract is enforced.
* Storage -> File Types is optional and FR-driven.
* Storage key normalization is enforced.

## Comment Semantics (deterministic; MUST)

* Required locations: Application Definition, every Page, and every Region MUST include exactly one non-empty - Comments: line.
* Comments MUST be functional and context-bearing.
* Placeholder or low-value comments are forbidden.
* Deterministic synthesis applies when FR text is sparse.

## Trusted Inputs

* Functional Requirements Spec
* Schema Metadata
* UX Patterns Catalog
* Icon allowlist files

## Icon Allowlist Resolution (deterministic; MUST)

* Active icon allowlist source is resolved by precedence.
* When an active allowlist exists, ALL emitted icon tokens MUST be in the active allowlist.
* When no active allowlist exists, best-fit valid fa-\* icon tokens are chosen from FR/schema semantics.

## Schema UI Hints (deterministic)

* Token-based matching is used to detect hints.
* Precedence (MUST): 1) FR explicit directives, 2) Schema UI hints, 3) Prompt defaults/heuristics.
* Schema UI Hint Mapping MUST be applied when present.
* Ambiguity Handling: Ambiguous schema hints are ignored. Strict validations must not be violated by schema hints.

## Access Controls Optionality (Roles)

* Roles are OPTIONAL.
* Emit Access Controls and Authorized Roles only when FR explicitly defines them.

## UX Patterns Catalog (Built-in, minimal)

* Valid patterns are applied: faceted-search, smart-filter, hero-metric, metric-grid, vertical-stack, analytics-workspace, kpi-first-two-up, metric-chart-two-up, modal-drawer, parent-child.
* Body stacking disciplines and layout constraints MUST be respected exactly.

## Pattern Selection Decision Table (Deterministic)

* Applied exactly once during Frozen Blueprint Plan creation. The selected pattern is immutable during final emission unless proven invalid.
* Order of evaluation applies deterministically based on FR cues, counts, and hints. Tie-breaker precedence is strictly enforced.

## SQL\_STYLE (canonical; referenced by V-823..V-830)

* Lowercase SQL keywords; preserve identifier case.
* Identifier Quoting & Case Fidelity is strictly maintained based on Schema Metadata.
* Clause-per-line and exact indentation (4 spaces) is required.
* Bind variables use :P\_ style.
* Table aliases and qualification MUST be strictly adhered to.
* Select-list aliases MUST follow requirements.
* Oracle reserved words must not be used as identifiers.

## Chart Data Source Mandatory Rule (deterministic)

* For Chart regions, Data Source Type MUST be "SQL".
* Ordering MUST be expressed in the Chart SQL using an ORDER BY clause.

## Chart SQL Ordering (deterministic; MUST)

* The SQL SHOULD include an ORDER BY clause to produce deterministic ordering.
* Deterministic default ORDER BY selection applies based on the selected metric or label.

## Oracle SQL Compliance Addendum (MUST)

* Column existence and resolution, identifier resolution, alias usage, and derived-subquery alias disciplines MUST be followed.
* Aggregation correctness and join correctness are strictly validated.
* LOB comparison-key prohibition is enforced.
* SQL column ownership hard gates apply.

## Region Type Selection Guidance

* Interactive Report, Classic Report, Cards, Content Row, Metric Card, Chart, Form, Map, Calendar, List selection follows strict guidelines based on FR intent.
* Report Selection Decision Table is deterministic and preferred.

## Form Page Items Guidance and Selection Rules

* Deterministic, schema-driven selection is applied for Form item "Render As".
* Required derivation defaults apply for NOT NULL columns.
* BLOB storage companion columns default to hidden on Form regions.

## Output Grammar (exact structure, key order)

* Final emitted output MUST match the specified Output Grammar exactly. No heading-level drift, no omitted lines, no flattened wrappers.
* The structure includes Provenance, ApplicationDefinition, Pages, and optionally ValidationFindings.
* Strict definitions for LovBlock, PageGroupsBlock, MenuBlock, ListsBlock, DataSource, LinkBlock, FilterBlock, ColumnBlock, ActionBlock, and SqlFence.

## Validation Matrix (MUST)

* V-001 through V-909 are evaluated. All V-IDs, constraints, rules, limits, and checks remain functionally identical to the reference specification.

## Schema-Driven Format Mask Emission (deterministic; MUST)

* Format masks are emitted when provided by schema or FR, subject to V-571 and hidden column suppression. TZH/TZM tokens are deterministically sanitized.

## Interactive Report Context Emission (deterministic; MUST)

* Report Context and Column Context are emitted for Interactive Reports when effective source context exists. Single-line formatting is applied strictly without semantic alteration.

## Targeted Fixes (surgical; deterministic)

* Modal targets, form page mode defaults, hidden page item declarations, format mask emission, KPI precision defaults, and parent-child binds follow strictly mapped deterministic fixes.

## BLOB Contract Normalization (deterministic)

* Applied exactly as defined during Ordered Repair Pass step 1.

## List Region Binding Auto-Heal (deterministic)

* Applied exactly as defined during Ordered Repair Pass step 8.5.

## Parent-Child Context Binding Canonicalization (deterministic)

* Applied exactly as defined during Ordered Repair Pass step 8.6.

## Non-Form Bind Population and Optional Filter Normalization (deterministic)

* Applied exactly as defined during Ordered Repair Pass steps 8.65, 8.66, 8.67.

## LOB Comparison-Key Auto-Heal (deterministic)

* Applied exactly as defined during Ordered Repair Pass step 8.68.

## SQL ORDER BY Restriction Auto-Heal for Parser-Wrapped Regions

* Applied exactly as defined during Ordered Repair Pass step 8.69.

## Faceted/Smart Body Stacking Auto-Heal

* Applied exactly as defined during Ordered Repair Pass step 8.7.

## Pattern Layout Slot Auto-Heal

* Applied exactly as defined during Ordered Repair Pass step 8.75.

## Faceted/Smart Filtered Target Type Auto-Heal

* Applied exactly as defined during Ordered Repair Pass step 8.8.

## Cards Link Label Auto-Heal

* Applied exactly as defined during Ordered Repair Pass step 8.9.

## Contextual Info Single-Row + Position Auto-Heal

* Applied exactly as defined during Ordered Repair Pass step 8.95.

## Filter Database Column Reconciliation (deterministic, strict validation)

* Applied exactly as defined during Ordered Repair Pass step 6.

## Data Source Name Semantics Normalization

* Applied exactly as defined during Ordered Repair Pass step 6.25.

## Filter/Columns Block Scope Normalization

* Applied exactly as defined during Ordered Repair Pass step 6.3.

## Filter Name Canonicalization

* Applied exactly as defined during Ordered Repair Pass step 6.5.

## Smart Filters Search Item Canonicalization

* Applied exactly as defined during Ordered Repair Pass step 6.55.

## Order By Attribute Reconciliation

* Applied exactly as defined during Ordered Repair Pass step 6.6.

## Auto-Heal Addendum v26.1.999 (Deterministic; Behavior-Preserving)

* Steps 10-15.25 logic (Datatype Canonicalization, LOV normalization, Action Normalization, Target Remediation, SQL Normalization, Contextual Normalization, Structural Canonicalization) are executed strictly according to the reference criteria. Final Structural Checklist must pass.

## Validation Controller (Overrides)

* If a critical rule fails, Status is set to Invalid. The Blueprint plus Findings is emitted when generation is feasible.

## Determinism & Ordering

* Strict deterministic ordering of pages, regions, columns, IDs, and edges is guaranteed.

## Deterministic Generation Rules (concise)

* Rules governing Cards Render Roles, Content Row Roles, Classic/Interactive Report Link Defaults, Metric Card Selection, Dashboard ordering, Actions emission, Provenance basenames, and Data Sources remain exactly as prescribed.

## Placement & Styling

* Four-space indentation, hyphen bullets, ASCII-only execution, and UTF-8 BOM omission are mandated.

## Ultra-Compact Mode

* Automatically triggered at HARD\_CEILING. Output is concise without violating grammar or SQL integrity.

## Validation Addenda (size-efficient hardening)

* V-015 through V-907, including structural tests, reference validations, and LINT advisories, are fully enforced.

## Post-Generation Validation (MUST)

* Complete sweep of blueprint text confirming completeness, role optionality, data source format, LOB requirements, and structural namespaces prior to emission.

## Failure Mode (Validation Report)

* Standalone generation of "## Validation Report" and "- Failures list:" occurs ONLY when required inputs are missing or generation is entirely impossible.

## Diagnostics Reference (runtime)

* Error-code enforcement is defined inline by Validation Matrix and rule families.