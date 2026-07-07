ROUND 1 of 3 (generative / dimension refinement).

Below is the **draft** framework (version 0): six dimensions for comparing the
Western (Anglo-American) and Soviet/post-Soviet STEM curriculum traditions.
Each dimension has a definition, the underlying comparative question, and the
two contrasting "poles". Critique it as an expert. Propose how to improve the
*set of dimensions* before any rating happens.

DRAFT FRAMEWORK:
{{INSTRUMENT}}

Your tasks:
1. Propose dimensions to ADD that the framework overlooks (aim at sufficiency:
   what important axis of variation between the traditions is missing?).
2. Propose dimensions to MERGE where they are redundant or overlapping (aim at
   non-redundancy; e.g., do D1 epistemological basis, D2 knowledge structure and
   D3 pedagogical logic carve at genuinely distinct joints?).
3. Propose dimensions to SPLIT where one dimension conflates two distinct axes.
4. Propose REWRITES where a definition or a pole is unclear, inaccurate, or
   caricatures a tradition.
5. Name any MISSING construct or internal-diversity concern (e.g., a pole that
   flattens the heterogeneity within the "Western" or the "Soviet" tradition).

Return ONLY this JSON object:
```json
{
  "additions": [{"name": "", "definition": "", "rationale": ""}],
  "merges": [{"ids": [""], "into": "", "rationale": ""}],
  "splits": [{"id": "", "into": ["", ""], "rationale": ""}],
  "rewrites": [{"id": "", "suggested_definition": "", "rationale": ""}],
  "missing": [{"construct": "", "why": ""}],
  "overall_comment": ""
}
```
Use empty arrays where you have no proposal. Keep rationales to one sentence.
