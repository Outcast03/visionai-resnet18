from pathlib import Path

import torch
from transformers import AutoImageProcessor, ResNetForImageClassification

MODEL_NAME = "microsoft/resnet-18"
REVISION = "65a5785d9156231087c481e0c7dd33a5ff6f7e3e"

# Загружаем модель один раз при запуске сервера.
processor = AutoImageProcessor.from_pretrained(
    MODEL_NAME,
    revision=REVISION,
    use_fast=False,
)
model = ResNetForImageClassification.from_pretrained(
    MODEL_NAME,
    revision=REVISION,
    use_safetensors=True,
)
model.eval()

# Индекс строки соответствует номеру класса в ResNet-18.
labels_file = Path(__file__).with_name("labels_ru.txt")
labels = labels_file.read_text(encoding="utf-8").splitlines()

if len(labels) != model.config.num_labels:
    raise ValueError("Число названий не совпадает с числом классов")


def classify_image(image):
    inputs = processor(images=image, return_tensors="pt")

    with torch.inference_mode():
        outputs = model(**inputs)

    # Сначала вычисляем вероятности всех классов, затем выбираем пять.
    probabilities = torch.softmax(outputs.logits[0], dim=0)
    scores, indices = torch.topk(probabilities, k=5)

    results = []
    for score, index in zip(scores, indices):
        label = labels[index.item()]
        confidence = score.item() * 100

        result = {
            "label": label,
            "confidence": round(confidence, 2),
        }
        results.append(result)

    return results
