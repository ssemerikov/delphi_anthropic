# Simulated multi-model Delphi: results summary

## Panel and procedure
Eleven LLM panelists across seven model families and two access channels: four Claude models via the
Claude Code Agent tool (Opus 4.8, Sonnet 5, Haiku 4.5, Fable 5) and seven models via the Ollama cloud
(gpt-oss 120B, Gemma 4 31B, Nemotron 3 Super, Nemotron 3 Ultra, Qwen3 Coder Next, MiniMax M3, GLM 4.7).
Each held one of seven expert personas (comparative-education scholar; curriculum theorist in the
Bernstein-Young line; Soviet-didactics scholar; Western science-education researcher; mathematics-education
specialist; teacher educator; assessment-and-measurement specialist). Three rounds: generative refinement
(R1), rating (R2), and re-rating after anonymised feedback (R3). Decoding temperature 0.3, seed 7 where the
channel honoured it. Every judgement is logged in `delphi/raw/`.

## Round 1 (generative)
The panel moved the framework from six to seven dimensions. It confirmed the reviewers' redundancy concern
about the D1-D3 cluster (10/11 proposed some merge within it, with no majority target), which was traced to
a drafting artefact and resolved by sharpening D1/D2/D3 rather than merging. It identified one genuine
sufficiency gap - curriculum governance/codification - proposed independently by 7-8/11 and added as D7
(which also supplies the Bernsteinian framing register). Nearly all panelists warned that the poles
caricatured each tradition; poles were reworded and the finding fed the manuscript's internal-diversity
revisions.

## Rounds 2-3 (rating, re-rating): importance ceiling, distinctiveness the real signal
All seven dimensions met the importance-consensus rule in both rounds (I-CVI = 1.00, modified kappa = 1.00,
S-CVI/Ave = 1.00). This ceiling is degenerate - partly genuine, partly LLM agreeableness - so it carries no
validation weight and every dimension is judged necessary.

The discriminating signal is DISTINCTIVENESS (non-redundancy), Aiken's V at R3:
- D7 Curriculum governance = 1.00 (median 4) - strongest, most clearly non-redundant
- D6 Social purpose = 0.97 (median 4)
- D5 Assessment philosophy = 0.85 (median 4)
- D2 Knowledge structure = 0.79 (median 3)
- D4 Teacher's role = 0.52 (median 3) - widest disagreement (supporters vs critics)
- D1 Epistemological basis = 0.36 (median 2) - LOW
- D3 Pedagogical logic = 0.36 (median 2) - LOW

On re-rating, the panel became MORE convinced of the D1/D3 overlap (both distinctiveness medians fell 3->2
and their IQRs contracted to 0), i.e. reflective convergence, not conformity. Mean distinctiveness IQR fell
from 0.86 (R2) to 0.43 (R3). Cross-family means were tightly clustered (importance 3.50-3.64;
distinctiveness 3.00-3.36), so no single family drives the result - though the endpoints are correlated and
several families are single-endpoint, so this is agreement among correlated models, not independent experts.

## What the panel changed in the final framework
Applied after R3 (see `instrument/vf_final.json`): D1 restricted to pure ontology (dropping the
"learner's route" phrasing that leaked into D3); D3 reframed as the theory of concept formation with
mainstream metodyka - not Davydov alone - as the Soviet pole; D5 anchored to the espoused conception of
valid evidence; teacher discretion moved from D4 to D7; all poles reworded to flag internal diversity.

## Honest limits
The panel is synthetic (LLMs, not human experts); it also generated part of the instrument it rated
(circularity); the importance ceiling reflects agreeableness; endpoints are correlated; the run is single-shot.
The exercise is therefore reported as refinement and PRE-validation, not validation - it complements, and does
not replace, a human-expert Delphi and classroom study, which remain the proper next steps. The method follows
Sokolyuk (2026).
