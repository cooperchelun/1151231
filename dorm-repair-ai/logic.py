from typing import Any
from ai_service import AIService
from config import (
    DEFAULT_STATUS,
    MAX_DESCRIPTION_LENGTH,
    STATUSES,
    URGENCY_ORDER,
)
from database import Database


class RepairService:
    def __init__(self, db: Database, ai_service: AIService) -> None:
        self.db = db
        self.ai_service = ai_service

    def create_ticket(self, description: str) -> str:
        text = (description or "").strip()
        if not text:
            return "請輸入報修內容。"
        if len(text) > MAX_DESCRIPTION_LENGTH:
            return "描述太長，請在 300 字以內。"

        try:
            category, urgency, building = self.ai_service.classify(text)
        except Exception:
            return "AI 暫時無法回應，請稍後再試。"

        if category == "未知":
            return "請說明是什麼問題（例如：水電、網路、家具）。"
        if building == "未知":
            return "請說明在哪一棟（例如：A棟、B棟）。"

        ticket_id = self.db.insert_ticket(
            description=text,
            category=category,
            urgency=urgency,
            building=building,
            status=DEFAULT_STATUS,
        )
        return f"已建立報修單 {ticket_id} 號：{building}{category}（緊急程度：{urgency}）。"

    def query_tickets(self, category: str = "全部") -> tuple[str, list[list[Any]]]:
        rows = self.db.list_tickets(category=category)
        if not rows:
            return "目前沒有符合的報修單。", []

        sorted_rows = sorted(
            rows,
            key=lambda r: (URGENCY_ORDER.get(r["urgency"], 99), r["id"]),
        )
        table = [
            [
                r["id"],
                r["description"],
                r["category"],
                r["urgency"],
                r["building"],
                r["status"],
            ]
            for r in sorted_rows
        ]
        return f"共 {len(table)} 筆報修單。", table

    def update_ticket_status(self, ticket_id: int | float | str | None, new_status: str) -> str:
        try:
            tid = int(ticket_id)
        except (TypeError, ValueError):
            return "找不到 0 號報修單。"

        ticket = self.db.get_ticket(tid)
        if ticket is None:
            return f"找不到 {tid} 號報修單。"

        if new_status not in STATUSES:
            return "請選擇正確的狀態。"

        if ticket["status"] == "已完成":
            return f"{tid} 號已完成，不能再修改。"

        self.db.update_status(tid, new_status)
        return f"{tid} 號狀態已改為 {new_status}。"
