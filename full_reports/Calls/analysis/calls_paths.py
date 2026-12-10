"""The single path centre of the calls analysis. Every script of this package imports it; no script builds a path of
its own, and nothing depends on the folder a script is started from.

    CENTRE        this package: 4DEVA-Meta/calls/
    EXTRACTION    2-extraction/   scripts that turn run outputs into tables
    DATASET       3-dataset/      the analysis-ready tables, CODEBOOK.md, SHA256SUMS (never written by a rerun)
    CHECK         4-check/        calls_check.py and its last result
    ANALYSIS      5-analysis/     analysis scripts and the rate tables they write
    FIGURES       6-figures/      K01-K08
    RERUN         rerun/          where a rerun of the extraction writes, for comparison with DATASET
    RELEASE       the release folder (holds 4DEVA-Meta/)
    RUNS_CSV      4DEVA-Meta/data/runs/runs.csv
    STYLE_DIR     4DEVA-Meta/data-visualisation/ (fourdeva_style.py)
    run_dir(f)    a run's output/diag_out folder:
                    FOURDEVA_WORKING_ROOT set   <root>/kaggle-runs/<f>/output/diag_out (the full downloaded outputs)
                    not set                     the run folder of the release module; traces and step records are not in
                                                the release (competition data) and must be downloaded first, see need()
    need(p, what) stop with the download command when p is missing
"""
import os
import sys
from pathlib import Path

CENTRE = Path(__file__).resolve().parent
EXTRACTION = CENTRE / "2-extraction"
DATASET = CENTRE / "3-dataset"
CHECK = CENTRE / "4-check"
ANALYSIS = CENTRE / "5-analysis"
FIGURES = CENTRE / "6-figures"
RERUN = CENTRE / "rerun"
RELEASE = CENTRE.parents[1]
META = RELEASE / "4DEVA-Meta"
RUNS_CSV = META / "data" / "runs" / "runs.csv"
STYLE_DIR = META / "data-visualisation"
WORKING_ROOT = Path(os.environ["FOURDEVA_WORKING_ROOT"]) if os.environ.get("FOURDEVA_WORKING_ROOT") else None

for p in (EXTRACTION, META / "tools", META / "tools" / "release", RELEASE / "4DEVA-Model" / "probe", STYLE_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from fourdeva_paths import need, run_folder  # noqa: E402


def run_dir(folder):
    if WORKING_ROOT:
        return WORKING_ROOT / "kaggle-runs" / folder / "output" / "diag_out"
    return run_folder(folder) / "output" / "diag_out"


__all__ = ["CENTRE", "EXTRACTION", "DATASET", "CHECK", "ANALYSIS", "FIGURES", "RERUN", "RELEASE", "META", "RUNS_CSV",
           "STYLE_DIR", "WORKING_ROOT", "run_dir", "need"]
