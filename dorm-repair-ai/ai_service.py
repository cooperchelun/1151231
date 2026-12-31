import os
from typing import Protocol
from dotenv import load_dotenv
from groq import Groq
from config import BUILDINGS, CATEGORIES, GROQ_MODEL, URGENCIES

load_dotenv()

SYSTEM_PROMPT = """你是宿舍報修分類助手。請根據住戶描述判斷問題類別、緊急程度與棟別。
只回傳一行，三個欄位用直線符號 | 隔開：類別|緊急程度|棟別
可選類別：水電、網路、家具、其他
可選緊急程度：高、中、低
可選棟別：A棟、B棟、C棟
若無法判斷類別請填「未知」；若無法判斷棟別請填「未知」；若無法判斷緊急程度請填「中」。
不要加任何多餘說明或 Markdown。"""


class AIService(Protocol):
    def classify(self, description: str) -> tuple[str, str, str]:
        ...


class GroqAIService:
    def __init__(self, api_key: str | None = None, model: str = GROQ_MODEL) -> None:
        key = api_key or os.getenv("GROQ_API_KEY")
        if not key:
            raise RuntimeError("Missing GROQ_API_KEY")
        self.client = Groq(api_key=key)
        self.model = model

    def classify(self, description: str) -> tuple[str, str, str]:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": description},
            ],
        )
        raw_text = (response.choices[0].message.content or "").strip()
        return parse_ai_response(raw_text)


class FakeAIService:
    """測試與離線用的假 AI。"""

    def __init__(self, fixed_response: str | None = None, should_fail: bool = False) -> None:
        self.fixed_response = fixed_response
        self.should_fail = should_fail

    def classify(self, description: str) -> tuple[str, str, str]:
        if self.should_fail:
            raise RuntimeError("Simulated AI failure")
        if self.fixed_response is not None:
            return parse_ai_response(self.fixed_response)

        category = "其他"
        if any(k in description for k in ["水", "電", "漏水", "停電", "跳電", "燈"]):
            category = "水電"
        elif any(k in description for k in ["網", "wifi", "WiFi", "網路", "斷線"]):
            category = "網路"
        elif any(k in description for k in ["桌", "椅", "床", "櫃", "家具"]):
            category = "家具"

        urgency = "高" if any(k in description for k in ["漏水", "停電", "跳電"]) else "中"

        building = "未知"
        for b in BUILDINGS:
            if b in description:
                building = b
                break

        return category, urgency, building


def parse_ai_response(raw_text: str) -> tuple[str, str, str]:
    first_line = raw_text.strip().splitlines()[0] if raw_text.strip() else ""
    parts = [p.strip() for p in first_line.split("|")]
    if len(parts) != 3:
        raise ValueError(f"Invalid AI response format: {raw_text!r}")

    category, urgency, building = parts
    category = category if category in CATEGORIES else "未知"
    urgency = urgency if urgency in URGENCIES else "中"
    building = building if building in BUILDINGS else "未知"
    return category, urgency, building
