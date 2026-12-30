"""
QUEST adaptive procedure wrapper.

Probe positions (cm) are converted to log10 before being passed to QuestHandler
so that the Weibull slope parameter beta=3.5 is well-scaled for cm-range values.
"""
from __future__ import annotations

import math
import pickle
from pathlib import Path
from typing import List

from psychopy.data import QuestHandler


class SpatialQuestHandler:
    def __init__(
        self,
        probe_positions_cm: List[float],
        start_val_cm: float,
        start_val_sd_cm: float,
        p_threshold: float,
        beta: float,
        delta: float,
        gamma: float,
        n_trials: int,
    ) -> None:
        self.probe_positions_cm = sorted(probe_positions_cm)

        # Convert cm to log10 space for QUEST
        start_log = math.log10(start_val_cm)
        # SD conversion via delta method: sigma_log ≈ sigma_cm / (cm * ln10)
        sd_log = start_val_sd_cm / (start_val_cm * math.log(10))
        min_log = math.log10(min(probe_positions_cm))
        max_log = math.log10(max(probe_positions_cm))

        self._handler = QuestHandler(
            startVal=start_log,
            startValSd=sd_log,
            pThreshold=p_threshold,
            nTrials=n_trials,
            beta=beta,
            delta=delta,
            gamma=gamma,
            minVal=min_log,
            maxVal=max_log,
            method="mean",
        )
        self._n_completed = 0

    # ------------------------------------------------------------------
    def next_probe_cm(self) -> float:
        """Return the QUEST-suggested probe position rounded to the nearest speaker (cm)."""
        log_val = next(self._handler)
        cm_val = 10.0 ** log_val
        return min(self.probe_positions_cm, key=lambda x: abs(x - cm_val))

    def add_response(self, probe_cm: float, response: int) -> None:
        """
        Update QUEST with the participant's response.

        response: 1 = judged closer to far reference, 0 = judged closer to near reference.
        The actual probe position is log10-transformed before being passed to QuestHandler.
        """
        self._handler.addResponse(response, intensity=math.log10(probe_cm))
        self._n_completed += 1

    def pse_estimate_cm(self) -> float:
        """Return the posterior mean PSE estimate in cm."""
        return 10.0 ** self._handler.mean()

    @property
    def n_completed(self) -> int:
        return self._n_completed

    # ------------------------------------------------------------------
    def save(self, path: Path) -> None:
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @classmethod
    def load(cls, path: Path) -> "SpatialQuestHandler":
        with open(path, "rb") as f:
            return pickle.load(f)
