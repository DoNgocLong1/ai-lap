from pathlib import Path

import pymupdf  # thư viện PyMuPDF (bản cũ import bằng tên fitz)
from docling.document_converter import DocumentConverter

# chạy file bằng lệnh: uv run app/ch4_document_reading/ch4_parse.py

BASE = Path(__file__).parent

out = BASE / "out"
out.mkdir(exist_ok=True)
conv = DocumentConverter()

for file in sorted((BASE / "data/docs").iterdir()):
    if file.suffix.lower() == ".pdf":
        with pymupdf.open(file) as doc:
            text = "\n".join(str(page.get_text()) for page in doc)
            (out / f"{file.stem}.pymuppdf.md").write_text(text, encoding="utf-8")
            print(f"{file.name:<28} PyMuPDF: {len(text):>6} ký tự")
    md = conv.convert(str(file)).document.export_to_markdown()
    (out / f"{file.stem}.docling.md").write_text(md, encoding="utf-8")
    print(f"{file.name:<28} Docling: {len(md):>6} ký tự")
