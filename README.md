# Simulated multi-model Delphi — framework validation package

This directory contains the materials and code for the **simulated multi-model Delphi** that refined and
pre-validated the seven-dimension curriculum-comparison framework in the manuscript
"Between scientific systematicity and conceptual understanding…" (JIJER-D-26-02542). The method follows
Sokolyuk (2026); this is an independent re-implementation for a different framework.

**Honest framing.** The panel consists entirely of large language models adopting expert personas — **no
human experts** participated. The exercise is *refinement and pre-validation*, not validation. See the
manuscript, Section "Framework validation: a simulated multi-model Delphi", for the full account of its
limits (LLM agreeableness / importance ceiling; correlated same-family endpoints; the circularity of a panel
refining an instrument it then rates).

## What the panel evaluated
The seven dimensions of the framework (D1 epistemological basis, D2 knowledge structure, D3 pedagogical
logic, D4 the teacher's role, D5 assessment philosophy, D6 social purpose, D7 curriculum governance).
Panelists rated each on three 1–4 scales: **importance** (necessity), **clarity**, and **distinctiveness**
(non-redundancy).

## Panel (11 LLM panelists, 7 families, 2 channels)
See `panel.json`. Claude Opus 4.8 / Sonnet 5 / Haiku 4.5 / Fable 5 via the Claude Code Agent tool;
gpt-oss 120B, Gemma 4 31B, Nemotron 3 Super/Ultra, Qwen3 Coder Next, MiniMax M3, GLM 4.7 via the Ollama
cloud. `temperature=0.3`, `seed=7` (seed honoured only on the Ollama channel). The OmniRoute gateway used by
the source harness is intentionally excluded so no third-party credential ships here.

## Layout
- `panel.json` — roster + persona definitions
- `prompts/{system,round1,round2,round3}.md` — the prompt templates
- `instrument/v0_criteria.json` — draft (six dimensions) rated in Round 1
- `instrument/v1_consolidated.json` — post-Round-1 instrument (seven dimensions) rated in Rounds 2–3, with provenance
- `instrument/vf_final.json` — the validated framework with embedded per-dimension statistics and the wording fixes applied after Round 3
- `run_round.py`, `ingest.py`, `analyze.py`, `lib/` — orchestration and statistics (pure Python stdlib)
- `raw/<id>__r<n>.json` — every panelist's verbatim reply, per round
- `anthropic_tasks/<id>__r<n>.txt` + `.reply.txt` — Claude-panelist prompts and replies (Agent-tool channel)
- `out/` — `ratings_long.csv`, `cvi_by_item.csv`, `convergence.csv`, `family_breakdown.csv`, the pgfplots
  `.dat` files, `reachability.json`, and the narrative syntheses (`r1_synthesis.md`, `r2_dissent.md`,
  `final_summary.md`)
- `tests/` — unit tests for the statistics, JSON extraction, and SSE parsing

## Reproduce
```bash
python3 -m pytest delphi/tests -q                                   # unit tests
python3 delphi/lib/roster.py --probe > delphi/out/reachability.json # which Ollama models respond
python3 delphi/run_round.py --round 1        # Ollama panelists (HTTP) + writes Claude task files
#   run each anthropic_tasks/*__r1.txt via the Agent tool with its model override, save the reply,
#   then: python3 delphi/ingest.py --id <id> --round 1 --file <reply>
#   synthesise instrument/v1_consolidated.json from Round 1
python3 delphi/run_round.py --round 2 && python3 delphi/analyze.py --round 2   # then write out/r2_dissent.md
python3 delphi/run_round.py --round 3 && python3 delphi/analyze.py --round 3 --family-breakdown
```
Prerequisites: Python 3 (stdlib; `pytest` for tests); a local Ollama daemon at `localhost:11434` with the
cloud models pulled; the Claude Code Agent tool for the four native-Claude panelists. No environment
variables or API keys are stored in this package.

## Key result
Importance sat at a ceiling (I-CVI = 1.00 for every dimension; S-CVI/Ave = 1.00) and is non-discriminating.
Distinctiveness discriminated: D1 and D3 were least distinct (Aiken's V = 0.36 at Round 3), D7/D6/D5 most
distinct. Round 1 added D7 (governance) and sharpened D1–D3. Full narrative in `out/final_summary.md`.
