# Deviations: paper 31 (RR vs RD)

Real deviations from the written plan (code/PLAN_public.txt, dated 9 December 2026) and from the scope of the F fixes. The full list of plan deviations is Table S1 of supplement.md; this file adds those of 23 December 2026.

1. Post hoc additions of 23 December 2026 (none was in the plan):
   - code/17_independent_mh_random.py: second implementation of Mantel-Haenszel random-effects pooling (results/independent_mh_random.json; rows added to Table S6).
   - code/18_worked_example.py: invented four-study illustration (Table 3) and recomputation of the near-threshold share (results/z_share_check.json). The illustration is constructed, not data.
   - Table S11 (simulation reporting by ADEMP) and references 22 and 23.
   - New Discussion subsections on the significance threshold and on collapsibility and portability.
2. Abstract: 90% near-threshold figure, direction caveat and simulation figures were added; the importance-verdict definition and one sentence on the shared numerator were removed from the Abstract (they remain in Methods and Results) to stay within 350 words.
3. The R scripts were not re-run (Rscript is not installed on this machine). The Python scripts 17 and 18 and the verification, reference and docx scripts were run.
4. Not done: JATS preview not rebuilt; docx rebuilt from manuscript.md and supplement.md; no human check.
5. The Handbook statement about pooling risk differences rests on the live page read through a summarising tool on 23 December 2026 and is paraphrased, not quoted. The owner should read chapter 10 once before submission.
