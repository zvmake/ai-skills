# Surface Reconnaissance Inventory Template (Read-Only)

Ready-to-use structure for a surface reconnaissance report (`SKILL.md`, Section 2 — "Pre-Design Surface Reconnaissance") when inspecting an area spanning > ~15 files or multiple modules prior to designing technical spec contracts.

```markdown
### Surface Inventory: <concise task topic>
- **Target files to modify/create:**
  - `<path/to/file:line>` — <file role and what is affected>
- **Affected contracts and their consumers (Blast Radius):**
  - `<Symbol / DTO / table / route>` (`<file:line>`) → consumers: `<file1:line>`, `<file2:line>`
- **Export, routing, and DI-registration points:**
  - `<path/to/module_or_init:line>` — <what is registered / exported>
- **Existing tests and fixtures:**
  - `<path/to/test_file:line>` — <current coverage and fixtures used>
- **Discovered documentation-vs-code discrepancies and potential decision forks:**
  - <claim in documentation vs actual state in `file:line`>
```
