"""
Experimenter-facing dialogs.

show_experimenter_dialog(): session info input (returns None if cancelled)
show_resume_dialog()      : resume vs. new-session confirmation (True = resume)
"""
from __future__ import annotations

from typing import Optional

from psychopy import gui


def show_experimenter_dialog() -> Optional[dict]:
    """
    Show a dialog for entering session information.
    Returns a dict with keys participant_id, condition, notes, or None if cancelled.
    """
    info = {
        "Participant ID": "",
        "Condition (e.g. front / rear / above / below)": "",
        "Key mapping": ["Normal  (LEFT = 1st sound)", "Reversed  (LEFT = 3rd sound)"],
        "Trial method": ["Fixed  (equal repeats per position)", "QUEST  (adaptive)"],
        "Trials per position N  (Fixed only)": "30",
        "Notes (optional)": "",
    }
    dlg = gui.DlgFromDict(
        dictionary=info,
        title="Spatial Bisection Task — Session Info",
        order=list(info.keys()),
    )
    if not dlg.OK:
        return None

    participant_id = info["Participant ID"].strip()
    condition = info["Condition (e.g. front / rear / above / below)"].strip()
    key_reversed = info["Key mapping"].startswith("Reversed")
    use_quest = info["Trial method"].startswith("QUEST  (adaptive)")
    try:
        n_per_position = max(1, int(info["Trials per position N  (Fixed only)"]))
    except ValueError:
        n_per_position = 10
    notes = info["Notes (optional)"].strip()

    if not participant_id:
        err = gui.Dlg(title="Error")
        err.addText("Participant ID cannot be empty.")
        err.show()
        return None

    return {
        "participant_id": participant_id,
        "condition": condition,
        "key_reversed": key_reversed,
        "use_quest": use_quest,
        "n_per_position": n_per_position,
        "notes": notes,
    }


def show_resume_dialog(participant_id: str, n_done: int, n_total: int) -> bool:
    """
    Ask whether to resume an interrupted session.
    Returns True to resume, False to start a new session.
    """
    dlg = gui.Dlg(title="Interrupted session detected")
    dlg.addText(f"Participant ID : {participant_id}")
    dlg.addText(f"Trials completed: {n_done} / {n_total}")
    dlg.addText("")
    dlg.addText("OK     -> Resume from where you left off")
    dlg.addText("Cancel -> Start a new session")
    dlg.show()
    return bool(dlg.OK)
