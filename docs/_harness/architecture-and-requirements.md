# Project Discovery, Requirements & AI Harness Architecture

## 1. Project Discovery

- **Repository Root:** `/mnt/d/repo/system-desing-handbook` (initialized from an empty directory).
- **Host Environment:** Linux / WSL with `python3` (`/usr/bin/python3`), `git`, and `npm` available.
- **Constraints:**
  - Strict module-by-module authoring; never bulk-generate modules.
  - Zero destructive shell operations, commits, or pushes.
  - Self-contained Markdown + Mermaid + pure-Python/SQL/YAML exercises so learners can inspect and run examples without heavyweight dependencies.

---

## 2. Requirements Analysis

### Target Audience
1. **Production Software Engineers (Mid -> Staff):** Engineers designing scalable backends, diagnosing distributed bottlenecks, and making defensible architecture trade-offs.
2. **System Design Interview Candidates (L4–L7):** Engineers practicing structured requirements gathering, capacity estimation, component architecture, and deep-dive trade-off articulation.

### Functional Requirements (Handbook Scope)
- Cover 12 progressive domains (`00-fundamentals` through `11-real-world-case-studies`).
- Enforce a uniform 11-section pedagogical structure in every module (from learning objectives and fundamentals to hands-on code, exercises, interview questions, and primary references).
- Provide reusable Mermaid architecture diagrams in `diagrams/` alongside embedded diagrams inside each module.

### Non-Functional Requirements (Engineering Quality)
- **Consistency:** Shared definitions in [glossary.md](glossary.md) and explicit cross-links across modules.
- **Verifiability:** Deterministic validation via [validate_handbook.py](validate_handbook.py) and tested runnable examples.
- **Traceability:** Every module's progress, validation status, and user approval recorded in [PROGRESS.md](../../PROGRESS.md).
- **Honesty & Accuracy:** No fabricated production statistics; illustrative estimations explicitly labeled and derived step by step.

---

## 3. AI Harness Architecture

Instead of unstructured single-shot prose generation, every module passes through a deterministic **AI Harness Loop**:

```mermaid
flowchart LR
    Read["1. Read AGENTS.md, PROGRESS.md & Glossary"] --> Plan["2. Confirm Module Scope"]
    Plan --> Template["3. Apply module-template.md (11 Sections)"]
    Template --> Author["4. Author Prose, Diagrams & Examples"]
    Author --> Gate["5. Run validate_handbook.py + Code Checks"]
    Gate -->|Fail| Author
    Gate -->|Pass| Review["6. Technical & Editorial Audit"]
    Review -->|Issues Found| Author
    Review -->|Pass| Track["7. Update PROGRESS.md (In Review)"]
    Track --> User["8. User Approval Gate"]
    User -->|Approved| Next["Proceed to Next Module"]
```

### Why This Harness Exists
- **Prevents structural drift:** Every module has identical section ordering and depth expectations.
- **Eliminates broken links and invalid diagrams:** `validate_handbook.py` catches missing headings, unclosed code/Mermaid fences, unsupported Mermaid diagram keywords, and dead relative links before review.
- **Enforces human-in-the-loop control:** `PROGRESS.md` and explicit approval gates prevent runaway multi-module generation.
