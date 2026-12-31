from ai_service import FakeAIService
from database import Database
from logic import RepairService


def make_service(tmp_path, ai=None) -> RepairService:
    db = Database(str(tmp_path / "test.db"))
    return RepairService(db=db, ai_service=ai or FakeAIService())


def test_create_validation_and_success(tmp_path):
    svc = make_service(tmp_path, FakeAIService("水電|中|A棟"))
    assert svc.create_ticket("   ") == "請輸入報修內容。"
    assert svc.create_ticket("a" * 301) == "描述太長，請在 300 字以內。"
    assert svc.create_ticket("A棟燈不亮") == "已建立報修單 1 號：A棟水電（緊急程度：中）。"


def test_query_sorting_and_empty(tmp_path):
    svc = make_service(tmp_path, FakeAIService())
    msg, rows = svc.query_tickets("全部")
    assert msg == "目前沒有符合的報修單。"
    assert rows == []

    svc.db.insert_ticket("低單", "其他", "低", "B棟", "待處理")
    svc.db.insert_ticket("高單2", "水電", "高", "A棟", "待處理")
    svc.db.insert_ticket("高單1", "水電", "高", "C棟", "待處理")
    svc.db.insert_ticket("中單", "網路", "中", "A棟", "待處理")

    _, rows = svc.query_tickets("全部")
    assert [r[0] for r in rows] == [3, 2, 4, 1]


def test_update_status_rules(tmp_path):
    svc = make_service(tmp_path, FakeAIService("網路|低|B棟"))
    assert svc.update_ticket_status(99, "處理中") == "找不到 99 號報修單。"

    svc.create_ticket("B棟網路斷線")
    assert svc.update_ticket_status(1, "錯誤狀態") == "請選擇正確的狀態。"
    assert svc.update_ticket_status(1, "已完成") == "1 號狀態已改為 已完成。"
    assert svc.update_ticket_status(1, "處理中") == "1 號已完成，不能再修改。"
