"""
Session-level management.

- Practice trials: random probe presentation, no QUEST, no feedback
- Main trials: QUEST-adaptive probe selection
- Escape key: safe abort with checkpoint save
- Resume: checkpoint detection and state restoration on restart
"""
from __future__ import annotations

import pickle
import random
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import psychopy.core as core
import psychopy.event as event
from psychopy.visual import TextStim, Window

from experiment.quest_handler import SpatialQuestHandler
from experiment.trial import TrialResult, run_trial


SpeakerMap = Dict[float, Tuple[int, float]]


# --------------------------------------------------------------------------
@dataclass
class SessionMeta:
    participant_id: str
    condition: str
    notes: str
    start_time: str
    session_dir: str
    trial_method: str = "QUEST"


@dataclass
class CheckpointData:
    meta: SessionMeta
    trial_data: List[dict]
    quest: Optional[SpatialQuestHandler]
    n_main_completed: int
    probe_sequence: Optional[List[float]] = None


# --------------------------------------------------------------------------
def build_speaker_map(cfg: dict) -> SpeakerMap:
    distances = cfg["speakers"]["distances_cm"]
    amplitudes = cfg["speakers"]["amplitudes"]
    return {float(d): (i, float(a)) for i, (d, a) in enumerate(zip(distances, amplitudes))}


def find_checkpoint(data_dir: Path, participant_id: str, condition: str) -> Optional[Path]:
    """Search data_dir for a checkpoint.pkl matching participant_id and condition."""
    if not data_dir.exists():
        return None
    prefix = f"{participant_id}_{condition}_"
    for session_dir in sorted(data_dir.iterdir(), reverse=True):
        if session_dir.is_dir() and session_dir.name.startswith(prefix):
            cp = session_dir / "checkpoint.pkl"
            if cp.exists():
                return cp
    return None


def save_checkpoint(path: Path, data: CheckpointData) -> None:
    with open(path, "wb") as f:
        pickle.dump(data, f)


def load_checkpoint(path: Path) -> CheckpointData:
    with open(path, "rb") as f:
        return pickle.load(f)


# --------------------------------------------------------------------------
class ExperimentSession:
    def __init__(
        self,
        meta: SessionMeta,
        cfg: dict,
        win: Window,
        key_reversed: bool = False,
        use_quest: bool = True,
        n_per_position: int = 10,
        resume_from: Optional[CheckpointData] = None,
    ) -> None:
        self.meta = meta
        self.cfg = cfg
        self.win = win
        self.key_reversed = key_reversed
        self.use_quest = use_quest
        self.n_per_position = n_per_position
        self.session_dir = Path(meta.session_dir)
        self.checkpoint_path = self.session_dir / "checkpoint.pkl"
        self.trials_csv = self.session_dir / "trials.csv"

        distances = cfg["speakers"]["distances_cm"]
        self.speaker_map = build_speaker_map(cfg)
        self.ref_near_cm = float(distances[0])
        self.ref_far_cm = float(distances[-1])
        self.probe_positions = [float(d) for d in distances[1:-1]]

        self._text = TextStim(win, text="", color="white", height=0.07, wrapWidth=1.8)

        if resume_from:
            self.trial_data: List[dict] = resume_from.trial_data
            self.quest = resume_from.quest
            self.n_main_completed = resume_from.n_main_completed
            self.probe_sequence: List[float] = resume_from.probe_sequence or []
        else:
            self.trial_data = []
            self.n_main_completed = 0
            if use_quest:
                self.quest: Optional[SpatialQuestHandler] = SpatialQuestHandler(
                    probe_positions_cm=self.probe_positions,
                    start_val_cm=cfg["quest"]["start_val_cm"],
                    start_val_sd_cm=cfg["quest"]["start_val_sd_cm"],
                    p_threshold=cfg["quest"]["p_threshold"],
                    beta=cfg["quest"]["beta"],
                    delta=cfg["quest"]["delta"],
                    gamma=cfg["quest"]["gamma"],
                    n_trials=cfg["experiment"]["n_trials"],
                )
                self.probe_sequence = []
            else:
                self.quest = None
                self.probe_sequence = self.probe_positions * n_per_position
                random.shuffle(self.probe_sequence)

    # ------------------------------------------------------------------
    def run(self) -> None:
        if self.n_main_completed == 0:
            self._run_practice()

        aborted = self._run_main_trials()

        if not aborted:
            if self.checkpoint_path.exists():
                self.checkpoint_path.unlink()
            self._show("Experiment complete.\nThank you!\n\nPress Space to exit.")
            event.waitKeys(keyList=["space", "return", "escape"])

    # ------------------------------------------------------------------
    def _run_practice(self) -> None:
        n = self.cfg["experiment"]["n_practice"]
        iti_s = self.cfg["stimulus"]["iti_ms"] / 1000.0
        first_time = True

        while True:
            probes = (self.probe_positions * (n // len(self.probe_positions) + 1))[:n]
            random.shuffle(probes)

            if self.key_reversed:
                key_hint = (
                    "LEFT  arrow : probe is closer to the 3rd sound\n"
                    "RIGHT arrow : probe is closer to the 1st sound"
                )
            else:
                key_hint = (
                    "LEFT  arrow : probe is closer to the 1st sound\n"
                    "RIGHT arrow : probe is closer to the 3rd sound"
                )

            if first_time:
                self._show(
                    f"Practice ({n} trials)\n\n"
                    "Listen to three sounds and press an arrow key:\n"
                    f"{key_hint}\n\n"
                    "Press Space to begin."
                )
            else:
                self._show(
                    f"Practice again ({n} trials)\n\n"
                    "Press Space to begin."
                )
            first_time = False
            event.waitKeys(keyList=["space", "return"])
            self._countdown()

            for i, probe_cm in enumerate(probes, 1):
                self._update_display(f"Practice  {i} / {n}", pse_str="--", status="Playing...")
                result = run_trial(i, probe_cm, self.cfg, self.speaker_map, is_practice=True, key_reversed=self.key_reversed)

                if result is None:
                    self._show("Practice interrupted.\n\nPress Space to continue.")
                    event.waitKeys(keyList=["space", "return", "escape"])
                    break

                self.trial_data.append(result.to_dict())
                self._update_display(f"Practice  {i} / {n}", pse_str="--",
                                     status=f"Response: {result.key_pressed}")
                core.wait(iti_s)

            self._show(
                "Practice complete.\n\n"
                "P : Practice again\n"
                "Space : Continue to main experiment"
            )
            keys = event.waitKeys(keyList=["p", "space", "return"])
            if "p" not in keys:
                break

        self._countdown()

    # ------------------------------------------------------------------
    def _run_main_trials(self) -> bool:
        """Run main trials. Returns True if aborted by Escape."""
        if self.use_quest:
            return self._run_quest_trials()
        else:
            return self._run_fixed_trials()

    def _run_quest_trials(self) -> bool:
        n_total = self.cfg["experiment"]["n_trials"]
        iti_s = self.cfg["stimulus"]["iti_ms"] / 1000.0

        for trial_num in range(self.n_main_completed + 1, n_total + 1):
            probe_cm = self.quest.next_probe_cm()
            pse_str = (
                f"{self.quest.pse_estimate_cm():.1f} cm"
                if self.n_main_completed > 0
                else "--"
            )
            self._update_display(f"Trial  {trial_num} / {n_total}", pse_str=pse_str,
                                 status="Playing...")

            result = run_trial(trial_num, probe_cm, self.cfg, self.speaker_map,
                               is_practice=False, key_reversed=self.key_reversed)

            if result is None:
                self._safe_quit(n_total)
                return True

            self.quest.add_response(probe_cm, result.response_far)
            self.n_main_completed += 1
            self.trial_data.append(result.to_dict())

            pse_str = f"{self.quest.pse_estimate_cm():.1f} cm"
            self._update_display(f"Trial  {trial_num} / {n_total}", pse_str=pse_str,
                                 status=f"Response: {result.key_pressed}")

            pd.DataFrame(self.trial_data).to_csv(self.trials_csv, index=False)
            core.wait(iti_s)

        return False

    def _run_fixed_trials(self) -> bool:
        n_total = len(self.probe_sequence)
        iti_s = self.cfg["stimulus"]["iti_ms"] / 1000.0

        for trial_num, probe_cm in enumerate(
            self.probe_sequence[self.n_main_completed:],
            self.n_main_completed + 1,
        ):
            self._update_display(f"Trial  {trial_num} / {n_total}", pse_str="--",
                                 status="Playing...")

            result = run_trial(trial_num, probe_cm, self.cfg, self.speaker_map,
                               is_practice=False, key_reversed=self.key_reversed)

            if result is None:
                self._safe_quit(n_total)
                return True

            self.n_main_completed += 1
            self.trial_data.append(result.to_dict())

            self._update_display(f"Trial  {trial_num} / {n_total}", pse_str="--",
                                 status=f"Response: {result.key_pressed}")

            pd.DataFrame(self.trial_data).to_csv(self.trials_csv, index=False)
            core.wait(iti_s)

        return False

    # ------------------------------------------------------------------
    def _safe_quit(self, n_total: int) -> None:
        """Save checkpoint and show abort message."""
        if self.trial_data:
            pd.DataFrame(self.trial_data).to_csv(self.trials_csv, index=False)

        cp_data = CheckpointData(
            meta=self.meta,
            trial_data=self.trial_data,
            quest=self.quest,
            n_main_completed=self.n_main_completed,
            probe_sequence=self.probe_sequence if not self.use_quest else None,
        )
        save_checkpoint(self.checkpoint_path, cp_data)

        self._show(
            f"Session interrupted.\n\n"
            f"Completed: {self.n_main_completed} / {n_total} trials\n\n"
            "Data saved. Press Space to exit."
        )
        event.waitKeys(keyList=["space", "return", "escape"])

    # ------------------------------------------------------------------
    def _update_display(self, trial_info: str, pse_str: str, status: str) -> None:
        if self.key_reversed:
            key_legend = "LEFT = closer to 3rd sound  |  RIGHT = closer to 1st sound  |  Esc = abort"
        else:
            key_legend = "LEFT = closer to 1st sound  |  RIGHT = closer to 3rd sound  |  Esc = abort"
        text = (
            f"ID: {self.meta.participant_id}   Condition: {self.meta.condition}\n\n"
            f"Trial: {trial_info}\n"
            f"PSE estimate: {pse_str}\n"
            f"Status: {status}\n\n"
            f"{key_legend}"
        )
        self._text.text = text
        self._text.draw()
        self.win.flip()

    def _countdown(self, seconds: int = 3) -> None:
        for i in range(seconds, 0, -1):
            self._show(str(i))
            core.wait(1.0)

    def _show(self, message: str) -> None:
        self._text.text = message
        self._text.draw()
        self.win.flip()
