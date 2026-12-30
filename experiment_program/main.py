"""
Spatial Bisection Task (8ch) — entry point

Usage:
    python main.py                 # run the experiment
    python main.py --list-devices  # print available audio devices and exit
"""
from __future__ import annotations

import os
os.environ["SD_ENABLE_ASIO"] = "1"

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import psychopy.visual as visual

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"


def load_config() -> dict:
    path = BASE_DIR / "config.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def make_session_dir(participant_id: str, condition: str) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    d = DATA_DIR / f"{participant_id}_{condition}_{ts}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def save_summary(session_dir: Path, meta: dict, fit: dict) -> None:
    row = {
        "participant_id": meta["participant_id"],
        "condition": meta["condition"],
        "notes": meta["notes"],
        "date": meta["start_time"][:10],
        "n_trials_completed": fit.get("n_trials_completed", ""),
        "pse_cm": fit.get("pse_cm"),
        "threshold_sigma_cm": fit.get("threshold_sigma_cm"),
        "bias_cm": fit.get("bias_cm"),
        "physical_center_cm": fit.get("physical_center_cm"),
        "r_squared": fit.get("r_squared"),
    }
    pd.DataFrame([row]).to_csv(session_dir / "summary.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Spatial Bisection Task (8ch)")
    parser.add_argument("--list-devices", action="store_true",
                        help="Print available audio devices and exit.")
    args = parser.parse_args()

    if args.list_devices:
        from audio.player import list_devices
        print(list_devices())
        sys.exit(0)

    cfg = load_config()
    DATA_DIR.mkdir(exist_ok=True)

    # Experimenter dialog
    from gui.dialog import show_experimenter_dialog, show_resume_dialog
    info = show_experimenter_dialog()
    if info is None:
        sys.exit(0)

    participant_id = info["participant_id"]
    condition = info["condition"]
    key_reversed = info["key_reversed"]
    use_quest = info["use_quest"]
    n_per_position = info["n_per_position"]
    notes = info["notes"]

    # Check for interrupted session
    from experiment.session import find_checkpoint, load_checkpoint, ExperimentSession, SessionMeta

    resume_from = None
    cp_path = find_checkpoint(DATA_DIR, participant_id, condition)
    if cp_path is not None:
        cp_data = load_checkpoint(cp_path)
        n_done = cp_data.n_main_completed
        n_total = cfg["experiment"]["n_trials"]
        if show_resume_dialog(participant_id, n_done, n_total):
            resume_from = cp_data
            session_dir = Path(cp_data.meta.session_dir)
        # Cancel -> start a new session

    if resume_from is None:
        session_dir = make_session_dir(participant_id, condition)

    # Experimenter monitor window
    win = visual.Window(
        size=(1800, 900),
        fullscr=False,
        color="black",
        units="norm",
        title="Spatial Bisection Task",
        checkTiming=False,
    )

    try:
        trial_method = "QUEST" if use_quest else f"Fixed_N{n_per_position}"
        meta = SessionMeta(
            participant_id=participant_id,
            condition=condition,
            notes=notes,
            start_time=datetime.now().isoformat(),
            session_dir=str(session_dir),
            trial_method=trial_method,
        )

        session = ExperimentSession(
            meta, cfg, win,
            key_reversed=key_reversed,
            use_quest=use_quest,
            n_per_position=n_per_position,
            resume_from=resume_from,
        )
        session.run()

        # Post-session analysis
        trials_csv = session_dir / "trials.csv"
        if trials_csv.exists():
            trial_data = pd.read_csv(trials_csv).to_dict("records")
            distances = cfg["speakers"]["distances_cm"]

            from analysis.fitting import fit_psychometric
            from analysis.plot import plot_psychometric

            fit = fit_psychometric(
                trial_data,
                ref_near_cm=float(distances[0]),
                ref_far_cm=float(distances[-1]),
            )
            fit["n_trials_completed"] = session.n_main_completed

            save_summary(session_dir, info | {"start_time": meta.start_time}, fit)
            plot_psychometric(
                fit,
                meta={"participant_id": participant_id, "condition": condition},
                save_path=session_dir / "psychometric_function.png",
            )

    finally:
        win.close()


if __name__ == "__main__":
    main()
