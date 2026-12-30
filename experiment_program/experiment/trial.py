"""
Single-trial logic: sound presentation followed by a key-press response.

Trial structure:
  Reference A (100 ms) -> ISI (500 ms) -> Probe (100 ms) -> ISI (500 ms) -> Reference B (100 ms)
  -> wait for key press (left / right / Escape)

left arrow : "the probe was closer to the FIRST sound"
right arrow: "the probe was closer to the LAST sound"

Internally the key press is decoded to response_far (0 or 1) for QUEST:
  1 = judged closer to the far reference (104 cm)
  0 = judged closer to the near reference (20 cm)
"""
from __future__ import annotations

import random
from dataclasses import dataclass, asdict
from typing import Dict, Optional, Tuple

import psychopy.core as core
import psychopy.event as event

from audio.generator import generate_noise_burst
from audio.player import play_on_channel


SpeakerMap = Dict[float, Tuple[int, float]]  # {distance_cm: (channel_idx, amplitude)}


@dataclass
class TrialResult:
    trial_num: int
    is_practice: bool
    probe_cm: float
    ref_order: str      # "near_first" or "far_first"
    ref_near_cm: float
    ref_far_cm: float
    key_pressed: str    # "left" or "right"
    response_far: int   # 1 = closer to far ref, 0 = closer to near ref

    def to_dict(self) -> dict:
        return asdict(self)


def run_trial(
    trial_num: int,
    probe_cm: float,
    cfg: dict,
    speaker_map: SpeakerMap,
    is_practice: bool = False,
    key_reversed: bool = False,
) -> Optional[TrialResult]:
    """
    Run one trial. Returns None if Escape is pressed.

    Parameters
    ----------
    trial_num   : trial number (for logging)
    probe_cm    : probe speaker distance (cm)
    cfg         : loaded config.json dict
    speaker_map : {distance_cm: (channel_idx, amplitude)}
    is_practice : flag for practice trials
    """
    isi_s = cfg["stimulus"]["isi_ms"] / 1000.0
    dur_ms = cfg["stimulus"]["duration_ms"]
    rf_ms = cfg["stimulus"]["rise_fall_ms"]
    sr = cfg["audio"]["sample_rate"]
    n_ch = cfg["audio"]["n_channels"]
    device = cfg["audio"].get("device_name")

    distances = cfg["speakers"]["distances_cm"]
    ref_near_cm = float(distances[0])
    ref_far_cm = float(distances[-1])

    # Randomise reference presentation order
    ref_order = random.choice(("near_first", "far_first"))
    if ref_order == "near_first":
        seq = [ref_near_cm, probe_cm, ref_far_cm]
    else:
        seq = [ref_far_cm, probe_cm, ref_near_cm]

    # Play sounds with ISI between them (no ISI after the last sound)
    for i, dist_cm in enumerate(seq):
        ch_idx, amp = speaker_map[dist_cm]
        burst = generate_noise_burst(dur_ms, rf_ms, sr, amp)
        play_on_channel(burst, ch_idx, n_ch, sr, device)
        if i < len(seq) - 1:
            core.wait(isi_s)

    # Wait for response
    event.clearEvents()
    keys = event.waitKeys(keyList=["left", "right", "escape"])
    if not keys:
        return None
    key = keys[0]

    if key == "escape":
        return None

    # Decode key press to near/far judgment
    if ref_order == "near_first":
        # 1st=near, 3rd=far
        response_far = 1 if (key == "right") != key_reversed else 0
    else:
        # 1st=far, 3rd=near
        response_far = 1 if (key == "left") != key_reversed else 0

    return TrialResult(
        trial_num=trial_num,
        is_practice=is_practice,
        probe_cm=probe_cm,
        ref_order=ref_order,
        ref_near_cm=ref_near_cm,
        ref_far_cm=ref_far_cm,
        key_pressed=key,
        response_far=response_far,
    )
