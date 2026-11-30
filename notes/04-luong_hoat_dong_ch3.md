# Luồng hoạt động chấm điểm prompt qua MCP (Chương 3)

## Mục tiêu

So sánh độ chính xác của 3 prompt phân loại ticket trong `app/ch3_prompt_engineering_and_structured_output/ticket_prompt.py`:

| Tên prompt | Biến trong code | Nội dung |
|---|---|---|
| `v1_zero_shot` | `V1_ZERO_SHOT_PROMPT` | Chỉ yêu cầu phân loại thành bug, feature hoặc question |
| `v2_definitions` | `V2_DEFINITIONS_PROMP` | Thêm định nghĩa từng loại, mức độ và module |
| `v3_few_shot` | `V3_FEW_SHOST` | Nội dung của v2 cộng thêm 3 ví dụ mẫu |

Việc chấm điểm **không cần API key**. Claude trong phiên chat đóng vai model gán nhãn. Server MCP `ch3-prompt-eval` (`app/ch3_prompt_engineering_and_structured_output/ch3_mcp_server.py`) chỉ đưa đề bài và chấm bài.

## Server MCP `ch3-prompt-eval`

Phần chấm điểm nằm trong một server riêng, tách khỏi `ticket-tools` (`app/mcp_server.py`):

| Server | File | Scope | Tool |
|---|---|---|---|
| `ticket-tools` | `app/mcp_server.py` | local (chỉ dự án này) | `classify`, `save_ticket`, `search_tickets`, ... |
| `ch3-prompt-eval` | `app/ch3_prompt_engineering_and_structured_output/ch3_mcp_server.py` | **user** (mọi dự án) | `get_verify_tasks`, `score_labels` |

Lệnh đăng ký ở scope user:

```bash
claude mcp add --scope user ch3-prompt-eval -- \
  uv run --directory /home/longdn16/project/ai-lab python -m app.ch3_prompt_engineering_and_structured_output.ch3_mcp_server
```

- `--scope user`: lưu cấu hình vào `~/.claude.json`, nên dùng được trong mọi thư mục, không chỉ trong `ai-lab`.
- `--directory /home/longdn16/project/ai-lab`: `uv` luôn chạy trong thư mục dự án, nên tìm được môi trường Python và package `app` dù Claude Code đang mở ở thư mục khác.
- Đường dẫn tới `data/tickets.csv` tính theo vị trí file code: `Path(__file__).parents[2]` lùi 2 cấp từ thư mục chứa file (`ch3_prompt_engineering_and_structured_output` → `app` → gốc dự án), nên không phụ thuộc thư mục hiện tại. Nếu chuyển file sang thư mục khác thì phải sửa lại số cấp này.

Các lệnh hay dùng:

```bash
claude mcp get ch3-prompt-eval              # xem trạng thái
claude mcp remove ch3-prompt-eval -s user   # gỡ đăng ký
```

Trong Claude Code, sau khi sửa `app/ch3_prompt_engineering_and_structured_output/ch3_mcp_server.py` thì gõ `/mcp` để kết nối lại server.

## Thành phần

| Thành phần | Vai trò |
|---|---|
| `data/tickets.csv` | 50 ticket có đáp án do người gán: 17 bug, 17 feature, 16 question |
| `TicketLabel` (`app/schemas.py`) | Schema của một nhãn: `category` (bug/feature/question), `severity` (low/medium/high), `module` (chuỗi) |
| `PROMPTS` (`app/ch3_prompt_engineering_and_structured_output/ch3_mcp_server.py`) | Dict nối tên prompt với nội dung prompt |
| `get_verify_tasks(prompt_name)` | Tool MCP bước 1: trả về đề bài của **một** prompt |
| `score_labels(labels)` | Tool MCP bước 2: chấm nhãn so với đáp án |

## Sơ đồ tổng thể

```
Bạn: "chấm điểm 3 prompt"
        │
        ▼
Claude Code (agent chính), tool lấy từ server ch3-prompt-eval
        │
        ├── subagent A ──► get_verify_tasks("v1_zero_shot")   ──► gán 50 nhãn ──┐
        ├── subagent B ──► get_verify_tasks("v2_definitions") ──► gán 50 nhãn ──┤
        └── subagent C ──► get_verify_tasks("v3_few_shot")    ──► gán 50 nhãn ──┤
                                                                               │
        ┌──────────────── gom 3 kết quả thành labels ◄─────────────────────────┘
        │
        ├──► score_labels(labels) ──► server đọc CSV, validate, so sánh
        ◄──── báo cáo độ chính xác
        │
        ▼
Claude tóm tắt kết quả cho bạn
```

Server MCP không lưu gì giữa các lần gọi tool. Agent chính tự gom kết quả của cả 3 subagent rồi gửi vào `score_labels` trong một lần gọi.

## Bước 1: lấy đề bài với `get_verify_tasks(prompt_name)`

Mỗi lần gọi tool chỉ trả về **một** prompt. Lý do: nếu người gán nhãn thấy cả 3 prompt cùng lúc thì khi làm `v1_zero_shot`, họ đã biết các định nghĩa trong v2 và v3. Khi đó kết quả của v1 sẽ cao hơn thực tế.

Tool xử lý như sau:

1. Kiểm tra `prompt_name`. Tên không nằm trong `PROMPTS` thì báo `ToolError` kèm danh sách tên hợp lệ.
2. Gọi `_load_labeled_tickets()` để đọc `data/tickets.csv`. File được đọc bằng `utf-8-sig` để đọc được cả file Excel có ký tự BOM ở đầu.
3. Bỏ cột `category` (đáp án), mỗi ticket chỉ giữ `id` và `content`.
4. Trả về:

```python
{
  "prompt_name": "v2_definitions",
  "system_prompt": "Phân loại ticket phần mềm. Định nghĩa: ...",
  "schema": { ...JSON schema của TicketLabel... },
  "tickets": [
    {"id": "1", "content": "<ticket>\nThông báo quá nhiều\nMỗi bình luận đều gửi một email; ...\n</ticket>"},
    {"id": "2", "content": "<ticket>\n...\n</ticket>"},
    ...
  ]
}
```

`content` có dạng `<ticket>\n{title}\n{description}\n</ticket>`, giống user message mà code gọi API trước đây gửi cho model.

Docstring của tool hướng dẫn Claude:
- Giao mỗi prompt cho một **subagent riêng**, để mỗi prompt được gán nhãn trong một ngữ cảnh mới.
- Coi `system_prompt` là system prompt duy nhất.
- Không đọc `data/tickets.csv`, vì file đó chứa đáp án.

## Bước 2: gán nhãn (Claude làm, không có code Python)

Đây là bước thay cho lời gọi `client.messages.create(...)` của code cũ. Mỗi subagent đọc `system_prompt` và 50 ticket rồi trả về nhãn theo `id`:

```python
{
  "1": {"category": "feature", "severity": "low",    "module": "thong_bao"},
  "2": {"category": "feature", "severity": "low",    "module": "giao_dien"},
  "4": {"category": "bug",     "severity": "medium", "module": "ho_so"},
  ...
}
```

Agent chính gom 3 kết quả thành tham số `labels`:

```python
labels = {
  "v1_zero_shot":   {"1": {...}, "2": {...}, ...},
  "v2_definitions": {...},
  "v3_few_shot":    {...},
}
```

Hai dữ liệu nối bước 1 với bước 3:
- **Tên prompt** là key ngoài cùng của `labels`.
- **`id` ticket** là key bên trong. Đây là `id` trong CSV, dạng chuỗi (`"1"`, `"2"`, ...).

`labels` **không phải** là dữ liệu `get_verify_tasks` trả về. Đó là bài làm Claude tạo ra sau khi đọc đề bài.

## Bước 3: chấm điểm với `score_labels(labels)`

### 3.1. Kiểm tra đầu vào

1. Đọc lại `data/tickets.csv`, lần này dùng các cột đáp án.
2. `_scored_fields(rows)` chọn các trường sẽ chấm. Trường nào trong `SCORED_FIELDS = ("category", "severity", "module")` có cột cùng tên trong CSV thì được chấm. CSV hiện chỉ có cột `category`, nên **hiện tại chỉ chấm `category`**. Thêm cột `severity` hoặc `module` vào CSV thì tool tự chấm thêm trường đó, không cần sửa code.
3. CSV không có cột đáp án nào thì báo `ToolError`.
4. `labels` có tên prompt không nằm trong `PROMPTS` thì báo `ToolError`. Gửi thiếu prompt thì được, tool chỉ chấm những prompt có trong `labels`.

### 3.2. Chấm từng ticket

Với mỗi prompt, tool duyệt 50 dòng của CSV:

```
by_id.get(r["id"])                 lấy nhãn của ticket; nếu thiếu thì được None
        │
        ▼
TicketLabel.model_validate(...)    thiếu trường, sai giá trị Literal hoặc None
        │                          → ghi vào invalid_schema {id, error}, bỏ qua ticket
        ▼
so sánh từng trường đang chấm      _norm(field, got) == _norm(field, expected)?
        │                          - đúng → correct[field] += 1
        │                          - sai  → ghi vào mismatches[field] = {expected, got}
        ▼
có mismatches                      → thêm vào wrong {id, title, ...mismatches}
```

`_norm` chuẩn hóa giá trị trước khi so sánh:
- Mọi trường: bỏ khoảng trắng ở hai đầu và chuyển sang chữ thường.
- Riêng `module`: đổi khoảng trắng thành `_`. Ví dụ: `"Bao Cao"` thành `"bao_cao"`.

### 3.3. Cách tính độ chính xác

```
accuracy[field] = correct[field] / tổng số ticket
```

Mẫu số luôn là **tổng số ticket trong CSV** (50). Vì vậy ticket bị thiếu nhãn hoặc sai schema cũng bị tính là sai.

### 3.4. Kết quả trả về

```python
{
  "scored_fields": ["category"],
  "unscored_fields": ["severity", "module"],
  "total_tickets": 50,
  "v1_zero_shot": {
    "accuracy": {"category": "41/50 (82%)"},
    "invalid_schema": [{"id": "17", "error": "Field required"}],
    "wrong": [
      {"id": "4", "title": "Ý kiến về bộ lọc phòng ban",
       "category": {"expected": "bug", "got": "feature"}},
      ...
    ]
  },
  "v2_definitions": {...},
  "v3_few_shot": {...}
}
```

| Trường | Ý nghĩa |
|---|---|
| `scored_fields` | Các trường đã được chấm (có cột đáp án trong CSV) |
| `unscored_fields` | Các trường chỉ được kiểm tra schema, không chấm đúng sai |
| `total_tickets` | Mẫu số khi tính độ chính xác |
| `accuracy` | Số đúng / tổng số ticket và phần trăm, cho từng trường |
| `invalid_schema` | Ticket bị thiếu nhãn hoặc nhãn sai schema, kèm lỗi đầu tiên của Pydantic |
| `wrong` | Ticket có ít nhất một trường sai, kèm giá trị đúng và giá trị Claude gán |

Các con số trong ví dụ trên chỉ để minh họa.

## So với cách gọi API trước đây

| | Gọi API (`verify_tickets`, đã bỏ) | MCP hiện tại |
|---|---|---|
| Ai gán nhãn | `claude-haiku-5-5` qua Claude API | Claude trong phiên chat (subagent) |
| Cần API key | Có | Không |
| Số lời gọi | 150 request API | 3 lần `get_verify_tasks` và 1 lần `score_labels` |
| Tách riêng từng prompt | Mỗi request là một ngữ cảnh mới | Mỗi prompt một lần gọi tool, nên giao cho một subagent riêng |
| Ép đúng schema | `tool_choice` bắt model trả về đúng tool | Chỉ dựa vào `schema` trong đề bài, nên `score_labels` validate lại |
| Trường được chấm | Chỉ `category` | Mọi trường có cột đáp án trong CSV |

## Hạn chế

- **Không đo đúng model của dự án.** Model của subagent mạnh hơn `claude-haiku-5-5`, nên độ chính xác thường cao hơn và khoảng cách giữa 3 prompt nhỏ hơn thực tế.
- **Tách prompt dựa vào cách Claude làm việc.** Nếu Claude không dùng subagent mà tự gán nhãn cả 3 prompt trong cùng một ngữ cảnh, các định nghĩa của v2 và v3 vẫn ảnh hưởng tới kết quả của v1.
- **Claude có thể đọc đáp án.** Claude vẫn có quyền đọc `data/tickets.csv`. Lời dặn "không đọc" trong docstring chỉ là hướng dẫn.
- **Số lỗi schema thường thấp hơn thực tế.** Claude tự viết JSON cẩn thận, nên `invalid_schema` không phản ánh hành vi thật của model nhỏ khi dùng tool use.

Cách này phù hợp để thử luồng code và schema. Muốn có kết quả so sánh đáng tin giữa 3 prompt thì cần API key để gọi đúng model của dự án.
