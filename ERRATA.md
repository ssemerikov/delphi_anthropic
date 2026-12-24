# Errata and clarifications (December 2026)

Found while checking the archive for the second revision of the manuscript. Nothing in `raw/`,
`anthropic_tasks/`, `instrument/`, or the original files in `out/` has been altered; where those files
disagree with this note, this note is correct.

1. **One Round 1 reply was cut off and miscounted.** `raw/minimax-m3__r1.json` stops at the output limit. Its
   `raw_text` is complete up to that point, but the `parsed` field kept only an inner fragment, so the tally in
   `out/r1_synthesis.md` and `instrument/v1_consolidated.json` missed its proposals. Recounted from `raw_text`
   (`out/r1_proposals.csv`): merges D1+D2 four, D2+D3 **four** (not three), all three two, none **one** (not
   two). The total, ten of eleven panelists, stands. Curriculum governance was proposed as a new dimension by
   **eight** of eleven, not "7-8"; a ninth named the role of the textbook as a missing construct.
2. **No numerical rule for applying proposals is defined here.** An earlier version of the manuscript stated a
   one-third threshold. The archive defines none (`v1_consolidated.json` mentions a "salience threshold" for minor
   candidates without giving a value), and the D1+D2 and D2+D3 merges, at four of eleven each, passed that mark
   without being applied. `out/r1_synthesis.md` records why: no majority for a single target, overlap traced to the
   wording, and the point that the dimensions can dissociate. The fuller argument in the manuscript came later.
3. **There were two system prompts.** `prompts/system.md` was reworded between Rounds 2 and 3. The version used
   in Rounds 1 and 2 is now also provided, as `prompts/system_rounds1-2.md`. It speaks of six dimensions, although
   the instrument rated in Round 2 already had seven.
4. **The overlap among D1, D2 and D3 was prompted.** The system prompt told panelists that reviewers had
   questioned it, the Round 1 task asked about it directly, and the Round 3 digest asked them to reconsider the
   dimensions with low distinctiveness. The fall in D1 and D3 from Round 2 to Round 3 may therefore reflect the
   feedback. `out/final_summary.md` is wrong to call it "reflective convergence, not conformity".
5. **The scores refer to the Round 2–3 wording.** Seven of the eleven Round 3 comments on D1 object to one phrase ("the learner's
   route to knowledge"), which was removed afterwards. Three panelists had raised it in Round 2; the Round 3 digest
   (`out/r2_dissent.md`) then quoted it to everyone, so the later count is partly an echo. The final wording in `vf_final.json` was never rated.
6. **Temperature and seed are nominal for the four Claude panelists.** `panel.json` and `raw/` record 0.3 and 7
   for all eleven, but the Agent tool does not expose either setting.
7. **`out/family_breakdown.csv` pools Rounds 2 and 3** and cannot show that no single family drove the result.
   `out/robustness.csv` answers that question for each round.
8. **"Validated" and "pre-validated"** in the original files should be read as "refined through an exploratory
   exercise". No human expert took part.
9. **The code ran only from a folder named `delphi`.** It now runs from any folder.
