"""
Generate and save a psychometric function plot.

Layout follows Fig. 2A of Aggius-Vella et al. (2022):
  x-axis : probe position (cm)
  y-axis : proportion of "closer to far reference" responses
  scatter: observed proportions (dot size proportional to trial count)
  curve  : fitted cumulative Gaussian
  dashed : PSE and physical midpoint (vertical), 0.5 (horizontal)
"""
from __future__ import annotations

import platform
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

# Set a font family that supports the OS default sans-serif
_JP_FONTS = {
    "Windows": ["Yu Gothic", "Meiryo", "MS Gothic"],
    "Darwin":  ["Hiragino Sans", "Hiragino Kaku Gothic Pro"],
    "Linux":   ["Noto Sans CJK JP", "IPAexGothic"],
}
matplotlib.rcParams["font.family"] = _JP_FONTS.get(platform.system(), ["sans-serif"])


def plot_psychometric(fit_result: dict, meta: dict, save_path: Path) -> None:
    """
    Parameters
    ----------
    fit_result : dict returned by analysis.fitting.fit_psychometric()
    meta       : {"participant_id": ..., "condition": ...}
    save_path  : output PNG path
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    probe_positions = fit_result.get("probe_positions", [])
    proportions = fit_result.get("proportions_far", [])
    n_per_pos = fit_result.get("n_per_position", [])
    pse = fit_result.get("pse_cm")
    sigma = fit_result.get("threshold_sigma_cm")
    physical_center = fit_result.get("physical_center_cm", 62.0)
    r2 = fit_result.get("r_squared")

    if probe_positions:
        sizes = [max(n * 15, 20) for n in n_per_pos]
        ax.scatter(probe_positions, proportions, s=sizes, color="black", zorder=5,
                   label="Observed")

    ref_near = fit_result.get("ref_near_cm")
    ref_far = fit_result.get("ref_far_cm")
    x_min = ref_near if ref_near is not None else (min(probe_positions) - 5 if probe_positions else physical_center - 30)
    x_max = ref_far  if ref_far  is not None else (max(probe_positions) + 5 if probe_positions else physical_center + 30)

    if pse is not None and sigma is not None:
        x_fit = np.linspace(x_min, x_max, 300)
        y_fit = norm.cdf(x_fit, loc=pse, scale=sigma)
        ax.plot(x_fit, y_fit, color="royalblue", linewidth=2, label="Cumulative Gaussian fit")
        ax.axvline(pse, color="crimson", linestyle="--", linewidth=1.5,
                   label=f"PSE = {pse:.1f} cm")

    ax.axvline(physical_center, color="gray", linestyle=":", linewidth=1.2,
               label=f"Physical midpoint = {physical_center:.1f} cm")
    ax.axhline(0.5, color="gray", linestyle=":", linewidth=1.0, alpha=0.6)

    ax.set_xlim(x_min - 2, x_max + 2)

    all_positions = sorted({x_min, *probe_positions, x_max})
    ax.set_xticks(all_positions)

    ax.set_xlabel("Probe position (cm)", fontsize=12)
    ax.set_ylabel('Proportion "closer to far reference"', fontsize=12)
    ax.set_ylim(-0.05, 1.05)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])

    title_lines = [
        "Spatial Bisection Task",
        f"ID: {meta.get('participant_id', '')}   Condition: {meta.get('condition', '')}",
    ]
    if pse is not None:
        stats = "  |  ".join(filter(None, [
            f"PSE = {pse:.1f} cm",
            f"sigma = {sigma:.1f} cm" if sigma else "",
            f"R² = {r2:.3f}" if r2 is not None else "",
        ]))
        title_lines.append(stats)
    else:
        title_lines.append(f"Fitting failed: {fit_result.get('error', '')}")

    ax.set_title("\n".join(title_lines), fontsize=10)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
