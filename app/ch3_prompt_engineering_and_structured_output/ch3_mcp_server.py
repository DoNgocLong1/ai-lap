"""MCP server chấm điểm 3 prompt phân loại ticket của chương 3 (không cần API key).

Claude đóng vai model: lấy đề bài bằng get_verify_tasks, tự gán nhãn,
rồi gửi kết quả vào score_labels để so với đáp án trong data/tickets.csv.
luồng hoạt động xem trong /notes/04-luong_hoat_dong_ch3.md
"""

import csv
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import ValidationError

from app.ch3_prompt_engineering_and_structured_output.ticket_prompt import (
    V1_ZERO_SHOT_PROMPT,
    V2_DEFINITIONS_PROMP,
    V3_FEW_SHOST,
)
from app.schemas import TicketLabel

mcp = MCPServer("ch3-prompt-eval")
TICKETS_CSV = Path(__file__).parents[2] / "data" / "tickets.csv"
PROMPTS = {
    "v1_zero_shot": V1_ZERO_SHOT_PROMPT,
    "v2_definitions": V2_DEFINITIONS_PROMP,
    "v3_few_shot": V3_FEW_SHOST,
}


def _load_labeled_tickets() -> list[dict]:
    # utf-8-sig: đọc được cả file CSV do Excel lưu (có ký tự BOM ở đầu)
    with TICKETS_CSV.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


@mcp.tool()
def get_verify_tasks(prompt_name: str) -> dict:
    """Bước 1 chấm điểm prompt phân loại KHÔNG cần API key (Claude đóng vai model).
    Mỗi lần chỉ lấy MỘT prompt (prompt_name là một trong v1_zero_shot, v2_definitions,
    v3_few_shot) để người gán nhãn không thấy định nghĩa của prompt khác.
    Nên giao mỗi prompt cho một subagent riêng: subagent coi "system_prompt" là
    system prompt duy nhất, gán nhãn từng ticket theo "schema", trả về JSON
    {ticket_id: {...}}; sau đó gom cả 3 kết quả gửi vào score_labels.
    Không đọc data/tickets.csv vì file đó chứa đáp án."""
    if prompt_name not in PROMPTS:
        raise ToolError(
            f"prompt_name không hợp lệ: {prompt_name}. Hợp lệ: {list(PROMPTS)}"
        )
    return {
        "prompt_name": prompt_name,
        "system_prompt": PROMPTS[prompt_name],
        "schema": TicketLabel.model_json_schema(),
        "tickets": [
            {
                "id": r["id"],
                "content": f"<ticket>\n{r['title']}\n{r['description']}\n</ticket>",
            }
            for r in _load_labeled_tickets()
        ],
    }


@mcp.tool()
def score_labels(labels: dict[str, dict[str, dict]]) -> dict:
    """Bước 2: labels = {tên_prompt: {ticket_id: {"category", "severity", "module"}}}.
    Chỉ chấm trường category, so với cột category trong data/tickets.csv.
    Ticket thiếu nhãn hoặc sai schema TicketLabel tính là sai.
    Trả về độ chính xác của từng prompt và danh sách ticket sai."""
    unknown = [name for name in labels if name not in PROMPTS]
    if unknown:
        raise ToolError(f"Tên prompt không hợp lệ: {unknown}. Hợp lệ: {list(PROMPTS)}")

    tickets = _load_labeled_tickets()
    report: dict = {"total_tickets": len(tickets)}

    for prompt_name, labels_by_id in labels.items():
        correct = 0
        wrong = []
        for ticket in tickets:
            expected = ticket["category"]
            try:
                label = TicketLabel.model_validate(labels_by_id.get(ticket["id"]))
                got = label.category
            except ValidationError:
                got = "(thiếu nhãn hoặc sai schema)"

            if got == expected:
                correct += 1
            else:
                wrong.append({"id": ticket["id"], "expected": expected, "got": got})

        report[prompt_name] = {
            "accuracy": f"{correct}/{len(tickets)} ({correct / len(tickets):.0%})",
            "wrong": wrong,
        }
    return report


if __name__ == "__main__":
    mcp.run()  # mặc định dùng stdio
