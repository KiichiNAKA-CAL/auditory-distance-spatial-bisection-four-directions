"""
Speaker channel check utility.

  1〜8 キー : そのチャンネルでホワイトノイズを再生 / もう一度押すと停止
  q または Ctrl+C : 終了

同時に複数チャンネルは再生されない。
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ["SD_ENABLE_ASIO"] = "1"
import numpy as np
import sounddevice as sd

BASE_DIR = Path(__file__).parent


# --------------------------------------------------------------------------
def getch() -> str:
    """1 文字だけ読み取る（Enter 不要）。macOS / Windows 両対応。"""
    if sys.platform == "win32":
        import msvcrt
        return msvcrt.getwch()
    else:
        import termios, tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


# --------------------------------------------------------------------------
def main() -> None:
    cfg       = json.loads((BASE_DIR / "config.json").read_text(encoding="utf-8"))
    sr        = cfg["audio"]["sample_rate"]
    n_ch      = cfg["audio"]["n_channels"]
    device    = cfg["audio"].get("device_name")
    distances = cfg["speakers"]["distances_cm"]
    amps      = cfg["speakers"]["amplitudes"]

    print("=" * 40)
    print(" Speaker Channel Check")
    print("=" * 40)
    print(f" Device  : {device}")
    print(f" Channels: {n_ch}  /  Sample rate: {sr} Hz")
    print()
    for i in range(n_ch):
        d = distances[i] if i < len(distances) else "?"
        a = amps[i]      if i < len(amps)      else "?"
        print(f"  [{i + 1}] ch{i + 1:>2}  {d:>5} cm   amp={a}")
    print()
    print(" Press 1-8 to play / press same key to stop.")
    print(" Press  q  to quit.")
    print("-" * 40)

    current_ch: int | None = None
    stream: sd.OutputStream | None = None

    def stop() -> None:
        nonlocal stream, current_ch
        if stream is not None:
            stream.stop()
            stream.close()
            stream = None
        current_ch = None

    def play(ch_idx: int) -> None:
        nonlocal stream, current_ch
        stop()
        amp = float(amps[ch_idx]) if ch_idx < len(amps) else 1.0

        def callback(outdata: np.ndarray, frames: int, _time, _status) -> None:
            outdata[:] = 0.0
            outdata[:, ch_idx] = (
                np.random.uniform(-1.0, 1.0, frames).astype(np.float32) * amp
            )

        stream = sd.OutputStream(
            samplerate=sr,
            channels=n_ch,
            device=device,
            callback=callback,
            dtype="float32",
        )
        stream.start()
        current_ch = ch_idx

    # Main loop
    while True:
        key = getch()

        if key in ("q", "Q", "\x03"):   # q / Ctrl+C
            stop()
            print("\n Quit.")
            break

        if key in "12345678":
            ch_idx = int(key) - 1
            if ch_idx >= n_ch:
                print(f"\r  ch{ch_idx + 1} は存在しません（n_channels={n_ch}）")
                continue

            d = distances[ch_idx] if ch_idx < len(distances) else "?"

            if current_ch == ch_idx:
                stop()
                print(f"\r  [{key}] ch{ch_idx + 1}  {d} cm  → stopped      ")
            else:
                play(ch_idx)
                print(f"\r  [{key}] ch{ch_idx + 1}  {d} cm  → playing...   ")


if __name__ == "__main__":
    main()
