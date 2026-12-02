import csv
import json
import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from pydantic import ValidationError

from app.schemas import TicketLabel

load_dotenv()
client = anthropic.Anthropic()

TICKETS_CSV = Path(__file__).parents[2] / "data" / "tickets.csv"


def _load_labeled_tickets() -> list[dict]:
    # utf-8-sig: đọc được cả file CSV do Excel lưu (có ký tự BOM ở đầu)
    with TICKETS_CSV.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


rows = _load_labeled_tickets()
ASK_JSON = "Phân loại ticket. Trả về JSON có 3 trường category, severity, module."
broken = 0
for r in rows:
    msg = client.messages.create(
        model=os.environ["MODEL"],
        max_tokens=300,
        system=ASK_JSON,
        messages=[
            {
                "role": "user",
                "content": f"<ticket>{r['title']}\n{r['description']}</ticket>",
            }
        ],
    )
    # Lấy block text đầu tiên; không có text thì json.loads("") báo lỗi -> tính là hỏng
    text = next((b.text for b in msg.content if b.type == "text"), "")
    text = (
        text.strip()
        .removeprefix("```json")
        .removeprefix("```")
        .removesuffix("```")
        .strip()
    )
    print("text: " + text)
    try:
        TicketLabel.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError):
        broken += 1

print(f"Xin JSON bằng lời: {broken}/{len(rows)} lần không đọc được hoặc sai schema")
