# Simulated multi-model Delphi: materials for an exploratory check of a framework

Materials and code for the **simulated Delphi panel** used to refine the seven-dimension
curriculum-comparison framework in the manuscript "Between scientific systematicity and conceptual
understanding…". The method follows Sokolyuk (2026); this is an independent re-implementation for a
different framework.

**What this is not.** The panel consists of large language models prompted to adopt expert personas. No human
expert took part. The exercise gave the authors critical feedback on a draft; it does not validate the
framework, and its statistics describe how these eleven correlated systems answered, nothing more.
**Read `ERRATA.md` first:** it corrects several statements in the original summaries.

## What the panel did
Round 1: criticised a six-dimension draft and proposed changes (no ratings). Rounds 2 and 3: rated, then
re-rated, a seven-dimension version (D1 epistemological basis, D2 knowledge structure, D3 pedagogical logic,
D4 the teacher's role, D5 assessment philosophy, D6 social purpose, D7 curriculum governance) on three 1–4
scales: importance, clarity and distinctiveness. The wording was revised again after Round 3; that final
wording (`instrument/vf_final.json`) has not been rated by anyone.

## Panel
Eleven panelists, seven model families, two access channels (`panel.json`). Claude Opus 4.8, Sonnet 5,
Haiku 4.5 and Fable 5 were run through the Claude Code Agent tool; gpt-oss 120B, Gemma 4 31B, Nemotron 3 Super
and Ultra, Qwen3 Coder Next, MiniMax M3 and GLM 4.7 through the Ollama cloud. Temperature 0.3 and seed 7 were
set on the Ollama channel. The Agent tool exposes neither setting, so the values recorded for the four Claude
panelists are nominal.

## Layout
- `panel.json`: roster and persona texts
- `prompts/`: `system_rounds1-2.md` and `system.md` (Round 3) are the two system prompts; `round1.md` to `round3.md` are the task prompts
- `instrument/`: `v0_criteria.json` (criticised in Round 1), `v1_consolidated.json` (rated in Rounds 2 and 3), `vf_final.json` (final wording)
- `raw/<id>__r<n>.json`: every reply, verbatim, in `raw_text`
- `anthropic_tasks/`: the exact prompts sent to the Claude panelists, and their replies
- `run_round.py`, `ingest.py`, `analyze.py`, `recount_round1.py`, `robustness.py`, `lib/`: code (Python standard library only)
- `out/`: ratings, statistics, and the original narrative summaries
- `tests/`: unit tests, plus checks that the archive reproduces

## Check the reported numbers
From this folder, whatever it is called:
```bash
python3 -m pytest tests -q                          # 30 tests; includes regenerating the archived prompts and outputs
python3 analyze.py --round 3 --family-breakdown     # ratings and statistics, from raw/
python3 recount_round1.py                           # Round 1 proposals, from raw/  -> out/r1_proposals.csv
python3 robustness.py                               # dependence on model families  -> out/robustness.csv
```
Python 3 is enough; the tests also need `pytest`.

## Run a new panel
A new run is a new study, not a reproduction: hosted models change, and the Claude aliases in `panel.json` follow
current releases. Work in a copy. `run_round.py` and `ingest.py` refuse to replace archived files unless given
`--overwrite`, and `run_round.py --dry-run` only prints the plan. A run needs a local Ollama daemon at
`localhost:11434` and the Claude Code Agent tool; no credentials are stored here.
```bash
python3 lib/roster.py --probe      # which Ollama models respond
python3 run_round.py --round 1     # calls the Ollama panelists, writes task files for the Claude panelists
python3 ingest.py --id <id> --round 1 --file <reply>     # once per Claude reply
# write instrument/v1_consolidated.json by hand, then Round 2, then out/r2_dissent.md by hand, then Round 3
```

## What came out
Every importance rating was 3 or 4, so importance tells the dimensions apart not at all (I-CVI = 1.00
throughout). Distinctiveness did vary: at Round 3, D1 and D3 were lowest (Aiken's V = 0.36 each), D7, D6 and D5
highest (1.00, 0.97, 0.85). Leaving out any one model family moves D1 and D3 only within 0.33–0.38.
