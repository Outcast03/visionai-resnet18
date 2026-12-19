from app.api import create_app
from app.model import classify_image

app = create_app(classify_image)
