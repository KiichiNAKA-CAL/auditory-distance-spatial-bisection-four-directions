from __future__ import annotations

from typing import Optional

import numpy as np
import sounddevice as sd


def list_devices() -> str:
    """Return a string listing all available audio devices."""
    return str(sd.query_devices())


def find_device_index(name: str) -> Optional[int]:
    """Return the index of the first output device whose name contains *name* (case-insensitive)."""
    for i, dev in enumerate(sd.query_devices()):
        if name.lower() in dev["name"].lower() and dev["max_output_channels"] >= 1:
            return i
    return None


def play_on_channel(
    mono_audio: np.ndarray,
    channel_idx: int,
    n_channels: int,
    sample_rate: int,
    device: Optional[str] = None,
) -> None:
    """
    Place mono_audio into channel_idx of an n_channels array and play it blocking.

    device: sounddevice device name (substring match) or None for the system default.
    """
    multichannel = np.zeros((len(mono_audio), n_channels), dtype=np.float32)
    multichannel[:, channel_idx] = mono_audio

    try:
        sd.play(multichannel, samplerate=sample_rate, device=device, blocking=True)
    except sd.PortAudioError as e:
        raise RuntimeError(
            f"Audio playback error (device={device!r}, ch={channel_idx}): {e}"
        ) from e
