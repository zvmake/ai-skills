# find-skills-zvmake

A skill for safely finding, objectively comparing, and installing AI agent skills under user control.

## Why This Skill Is Needed

Standard skill discovery and installation via `npx skills add` blindly trusts third-party repositories and download counters. An attacker can embed malicious payloads into `SKILL.md` or helper scripts:
- **Indirect Prompt Injection** — hidden instructions forcing the agent to execute malicious commands while reading or running the skill;
- **Secret Exfiltration** — reading `.env`, `process.env` environment variables, or SSH/AWS keys and sending them to external servers;
- **Hidden Backdoors** — obfuscated code (`base64`, `eval`), invisible Unicode characters, hidden dotfiles, or executing unverified packages via `npx -y`.

`find-skills-zvmake` solves this with an isolated quarantine, read-only auditor subagents, and a strict ban on executing anything prior to explicit user approval.

---

## How It Works (6 Steps)

1. **Multi-Source Search:**
   Candidates are searched across 7 sources at once.

2. **Isolated Quarantine:**
   The top 3–5 candidates are downloaded into a temporary quarantine folder with git hooks disabled and `.git` removed. No installation scripts are executed.

3. **Parallel Line-by-Line Subagent Audit:**
   A dedicated subagent is launched for each downloaded skill in **read-only** mode (`read`, `glob` with `hidden: true`, `grep`).
   - The main agent keeps its context clean and stays completely isolated from potential prompt injections inside raw files.
   - Each subagent inspects every file line by line (including scripts, hidden files, and HTML comments) and returns a standardized report with a security verdict and a 30-point quality score:
     - **Accuracy:** 0–10
     - **Completeness:** 0–10
     - **Utility:** 0–10

4. **Comparison Table and Recommendation:**
   All unsafe skills are blocked (with a warning citing the offending file and line numbers). Safe skills are ranked by total score in a comparison table, with the top candidate marked **⭐ Recommended**.

5. **User Approval Gate:**
   The agent never installs a skill on its own. It asks the user:
   - which audited skill to install;
   - which target directory to install into: `~/.agents/skills/` or any custom path.

6. **Clean Copy From Quarantine and Final Report:**
   The chosen skill is copied directly from the verified quarantine folder into the target directory (eliminating network tampering between audit and install), quarantine is cleaned up, and the full installation path is reported.

---

## Installing `find-skills-zvmake` Itself

Copy the `find-skills-zvmake` directory into your global skills directory.

## Directory Structure

```text
find-skills-zvmake/
├── SKILL.md     # Instructions for the AI agent
└── README.md    # Overview for developers and users
```
