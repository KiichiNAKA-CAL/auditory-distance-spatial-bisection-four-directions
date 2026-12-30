import numpy as np


def generate_noise_burst(
    duration_ms: float,
    rise_fall_ms: float,
    sample_rate: int,
    amplitude: float,
) -> np.ndarray:
    """
    Generate a broadband white noise burst with a raised cosine rise/fall envelope.

    amplitude: linear scale factor (0.0–1.0), set per speaker distance.
    """
    n_total = int(sample_rate * duration_ms / 1000)
    n_ramp = int(sample_rate * rise_fall_ms / 1000)

    noise = np.random.randn(n_total).astype(np.float32)

    envelope = np.ones(n_total, dtype=np.float32)
    ramp = (0.5 * (1.0 - np.cos(np.pi * np.arange(n_ramp) / n_ramp))).astype(np.float32)
    envelope[:n_ramp] = ramp
    envelope[-n_ramp:] = ramp[::-1]

    return noise * envelope * np.float32(amplitude)
