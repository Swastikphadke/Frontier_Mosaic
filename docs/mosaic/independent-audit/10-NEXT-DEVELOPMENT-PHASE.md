# 10 · Recommended Next Development Phase

Based on our independent audit findings (`Phases 1–8`), all 34 code, testing, evaluation, and documentation tasks (`W01`–`W34`) and all 81 verification specifications (`T01`–`T81`, 84 pytest items) are **verified complete**. Only `W35` (live video screen capture) and `W36` (authorized external submission) remain open.

Below is our evaluation of candidate next-phase investments and our prioritized execution plan.

---

## 1. Evaluation of Candidate Enhancements

| Candidate Enhancement | Competition Value | Engineering Effort / Risk | Recommendation |
|---|---|---|---|
| **1. Capture the 175-Second Demo Video (`W35`) Using `--pretty` 3-Panel Mode** | **CRITICAL (Mandatory for Submission)** | **Low (~30 mins)** — `demo/mosaic/replay.py --pretty`, `storyboard.md`, and `captions.vtt` are ready and verified (`T69, T80`). | **P0 — Execute Immediately Before Submission** |
| **2. Clean Standalone Submission Export (`W36` / Risk `U10`)** | **HIGH (Protects Hackathon Eligibility)** | **Low (~15 mins)** — Package `toolshield/mosaic/`, `evaluation/mosaic/`, `tests/mosaic/`, `demo/mosaic/`, `docs/mosaic/`, and `evidence/mosaic/` with a dedicated standalone `pyproject.toml` and `README.md` if organizers forbid pre-existing repo history. | **P0 — Prepare Clean Export Script / Branch** |
| **3. Second Operational Workflow via Parameterized Attribute Vocabulary** | **HIGH (Answers "Does It Generalize Beyond `09/11` and `Red/Blue`?")** | **Low–Medium (~2 hours)** — Relax `ALLOWED_SLOTS`, `ALLOWED_BANDS`, and `ALLOWED_CATEGORIES` in `contracts.py` from hardcoded 2-element tuples to bounded ASCII labels (`[A-Za-z0-9_]{1,16}`, up to $K$ values) while keeping $S0$–$S8$ identical, and add a second domain fixture (e.g., **Security Incident Response**: assigning an on-call responder shift `TIER1`/`TIER2` now + publishing post-mortem severity `SEV1`/`SEV2` later without identifying which business unit reported the breach). | **P1 — Highest-Leverage Technical Enhancement** |
| **4. Live Local MCP Host / Agent Walkthrough** | **MEDIUM–HIGH (Proves Real Agent Integration)** | **Low (~45 mins)** — Connect an open-weight local model (via Ollama/vLLM or official `mcp` Python client script) to `_stdio_server` as `BOOKER` and `BILLER` on `S0` and `S1`. | **P1 — Strong Live Demo Supplement** |
| **5. Interactive Terminal / Web Scenario Editor & Confidentiality Visualizer** | **MEDIUM** | **Medium (~3–4 hours)** — While visually appealing, a browser UI adds build/port dependencies that can distract from the 175-second terminal proof. Our `--pretty` 3-panel CLI view already visualizes the roster, board, and equivalence classes cleanly. | **P2 — Optional Only If Time Permits** |
| **6. CP-SAT / MILP Solver Backend for $n > 12$ (`MC04`)** | **LOW–MEDIUM** | **Medium–High** — Requires external solver (`ortools` / `z3`) and breaks the zero-dependency stdlib footprint without changing the core conceptual pitch. | **Defer to Post-Competition (`MC04`)** |

---

## 2. Prioritized Action Plan for Final Submission (`W35`–`W36`)

### Step 1: Record the 175-Second Verification Film (`W35`)
Run the 7 verified storyboard commands with `--pretty` in a high-contrast terminal alongside `demo/mosaic/captions.vtt`:
```powershell
python -m demo.mosaic.replay --case S0 --arm ORD --focus A --pretty
python -m demo.mosaic.replay --case S0 --arm SEQ --focus A --pretty
python -m demo.mosaic.replay --case S0 --arm MOSAIC --focus A --pretty
python -m demo.mosaic.replay --case S1 --arm MOSAIC --compare FIXED --pretty
python -m demo.mosaic.replay --case S2 --arm MOSAIC --pretty
python -m demo.mosaic.replay --case S5 --arm MOSAIC --choose-later --pretty
python -m demo.mosaic.replay --case S6 --arm MOSAIC --pretty
```

### Step 2: Final Pre-Submission Verification Gate (`W36`)
Before packaging or pushing externally (with user authorization):
```powershell
# 1. Run all 84 verification and audit hardening tests
python -m pytest tests/mosaic -v

# 2. Re-verify all persisted evidence roots
python -m evaluation.mosaic.compare evidence/mosaic/pilot
python -m evaluation.mosaic.compare evidence/mosaic/core
python -m evaluation.mosaic.compare evidence/mosaic/choice
python -m evaluation.mosaic.compare evidence/mosaic/heldout
python -m evaluation.mosaic.compare evidence/mosaic/generated
```
