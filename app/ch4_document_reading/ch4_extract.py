import asyncio
from pathlib import Path

from anthropic.types import ToolParam

from app.ch4_document_reading.schemas import SrsExtract
from app.llm import call_llm

# chạy file bằng lệnh: uv run python -m app.ch4_document_reading.ch4_extract
BASE = Path(__file__).parent

TOOL: ToolParam = {
    "name": "save_feature",
    "description": "Lưu danh sách chức năngtrích từ tài liệu",
    "input_schema": SrsExtract.model_json_schema(),
}

SYSTEM = (
    "Trích danh sách chức năng phần mềm được mô tả trong tài liệu. "
    "Chỉ lấy thứ có trong tài liệu, không suy đoán. evidence phải chép nguyên văn từ tài liệu."
)

out = BASE / "out"


async def main():
    for md_file in Path(out).glob("*.docling.md"):
        md = md_file.read_text(encoding="utf-8")
        msg = await call_llm(
            system_prompt=SYSTEM,
            messages=[{"role": "user", "content": f"<document>\n{md}\n</document>"}],
            max_tokens=4000,
            tools=[TOOL],
            tool_choice={"type": "tool", "name": "save_feature"},
        )
        data = SrsExtract.model_validate(
            next(b for b in msg.content if b.type == "tool_use").input
        )
        name = md_file.name.removesuffix(".docling.md")
        (Path(out) / f"{name}.extract.json").write_text(
            data.model_dump_json(indent=2), encoding="utf-8"
        )
        print(f"{name}: {len(data.features)} chức năng")
        for f in data.features:
            if " ".join(f.evidence.split()) not in " ".join(md.split()):
                print("CẦN XEM LẠI (trích dẫn không có trong tài liệu):", f.name)


asyncio.run(main())
