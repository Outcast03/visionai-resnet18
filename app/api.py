from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).parent
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 20_000_000


def read_image(file: UploadFile):
    if file.size is not None and file.size > MAX_BYTES:
        raise HTTPException(413, "Выберите файл размером до 10 МБ.")

    try:
        with Image.open(file.file, formats=["JPEG", "PNG", "WEBP"]) as image:
            pixels = image.width * image.height
            if pixels > MAX_PIXELS:
                raise HTTPException(413, "Разрешение фото превышает 20 Мп.")

            # Учитываем ориентацию снимка с камеры телефона.
            ImageOps.exif_transpose(image, in_place=True)
            return image.convert("RGB")
    except Image.DecompressionBombError:
        raise HTTPException(413, "Слишком большое изображение.") from None
    except (OSError, ValueError, SyntaxError):
        raise HTTPException(400, "Выберите исправный JPEG, PNG или WebP.") from None


def create_app(classify):
    app = FastAPI(title="VisionAI")
    static_files = StaticFiles(directory=BASE_DIR / "static")
    app.mount("/static", static_files)
    inference_lock = Lock()

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(BASE_DIR / "templates" / "index.html")

    @app.post("/api/predict")
    def predict(file: UploadFile):
        # Обрабатываем по одному фото, чтобы ограничить расход памяти.
        with inference_lock, read_image(file) as image:
            results = classify(image)

        return {"results": results}

    return app
