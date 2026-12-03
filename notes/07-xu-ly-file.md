# 07. Xử lý file: `Path`, `iterdir`, `glob`, PyMuPDF, Docling, `json`

Ghi chú khi đọc code chương 4 (`app/ch4_document_reading/`):

- `ch4_parse.py`: đọc tài liệu trong `data/docs/`, chuyển sang Markdown bằng PyMuPDF và Docling, ghi vào `out/`.
- `ch4_extract.py`: đọc các file `out/*.docling.md`, gửi cho LLM để trích danh sách chức năng, ghi ra `*.extract.json`.

## I. `pathlib.Path`

### 1. `Path` là gì

`Path` thuộc module chuẩn `pathlib`. Nó biểu diễn **đường dẫn file/thư mục dưới dạng object** thay vì chuỗi, nên bạn không phải ghép chuỗi bằng tay như `os.path.join`.

```python
from pathlib import Path
```

So với cách cũ dùng `os.path`:

```python
# os.path
os.path.join(os.path.dirname(__file__), "out", "a.md")
# pathlib
Path(__file__).parent / "out" / "a.md"
```

Code mới nên dùng `pathlib`, vì dễ đọc hơn và chạy được trên mọi hệ điều hành.

### 2. `BASE = Path(__file__).parent`

```python
BASE = Path(__file__).parent
out = BASE / "out"
```

- `__file__` là đường dẫn của chính file đang chạy, ví dụ `.../app/ch4_document_reading/ch4_extract.py`.
- `Path(__file__)` chuyển chuỗi đó thành object `Path`.
- `.parent` lấy thư mục chứa file, tức `.../app/ch4_document_reading/`.

Nhờ vậy, dù bạn chạy lệnh từ thư mục nào, `BASE` vẫn trỏ đúng vào thư mục của file code. Viết `Path("out")` thì khác: đường dẫn sẽ tính theo **thư mục đang đứng khi chạy lệnh**, nên dễ trỏ sai chỗ.

`out = BASE / "out"` đã là một `Path`, nên bọc thêm `Path(out)` là thừa, dù không gây lỗi.

### 3. Các thao tác hay dùng

```python
p = Path("data") / "docs" / "a.md"   # toán tử / dùng để nối đường dẫn

# Thông tin
p.name          # "a.md"
p.stem          # "a"            (tên bỏ đuôi cuối)
p.suffix        # ".md"
p.parent        # Path("data/docs")
p.resolve()     # đổi sang đường dẫn tuyệt đối

# Kiểm tra
p.exists()
p.is_file()
p.is_dir()

# Đọc / ghi
p.read_text(encoding="utf-8")          # đọc cả file thành chuỗi
p.write_text("abc", encoding="utf-8")  # ghi chuỗi ra file (ghi đè)
p.read_bytes(), p.write_bytes(b"...")

# Thư mục
p.parent.mkdir(parents=True, exist_ok=True)  # tạo thư mục; có rồi thì bỏ qua
```

Lưu ý với file có nhiều đuôi như `a.docling.md`:

```python
p = Path("a.docling.md")
p.stem                        # "a.docling"   (chỉ bỏ đuôi cuối)
p.suffix                      # ".md"
p.suffixes                    # [".docling", ".md"]
p.name.removesuffix(".docling.md")   # "a"   (cách dùng trong ch4_extract.py)
```

### 4. Kiểu của `Path`

Gọi `Path(...)` thì Python tự chọn lớp phù hợp với hệ điều hành:

- Linux/macOS: `PosixPath`
- Windows: `WindowsPath`

Cả hai đều là lớp con của `Path`, nên trong code cứ coi là `Path`.

```python
for md_file in out.glob("*.docling.md"):
    print(type(md_file))              # <class 'pathlib.PosixPath'>
    print(isinstance(md_file, Path))  # True
```

Editor (Pylance) tự suy ra kiểu, nên không cần ghi type hint. Rê chuột lên biến sẽ thấy kiểu của nó.

## II. Liệt kê file: `iterdir`, `glob`, `rglob`

### 1. Vì sao dùng được `Path` trong `for`

```python
for md_file in Path(out).glob("*.docling.md"):
```

Bản thân `Path` **không** lặp được trong `for`. Thứ được lặp là **kết quả của `.glob(...)`**, một **generator** sinh ra từng object `Path`.

`for x in ...` chạy được với mọi thứ **iterable**: list, tuple, string, dict, file, generator...

```python
g = out.glob("*.docling.md")
print(g)          # <generator object Path.glob at 0x...>
print(list(g))    # [PosixPath('.../a.docling.md'), ...]

for x in Path("out"):   # TypeError: 'PosixPath' object is not iterable
    ...
```

Vì mỗi phần tử là `Path`, bên trong vòng lặp gọi được `md_file.read_text()`, `md_file.name`...

Lưu ý: generator chỉ dùng được **một lần**. Lặp lại lần hai sẽ không ra gì. Cần dùng nhiều lần thì chuyển sang `list(...)`.

### 2. `iterdir()`

```python
for file in sorted((BASE / "data/docs").iterdir()):
```

Đọc từ trong ra ngoài:

1. `BASE / "data/docs"`: `Path` trỏ tới `.../ch4_document_reading/data/docs`.
2. `.iterdir()`: liệt kê mọi thứ **nằm ngay trong** thư mục, trả về generator gồm các `Path`.
   - Kết quả có cả file lẫn thư mục con, và cả file ẩn như `.DS_Store`.
   - Không đi vào thư mục con.
   - Thứ tự trả về **không cố định**, tùy hệ điều hành.
3. `sorted(...)`: gom thành list và sắp theo chữ cái, để mỗi lần chạy các file được xử lý theo cùng một thứ tự.
4. `for file in ...`: mỗi `file` là một `Path`.

```
data/docs/
├── b_spec.docx
├── a_srs.pdf
└── c_note.pdf
```

```python
list(docs.iterdir())     # thứ tự có thể lộn xộn: [b_spec.docx, a_srs.pdf, c_note.pdf]
sorted(docs.iterdir())   # luôn ra: [a_srs.pdf, b_spec.docx, c_note.pdf]
```

### 3. `glob()` và `rglob()`

```python
docs.glob("*")          # gần giống iterdir(); vẫn lấy cả file ẩn
docs.glob("*.pdf")      # chỉ file .pdf ở cấp đầu tiên
docs.glob("**/*.pdf")   # .pdf ở mọi cấp thư mục con
docs.rglob("*.pdf")     # giống dòng trên, viết gọn hơn
```

Lưu ý:

- `pathlib.glob("*")` **vẫn lấy file ẩn**, khác với glob trên terminal.
- Trên Linux, `glob("*.pdf")` **phân biệt hoa thường**, nên bỏ qua file tên `A.PDF`.
- Không hỗ trợ nhiều mẫu cùng lúc kiểu `*.{pdf,docx}`.

### 4. So sánh

| Cách viết | Lấy được gì |
|---|---|
| `iterdir()` | Mọi thứ ở cấp đầu tiên |
| `glob("*")` | Gần như giống `iterdir()` |
| `glob("*.pdf")` | Chỉ file PDF ở cấp đầu tiên |
| `rglob("*.pdf")` | PDF ở mọi cấp thư mục con |

### 5. Lọc nhiều loại file

Cần nhiều loại file thì dùng `iterdir()` rồi tự lọc theo `suffix`:

```python
EXTS = {".pdf", ".docx", ".md"}

for file in sorted(docs.iterdir()):
    if not file.is_file() or file.suffix.lower() not in EXTS:
        continue
    ...
```

Cách này loại luôn thư mục con, file lạ như `.DS_Store`, và không phân biệt hoa thường.

Trong `ch4_parse.py` hiện tại, chỉ phần PyMuPDF nằm trong `if file.suffix.lower() == ".pdf"`. Phần Docling chạy với **mọi** thứ `iterdir()` trả về. Nếu `data/docs` có file Docling không đọc được hoặc có thư mục con, `conv.convert` sẽ báo lỗi.

## III. PyMuPDF

### 1. Giới thiệu

- Thư viện đọc và xử lý PDF, viết trên nền MuPDF (C), nên **rất nhanh**.
- Cài đặt: `uv add pymupdf`. Import: `import pymupdf`. Bản cũ import bằng tên `fitz`, nhiều tài liệu trên mạng vẫn dùng tên này.
- Ngoài PDF còn mở được XPS, EPUB, ảnh... Không đọc được `.docx`.

### 2. Dùng cơ bản

```python
import pymupdf

with pymupdf.open(file) as doc:      # doc là Document; with để tự đóng file
    print(doc.page_count, doc.metadata)
    for page in doc:                 # Document lặp được, mỗi phần tử là Page
        text = page.get_text()       # mặc định là "text": văn bản thuần
```

Dòng trong `ch4_parse.py`:

```python
text = "\n".join(str(page.get_text()) for page in pymupdf.open(file))
```

- `pymupdf.open(file)`: mở PDF. Truyền `Path` vào trực tiếp được.
- `for page in ...`: lặp từng trang.
- `page.get_text()`: lấy văn bản của trang.
- `"\n".join(...)`: nối text các trang, mỗi trang cách nhau một dòng.

Dòng này không đóng `doc`. Với script nhỏ thì không sao; xử lý nhiều file thì nên dùng `with`.

### 3. Các chế độ `get_text`

```python
page.get_text("text")             # văn bản thuần (mặc định)
page.get_text("text", sort=True)  # sắp lại theo vị trí: trên→dưới, trái→phải
page.get_text("blocks")           # list khối văn bản kèm tọa độ
page.get_text("words")            # list từng từ kèm tọa độ
page.get_text("dict")             # cấu trúc chi tiết: block → line → span (font, cỡ chữ...)
```

### 4. Ưu và nhược điểm

| Ưu điểm | Nhược điểm |
|---|---|
| Rất nhanh, nhẹ, không cần model AI | Chỉ lấy chữ thô, **mất cấu trúc** (heading, bảng, danh sách) |
| Dễ dùng | Bảng bị vỡ thành các dòng chữ rời |
| Lấy được tọa độ, font, ảnh | PDF scan (ảnh chụp) thì ra **chuỗi rỗng**, cần OCR riêng |
| | Bố cục nhiều cột có thể bị đọc sai thứ tự |

Muốn ra Markdown từ PyMuPDF thì có thư viện riêng là `pymupdf4llm` (`pymupdf4llm.to_markdown(path)`).

## IV. Docling

### 1. Giới thiệu

- Thư viện của IBM, chuyển tài liệu thành dạng có cấu trúc để đưa cho LLM/RAG.
- Đọc được nhiều định dạng: PDF, DOCX, PPTX, XLSX, HTML, Markdown, ảnh...
- Dùng **model AI** để nhận dạng bố cục (heading, đoạn, bảng, hình) và cấu trúc bảng. Có OCR cho PDF scan.
- Cài đặt: `uv add docling`. Lần chạy đầu sẽ **tải model** về máy nên hơi lâu.

### 2. Dùng cơ bản

```python
from docling.document_converter import DocumentConverter

conv = DocumentConverter()                    # tạo một lần, dùng lại cho nhiều file
result = conv.convert(str(file))              # nhận đường dẫn hoặc URL
md = result.document.export_to_markdown()     # xuất Markdown
```

- `conv.convert(...)` trả về `ConversionResult`.
- `result.document` là `DoclingDocument`, chứa cấu trúc đầy đủ của tài liệu.
- Các cách xuất khác: `export_to_dict()`, `export_to_html()`, `export_to_text()`...

Nên tạo `DocumentConverter()` **một lần** ngoài vòng lặp như trong `ch4_parse.py`, vì việc khởi tạo phải nạp model nên khá tốn thời gian.

### 3. Tùy chỉnh pipeline PDF

```python
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

opts = PdfPipelineOptions()
opts.do_ocr = False              # tắt OCR nếu PDF có sẵn text, chạy nhanh hơn
opts.do_table_structure = True   # nhận dạng cấu trúc bảng

conv = DocumentConverter(
    format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}
)
```

### 4. Ưu và nhược điểm

| Ưu điểm | Nhược điểm |
|---|---|
| Giữ cấu trúc: heading `#`, danh sách, **bảng Markdown** | Chậm hơn PyMuPDF nhiều |
| Đọc nhiều định dạng (PDF, DOCX, PPTX...) | Nặng: phải tải model, tốn RAM/CPU (có GPU thì nhanh hơn) |
| Có OCR cho PDF scan | Cài đặt kéo theo nhiều thư viện phụ thuộc |
| Output hợp để đưa cho LLM | |

## V. So sánh PyMuPDF và Docling

| Tiêu chí | PyMuPDF | Docling |
|---|---|---|
| Tốc độ | Rất nhanh | Chậm hơn |
| Cách hoạt động | Đọc lớp text có sẵn của PDF | Model AI phân tích bố cục |
| Output | Chữ thô | Markdown có cấu trúc |
| Bảng | Bị vỡ | Giữ dạng bảng |
| PDF scan | Rỗng (cần OCR riêng) | Có OCR |
| Định dạng | PDF và một số loại khác | PDF, DOCX, PPTX, XLSX, HTML, MD... |
| Dùng khi | Cần nhanh, chỉ cần chữ, xử lý số lượng lớn | Cần giữ cấu trúc, đưa cho LLM/RAG |

`ch4_parse.py` chạy cả hai để so sánh. Kết quả nằm ở `out/*.pymuppdf.md` và `out/*.docling.md`, kèm số ký tự in ra màn hình. `ch4_extract.py` chỉ dùng bản `*.docling.md`, vì LLM trích thông tin chính xác hơn khi tài liệu còn giữ heading và bảng.

## VI. `json`

### 1. `load`, `loads`, `dump`, `dumps`

Chữ **`s`** ở cuối là viết tắt của **string**:

| Hàm | Chiều | Làm việc với |
|---|---|---|
| `json.loads(s)` | JSON → Python | **chuỗi** (`str`/`bytes`) |
| `json.load(f)` | JSON → Python | **file object** (thứ đã mở bằng `open`) |
| `json.dumps(obj)` | Python → JSON | trả về **chuỗi** |
| `json.dump(obj, f)` | Python → JSON | ghi thẳng vào **file object** |

Mẹo nhớ: hàm có `s` làm việc với chuỗi, hàm không có `s` làm việc với file.

```python
import json

# loads: chuỗi -> Python
data = json.loads('{"name": "An", "age": 20}')
data["name"]   # "An"

# load: file -> Python
with open("a.json", encoding="utf-8") as f:
    data = json.load(f)

# dumps: Python -> chuỗi
s = json.dumps({"name": "An"})   # '{"name": "An"}'

# dump: Python -> file
with open("a.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

Nếu đang dùng `Path` thì thường kết hợp `loads`/`dumps` với `read_text`/`write_text`, không cần `open`. `ch4_score.py` đang dùng cách này:

```python
from pathlib import Path

data = json.loads(Path("a.json").read_text(encoding="utf-8"))
Path("b.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
```

### 2. Tham số hay dùng của `dump`/`dumps`

```python
json.dumps(
    data,
    ensure_ascii=False,   # giữ nguyên tiếng Việt; mặc định True sẽ ra "Đ..."
    indent=2,             # xuống dòng, thụt lề cho dễ đọc
    sort_keys=True,       # sắp key theo chữ cái
    default=str,          # cách đổi kiểu không chuẩn (datetime, Path, set...) sang JSON
)
```

Ví dụ về `ensure_ascii`:

```python
json.dumps({"ten": "Đức"})                      # '{"ten": "\\u0110\\u1ee9c"}'
json.dumps({"ten": "Đức"}, ensure_ascii=False)  # '{"ten": "Đức"}'
```

Viết `default=str` để không bị lỗi `TypeError: Object of type datetime is not JSON serializable`:

```python
from datetime import datetime
json.dumps({"t": datetime.now()}, default=str)  # '{"t": "2026-12-03 10:00:00.123"}'
```

### 3. Bảng đổi kiểu

| JSON | Python |
|---|---|
| object `{}` | `dict` |
| array `[]` | `list` |
| string | `str` |
| number | `int` / `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Cần lưu ý:

- `tuple` khi ghi ra sẽ thành array, đọc lại thì thành `list`.
- Key của dict luôn thành chuỗi: `{1: "a"}` qua `dumps` rồi `loads` sẽ ra `{"1": "a"}`.
- `set`, `datetime`, `Path` không ghi trực tiếp được, phải dùng `default=...` hoặc tự đổi trước.

### 4. Bắt lỗi khi chuỗi không phải JSON hợp lệ

Hay gặp khi parse output của LLM:

```python
try:
    data = json.loads(text)
except json.JSONDecodeError as e:
    print("JSON lỗi:", e.msg, "tại dòng", e.lineno, "cột", e.colno)
```

### 5. Khi dùng Pydantic

Với model Pydantic, nên dùng hàm của Pydantic thay vì `json`. Pydantic vừa kiểm tra dữ liệu, vừa tự xử lý các kiểu như `datetime`:

```python
# JSON string -> model (parse + validate trong một bước)
obj = SrsExtract.model_validate_json(Path("a.extract.json").read_text(encoding="utf-8"))

# dict -> model
obj = SrsExtract.model_validate(data)

# model -> JSON string
s = obj.model_dump_json(indent=2)

# model -> dict
d = obj.model_dump()

# model -> JSON Schema (dùng làm input_schema cho tool của LLM)
schema = SrsExtract.model_json_schema()
```

Trong `ch4_extract.py`:

- `SrsExtract.model_json_schema()` tạo `input_schema` cho tool `save_feature`.
- `.input` của block `tool_use` đã là `dict` sẵn, nên gọi thẳng `model_validate(...)`, không cần `json.loads`.
- `data.model_dump_json(indent=2)` đổi model thành chuỗi JSON, rồi `write_text` ghi ra file `*.extract.json`.
