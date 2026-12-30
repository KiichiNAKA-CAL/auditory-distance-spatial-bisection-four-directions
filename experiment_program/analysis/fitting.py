"""
Fit a cumulative Gaussian psychometric function to bisection data and
compute PSE, threshold (sigma), bias, and R².

Follows the analysis in Aggius-Vella et al. (2022, Hearing Research):
  PSE   : midpoint of the fitted function (50 % response probability)
  sigma : standard deviation of the cumulative Gaussian (reciprocal of slope)
  bias  : PSE - physical midpoint (negative = bias toward body)
  R²    : coefficient of determination between observed proportions and fit
"""
from __future__ import annotations

from collections import defaultdict
from typing import List

import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import norm


def fit_psychometric(
    trial_data: List[dict],
    ref_near_cm: float,
    ref_far_cm: float,
) -> dict:
    """
    Fit a cumulative Gaussian to the main (non-practice) trial data.

    Parameters
    ----------
    trial_data  : list of dicts as stored in trials.csv
    ref_near_cm : distance of the near reference (cm)
    ref_far_cm  : distance of the far reference (cm)

    Returns
    -------
    dict with keys:
        pse_cm, threshold_sigma_cm, bias_cm, physical_center_cm, r_squared,
        probe_positions, proportions_far, n_per_position
        error (only present on fitting failure)
    """
    physical_center = (ref_near_cm + ref_far_cm) / 2.0

    main = [t for t in trial_data if not t.get("is_practice", False)]

    if len(main) < 4:
        return {
            "pse_cm": None,
            "threshold_sigma_cm": None,
            "bias_cm": None,
            "physical_center_cm": physical_center,
            "r_squared": None,
            "probe_positions": [],
            "proportions_far": [],
            "n_per_position": [],
            "error": "Insufficient number of trials for fitting.",
        }

    responses: dict = defaultdict(list)
    for t in main:
        responses[float(t["probe_cm"])].append(int(t["response_far"]))

    probe_positions = sorted(responses.keys())
    proportions = [float(np.mean(responses[p])) for p in probe_positions]
    n_per_pos = [len(responses[p]) for p in probe_positions]

    x = np.array(probe_positions)
    y = np.array(proportions)

    def cum_gaussian(x: np.ndarray, mu: float, sigma: float) -> np.ndarray:
        return norm.cdf(x, loc=mu, scale=sigma)

    try:
        popt, _ = curve_fit(
            cum_gaussian,
            x,
            y,
            p0=[physical_center, 15.0],
            bounds=([ref_near_cm, 1.0], [ref_far_cm, 80.0]),
            maxfev=5000,
        )
        pse, sigma = float(popt[0]), float(popt[1])

        y_pred = cum_gaussian(x, pse, sigma)
        ss_res = float(np.sum((y - y_pred) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r_squared = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0

        return {
            "pse_cm": pse,
            "threshold_sigma_cm": sigma,
            "bias_cm": pse - physical_center,
            "physical_center_cm": physical_center,
            "r_squared": r_squared,
            "probe_positions": probe_positions,
            "proportions_far": proportions,
            "n_per_position": n_per_pos,
            "ref_near_cm": ref_near_cm,
            "ref_far_cm": ref_far_cm,
        }

    except Exception as e:
        return {
            "pse_cm": None,
            "threshold_sigma_cm": None,
            "bias_cm": None,
            "physical_center_cm": physical_center,
            "r_squared": None,
            "probe_positions": probe_positions,
            "proportions_far": proportions,
            "n_per_position": n_per_pos,
            "ref_near_cm": ref_near_cm,
            "ref_far_cm": ref_far_cm,
            "error": str(e),
        }
