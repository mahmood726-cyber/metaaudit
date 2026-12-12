"""Build the two single-fault loader variants used for the ablation (text-level combinations of the
old loader (master 7ebdc18) and the fixed loader (18a3559)).  Writes full metaaudit package copies
under the directory given as argv[1] (a scratch dir); the source repo is only read."""
import re, shutil, sys
from pathlib import Path
here = Path(__file__).parent
out = Path(sys.argv[1]); src_pkg = Path(__import__("os").environ["METAAUDIT_PKG"])
old = (here / "loader_old.py").read_text(encoding="utf-8").replace("\r\n", "\n")
new = (here / "loader_fixed.py").read_text(encoding="utf-8").replace("\r\n", "\n")
def func(text):
    m = re.search(r"def detect_data_type\(.*?\n\n\n@dataclass", text, re.S)
    return m.group(0)[:-len("@dataclass")]
# T = type rule fixed, grouping still by Analysis.number only
T = new.replace('''    keys = ["Analysis.number"]
    if "Analysis.group" in df.columns:
        keys = ["Analysis.group", "Analysis.number"]''', '''    keys = ["Analysis.number"]''')
assert T != new
# G = grouping fixed, type rule still the old one
G = new.replace(func(new), func(old))
assert G != new
for name, text in (("T", T), ("G", G)):
    d = out / name / "metaaudit"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(src_pkg, d, ignore=shutil.ignore_patterns("__pycache__"))
    (d / "loader.py").write_text(text, encoding="utf-8")
    print("built", d)
