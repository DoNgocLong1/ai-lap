import csv
import os
from pathlib import Path

import anthropic
from anthropic.types import ToolParam
from dotenv import load_dotenv
from pydantic import ValidationError

from app.ch3_prompt_engineering_and_structured_output.ticket_prompt import (
    V1_ZERO_SHOT_PROMPT,
    V2_DEFINITIONS_PROMP,
    V3_FEW_SHOST,
)
from app.schemas import TicketLabel

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]

TOOL: ToolParam = {
    "name": "label_ticket",
    "description": "Gán nhãn cho ticket",
    "input_schema": TicketLabel.model_json_schema(),
}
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


def classify(system: str, title: str, desc: str) -> TicketLabel | None:
    msg = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system=system,
        tools=[TOOL],
        tool_choice={"type": "tool", "name": "label_ticket"},
        messages=[{"role": "user", "content": f"<ticket>\n{title}\n{desc}\n</ticket>"}],
    )
    block = next(b for b in msg.content if b.type == "tool_use")
    try:
        return TicketLabel.model_validate(block.input)
    except ValidationError:
        return None


print(f"{'prompt':<18}{'đúng':>6}{'lỗi schema':>12}{'độ chính xác':>15}")
rows = _load_labeled_tickets()
for key, system in PROMPTS.items():
    correct = invalid = 0
    for r in rows:
        label = classify(system, r["title"], r["description"])
        if label is None:
            invalid += 1
        elif label.category == r["category"]:
            correct += 1
        else:
            print(
                "SAI:",
                r["title"],
                "| đúng là",
                r["category"],
                "| modelnói",
                label.category,
            )
    print(f"{key:<18}{correct:>6}{invalid:>12}{correct / len(rows):>14.0%}")
