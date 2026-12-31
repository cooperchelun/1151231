import gradio as gr
from ai_service import FakeAIService, GroqAIService
from config import CATEGORIES, STATUSES
from database import Database
from logic import RepairService


def build_service() -> RepairService:
    db = Database()
    try:
        ai = GroqAIService()
    except RuntimeError:
        ai = FakeAIService()
    return RepairService(db=db, ai_service=ai)


service = build_service()


def handle_create(description: str) -> str:
    return service.create_ticket(description)


def handle_query(category: str):
    msg, rows = service.query_tickets(category)
    return msg, rows


def handle_update(ticket_id: int, status: str) -> str:
    return service.update_ticket_status(ticket_id, status)


with gr.Blocks(title="AI 宿舍報修系統") as demo:
    gr.Markdown("# AI 宿舍報修系統")

    with gr.Tab("新增報修"):
        desc_input = gr.Textbox(label="報修描述", placeholder="例如：A棟三樓走廊的燈不亮了", lines=3)
        submit_btn = gr.Button("送出報修")
        create_output = gr.Textbox(label="結果", interactive=False)
        submit_btn.click(handle_create, inputs=desc_input, outputs=create_output)

    with gr.Tab("查詢報修單"):
        category_filter = gr.Dropdown(choices=["全部"] + CATEGORIES, value="全部", label="問題類別")
        query_btn = gr.Button("查詢")
        query_status = gr.Textbox(label="查詢狀態", interactive=False)
        tickets_table = gr.Dataframe(
            headers=["單號", "描述", "類別", "緊急程度", "棟別", "狀態"],
            interactive=False,
        )
        query_btn.click(handle_query, inputs=category_filter, outputs=[query_status, tickets_table])

    with gr.Tab("更新狀態"):
        ticket_id_input = gr.Number(label="單號", precision=0)
        status_input = gr.Dropdown(choices=STATUSES, label="新狀態")
        update_btn = gr.Button("更新")
        update_output = gr.Textbox(label="更新結果", interactive=False)
        update_btn.click(handle_update, inputs=[ticket_id_input, status_input], outputs=update_output)


if __name__ == "__main__":
    demo.launch()
