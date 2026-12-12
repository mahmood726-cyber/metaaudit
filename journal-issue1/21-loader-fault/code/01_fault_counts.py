"""Count the two loader faults over the whole corpus (old loader = metaaudit master 7ebdc18,
fixed loader = branch fix-loader-grouping 18a3559). Read-only on the corpus."""
import json, sys
import pandas as pd
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from common import load_all, PAPER
import loader_old as OLD, loader_fixed as NEW

revs = load_all()
rows, old_rows = [], []
for rid, df in revs.items():
    new_groups = NEW.split_by_analysis(df, rid)
    old_groups = OLD.split_by_analysis(df, rid)
    for og in old_groups:
        # constituents (true analyses) of this old analysis number
        sub = df[df["Analysis.number"] == og.analysis_number]
        ngroups = sub["Analysis.group"].nunique() if "Analysis.group" in sub else 1
        old_rows.append(dict(review=rid, number=og.analysis_number, old_type=og.data_type.value,
                             fixed_type_on_merged=NEW.detect_data_type(og.df).value,
                             n_comparisons=ngroups, rows=len(og.df)))
    old_by_num = {g.analysis_number: g for g in old_groups}
    for ng in new_groups:
        og = old_by_num[ng.analysis_number]
        rows.append(dict(review=rid, group=ng.analysis_group, number=ng.analysis_number, ma_id=ng.ma_id,
                         k_rows=ng.k, fixed_type=ng.data_type.value, old_type=og.data_type.value,
                         old_ma_id=og.ma_id, old_k_rows=og.k))
A = pd.DataFrame(rows); O = pd.DataFrame(old_rows)
# an old analysis merges comparisons if it has >1 constituent true analysis
cons = A.groupby(["review", "number"]).size().rename("n_constituents").reset_index()
O = O.merge(cons, on=["review", "number"])
A = A.merge(cons, on=["review", "number"])
A["merged_in_old"] = A.n_constituents > 1
A["type_misread_in_old"] = A.fixed_type != A.old_type
A.to_csv(PAPER / "results" / "true_analyses_fault_flags.csv", index=False)
O.to_csv(PAPER / "results" / "old_analyses.csv", index=False)

S = {}
S["review_files"] = len(revs)
S["rows_total"] = int(sum(len(d) for d in revs.values()))
S["old_analyses"] = len(O); S["true_analyses"] = len(A)
S["old_type_counts"] = O.old_type.value_counts().to_dict()
S["old_binary_but_fixedtype_on_merged_is_nonbinary"] = O[(O.old_type == "binary") & (O.fixed_type_on_merged != "binary")].fixed_type_on_merged.value_counts().to_dict()
S["old_analyses_merging_ge2_comparisons"] = int((O.n_comparisons > 1).sum())
S["old_analyses_mixing_types"] = int((A.groupby(["review","number"]).fixed_type.nunique() > 1).sum())
S["true_type_counts"] = A.fixed_type.value_counts().to_dict()
S["true_analyses_misread_type"] = int(A.type_misread_in_old.sum())
S["true_misread_by_pair"] = A[A.type_misread_in_old].groupby(["fixed_type","old_type"]).size().rename("n").reset_index().to_dict("records")
S["true_analyses_in_merged_old_group"] = int(A.merged_in_old.sum())
S["true_analyses_either_fault"] = int((A.merged_in_old | A.type_misread_in_old).sum())
S["true_analyses_both"] = int((A.merged_in_old & A.type_misread_in_old).sum())
S["true_analyses_neither"] = int((~A.merged_in_old & ~A.type_misread_in_old).sum())
S["rows_in_misread"] = int(A[A.type_misread_in_old].k_rows.sum())
json.dump(S, open(PAPER / "results" / "fault_counts.json", "w"), indent=1)
print(json.dumps(S, indent=1))
