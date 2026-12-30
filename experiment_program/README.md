# Spatial Bisection Task (8ch)

A spatial bisection task for auditory distance perception, based on Aggius-Vella et al. (2022, *Hearing Research*).
Sounds are presented from an array of eight loudspeakers. The probe distance on each trial is set by the **Fixed** method (the same number of trials per probe distance) or by **QUEST** (an adaptive method), and the program estimates the point of subjective equality (PSE) and the threshold (σ).

---

## Overview

| Item | Content |
|------|---------|
| Task | Spatial bisection task |
| Sound | White noise burst (100 ms, including 10-ms raised-cosine ramps at onset and offset); a new noise sample for each sound |
| Silent interval between sounds (ISI) | 500 ms |
| Interval between the response and the next trial (ITI) | 2000 ms |
| Trial method | Fixed (default) or QUEST (adaptive) |
| Reference sounds | ch1 = 20 cm (near), ch8 = 104 cm (far); the order is selected at random on each trial |
| Probe | ch2 to ch7 (32, 44, 56, 68, 80, 92 cm), six distances |
| Response (Normal) | ← : closer to the 1st sound / → : closer to the 3rd sound |
| Response (Reversed) | ← : closer to the 3rd sound / → : closer to the 1st sound |
| Main trials (Fixed) | 6 probe distances × N trials (default N = 30, 180 trials in total) |
| Main trials (QUEST) | 60 (set in `config.json`) |
| Practice trials | 10 per block (set in `config.json`), no feedback; the block can be repeated |

---

## Use in the study

This section describes how the program was run for the article. The settings in `config.json` are those of the study.

- **Trial method:** Fixed, with 30 trials per probe distance (180 main trials per condition). The QUEST mode is implemented but was not used in the study.
- **Practice:** blocks of 10 trials, repeated until the participant was familiar with the task (usually three blocks; range: two to four).
- **Conditions:** `front`, `rear`, `above`, and `below`. The program does not depend on the condition name: the condition was set by the physical orientation of the array relative to the participant, and the name only labels the output.
- **Key mapping:** Normal or Reversed, assigned per participant (in each experiment, Normal for 13 participants and Reversed for 12).
- **Amplitude:** the same value (0.8) for all eight channels, so sound pressure level was not equalized across loudspeaker distances.
- **Software:** Python 3.10.11 and PsychoPy 2026.1.3 on Windows 11.
- **Audio interface:** RME Fireface UFX III.
- **Participants** were blindfolded during the task and did not see the program window.

The trial files written by the program (`trials.csv`) are the source of `data/spatial_bisection_trials.csv` in this repository, in which the trials of all sessions are combined and the participant identifiers are replaced by anonymous codes.
`summary.csv` and `psychometric_function.png`, which the program writes at the end of a session, were used only to monitor the sessions. The analyses in the article were run with `analysis.R` at the root of this repository.

---

## Files

| File | Content |
|------|---------|
| `main.py` | Entry point: dialogs, session folder, session, summary, and plot |
| `check_speakers.py` | Loudspeaker check tool (see `SPEAKER_CHECK.md`) |
| `config.json` | Settings |
| `requirements.txt` | Python packages |
| `gui/dialog.py` | Experimenter dialogs |
| `experiment/session.py` | Practice blocks, main trials, interruption, and resumption |
| `experiment/trial.py` | One trial: presentation of the three sounds and the response |
| `experiment/quest_handler.py` | QUEST mode |
| `audio/generator.py` | Generation of the noise bursts |
| `audio/player.py` | Playback on one channel; list of audio devices |
| `analysis/fitting.py`, `analysis/plot.py` | Fit and plot at the end of a session |

---

## Requirements

- Python 3.10 (3.10.11 in the study)
- Windows or macOS (Windows 11 in the study)
- An audio interface with at least eight output channels (RME Fireface UFX III in the study)

---

## Set-up

### 1. Create a Python virtual environment

**macOS / Linux**
```bash
cd experiment_program
python3.10 -m venv .venv
source .venv/bin/activate
```

**Windows**
```powershell
cd experiment_program
py -3.10 -m venv .venv
.venv\Scripts\activate
```

### 2. Install the packages

```bash
pip install -r requirements.txt
```

`requirements.txt` gives minimum versions only. To install the PsychoPy version used in the study, run the following command as well:

```bash
pip install psychopy==2026.1.3
```

> **Note**: `psychopy` has many dependencies, so the installation can take several minutes.

### 3. Check the audio device

```bash
python main.py --list-devices
```

Example of the output on Windows:
```
  0 Microsoft Sound Mapper - Input, MME (2 in, 0 out)
  ...
  10 ASIO MADIface USB, ASIO (30 in, 30 out)
```

Set `audio.device_name` in `config.json` to the name of the device. Part of the name is sufficient, and upper and lower case are not distinguished, but the text must identify a single output device. For example, `MADIface` matches `ASIO MADIface USB` in the list above. If `device_name` is `null`, the default output device of the system is used.

---

## Loudspeaker layout

The distances are measured from the center of the participant's head along the array.

```
center of the head
 |
 |<-- 20 cm -->|<- 12 cm ->|<- 12 cm ->|<- 12 cm ->|<- 12 cm ->|<- 12 cm ->|<- 12 cm ->|<- 12 cm ->|
 |             |           |           |           |           |           |           |           |
             [ch1]       [ch2]       [ch3]       [ch4]       [ch5]       [ch6]       [ch7]       [ch8]
             20 cm       32 cm       44 cm       56 cm       68 cm       80 cm       92 cm       104 cm
           (near ref)   (probe)     (probe)     (probe)     (probe)     (probe)     (probe)    (far ref)
```

The channel numbers are the output channels of the audio device: ch1 is its first output channel.

**Note**: Change the position of the array relative to the participant according to the condition (front / rear / above / below). In the front condition, the participant faces the array; in the rear condition, the participant sits with their back to it. In the above and below conditions of the study, the array was placed vertically behind the participant. The dimensions of the set-up are given in the article.

---

## Running the experiment

### Start

```bash
python main.py
```

### Experimenter dialog

The program starts with a dialog.

| Item | Content |
|------|---------|
| Participant ID | Example: `P01`. If it is empty, an error is shown and the program ends |
| Condition | Example: `front` / `rear` / `above` / `below` (free text) |
| Key mapping | `Normal` (LEFT = 1st sound) / `Reversed` (LEFT = 3rd sound) |
| Trial method | `Fixed` (equal repeats per position, **default**) / `QUEST` (adaptive) |
| Trials per position N | Number of trials per probe distance for Fixed (default: 30). If the entry is not an integer, 10 is used |
| Notes | Optional (saved in `summary.csv`) |

> **Detection of interrupted sessions**: The program asks whether to resume only if there is a checkpoint with the same participant ID **and** the same condition name. If the condition name differs (for example, `rear` is entered and only a checkpoint for `front` exists), a new session is started.

### Countdown before the trials

A **3-2-1 countdown** (1 s each) is shown before the first trial of each practice block and before the first main trial, after the experimenter has pressed Space. There is no countdown when an interrupted session is resumed in the main trials.

### Trial timing

Each trial has the following sequence.

```
[Reference A 100 ms] - ISI 500 ms - [Probe 100 ms] - ISI 500 ms - [Reference B 100 ms]
    |
  Wait for the response (left / right arrow key, no time limit)
    |
  ITI 2000 ms (wait before the next trial)
```

- References A and B are the near and far reference sounds in an order selected at random on each trial.
- Responses are not accepted while the sounds are presented. Keys pressed during the sounds or during the ITI are discarded; key input is enabled after the third sound.
- The next trial starts 2000 ms after the response.
- The ISI and the ITI are software waits: the ISI starts when the playback of a sound has ended, and the time needed to open the audio stream for the next sound is added to it.
- The ISI and the ITI can be changed with `stimulus.isi_ms` and `stimulus.iti_ms` in `config.json`.

### Sounds

Each sound is Gaussian white noise (standard deviation 1) multiplied by the envelope (raised-cosine ramps, included in the 100 ms) and by the amplitude of the channel. A new noise sample is generated for each sound. The program does not normalize or limit the samples. They are passed to the audio driver as 32-bit floating-point values at 44.1 kHz; the resolution of the digital-to-analog conversion depends on the audio interface.

### Practice trials

In a block of 10 practice trials, the probe distances 32, 44, 56, and 68 cm are presented twice and 80 and 92 cm once, in random order.

| Operation | Action |
|-----------|--------|
| **Space** (after a practice block) | Continue to the main trials (they start after the 3-s countdown) |
| **P** (after a practice block) | Practice again (any number of times) |
| **Esc** (during practice, while the program waits for a response) | Interrupt the block. "Practice interrupted." is shown, and Space leads to the screen at the end of the practice (not directly to the main trials) |

### Interruption and resumption

| Operation | Action |
|-----------|--------|
| **Esc** (during the main trials, while the program waits for a response) | Interrupt the session. The completed trials and the QUEST state (or, for Fixed, the order of the probes) are saved in `checkpoint.pkl` |
| **Restart with the same participant ID and condition name** | The interrupted session is detected, and the program asks whether to resume it |
| **OK** | Restore the state and resume from the interrupted trial |
| **Cancel** | Start a new session (the interrupted data are kept) |

- `trials.csv` is updated after every main trial. A checkpoint is written only when the session is interrupted with Esc.
- When a session is resumed, enter the same key mapping and the same trial method as before: they are read from the dialog, not from the checkpoint. N is not used, because the order of the remaining trials is taken from the checkpoint.
- If no main trial was completed before the interruption, the practice is run again.
- The total number of trials shown in the resume dialog is `experiment.n_trials` in `config.json` (60), also for the Fixed method.
- The checkpoint stores the path of the session folder, so the folder must not be moved before the session is resumed.

### Experimenter display

The PsychoPy window (1800 × 900 px) shows the following information for the experimenter. Participants do not look at it.

```
ID: P01   Condition: front

Trial: Trial  15 / 180
PSE estimate: --
Status: Response: left

LEFT = closer to 1st sound  |  RIGHT = closer to 3rd sound  |  Esc = abort
```

- `PSE estimate` is always `--` for the Fixed method. For QUEST, it shows the current estimate after the first main trial.
- `Status` is `Playing...` from the start of the trial until the response, and then `Response: left` or `Response: right`.
- With the Reversed key mapping, the last line is reversed as well.

### Response device

The program accepts the left and right arrow keys. In the study, participants responded with a three-key programmable keyboard, on which the left and the right key were used.
PsychoPy receives input from all connected keyboards, so no special setting is needed.
However, **the PsychoPy window must have the focus during the experiment**: key presses are not received while another application is active.

---

## Settings in `config.json`

```json
{
    "audio": {
        "device_name": "MADIface",
        "sample_rate": 44100,
        "n_channels": 8
    },
    "speakers": {
        "distances_cm": [20, 32, 44, 56, 68, 80, 92, 104],
        "amplitudes":   [0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8]
    },
    "stimulus": {
        "duration_ms": 100,
        "rise_fall_ms": 10,
        "isi_ms": 500,
        "iti_ms": 2000
    },
    "experiment": {
        "n_trials": 60,
        "n_practice": 10
    },
    "quest": {
        "start_val_cm": 62.0,
        "start_val_sd_cm": 20.0,
        "p_threshold": 0.5,
        "beta": 3.5,
        "delta": 0.01,
        "gamma": 0.0
    }
}
```

| Item | Content |
|------|---------|
| `audio.device_name` | Name of the output device, or part of it (upper and lower case are not distinguished) |
| `audio.sample_rate` | Sampling rate (Hz) |
| `audio.n_channels` | Number of output channels |
| `speakers.distances_cm` | Distance of the loudspeaker on each channel (cm). The first value is the near reference, the last value is the far reference, and the values between them are the probe distances |
| `speakers.amplitudes` | Amplitude factor of each channel (linear) |
| `stimulus.duration_ms` | Sound duration, including the ramps (ms) |
| `stimulus.rise_fall_ms` | Duration of the onset ramp and of the offset ramp (ms) |
| `stimulus.isi_ms` | Silent interval between the sounds of a trial (ms) |
| `stimulus.iti_ms` | Wait after the response (ms) |
| `experiment.n_trials` | Number of main trials in the QUEST mode. For Fixed, the number of trials is set in the dialog |
| `experiment.n_practice` | Number of trials in a practice block |
| `quest.start_val_cm` | Prior estimate of the PSE (cm), here the physical midpoint |
| `quest.start_val_sd_cm` | Standard deviation of the prior distribution (cm) |
| `quest.p_threshold` | Response probability tracked by QUEST (0.5 for the PSE) |
| `quest.beta` | Slope of the Weibull function (in log10 space) |
| `quest.delta` | Lapse rate |
| `quest.gamma` | Guess rate (0 for the bisection task) |

### Amplitudes

The loudspeakers are physically placed at different distances, so the amplitude is the same for all channels (0.8). Differences in level between the distances arise from the propagation of the sound. To change the level of single loudspeakers, change the individual values of `amplitudes`.

---

## Trial methods

### Fixed (default)

Each of the six probe distances (32, 44, 56, 68, 80, and 92 cm) is presented N times. All trials (6 × N) are shuffled together and presented in random order.

- N is entered in the dialog for each session (default: 30, 180 trials in total).
- The PSE is not estimated during the session.
- All probe distances have the same number of trials for the fit of the psychometric function.
- The shuffled order is saved in the checkpoint, so that an interrupted session continues with the same order.

### QUEST

QUEST (Watson & Pelli, 1983) is a Bayesian adaptive method. It keeps a probability distribution of the PSE, updates it with the response on each trial, and places the next probe near the current estimate. The program uses `QuestHandler` of PsychoPy with `method="mean"`: the next value is the mean of the posterior distribution, and the probe is presented from the probe loudspeaker nearest to this value (in cm).

The slope of the Weibull function (`beta` = 3.5) is defined for a logarithmic scale, so the distances are converted to log10(cm) before they are passed to `QuestHandler`:

```
startVal        = log10(62.0) ≈ 1.792
startValSd      = start_val_sd_cm / (start_val_cm × ln 10) ≈ 0.140   (delta method)
minVal / maxVal = log10(32) / log10(92)
```

| Parameter | Value | Reason |
|-----------|-------|--------|
| `p_threshold` | 0.5 | The PSE is the distance with a response probability of 50% |
| `method` | `"mean"` | The mean of the posterior distribution is used as the estimate |

**Known limitation**: Each interruption with Esc uses up one of the trials counted by `QuestHandler`. A resumed QUEST session therefore ends with a `StopIteration` error before the last trial. The trials completed until then are in `trials.csv`. The Fixed method is not affected.

---

## Output files

A folder is created for each session:

```
data/
└── {participant_id}_{condition}_{YYYYMMDD_HHMMSS}/
    ├── trials.csv                    # data of each trial
    ├── summary.csv                   # PSE, threshold, and other summary values
    ├── psychometric_function.png     # plot of the psychometric function
    └── checkpoint.pkl                # only after an interruption (deleted when the session is completed)
```

`summary.csv` and `psychometric_function.png` are also written when a session is interrupted; they are overwritten when it is completed.

### Columns of `trials.csv`

| Column | Type | Content |
|--------|------|---------|
| `trial_num` | int | Trial number (starts at 1 in each practice block and in the main trials) |
| `is_practice` | bool | `True` for practice trials |
| `probe_cm` | float | Probe distance (cm) |
| `ref_order` | str | Order of the reference sounds (`near_first` / `far_first`) |
| `ref_near_cm` | float | Distance of the near reference sound (cm) |
| `ref_far_cm` | float | Distance of the far reference sound (cm) |
| `key_pressed` | str | Key pressed (`left` / `right`) |
| `response_far` | int | 1 if the probe was judged closer to the far reference sound, 0 if it was judged closer to the near reference sound |

The participant ID and the condition are not in `trials.csv`; they are in the folder name and in `summary.csv`. The key mapping is already taken into account in `response_far`. It is not saved separately, but it follows from `ref_order`, `key_pressed`, and `response_far`.

### Columns of `summary.csv`

| Column | Content |
|--------|---------|
| `participant_id`, `condition`, `notes` | Entries of the dialog |
| `date` | Date of the session (date of the resumption if the session was resumed) |
| `n_trials_completed` | Number of completed main trials |
| `pse_cm` | PSE (cm): mean of the cumulative Gaussian function |
| `threshold_sigma_cm` | Threshold σ (cm): standard deviation of the cumulative Gaussian function |
| `bias_cm` | Bias (cm): PSE minus the physical midpoint (negative values: the PSE is closer to the participant than the midpoint) |
| `physical_center_cm` | Physical midpoint (cm): (near reference + far reference) / 2 |
| `r_squared` | Coefficient of determination *R*² between the observed and the fitted proportions |

These values come from an unweighted least-squares fit to the proportions of "far" responses in the main trials (`scipy.optimize.curve_fit`, PSE limited to 20–104 cm and σ to 1–80 cm). The article uses a different fit (a binomial generalized linear model with a probit link, see `analysis.R`), so the values are not identical. The fit is skipped if fewer than four main trials were completed.

### Plot of the psychometric function

- **Black points**: observed proportion of responses "closer to the far reference" at each probe distance (point size proportional to the number of trials)
- **Blue curve**: fitted cumulative Gaussian function
- **Red dashed line**: PSE (proportion of 0.5)
- **Gray dotted line (vertical)**: physical midpoint (62 cm)
- **Gray dotted line (horizontal)**: proportion of 0.5

A PSE to the left of the physical midpoint (a negative bias) is closer to the participant than the midpoint.

---

## Troubleshooting

### The device is not found, or there is no sound

1. Show the list of devices with `python main.py --list-devices`.
2. Set `device_name` in `config.json` to the name in the list. The error `No output device matching ...` means that no output device has this name; `Multiple output devices found for ...` means that the text matches more than one device, so a longer part of the name is needed.
3. Set the sampling rate of the audio interface to 44100 Hz (for RME devices, in TotalMix FX or in the driver settings).
4. On macOS, check that the audio interface is shown in System Settings > Sound > Output.
5. On Windows, the device is used through ASIO. If `ASIO` is shown after the device name in the list, the access is correct. If the device is not in the list, start TotalMix FX and try again. The Windows package of `sounddevice` includes ASIO support in version 0.5.1 and later when the environment variable `SD_ENABLE_ASIO` is set; `main.py` and `check_speakers.py` set this variable.

### PsychoPy cannot be imported

```bash
pip install --upgrade psychopy
```

If the installation of wxPython fails, install a version for which a prebuilt package for Python 3.10 is available, and then install PsychoPy again:

```bash
pip install --only-binary :all: wxPython
```

### `AttributeError: ObjCInstance b'NSConcreteNotification' has no attribute b'type'`

This error occurs on macOS 15 (Sequoia). pyglet 1.5.x fails when it processes an `NSConcreteNotification` object in the Cocoa event queue.

**Correction**: In the method `step()` in `.venv/lib/python3.10/site-packages/pyglet/app/cocoa.py`, replace the line that calls `event.type()` and the `if` line after it with the following lines:

```python
try:
    event_type = event.type()
except AttributeError:
    # macOS 15: NSConcreteNotification lacks .type(); skip safely.
    event_type = None
if event_type is not None and event_type != cocoapy.NSApplicationDefined:
```

> **Note**: The file is overwritten when pyglet is installed again or when the virtual environment is created again. The correction must then be repeated.

### Python version errors

The program has been run with Python 3.10 only. Create a virtual environment for this version with `python3.10 -m venv .venv` (Windows: `py -3.10 -m venv .venv`) and install the packages in it. Conflicts between the dependencies can occur with Python 3.11 or later.

### `checkpoint.pkl` is damaged

Delete the file in the folder of the session, and then start the program again to run a new session:

```bash
rm data/{participant_id}_{condition}_{YYYYMMDD_HHMMSS}/checkpoint.pkl
```

---

## References

Aggius-Vella, E., Gori, M., Campus, C., Moore, B. C. J., Pardhan, S., Kolarik, A. J., & Van der Stoep, N. (2022).
Auditory distance perception in front and rear space.
*Hearing Research*, 417, 108468.
https://doi.org/10.1016/j.heares.2022.108468

Watson, A. B., & Pelli, D. G. (1983).
QUEST: A Bayesian adaptive psychometric method.
*Perception & Psychophysics*, 33, 113–120.
