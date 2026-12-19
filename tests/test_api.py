from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.api import BASE_DIR, MAX_BYTES, create_app


def fake_classify(image):
    # Проверяем подготовку фото без загрузки ResNet-18.
    assert image.mode == "RGB"
    assert image.size == (32, 24)
    return [{"label": "Кошка", "confidence": 95.0}]


app = create_app(fake_classify)
client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "Загрузите фотографию" in response.text


@pytest.mark.parametrize("format_name", ["JPEG", "PNG", "WEBP"])
def test_prediction(format_name):
    image = Image.new("L", (32, 24))
    buffer = BytesIO()
    image.save(buffer, format=format_name)
    files = {"file": buffer.getvalue()}

    response = client.post("/api/predict", files=files)

    assert response.status_code == 200
    assert response.json() == {
        "results": [{"label": "Кошка", "confidence": 95.0}]
    }


def test_invalid_image():
    response = client.post("/api/predict", files={"file": b"broken"})
    assert response.status_code == 400


def test_missing_file():
    response = client.post("/api/predict")
    assert response.status_code == 422


def test_file_limit():
    large_file = bytes(MAX_BYTES + 1)
    response = client.post("/api/predict", files={"file": large_file})
    assert response.status_code == 413


def test_labels():
    labels_file = BASE_DIR / "labels_ru.txt"
    labels = labels_file.read_text(encoding="utf-8").splitlines()
    assert len(labels) == 1000
    assert all(labels)
    assert labels[284] == "Сиамская кошка"
