# ECG Signal Processor

## Вариант №10

REST API сервер для обработки электрокардиографических сигналов.

Проект разработан на Python с использованием FastAPI.

## Возможности

Программа выполняет:

1. Загрузку сигнала ЭКГ из текстового файла.
2. Оценку изолинии медианным фильтром с окном 200 мс.
3. Удаление дрейфа изолинии.
4. Фильтрацию ФНЧ Баттерворта с частотой среза 40 Гц.
5. Обнаружение R-пиков.
6. Оценку отношения сигнал/шум (SNR).
7. Определение качества сигнала.
8. Расчёт средней ЧСС по качественным участкам.

## Используемые технологии

- Python
- FastAPI
- Uvicorn
- NumPy
- SciPy
- Requests
- Matplotlib
- Git

## Структура проекта

biosignal-processor-ivanov/
- app.py
- signal_processor.py
- config.py
- requirements.txt
- .gitignore
- README.md
- test_data/
  - raw_signal.txt
  - test_client.py
  - generate_signal.py

## Установка

### 1. Клонирование репозитория

```bash
git clone https://github.com/Zheleznyimis/biosignal-processor-Kuzub.git
```

### 2. Переход в папку проекта

```bash
cd biosignal-processor-Kuzub
```

### 3. Переключение на ветку dev

```bash
git switch dev
```

### 4. Создание виртуального окружения

```bash
python -m venv venv
```

### 5. Активация окружения

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 6. Установка зависимостей

```bash
python -m pip install -r requirements.txt
```

## Запуск сервера

```bash
python app.py
```

Сервер запускается по адресу:

http://127.0.0.1:8000

Документация Swagger:

http://127.0.0.1:8000/docs

## API

### GET /

Проверка состояния сервера.

Пример ответа:

```json
{
  "status": "success",
  "message": "ECG Processing Server is running",
  "variant": 10
}
```

### POST /analyze

Обработка загруженного сигнала ЭКГ.

Параметры:

- file: TXT или CSV с одним числом на строку.
- fs: частота дискретизации в Гц.

Пример запроса:

```bash
curl -X POST "http://127.0.0.1:8000/analyze?fs=250" -F "file=@test_data/raw_signal.txt"
```

Пример структуры ответа:

```json
{
  "status": "success",
  "variant": 10,
  "fs": 250,
  "raw_signal": [],
  "filtered_signal": [],
  "detected_events": [],
  "calculated_features": {
    "mean_amplitude": 0.0,
    "std_amplitude": 0.0,
    "number_of_peaks": 0,
    "snr_db": null,
    "signal_quality": [],
    "high_quality_peaks": [],
    "heart_rate_bpm": null
  }
}
```

Пример показывает структуру. Фактические значения
рассчитываются по загруженному сигналу.

## Тестирование

### Генерация тестового сигнала

```bash
python test_data/generate_signal.py
```

### Запуск сервера

```bash
python app.py
```

### Запуск тестового клиента

В другом терминале:

```bash
python test_data/test_client.py
```

Программа строит два графика:

1. Исходная ЭКГ.
2. Отфильтрованная ЭКГ с обнаруженными R-пиками.

Красные точки обозначают пики высокого качества.

Оранжевые точки обозначают пики низкого качества.

## Особенности алгоритма

Для оценки SNR используется приближённый метод
сравнения энергии сигнала в области R-пиков
и энергии между сокращениями.

Порог качества задаётся в config.py.

Алгоритм предназначен для учебных целей
и не является медицинским диагностическим инструментом.

## Git

Разработка выполняется в ветке dev.

История проекта включает:

1. Настройку окружения.
2. Реализацию математических алгоритмов.
3. Интеграцию сервера и документирование.
