from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from signal_processor import process_biosignal
from config import DEFAULT_FS

import uvicorn


app = FastAPI(
    title="ECG Signal Processing Server",
    description="REST API для обработки ЭКГ, вариант 10",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "ECG Processing Server is running",
        "variant": 10
    }


@app.post("/analyze", summary="Обработка сигнала ЭКГ")
async def analyze_signal(
    file: UploadFile = File(...),
    fs: float = Query(
        DEFAULT_FS,
        gt=0,
        description="Частота дискретизации в Гц"
    )
):

    filename = file.filename or ""

    if not filename.lower().endswith((".txt", ".csv")):
        raise HTTPException(
            status_code=400,
            detail="Разрешены только файлы .txt и .csv"
        )

    try:
        contents = await file.read()

        text = contents.decode("utf-8")

        lines = text.strip().splitlines()

        raw_signal = [
            float(line.strip())
            for line in lines
            if line.strip()
        ]

        if not raw_signal:
            raise ValueError("Файл пуст")

        result = process_biosignal(
            raw_signal,
            fs=fs
        )

        return {
            "status": "success",
            "variant": 10,
            "fs": fs,
            **result
        }

    except (ValueError, UnicodeDecodeError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )