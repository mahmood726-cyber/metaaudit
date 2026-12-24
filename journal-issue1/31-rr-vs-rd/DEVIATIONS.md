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

## 24 December 2026 (F-new-1 to F-new-4 of REVIEW_fresh_23dec_second.md)
- F-new-1: tables renumbered in order of appearance (invented example now Table 1; primary disagreement Table 2; by pooling method Table 3). Text, caption and verify_numbers.py phrase updated.
- F-new-2/3: Abstract shortened to 348 words including section labels (was 350); no number added or changed.
- F-new-4: "to a similar degree" replaced by the two figures (about 9 points for the counted event, up to 13 points for the pooling method; 11.4 vs 2.8 and 0.5 to 13.3). Same change in the Abstract. verify_numbers.py phrase updated.
- Not done: F-new-5 (JATS rebuild) waits for owner facts (H items). docx rebuilt from manuscript.md. No PROTOCOL.md or PROTOCOL.sha256 exists in this folder, so sha256sum -c is not applicable. R scripts not re-run.
