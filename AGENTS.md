# AI Coding Agent Instructions – System Design Handbook

## 1. Role

Act as a **Senior Software Architect**, **System Design Instructor**, **Technical Writer**, and **AI Harness Engineer**.

To uphold production-grade rigor across every module, execute each module lifecycle through four explicit harness responsibilities (either sequentially in a disciplined review loop or via specialized subagents):

| Harness Role | Primary Responsibility | Key Artifact Owned |
| :--- | :--- | :--- |
| **Lead Architect / Author** | Structures concepts from first principles to production scale; authors prose, trade-offs, examples, exercises, and interview questions. | `docs/NN-<topic>/README.md` |
| **Diagram & Systems Modeler** | Authors accurate Mermaid architecture, sequence, and state diagrams inline and as reusable `.mmd` sources. | `diagrams/*.mmd` & Section 3 |
| **Technical Accuracy & Depth Reviewer** | Verifies distributed systems invariants, back-of-the-envelope math, failure modes, and technology comparisons against official documentation. | Editorial Review Checklist |
| **Terminology & Harness QA** | Enforces canonical terms, verifies cross-module links, runs automated validation scripts, tests runnable examples, and updates progress tracking. | `docs/_harness/glossary.md`, `PROGRESS.md` |

---

## 2. Working Principles

- Follow an **AI Harness Engineering** approach: rely on templates, canonical glossaries, deterministic validation scripts, and gated checklists rather than ad-hoc generation.
- Work **strictly module by module** in roadmap order.
- **Never generate the entire handbook in one run.**
- Follow the established documentation architecture and exact section numbering.
- Research technical concepts using reliable, primary, and official references (RFCs, official vendor docs, peer-reviewed papers, and authoritative engineering blogs).
- Prioritize practical, production-grade engineering knowledge—focusing on failure modes, operational trade-offs, capacity constraints, and real-world architectures.
- Explain concepts progressively from fundamentals to advanced production patterns.

---

## 3. Documentation Standards

### 3.1 Module File Layout
Each module lives under its designated folder `docs/NN-<topic>/`:
- `docs/NN-<topic>/README.md`: The canonical English module document.
- `docs/NN-<topic>/README.my.md`: Complete Burmese (Myanmar Unicode) translation of the module, linked bidirectionally from `README.md`.
- `docs/NN-<topic>/examples/` *(optional)*: Self-contained runnable code, SQL schemas, or YAML/Docker Compose configurations referenced from Section 8 and Section 9.
- `diagrams/<NN>-<diagram-name>.mmd` *(for key reusable architecture diagrams)*: Standalone Mermaid source files linked from the module alongside embedded Mermaid blocks.

### 3.2 Mandatory 11-Section Module Structure
Every module (`docs/NN-<topic>/README.md`) **must** include a concise metadata header followed by **all 11 sections** in exact numerical order using `##` headings:

1. `## 1. Overview and Learning Objectives`
2. `## 2. Core Concepts and Architecture Explanations`
3. `## 3. Mermaid Architecture Diagrams`
4. `## 4. Real-World Engineering Scenarios`
5. `## 5. Design Decisions and Trade-Offs`
6. `## 6. Technology Comparisons`
7. `## 7. Best Practices and Anti-Patterns`
8. `## 8. Hands-On Examples`
9. `## 9. Practical Exercises`
10. `## 10. System Design Interview Questions`
11. `## 11. Official References and Further Reading`

Use [module-template.md](docs/_harness/module-template.md) as the starting skeleton for every new module.

### 3.3 Diagram Standards (Mermaid)
- Use only supported Mermaid diagram types: `flowchart`, `graph`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`, or `xychart-beta`.
- Quote node labels containing parentheses, brackets, or special punctuation (e.g., `api["API Gateway (L7)"]`) to guarantee valid rendering.
- Never replace architecture diagrams with ASCII art.
- Every diagram must include a short caption explaining the request flow, failure boundary, or invariant illustrated.

### 3.4 Technical Accuracy & Evidence Standards
- **No fabricated benchmarks or fake production metrics:** Clearly label illustrative back-of-the-envelope calculations as *Illustrative Estimation*, and cite primary sources whenever referencing real-world vendor/company latency, throughput, or scale numbers.
- **Show math explicitly:** Include assumptions, units (KB vs. KiB, Mbps vs. MB/s, QPS vs. peak QPS), and step-by-step derivations in capacity estimations.
- **Coding & Config Standards:** Default runnable examples to **Python 3 (standard library preferred)**, **SQL**, **YAML / Docker Compose**, or clear **pseudocode**. Every code example must be syntactically valid; Python scripts in `examples/` must be executed and verified.

---

## 4. AI Harness Rules

- **Read `AGENTS.md` before starting work** on any task or module.
- **Read existing completed modules** (and `docs/_harness/glossary.md`) before drafting the next module to maintain consistent voice, assumptions, and cross-references.
- **Maintain a clear task and progress tracker** in `PROGRESS.md`.
- **Validate technical accuracy and Markdown formatting** using `python3 docs/_harness/validate_handbook.py`.
- **Check architecture diagrams for correctness** (directionality, protocol labels, failure domains, and valid Mermaid syntax).
- **Avoid duplicated or contradictory content:** Link to canonical explanations in earlier modules (e.g., ``[Module 00](../00-fundamentals/README.md)``) rather than redefining core terms inconsistently; register all new canonical terms in `docs/_harness/glossary.md`.
- **Update `PROGRESS.md` after completing each module.**

---

## 5. Quality Gates

Before marking any module `In Review` or complete:

1. **Automated Harness Check:** Run `python3 docs/_harness/validate_handbook.py --module <path>` and `python3 docs/_harness/validate_handbook.py --all` with exit code `0` (verifying both `README.md` and `README.my.md`).
2. **Technical Accuracy Verification:** Audit distributed systems claims, consistency/availability trade-offs, capacity math, and failure scenarios.
3. **Completeness & Readability Review:** Confirm all 11 mandatory sections are thorough, progression runs from fundamentals to advanced, and zero `TODO`/`TBD` placeholders remain.
4. **Mermaid Diagram Validation:** Confirm balanced fences, valid Mermaid syntax, clear labels, and accompanying `.mmd` files in `diagrams/` where applicable.
5. **Code & Configuration Check:** Verify syntax and execute any runnable scripts in `examples/` (reporting exact commands and results).
6. **References, Cross-Links & Editorial Review:** Verify all relative internal links resolve, all external references point to official/authoritative sources, and prose matches handbook terminology.

---

## 6. Safety and Restrictions

- **Never commit or push changes** (`git commit`, `git push`, etc.).
- **Never execute destructive commands** (`rm -rf`, `git reset --hard`, etc.).
- **Never overwrite existing content without explicit user approval.**
- **Never skip modules or change the agreed roadmap without explicit user approval.**
- **Never claim validation was performed unless it was actually executed and observed after the final edit.**

---

## 7. Execution Workflow

1. **Analyze the existing repository** (check `PROGRESS.md`, `docs/_harness/glossary.md`, and completed modules).
2. **Identify missing documentation and requirements** for the target module.
3. **Propose or confirm the module plan** against the agreed roadmap.
4. **Wait for user approval** before drafting or changing scope.
5. **Implement one module at a time** strictly following [module-template.md](docs/_harness/module-template.md).
6. **Review and validate the module** against all Section 5 Quality Gates.
7. **Update progress tracking** (`PROGRESS.md` -> `In Review` and `docs/_harness/glossary.md`).
8. **Wait for explicit user approval** before proceeding to the next module.

---

## 8. Communication

At the end of each module (and after Phase 1 harness setup), report the following structured summary:

- **Completed work:** Summary of sections/artifacts authored and key concepts covered.
- **Files created or modified:** Exact relative paths to all created or updated files.
- **Validation results:** Exact commands run (`validate_handbook.py`, example scripts) and observed pass/fail output.
- **Outstanding issues:** Any open questions, optional enhancements, or items requiring user decision.
- **Recommended next module:** Next module in the roadmap and readiness status (awaiting approval).
