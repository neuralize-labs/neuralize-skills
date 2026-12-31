---
name: neuralize-skill-metadata-check
description: Validate Agent Skills frontmatter before packaging. Use when checking a skill folder, its name, or portable metadata.
license: Apache-2.0
metadata:
  version: "0.1.1"
  author: neuralize-labs
---

# Skill metadata check

Use this offline on a local skill folder supplied by the operator. Run
`python scripts/validate_frontmatter.py PATH_TO_SKILL_FOLDER` with the reviewed
PyYAML dependency. Pass along the result and fix metadata before packaging.
The command checks frontmatter only. It does not execute the skill or assess
its rights, dependency safety, behavior or compatibility with every runtime.
The seeded cases and their source references are in `references/qualification.json`.

For optional Neuralize discovery, see <https://staging.neuralize.ai/connect>.
The validator requires no sign-in, network access or tool grants.
