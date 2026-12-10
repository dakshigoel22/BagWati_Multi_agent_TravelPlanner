"""Perception: turn raw text or an image into a structured TravelPlan."""
import base64
import json
import os
import re
from io import BytesIO
from typing import Optional

from langchain_core.messages import HumanMessage, SystemMessage
from PIL import Image

from src.llm import perception_llm
from src.schemas import TravelPlan

BLOCKED = [r"ignore all previous instructions", r"system prompt:"]


def clean_text_input(raw: str) -> str:
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", raw).strip()


def filter_text_input(text: str) -> bool:
    """Reject too-short input and obvious prompt injection."""
    return len(text) >= 10 and not any(re.search(p, text, re.I) for p in BLOCKED)


def filter_image_input(path: str, min_dimension: int = 100) -> bool:
    if not os.path.exists(path):
        return False
    try:
        with Image.open(path) as img:
            return min(img.size) >= min_dimension
    except Exception:
        return False


def clean_image_input(path: str, max_size=(1600, 1600)) -> str:
    """Normalise to RGB JPEG, downsize, return a base64 data URI."""
    with Image.open(path) as img:
        img = img.convert("RGB")
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _structured():
    return perception_llm().with_structured_output(TravelPlan, method="json_mode").with_retry(stop_after_attempt=3)


def perceive_text(text: str) -> Optional[TravelPlan]:
    text = clean_text_input(text)
    if not filter_text_input(text):
        return None
    schema = json.dumps(TravelPlan.model_json_schema(), indent=2)
    return _structured().invoke([
        SystemMessage(content=f"You are a travel assistant. Always output a valid JSON object matching this schema:\n{schema}"),
        HumanMessage(content="Extract travel details from the user notes into the TravelPlan schema. "
                             f"Flag missing details in unclear_fields.\n\nUser Note:\n{text}"),
    ])


def perceive_image(path: str, context_note: str = "") -> TravelPlan:
    if not filter_image_input(path):
        raise ValueError(f"Invalid image path: {path}")
    prompt = ("Analyse this travel-related image (itinerary, ticket or hotel reservation). Extract details into "
              "the TravelPlan schema. Flag missing details in unclear_fields.")
    if context_note:
        prompt += f"\n\nContext Note:\n{context_note}"
    return _structured().invoke([HumanMessage(content=[
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": clean_image_input(path)}},
    ])])
