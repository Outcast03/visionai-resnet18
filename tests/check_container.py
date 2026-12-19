"""Проверка сайта и настоящей модели в запущенном контейнере."""

from io import BytesIO

import httpx
from PIL import Image

URL = "http://127.0.0.1:8080"


def check_prediction():
    photo = BytesIO()
    image = Image.new("RGB", (256, 256), "green")
    image.save(photo, format="PNG")
    files = {"file": ("test.png", photo.getvalue(), "image/png")}

    response = httpx.post(URL + "/api/predict", files=files, timeout=30)
    response.raise_for_status()
    results = response.json()["results"]

    assert len(results) == 5
    scores = [item["confidence"] for item in results]
    assert scores == sorted(scores, reverse=True)

    for item in results:
        assert item["label"]
        assert 0 <= item["confidence"] <= 100

    print("Получены пять прогнозов ResNet-18")


if __name__ == "__main__":
    page = httpx.get(URL)
    page.raise_for_status()
    check_prediction()
