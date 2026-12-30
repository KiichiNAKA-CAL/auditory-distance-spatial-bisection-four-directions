# Loudspeaker check tool (`check_speakers.py`)

This tool is used before an experiment to check that each channel is connected to the correct loudspeaker and produces sound.

---

## Start

```bash
python check_speakers.py
```

The program shows the list of channels, using the settings in `config.json`:

```
========================================
 Speaker Channel Check
========================================
 Device  : MADIface
 Channels: 8  /  Sample rate: 44100 Hz

  [1] ch 1     20 cm   amp=0.8
  [2] ch 2     32 cm   amp=0.8
  [3] ch 3     44 cm   amp=0.8
  [4] ch 4     56 cm   amp=0.8
  [5] ch 5     68 cm   amp=0.8
  [6] ch 6     80 cm   amp=0.8
  [7] ch 7     92 cm   amp=0.8
  [8] ch 8    104 cm   amp=0.8

 Press 1-8 to play / press same key to stop.
 Press  q  to quit.
----------------------------------------
```

---

## Operation

| Key | Action |
|-----|--------|
| `1` to `8` | Start continuous white noise on this channel |
| The same key again | Stop the channel that is playing |
| Another number key | Stop the channel that is playing and switch to the new channel |
| `q` (or Ctrl+C) | Quit |

- The Enter key is not needed: the program reacts as soon as a key is pressed.
- Only one channel is played at a time.

---

## Procedure

1. Switch on the audio interface and the loudspeaker array.
2. Run `python check_speakers.py`.
3. Press `1` and check that the sound comes from ch1 (the nearest loudspeaker, 20 cm).
4. Press `1` to stop the sound, and press `2` to continue with ch2.
5. Check all channels in order from `1` to `8`.
6. Press `q` to quit.

---

## Notes

- **The amplitude factors are those of the experiment** (`speakers.amplitudes` in `config.json`). They are the same for all channels, so the sound at the position of the head becomes softer with the distance of the loudspeaker.
- The noise is not identical to the sounds of the experiment. This tool plays continuous noise with uniformly distributed samples (between −1 and 1, multiplied by the amplitude factor), whereas the experiment presents 100-ms bursts of Gaussian noise. The level of the two sounds therefore differs at the same amplitude factor.
- If the device is not found, check its name with `python main.py --list-devices` and change `audio.device_name` in `config.json`.
- Set the sampling rate of the audio interface to 44100 Hz (for RME devices, in TotalMix FX or in the driver settings).
- The comments in `check_speakers.py` and one message are in Japanese. The message `ch… は存在しません` means that the channel does not exist; it is shown when the number is larger than `audio.n_channels`.
