import requests
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path


URL = "http://127.0.0.1:8000/analyze"
FS = 250

FILE_PATH = Path(__file__).parent / "raw_signal.txt"


def main():

    with open(FILE_PATH, "rb") as file:
        response = requests.post(
            URL,
            files={"file": file},
            params={"fs": FS},
            timeout=30
        )

    response.raise_for_status()

    result = response.json()

    raw_signal = np.array(result["raw_signal"])
    filtered_signal = np.array(result["filtered_signal"])

    events = np.array(
        result["detected_events"],
        dtype=int
    )

    features = result["calculated_features"]
    quality_flags = features["signal_quality"]

    time = np.arange(len(raw_signal)) / FS

    print("Статус:", result["status"])
    print("Вариант:", result["variant"])
    print("Количество R-пиков:", len(events))
    print("SNR (дБ):", features["snr_db"])
    print("ЧСС (BPM):", features["heart_rate_bpm"])

    plt.figure(figsize=(12, 8))

    # Исходный сигнал
    plt.subplot(2, 1, 1)

    plt.plot(
        time,
        raw_signal,
        color="blue",
        label="Исходный сигнал"
    )

    plt.title("Исходная ЭКГ")
    plt.xlabel("Время, с")
    plt.ylabel("Амплитуда")
    plt.legend()
    plt.grid(True)

    # Отфильтрованный сигнал
    plt.subplot(2, 1, 2)

    plt.plot(
        time,
        filtered_signal,
        color="green",
        label="Отфильтрованная ЭКГ"
    )

    # Отмечаем R-пики
    for peak, quality in zip(events, quality_flags):

        color = "red" if quality == "high" else "orange"

        plt.scatter(
            time[peak],
            filtered_signal[peak],
            color=color,
            s=40
        )

    plt.title("Отфильтрованная ЭКГ с R-пиками")
    plt.xlabel("Время, с")
    plt.ylabel("Амплитуда")

    plt.scatter([], [], color="red", label="Высокое качество")
    plt.scatter([], [], color="orange", label="Низкое качество")

    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    # Сохраняем графики в PNG
    output_path = Path(__file__).parent / "ecg_graphs.png"

    plt.savefig(output_path, dpi=150)

    print("Графики сохранены:", output_path)

    plt.show()


if __name__ == "__main__":
    main()