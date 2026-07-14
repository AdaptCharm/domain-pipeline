#!/usr/bin/env python3
"""
domain_pipeline.py
===================
Domain Project Generator CLI.
Orchestrates AI prompts, dumps, and project validation.
"""

import os
import sys
import json
import re
import textwrap
from pathlib import Path
from typing import List, Dict, Optional

# ---------------------------------------------------------------------------
# Constants & Shared Templates
# ---------------------------------------------------------------------------
TEMPLATE_VERSION = "2.6"

OUTPUT_PROTOCOL = textwrap.dedent("""\
    OUTPUT PROTOCOL (read carefully):
    - Wrap EACH deliverable file below in its own marker pair, exactly:
      <OUTPUT_START file="EXACT_FILENAME">
      ...full file content, nothing added or removed...
      <OUTPUT_END>
    - Use the EXACT filename given for each block below.
    - Output NOTHING outside the marker blocks.
""")

REFERENCE_NOTE = textwrap.dedent("""\
    A NOTE ON REFERENCE FILES: Embedded reference files appear in the 
    REFERENCE FILES section above. Treat each embedded file exactly as if 
    it had been attached under that filename.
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
    You are generating TWO re-runnable Oracle Database DDL scripts.
    Match the section structure and conventions of the reference schema precisely.

    {{OUTPUT_PROTOCOL}}
    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SCHEMA PREFIX: {{PREFIX}}
    ENTITIES:
    {{ENTITIES}}
    RELATIONSHIPS:
    {{RELATIONSHIPS}}

    BLOCK 1 -- file="{{SLUG}}-schema-19c.sql" -- Oracle 19c-compatible baseline.
    BLOCK 2 -- file="{{SLUG}}-schema-26ai.sql" -- Oracle Database 26ai variant.
""")

TEMPLATE_SEED = textwrap.dedent("""\
    You are generating TWO re-runnable Oracle seed-data scripts.
    Match the structure and realism conventions of the reference seed-data precisely.

    {{OUTPUT_PROTOCOL}}
    {{REFERENCE_NOTE}}

    SCHEMA: Respect every table, column, and constraint in the attached DDL files.

    BLOCK 1 -- file="{{SLUG}}-seed-data-19c.sql" -- seeds 19c schema.
    BLOCK 2 -- file="{{SLUG}}-seed-data-26ai.sql" -- seeds 26ai schema.
""")

TEMPLATE_METADATA = textwrap.dedent("""\
    You are generating a schema metadata document.
    Match the section structure and vocabulary of the reference metadata file precisely.

    {{OUTPUT_PROTOCOL}}
    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SOURCE: Use the baseline 19c schema as ground truth.

    BLOCK -- file="{{SLUG}}-schema-metadata.md"
""")

TEMPLATE_FR = textwrap.dedent("""\
    You are generating a functional requirements document in EARS syntax.

    {{OUTPUT_PROTOCOL}}
    {{REFERENCE_NOTE}}

    DOMAIN: {{DOMAIN}}
    SCHEMA: Use ONLY the attached schema-metadata.md.

    BLOCK -- file="{{SLUG}-functional-requirements.md"
""")

TEMPLATE_BLUEPRINT = textwrap.dedent("""\
    ## TASK

    Using the prompt and icon allowlist files:
    - references/blueprint-prompt.md
    - references/apex-fa-icons-allowlist.txt

    Generate:
    - out/{{SLUG}}-blueprint.md

    Using:
    - out/{{SLUG}-functional-requirements.md
    - out/{{SLUG}-schema-metadata.md

    Don't read any other files unless directed by the prompt.
""")

# ---------------------------------------------------------------------------
# Core Utilities
# ---------------------------------------------------------------------------

def detect_language(file_path: Path) -> str:
    return {
        ".sql": "sql", ".md": "markdown", ".txt": "text", ".json": "json",
        ".py": "python", ".yml": "yaml", ".yaml": "yaml", ".csv": "text",
    }.get(file_path.suffix.lower(), "text")

def generate_tree_str(files: List[Path]) -> str:
    # Group files by their parent directory
    tree_dict = {}
    for f in files:
        folder = f.parent.name
        if folder not in tree_dict:
            tree_dict[folder] = []
        tree_dict[folder].append(f.name)
    
    if not tree_dict:
        return ""
        
    lines = ["."]
    folders = sorted(list(tree_dict.keys()))
    for i, folder in enumerate(folders):
        is_last_folder = (i == len(folders) - 1)
        folder_prefix = "└── " if is_last_folder else "├── "
        lines.append(f"{folder_prefix}{folder}/")
        
        file_list = sorted(tree_dict[folder])
        for j, file in enumerate(file_list):
            is_last_file = (j == len(file_list) - 1)
            if is_last_folder:
                file_prefix = "    └── " if is_last_file else "    ├── "
            else:
                file_prefix = "│   └── " if is_last_file else "│   ├── "
            lines.append(f"{file_prefix}{file}")
            
    return "\n".join(lines)

def embed_files(prompt: str, files: List[Path]) -> str:
    blocks = []
    valid_files = [f for f in files if f.exists()]
    
    for f in valid_files:
        lang = detect_language(f)
        blocks.append(
            f"### File: {f.parent.name}/{f.name}\n"
            f"Language: {lang}\n"
            f"```{lang}\n"
            f"{f.read_text(encoding='utf-8')}\n"
            f"```"
        )
        
    if not blocks:
        return prompt
        
    tree_str = generate_tree_str(valid_files)
    tree_section = (
        "DIRECTORY TREE\n"
        "===============\n\n"
        "```text\n"
        f"{tree_str}\n"
        "```\n\n"
    )
    
    return (
        tree_section +
        "REFERENCE FILES\n"
        "===============\n\n"
        + "\n---\n".join(blocks)
        + "\n\n"
        + prompt
    )

def fill_template(template: str, mapping: dict) -> str:
    out = template
    for key, value in mapping.items():
        out = out.replace("{{" + key + "}}", str(value))
    return out

# ---------------------------------------------------------------------------
# Project Management
# ---------------------------------------------------------------------------

class DomainProject:
    def __init__(self, domain_name: str, base_dir: str = "projects", refs_dir: str = "references"):
        self.raw_name = domain_name
        self.slug = re.sub(r"[^a-z0-9-]", "-", domain_name.lower()).strip("-")
        
        self.project_dir = Path(base_dir) / self.slug
        self.prompts_dir = self.project_dir / "prompts"
        self.out_dir = self.project_dir / "out"
        self.dump_file = self.project_dir / "dump.txt"
        self.manifest_file = self.project_dir / "project.json"
        
        # Shared references directory at the root level
        self.refs_dir = Path(refs_dir)
        
        self.expected_files = [
            f"{self.slug}-schema-19c.sql",
            f"{self.slug}-schema-26ai.sql",
            f"{self.slug}-seed-data-19c.sql",
            f"{self.slug}-seed-data-26ai.sql",
            f"{self.slug}-schema-metadata.md",
            f"{self.slug}-functional-requirements.md",
            f"{self.slug}-blueprint.md"
        ]

    def init_project(self, desc: str, prefix: str, entities: str, rels: str):
        self.prompts_dir.mkdir(parents=True, exist_ok=True)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.refs_dir.mkdir(parents=True, exist_ok=True) # Ensure global refs folder exists
        self.dump_file.touch(exist_ok=True)

        manifest = {
            "domain": self.raw_name,
            "slug": self.slug,
            "description": desc,
            "prefix": prefix,
            "entities": entities,
            "relationships": rels,
            "template_version": TEMPLATE_VERSION,
            "stages": {
                "prompts_created": True,
                "dump_split": False,
                "blueprint_prompt": False
            }
        }
        self.save_manifest(manifest)

    def load_manifest(self) -> dict:
        if self.manifest_file.exists():
            return json.loads(self.manifest_file.read_text(encoding="utf-8"))
        return {}

    def save_manifest(self, data: dict):
        self.manifest_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

# ---------------------------------------------------------------------------
# CLI Commands
# ---------------------------------------------------------------------------

def cmd_create_prompts():
    domain = input("Domain name:\n> ")
    proj = DomainProject(domain)
    
    if proj.manifest_file.exists():
        print(f"Project '{proj.slug}' already exists. Load settings and generate next prompts? (y/n)")
        if input("> ").lower() != 'y': return
        manifest = proj.load_manifest()
        desc = manifest.get("description", "")
        prefix = manifest.get("prefix", "")
        entities = manifest.get("entities", "")
        rels = manifest.get("relationships", "")
    else:
        desc = input("Description (e.g. Short-term rental marketplace...):\n> ")
        prefix = input("Prefix (e.g. ABNB):\n> ")
        entities = input("Entities (semicolon separated) [Leave blank for AI to design]:\n> ")
        rels = input("Relationships (semicolon separated) [Leave blank for AI to design]:\n> ")

    proj.init_project(desc, prefix, entities, rels)

    # Handle defaults safely
    entities_formatted = "\n".join(f"- {e.strip()}" for e in entities.split(";") if e.strip())
    if not entities_formatted.strip():
        entities_formatted = DEFAULT_ENTITIES_TEXT
        
    rels_formatted = "\n".join(f"- {r.strip()}" for r in rels.split(";") if r.strip())
    if not rels_formatted.strip():
        rels_formatted = DEFAULT_RELS_TEXT

    mapping = {
        "DOMAIN": desc,
        "PREFIX": prefix.upper(),
        "SLUG": proj.slug,
        "ENTITIES": entities_formatted,
        "RELATIONSHIPS": rels_formatted,
        "OUTPUT_PROTOCOL": OUTPUT_PROTOCOL,
        "REFERENCE_NOTE": REFERENCE_NOTE
    }

    print(f"\nEvaluating prompts for {proj.slug}...")
    
    # Define Prompts and their required dependencies
    pipeline_prompts = [
        (
            "01_ddl_prompt.txt", 
            TEMPLATE_DDL, 
            [proj.refs_dir / "order-entry-schema-19c.sql"]
        ),
        (
            "02_seed_data_prompt.txt", 
            TEMPLATE_SEED, 
            [proj.out_dir / f"{proj.slug}-schema-19c.sql", proj.refs_dir / "order-entry-seed-data-19c.sql"]
        ),
        (
            "03_schema_metadata_prompt.txt", 
            TEMPLATE_METADATA, 
            [proj.out_dir / f"{proj.slug}-schema-19c.sql", proj.refs_dir / "order-entry-schema-metadata.md"]
        ),
        (
            "04_functional_requirements_prompt.txt", 
            TEMPLATE_FR, 
            [proj.out_dir / f"{proj.slug}-schema-metadata.md", proj.refs_dir / "order-entry-functional-requirements.md", proj.refs_dir / "apex-fa-icons-allowlist.txt"]
        )
    ]

    generated_any = False
    for filename, template_text, dependencies in pipeline_prompts:
        missing_deps = [d.name for d in dependencies if not d.exists()]
        
        if missing_deps:
            print(f"  [-] Skipping {filename} (Waiting for: {', '.join(missing_deps)})")
        else:
            prompt_content = embed_files(fill_template(template_text, mapping), dependencies)
            (proj.prompts_dir / filename).write_text(prompt_content, encoding="utf-8")
            print(f"  [✓] {filename}")
            generated_any = True

    if generated_any:
        print("\nNext step: Paste generated prompt(s) into AI, append responses to dump.txt, then select option 2.")
    else:
        print("\nNo new prompts generated. Ensure you split your dump.txt to produce the missing dependencies!")

def cmd_split_dump():
    domain = input("Domain slug:\n> ")
    proj = DomainProject(domain)
    
    if not proj.dump_file.exists():
        print(f"[!] dump.txt not found at {proj.dump_file}")
        return

    dump_text = proj.dump_file.read_text(encoding="utf-8")
    pattern = re.compile(r'<OUTPUT_START\s+file="([^"]+)">\n(.*?)\n<OUTPUT_END>', re.DOTALL)
    
    blocks = {}
    for match in pattern.finditer(dump_text):
        blocks[match.group(1).strip()] = match.group(2)

    if not blocks:
        print("[!] No <OUTPUT_START> blocks found in dump.txt.")
        return

    print(f"\nExtracting to {proj.out_dir}:")
    for filename, content in blocks.items():
        out_path = proj.out_dir / filename
        out_path.write_text(content, encoding="utf-8")
        print(f"  [✓] {filename}")

    # Validate
    missing = [f for f in proj.expected_files if f not in blocks and not (proj.out_dir / f).exists()]
    if missing:
        print("\n[!] Missing expected files in out folder:")
        for m in missing: print(f"  - {m}")
    else:
        print(f"\nAll expected files present.")
        manifest = proj.load_manifest()
        if "stages" in manifest:
            manifest["stages"]["dump_split"] = True
            proj.save_manifest(manifest)

def cmd_generate_blueprint():
    domain = input("Domain slug:\n> ")
    proj = DomainProject(domain)

    # 5. Blueprint Prompt Generation
    blueprint_refs = [
        proj.out_dir / f"{proj.slug}-schema-metadata.md",
        proj.out_dir / f"{proj.slug}-functional-requirements.md",
        proj.refs_dir / "blueprint-prompt.md",
        proj.refs_dir / "apex-fa-icons-allowlist.txt"
    ]
    
    missing_deps = [d.name for d in blueprint_refs if not d.exists()]
    if missing_deps:
        print(f"\n[!] Cannot generate blueprint prompt. Waiting for: {', '.join(missing_deps)}")
        return

    print("\nPacking Blueprint Prompt...")
    raw_task = fill_template(TEMPLATE_BLUEPRINT, {"SLUG": proj.slug})
    packed = embed_files(raw_task, blueprint_refs)
    
    out_file = proj.prompts_dir / "05_blueprint_prompt.txt"
    out_file.write_text(packed, encoding="utf-8")
    
    print(f"  [✓] Created {out_file.relative_to(proj.project_dir.parent)}")
    
    manifest = proj.load_manifest()
    if "stages" in manifest:
        manifest["stages"]["blueprint_prompt"] = True
        proj.save_manifest(manifest)

def cmd_status():
    domain = input("Domain slug:\n> ")
    proj = DomainProject(domain)
    
    manifest = proj.load_manifest()
    if not manifest:
        print(f"[!] No project found for {proj.slug}")
        return

    print(f"\nPipeline Status: {manifest.get('domain', proj.slug).capitalize()}")
    stages = manifest.get("stages", {})
    
    ddl_ok = (proj.out_dir / f"{proj.slug}-schema-19c.sql").exists()
    seed_ok = (proj.out_dir / f"{proj.slug}-seed-data-19c.sql").exists()
    md_ok = (proj.out_dir / f"{proj.slug}-schema-metadata.md").exists()
    fr_ok = (proj.out_dir / f"{proj.slug}-functional-requirements.md").exists()
    
    print(f"  [{'✓' if stages.get('prompts_created') else ' '}] Prompts configured")
    print(f"  [{'✓' if ddl_ok else ' '}] DDL generated")
    print(f"  [{'✓' if seed_ok else ' '}] Seed data generated")
    print(f"  [{'✓' if md_ok and fr_ok else ' '}] Metadata & Requirements generated")
    print(f"  [{'✓' if stages.get('blueprint_prompt') else ' '}] Blueprint prompt generated")

def main():
    while True:
        print("\n" + "="*35)
        print(" Domain Generation Pipeline")
        print("="*35)
        print("1. Create/Update domain prompt package")
        print("2. Split AI dump.txt into output files")
        print("3. Generate blueprint prompt")
        print("4. Pipeline status")
        print("5. Exit")
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1': cmd_create_prompts()
        elif choice == '2': cmd_split_dump()
        elif choice == '3': cmd_generate_blueprint()
        elif choice == '4': cmd_status()
        elif choice == '5': break
        else: print("Invalid choice.")

if __name__ == "__main__":
    main()
