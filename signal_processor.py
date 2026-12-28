import numpy as np

from scipy.signal import (
    medfilt,
    butter,
    sosfiltfilt,
    find_peaks
)

from config import (
    DEFAULT_FS,
    MEDIAN_WINDOW_MS,
    LOWPASS_CUTOFF,
    FILTER_ORDER,
    MIN_PEAK_DISTANCE,
    PEAK_PROMINENCE_FACTOR,
    SNR_THRESHOLD_DB
)


def filter_signal(raw_data: np.ndarray, fs: float, **kwargs) -> np.ndarray:
    """
    Фильтрация ЭКГ:
    1. Медианный фильтр 200 мс.
    2. Удаление изолинии.
    3. ФНЧ Баттерворта 40 Гц.
    """

    if fs <= 0:
        raise ValueError("Частота дискретизации должна быть положительной")

    if len(raw_data) < 30:
        raise ValueError("Сигнал слишком короткий")

    window_size = int(MEDIAN_WINDOW_MS * fs / 1000)

    if window_size % 2 == 0:
        window_size += 1

    window_size = max(window_size, 3)

    baseline = medfilt(raw_data, kernel_size=window_size)

    corrected_signal = raw_data - baseline

    cutoff = min(LOWPASS_CUTOFF, fs * 0.45)

    sos = butter(
        FILTER_ORDER,
        cutoff,
        btype="lowpass",
        fs=fs,
        output="sos"
    )

    filtered_signal = sosfiltfilt(sos, corrected_signal)

    return filtered_signal


def detect_events(filtered_data: np.ndarray, fs: float, **kwargs) -> list:
    """
    Обнаружение R-пиков.
    """

    distance = max(1, int(MIN_PEAK_DISTANCE * fs))

    prominence = (
        np.std(filtered_data) * PEAK_PROMINENCE_FACTOR
    )

    peaks, _ = find_peaks(
        filtered_data,
        distance=distance,
        prominence=prominence
    )

    return peaks.tolist()


def calculate_local_snr(
    filtered_data: np.ndarray,
    peak_index: int,
    fs: float
) -> float:
    """
    Приближённая оценка локального SNR
    вокруг отдельного R-пика.
    """

    # Анализируем участок длиной 1 секунда
    half_window = int(0.5 * fs)

    start = max(0, peak_index - half_window)

    end = min(len(filtered_data), peak_index + half_window)

    segment = filtered_data[start:end]

    if len(segment) < 10:
        return 0.0

    # Область сигнала вокруг R-пика
    peak_radius = max(1, int(0.08 * fs))

    local_peak = peak_index - start

    signal_mask = np.zeros(len(segment), dtype=bool)

    left = max(0, local_peak - peak_radius)

    right = min(len(segment), local_peak + peak_radius + 1)

    signal_mask[left:right] = True

    signal_part = segment[signal_mask]

    noise_part = segment[~signal_mask]

    if len(signal_part) == 0 or len(noise_part) == 0:
        return 0.0

    signal_power = np.mean(signal_part ** 2)

    noise_power = np.mean(noise_part ** 2)

    if noise_power <= 0:
        return 0.0

    snr = 10 * np.log10(signal_power / noise_power)

    return float(snr)


def extract_features(
    filtered_data: np.ndarray,
    event_indices: list,
    fs: float
) -> dict:
    """
    Расчёт локального SNR и ЧСС по качественным участкам.
    """

    snr_values = []

    quality_flags = []

    for peak in event_indices:

        snr = calculate_local_snr(
            filtered_data,
            peak,
            fs
        )

        snr_values.append(snr)

        quality = (
            "high"
            if snr >= SNR_THRESHOLD_DB
            else "low"
        )

        quality_flags.append(quality)

    high_quality_peaks = [
        peak
        for peak, quality in zip(event_indices, quality_flags)
        if quality == "high"
    ]

    heart_rate = None

    # Используем только соседние качественные сокращения
    valid_rr = []

    for i in range(len(event_indices) - 1):

        if (
            quality_flags[i] == "high"
            and quality_flags[i + 1] == "high"
        ):

            rr = (
                event_indices[i + 1] - event_indices[i]
            ) / fs

            if rr > 0:
                valid_rr.append(rr)

    if valid_rr:

        heart_rate = float(
            60 / np.mean(valid_rr)
        )

    features = {
        "mean_amplitude": float(np.mean(filtered_data)),
        "std_amplitude": float(np.std(filtered_data)),
        "number_of_peaks": len(event_indices),
        "snr_db": (
            float(np.mean(snr_values))
            if snr_values
            else None
        ),
        "signal_quality": quality_flags,
        "high_quality_peaks": high_quality_peaks,
        "heart_rate_bpm": heart_rate
    }

    return features


def process_biosignal(
    raw_signal_list: list,
    fs: float = DEFAULT_FS
) -> dict:
    """
    Полный цикл обработки ЭКГ.
    """

    raw_np = np.array(raw_signal_list, dtype=float)

    if raw_np.ndim != 1 or not np.all(np.isfinite(raw_np)):
        raise ValueError("Сигнал должен содержать конечные числа")

    filtered_np = filter_signal(raw_np, fs)

    events = detect_events(filtered_np, fs)

    features = extract_features(
        filtered_np,
        events,
        fs
    )

    return {
        "raw_signal": raw_np.tolist(),
        "filtered_signal": filtered_np.tolist(),
        "detected_events": events,
        "calculated_features": features
    }