from dataclasses import dataclass

from anthropic.types import TextBlock

from app.llm import call_llm
from app.schemas import TicketOut

MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = """Bạn là hệ thống phân loại ticket phần mềm.
Đọc ticket và trả về DUY NHẤT một object JSON. Không viết văn bản khác. Không dùng markdown.
JSON có các trường:
- category: một trong "bug", "feature_request", "question"
- severity: một trong "low", "medium", "high", "critical"
- module: tên module bị ảnh hưởng; dùng "unknown" nếu ticket không nêu
- summary: tóm tắt ticket trong 1 câu tiếng Việt"""


@dataclass
class ClassifyRequest:
    model: str
    system: str
    max_tokens: int
    messages: list[dict[str, str]]


def parse_llm_output(text: str) -> TicketOut:
    text = text.strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return TicketOut.model_validate_json(text)


def build_request(content: str) -> ClassifyRequest:
    return ClassifyRequest(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": content}],
    )


async def classify_ticket(content: str) -> TicketOut:
    request: ClassifyRequest = build_request(content)
    msg = await call_llm(
        system_prompt=request.system,
        messages=[{"role": "user", "content": content}],
        max_tokens=request.max_tokens,
    )
    for block in msg.content:
        if isinstance(block, TextBlock):
            return parse_llm_output(block.text)
    raise ValueError(f"LLM không trả về text (stop_reason={msg.stop_reason})")
