import numpy as np

from pathlib import Path


# Частота дискретизации
FS = 250

# Длительность сигнала (секунды)
DURATION = 10

# Временная ось
t = np.arange(0, DURATION, 1 / FS)

# Медленный дрейф изолинии
baseline = 0.15 * np.sin(2 * np.pi * 0.3 * t)

# Небольшой шум
rng = np.random.default_rng(42)

noise = 0.03 * rng.normal(size=len(t))

# Создаём сигнал
signal = baseline + noise

# Добавляем искусственные R-пики
for peak_time in np.arange(0.5, DURATION, 0.8):

    r_peak = np.exp(
        -0.5 * ((t - peak_time) / 0.025) ** 2
    )

    signal += r_peak

# Путь к файлу
output_file = Path(__file__).parent / "raw_signal.txt"

# Сохраняем сигнал
np.savetxt(
    output_file,
    signal,
    fmt="%.6f"
)

print("Тестовый сигнал создан!")

print("Файл:", output_file)

print("Количество отсчётов:", len(signal))
