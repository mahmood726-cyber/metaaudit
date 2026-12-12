import os
import pandas as pd
import pytest
from pathlib import Path
from metaaudit.loader import (
    load_rda_file,
    detect_data_type,
    split_by_analysis,
    load_all_reviews,
    DataType,
)


def _pairwise70_dir():
    env_data = os.getenv("METAAUDIT_DATA_DIR") or os.getenv("PAIRWISE70_DATA_DIR")
    candidates = []
    if env_data:
        candidates.append(Path(env_data).expanduser())
    project_root = Path(__file__).resolve().parents[1]
    candidates.extend([
        project_root.parent / "Projects" / "Pairwise70" / "data",
        project_root.parent / "Models" / "Pairwise70" / "data",
    ])
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


PAIRWISE70_DIR = _pairwise70_dir()
SAMPLE_RDA = (PAIRWISE70_DIR / "CD000028_pub4_data.rda") if PAIRWISE70_DIR else None


def test_detect_binary(binary_study_data):
    assert detect_data_type(binary_study_data) == DataType.BINARY


def test_detect_continuous(continuous_study_data):
    assert detect_data_type(continuous_study_data) == DataType.CONTINUOUS


def test_split_by_analysis(multi_analysis_data):
    groups = split_by_analysis(multi_analysis_data)
    assert len(groups) == 2
    assert len(groups[0].df) == 5
    assert len(groups[1].df) == 3
    assert groups[0].analysis_number == 1
    assert groups[1].analysis_number == 2


@pytest.mark.skipif(
    SAMPLE_RDA is None or not SAMPLE_RDA.exists(),
    reason="Pairwise70 data not available"
)
def test_load_real_rda():
    review = load_rda_file(SAMPLE_RDA)
    assert review.review_id == "CD000028_pub4_data"
    assert len(review.df) > 0
    assert "Study" in review.df.columns
    assert review.data_type in (DataType.BINARY, DataType.CONTINUOUS, DataType.GIV)


@pytest.mark.skipif(
    PAIRWISE70_DIR is None or not PAIRWISE70_DIR.exists(),
    reason="Pairwise70 data not available"
)
def test_load_all_reviews_sample():
    reviews = load_all_reviews(PAIRWISE70_DIR, max_reviews=5)
    assert len(reviews) == 5
    for r in reviews:
        assert r.review_id is not None
        assert len(r.df) > 0


def _rows(group, number, **values):
    base = {
        "Analysis.group": group, "Analysis.number": number, "Study": "S",
        "Experimental.cases": 0, "Experimental.N": 50,
        "Control.cases": 0, "Control.N": 50,
        "Experimental.mean": 0.0, "Experimental.SD": 0.0,
        "Control.mean": 0.0, "Control.SD": 0.0,
        "GIV.Mean": 0.0, "GIV.SE": 0.0,
    }
    base.update(values)
    return pd.DataFrame([base, base])


def test_comparisons_are_not_merged():
    df = pd.concat([_rows(1, 1, **{"Experimental.cases": 5}),
                    _rows(2, 1, **{"Experimental.cases": 7})])
    groups = split_by_analysis(df, "R")
    assert [g.ma_id for g in groups] == ["R__G1A1", "R__G2A1"]
    assert [g.k for g in groups] == [2, 2]


@pytest.mark.parametrize("values,expected", [
    ({"Experimental.mean": 207.5, "Experimental.SD": 147.5,
      "Control.mean": 419.5, "Control.SD": 200.0}, DataType.CONTINUOUS),
    ({"GIV.Mean": -0.2, "GIV.SE": 0.1}, DataType.GIV),
    ({"Experimental.cases": 5, "GIV.SE": 0.3}, DataType.BINARY),
    ({}, DataType.BINARY),
])
def test_zero_filled_columns_do_not_decide_the_type(values, expected):
    assert detect_data_type(_rows(1, 1, **values)) == expected
