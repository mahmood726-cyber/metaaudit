"""REML tau2 against metafor 5.0-1 on metadat::dat.bcg (log risk ratios)."""
import numpy as np

from metaaudit.recompute import _reml_tau2

YI = np.array([-0.889311333920, -1.585388657201, -1.348073148300, -1.441551190021, -0.217547322211, -0.786115585819, -1.620898223598,
               0.011952333524, -0.469417648738, -1.371344803473, -0.339358828338, 0.445913400571, -0.017313948217])
VI = np.array([0.325584765004, 0.194581121398, 0.415367965368, 0.020010031902, 0.051210172170, 0.006905618456, 0.223017247572,
               0.003961579298, 0.056434210463, 0.073024793613, 0.012412213972, 0.532505845200, 0.071404659684])


def test_reml_matches_metafor_not_paule_mandel():
    tau2, converged = _reml_tau2(YI, VI, max_iter=500, tol=1e-10)
    assert converged
    assert abs(tau2 - 0.3132432581) < 1e-6  # metafor REML; Paule-Mandel would give 0.3180937
