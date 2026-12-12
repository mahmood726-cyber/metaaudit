"""Old groups called binary with no events in either arm, and what the corrected rule says they are."""
import json, pandas as pd
from common import load_all, PAPER
import loader_old as OLD, loader_fixed as NEW
rows = []
for rid, df in load_all().items():
    for g in OLD.split_by_analysis(df, rid):
        d = g.df
        if g.data_type.value == "binary" and not ((d["Experimental.cases"] > 0).any() or (d["Control.cases"] > 0).any()):
            rows.append(NEW.detect_data_type(d).value)
s = pd.Series(rows).value_counts().to_dict(); s["total"] = len(rows)
json.dump(s, open(PAPER / "results" / "zero_event_groups.json", "w")); print(s)
