CATEGORIES = ["水電", "網路", "家具", "其他"]
URGENCIES = ["高", "中", "低"]
BUILDINGS = ["A棟", "B棟", "C棟"]
STATUSES = ["待處理", "處理中", "已完成"]

DEFAULT_STATUS = "待處理"
MAX_DESCRIPTION_LENGTH = 300

GROQ_MODEL = "openai/gpt-oss-20b"
DB_PATH = "dorm_repair.db"

URGENCY_ORDER = {
    "高": 0,
    "中": 1,
    "低": 2,
}
