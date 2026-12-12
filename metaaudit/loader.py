"""Load Pairwise70 .rda files into standardised DataFrames."""

from __future__ import annotations

import enum
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import pandas as pd
import pyreadr


class DataType(enum.Enum):
    BINARY = "binary"
    CONTINUOUS = "continuous"
    GIV = "giv"


BINARY_COLS = {"Experimental.cases", "Experimental.N", "Control.cases", "Control.N"}
CONTINUOUS_COLS = {
    "Experimental.mean", "Experimental.SD", "Experimental.N",
    "Control.mean", "Control.SD", "Control.N",
}
GIV_COLS = {"GIV.Mean", "GIV.SE"}


def detect_data_type(df: pd.DataFrame) -> DataType:
    """Data type of ONE analysis, judged by values, not by which cells are filled.

    Pairwise70 stores 0 (not NaN) in the columns an analysis does not use, and
    fills GIV.SE (with GIV.Mean 0) on many binary and continuous rows.
    """
    cols = set(df.columns)

    def values(name: str) -> pd.Series:
        if name not in cols:
            return pd.Series(float("nan"), index=df.index)
        return pd.to_numeric(df[name], errors="coerce")

    giv_se = values("GIV.SE")
    if ((values("GIV.Mean").fillna(0) != 0) & (giv_se > 0)).any():
        return DataType.GIV
    if (values("Experimental.cases") > 0).any() or (values("Control.cases") > 0).any():
        return DataType.BINARY
    if (values("Experimental.SD") > 0).any() or (values("Control.SD") > 0).any():
        return DataType.CONTINUOUS
    if (giv_se > 0).any():
        return DataType.GIV
    # No events, no SDs, no standard errors: a binary analysis with zero events.
    if BINARY_COLS.issubset(cols) and (values("Experimental.N") > 0).any():
        return DataType.BINARY
    if CONTINUOUS_COLS.issubset(cols) and not BINARY_COLS.issubset(cols):
        return DataType.CONTINUOUS
    return DataType.GIV


@dataclass
class AnalysisGroup:
    """One meta-analysis within a review (one Analysis.group + Analysis.number)."""
    df: pd.DataFrame
    analysis_number: int
    data_type: DataType
    review_id: str
    review_doi: Optional[str] = None
    review_title: Optional[str] = None
    outcome: Optional[str] = None
    comparison: Optional[str] = None
    analysis_group: int = 1

    @property
    def k(self) -> int:
        return len(self.df)

    @property
    def ma_id(self) -> str:
        return f"{self.review_id}__G{self.analysis_group}A{self.analysis_number}"


@dataclass
class ReviewData:
    """All data from one Cochrane review (.rda file)."""
    review_id: str
    df: pd.DataFrame
    data_type: DataType
    review_doi: Optional[str] = None
    review_title: Optional[str] = None
    analyses: list[AnalysisGroup] = field(default_factory=list)
    study_names: set = field(default_factory=set)


def split_by_analysis(df: pd.DataFrame, review_id: str = "",
                      review_doi: str | None = None,
                      review_title: str | None = None) -> list[AnalysisGroup]:
    if len(df) == 0:
        return []
    groups = []
    if "Analysis.number" not in df.columns:
        dtype = detect_data_type(df)
        outcome = df["Outcome"].iloc[0] if "Outcome" in df.columns else None  # sentinel:skip-line P1-empty-dataframe-access
        comparison = df["Comparison"].iloc[0] if "Comparison" in df.columns else None  # sentinel:skip-line P1-empty-dataframe-access
        groups.append(AnalysisGroup(
            df=df, analysis_number=1, data_type=dtype,
            review_id=review_id, review_doi=review_doi,
            review_title=review_title, outcome=outcome,
            comparison=comparison,
        ))
        return groups

    # Analysis.number restarts in every comparison (Analysis.group), so both
    # are needed: number alone pools different comparisons together.
    keys = ["Analysis.number"]
    if "Analysis.group" in df.columns:
        keys = ["Analysis.group", "Analysis.number"]
    for key, sub_df in df.groupby(keys):
        ana_group, ana_num = key if len(keys) == 2 else (1, key[0])
        sub_df = sub_df.reset_index(drop=True)
        dtype = detect_data_type(sub_df)
        outcome = sub_df["Outcome"].iloc[0] if "Outcome" in sub_df.columns else None  # sentinel:skip-line P1-empty-dataframe-access
        comparison = sub_df["Comparison"].iloc[0] if "Comparison" in sub_df.columns else None  # sentinel:skip-line P1-empty-dataframe-access
        groups.append(AnalysisGroup(
            df=sub_df, analysis_number=int(ana_num), data_type=dtype,
            review_id=review_id, review_doi=review_doi,
            review_title=review_title, outcome=outcome,
            comparison=comparison, analysis_group=int(ana_group),
        ))
    return sorted(groups, key=lambda g: (g.analysis_group, g.analysis_number))


def load_rda_file(path: str | Path) -> ReviewData:
    path = Path(path)
    result = pyreadr.read_r(str(path))
    df = list(result.values())[0]
    review_id = path.stem
    data_type = detect_data_type(df)
    # Real empty-df guard: load_rda_file can encounter an .rda that decodes
    # to a 0-row DataFrame (malformed or header-only). Without this guard
    # iloc[0] would IndexError at load time.
    review_doi = (
        df["review_doi"].iloc[0]  # sentinel:skip-line P1-empty-dataframe-access
        if "review_doi" in df.columns and len(df) > 0
        else None
    )
    review_title = (
        df["review_title"].iloc[0]  # sentinel:skip-line P1-empty-dataframe-access
        if "review_title" in df.columns and len(df) > 0
        else None
    )
    analyses = split_by_analysis(df, review_id, review_doi, review_title)
    # Extract study names once at load time to avoid re-scanning df later
    study_names = set(df["Study"].dropna().unique()) if "Study" in df.columns else set()
    return ReviewData(
        review_id=review_id, df=df, data_type=data_type,
        review_doi=review_doi, review_title=review_title,
        analyses=analyses, study_names=study_names,
    )


def load_all_reviews(data_dir: str | Path,
                     max_reviews: int | None = None) -> list[ReviewData]:
    data_dir = Path(data_dir)
    rda_files = sorted(data_dir.glob("*.rda"))
    if max_reviews is not None:
        rda_files = rda_files[:max_reviews]
    reviews = []
    for f in rda_files:
        try:
            reviews.append(load_rda_file(f))
        except Exception as e:
            print(f"WARNING: Failed to load {f.name}: {e}")
    return reviews
