# 01. Gọi LLM với `client.messages.create`

Ghi chú về một lần gọi Claude API trong Python: gửi gì đi (input), nhận gì về (output), và đọc kết quả thế nào. Ví dụ lấy từ hàm `classify` trong `app/ch3_prompt_engineering_and_structured_output/ch3_eval.py`.

## Toàn cảnh

```
Code Python                          Claude API (POST /v1/messages)
───────────                          ──────────────────────────────
client.messages.create(
    model, max_tokens,
    system, messages,          ──►   model đọc: tools → system → messages
    tools, tool_choice,              sinh câu trả lời
)                              ◄──   trả về object Message
msg.content, msg.stop_reason,
msg.usage
```

- **API không lưu trạng thái.** Mỗi lần gọi là độc lập. Muốn hội thoại nhiều lượt thì phải gửi lại toàn bộ lịch sử trong `messages`.
- **Mọi tính năng đi qua một endpoint duy nhất** (`/v1/messages`). Tool use, system prompt, structured output đều là tham số của lời gọi này.

## Đoạn code mẫu

```python
import anthropic
from anthropic.types import ToolParam

client = anthropic.Anthropic()          # tự đọc ANTHROPIC_API_KEY từ biến môi trường

TOOL: ToolParam = {
    "name": "label_ticket",
    "description": "Gán nhãn cho ticket",
    "input_schema": TicketLabel.model_json_schema(),
}

msg = client.messages.create(
    model=MODEL,                         # ví dụ: "claude-haiku-5-5"
    max_tokens=500,
    system=system,                       # một trong 3 prompt v1, v2, v3
    tools=[TOOL],
    tool_choice={"type": "tool", "name": "label_ticket"},
    messages=[{"role": "user", "content": f"<ticket>\n{title}\n{desc}\n</ticket>"}],
)
block = next(b for b in msg.content if b.type == "tool_use")
label = TicketLabel.model_validate(block.input)
```

## Khởi tạo client

| Cách tạo | Dùng khi |
|---|---|
| `anthropic.Anthropic()` | Code đồng bộ (`ch3_eval.py`, `ch3_json_vs_tool.py`) |
| `anthropic.AsyncAnthropic()` | Code `async`/`await` (`app/llm.py`), gọi nhiều request song song |

Tham số hay dùng khi tạo client:

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `api_key` | Đọc từ `ANTHROPIC_API_KEY` | Không nên ghi key trực tiếp trong code |
| `max_retries` | 2 | SDK tự gọi lại khi lỗi mạng, 408, 409, 429, 5xx |
| `timeout` | 10 phút | Tính bằng giây. `app/llm.py` đặt `timeout=30` |

## Input: các tham số của `messages.create`

### Tham số bắt buộc

| Tham số | Kiểu | Ý nghĩa | Trong `ch3_eval.py` |
|---|---|---|---|
| `model` | `str` | Model nào xử lý request | `MODEL` đọc từ `.env` |
| `max_tokens` | `int` | Số token **output** tối đa. Hết giới hạn thì model dừng giữa chừng, `stop_reason = "max_tokens"` | `500` |
| `messages` | `list[dict]` | Nội dung hội thoại, gồm các tin nhắn `user` và `assistant` | 1 tin nhắn `user` chứa ticket |

### Tham số tùy chọn

| Tham số | Kiểu | Ý nghĩa | Trong `ch3_eval.py` |
|---|---|---|---|
| `system` | `str` hoặc list block | Hướng dẫn chung cho model: vai trò, quy tắc, định dạng | Prompt v1, v2 hoặc v3 |
| `tools` | `list[ToolParam]` | Danh sách tool model được gọi, kèm schema đầu vào | `[TOOL]` |
| `tool_choice` | `dict` | Model có được, có phải, hay không được gọi tool | Bắt buộc gọi `label_ticket` |
| `stop_sequences` | `list[str]` | Gặp chuỗi này thì dừng sinh, `stop_reason = "stop_sequence"` | Không dùng |
| `thinking` | `dict` | Bật hoặc tắt suy luận trước khi trả lời, ví dụ `{"type": "adaptive"}` | Không dùng |
| `output_config` | `dict` | `effort` (mức suy luận và chi phí token), `format` (structured output theo JSON schema) | Không dùng |
| `metadata` | `dict` | Thông tin gắn kèm request, ví dụ `{"user_id": "..."}` | Không dùng |
| `temperature`, `top_p`, `top_k` | `float`/`int` | Điều chỉnh độ ngẫu nhiên. **Nhiều model mới đã bỏ, gửi lên sẽ lỗi 400** | Không dùng |

### `messages`: nội dung hội thoại

Mỗi phần tử có `role` và `content`:

```python
{"role": "user", "content": "<ticket>\n...\n</ticket>"}
```

| `role` | Ai nói |
|---|---|
| `user` | Người dùng (hoặc code của bạn): câu hỏi, dữ liệu, kết quả tool |
| `assistant` | Model, khi gửi lại câu trả lời cũ trong hội thoại nhiều lượt |

- Tin nhắn đầu tiên phải là `user`.
- **System prompt không phải là một role** trong `messages`, mà đi qua tham số `system`. Đây là điểm khác với OpenAI.

`content` có 2 dạng:

```python
# Dạng ngắn: một chuỗi
{"role": "user", "content": "Xin chào"}

# Dạng đầy đủ: danh sách block (text, image, document, tool_result, ...)
{"role": "user", "content": [
    {"type": "text", "text": "Ảnh này có gì?"},
    {"type": "image", "source": {"type": "url", "url": "https://..."}},
]}
```

Bọc dữ liệu trong thẻ XML như `<ticket>...</ticket>` giúp model phân biệt đâu là dữ liệu cần xử lý, đâu là lời hướng dẫn.

### `system`: hướng dẫn chung

- Áp dụng cho toàn bộ hội thoại.
- Phù hợp để đặt vai trò, định nghĩa nhãn, quy tắc, ví dụ few-shot. 3 prompt của chương 3 đều được truyền qua đây.
- Nội dung `system` nên giữ cố định giữa các request để tận dụng prompt caching (xem phần chi phí).

### `tools`: khai báo tool

```python
{
    "name": "label_ticket",                           # tên tool, model dùng tên này khi gọi
    "description": "Gán nhãn cho ticket",             # mô tả để model biết khi nào dùng
    "input_schema": TicketLabel.model_json_schema(),  # JSON schema của dữ liệu model phải điền
}
```

- `input_schema` là phần quan trọng nhất. Model **nhìn thấy** schema này, nên biết các trường bắt buộc và giá trị hợp lệ (`enum`).
- Tool không cần là hàm có thật. Ở đây `label_ticket` chỉ là "khuôn" để lấy dữ liệu có cấu trúc. Code không chạy tool nào, chỉ đọc dữ liệu model đã điền.
- Có thể thêm `"strict": True` vào định nghĩa tool để bảo đảm `input` luôn khớp schema. Khi đó schema cần có `additionalProperties: false`.
- Khai báo kiểu `ToolParam` để Pyright không báo lỗi khi truyền vào `tools=`.

### `tool_choice`: điều khiển việc gọi tool

| Giá trị | Ý nghĩa |
|---|---|
| `{"type": "auto"}` | Mặc định khi có `tools`. Model tự chọn trả lời bằng văn bản hay gọi tool |
| `{"type": "any"}` | Bắt buộc gọi một tool bất kỳ trong danh sách |
| `{"type": "tool", "name": "label_ticket"}` | Bắt buộc gọi đúng tool này. `ch3_eval.py` dùng cách này |
| `{"type": "none"}` | Không được gọi tool |

> **Lưu ý:** một số model mới (Claude Opus 5.5, Claude Sonnet 5.5, Claude Fable 5.1) **không hỗ trợ** `any` và `tool`, gửi lên sẽ lỗi 400. Với các model này, dùng `{"type": "auto"}` kèm `"strict": True` trên tool và dặn trong prompt phải gọi tool, hoặc dùng structured output qua `output_config.format`. Khi đổi `MODEL` trong `.env` cần kiểm tra lại điểm này.

## Output: object `Message`

`messages.create` trả về một object `Message` (Pydantic model). Với ticket "Không đăng nhập được", kết quả có dạng:

```python
Message(
    id="msg_01AbC...",
    type="message",
    role="assistant",
    model="claude-haiku-5-5",
    content=[
        ToolUseBlock(
            type="tool_use",
            id="toolu_01XyZ...",
            name="label_ticket",
            input={"category": "bug", "severity": "high", "module": "dang_nhap"},
        )
    ],
    stop_reason="tool_use",
    stop_sequence=None,
    usage=Usage(input_tokens=612, output_tokens=58, ...),
)
```

Các số `id` và `usage` ở trên chỉ để minh họa.

### Các trường của `Message`

| Trường | Ý nghĩa |
|---|---|
| `id` | Mã của response. Nên log lại khi cần báo lỗi |
| `role` | Luôn là `"assistant"` |
| `model` | Model đã xử lý request |
| `content` | **Danh sách block** model trả về. Đây là phần chứa kết quả |
| `stop_reason` | Lý do model dừng sinh (xem bảng bên dưới) |
| `stop_sequence` | Chuỗi dừng đã gặp, nếu `stop_reason = "stop_sequence"` |
| `stop_details` | Chi tiết khi model từ chối (`stop_reason = "refusal"`), các trường hợp khác là `None` |
| `usage` | Số token đã dùng, để tính chi phí |

### `content`: danh sách block

`content` là **list**, không phải chuỗi. Mỗi block có `type` riêng:

| `type` | Thuộc tính chính | Khi nào xuất hiện |
|---|---|---|
| `text` | `.text` | Model trả lời bằng văn bản |
| `tool_use` | `.id`, `.name`, `.input` (dict) | Model gọi tool |
| `thinking` | `.thinking` | Khi bật `thinking`. Model mới mặc định để trống phần nội dung |

Vì một response có thể có nhiều loại block, **luôn lọc theo `type`** thay vì lấy `content[0]`:

```python
# Lấy text (ch3_json_vs_tool.py)
text = next((b.text for b in msg.content if b.type == "text"), "")

# Lấy tool_use (ch3_eval.py)
block = next(b for b in msg.content if b.type == "tool_use")
block.input   # đã là dict, không cần json.loads
```

`msg.content[0].text` vừa bị Pyright báo lỗi kiểu, vừa có thể lỗi khi chạy nếu block đầu không phải `text`.

Chi tiết về các loại block và cách đọc xem phần **02. `msg.content`** ở cuối file.

### `stop_reason`: vì sao model dừng

| Giá trị | Ý nghĩa | Cần làm gì |
|---|---|---|
| `end_turn` | Model trả lời xong bình thường | Đọc block `text` |
| `tool_use` | Model gọi tool | Đọc block `tool_use`. Trong vòng lặp agent: chạy tool rồi gửi `tool_result` lại |
| `max_tokens` | Hết giới hạn `max_tokens`, câu trả lời bị cắt | Tăng `max_tokens`. Kết quả lúc này có thể thiếu hoặc JSON bị cụt |
| `stop_sequence` | Gặp một chuỗi trong `stop_sequences` | Đọc `stop_sequence` |
| `pause_turn` | Model tạm dừng (dùng trong luồng agent với server tool) | Gửi lại để model tiếp tục |
| `refusal` | Model từ chối vì lý do an toàn | Đọc `stop_details` |

Code nên kiểm tra `stop_reason` trước khi đọc `content`, nhất là trường hợp `max_tokens`.

### `usage`: token và chi phí

| Trường | Ý nghĩa |
|---|---|
| `input_tokens` | Token đầu vào không lấy từ cache: `tools` + `system` + `messages` |
| `output_tokens` | Token model sinh ra |
| `cache_creation_input_tokens` | Token được ghi vào cache (giá cao hơn input thường một chút) |
| `cache_read_input_tokens` | Token đọc từ cache (rẻ hơn nhiều so với input thường) |

- **Chi phí** = `input_tokens × giá input` + `output_tokens × giá output` (giá tính theo 1 triệu token, mỗi model một giá).
- **`tools` cũng tính vào input:** schema trong `tools` được gửi kèm mọi request, nên làm tăng `input_tokens`.
- **Prompt caching** giúp giảm chi phí khi phần đầu request (`tools` → `system` → phần đầu `messages`) giống nhau giữa các lần gọi. Trong `ch3_eval.py`, `tools` và `system` giống nhau cho cả 50 ticket của cùng một prompt, nên đây là chỗ có thể cache.

`app/llm.py` đang log `input_tokens`, `output_tokens` và `stop_reason` sau mỗi lần gọi.

## Xử lý lỗi

Lỗi API được ném ra dưới dạng exception. Nên bắt từ lỗi cụ thể đến lỗi chung:

```python
try:
    msg = client.messages.create(...)
except anthropic.AuthenticationError:      # 401: sai hoặc thiếu API key
    ...
except anthropic.NotFoundError:            # 404: sai tên model
    ...
except anthropic.RateLimitError:           # 429: gọi quá nhanh, SDK đã tự thử lại max_retries lần
    ...
except anthropic.BadRequestError as e:     # 400: tham số sai, ví dụ tool_choice không được model hỗ trợ
    ...
except anthropic.APIStatusError as e:      # các mã lỗi HTTP khác, ví dụ 5xx
    ...
except anthropic.APIConnectionError:       # lỗi mạng
    ...
```

Lỗi trong nội dung response **không** phải exception của API, code phải tự xử lý:

| Tình huống | Lỗi Python |
|---|---|
| Không có block `tool_use` mà vẫn gọi `next(...)` | `StopIteration` |
| `json.loads` trên text có markdown ```` ```json ```` | `json.JSONDecodeError` |
| Dữ liệu sai schema, ví dụ `"Bug"` thay vì `"bug"` | `pydantic.ValidationError` |

## Ba cách lấy dữ liệu có cấu trúc

| Cách | Cách làm | Mức ổn định | File ví dụ |
|---|---|---|---|
| Xin JSON bằng lời | Dặn trong `system`, tự `json.loads` từ block `text` | Thấp: hay bị bọc markdown, sai giá trị | `ch3_json_vs_tool.py` |
| Tool use | Khai báo `tools` với `input_schema`, đọc `block.input` | Cao: model thấy schema, `input` đã là dict | `ch3_eval.py` |
| Structured output | `output_config={"format": {...}}` hoặc `client.messages.parse(...)` | Cao: API ràng buộc output theo schema | Chưa dùng trong dự án |

Dù dùng cách nào, vẫn nên validate lại bằng Pydantic (`TicketLabel.model_validate`) trước khi dùng dữ liệu.

## Tóm tắt nhanh

```
INPUT                                   OUTPUT (Message)
─────                                   ────────────────
model        model nào                  content      list block: text / tool_use / thinking
max_tokens   trần token output          stop_reason  end_turn / tool_use / max_tokens / ...
system       hướng dẫn chung            usage        input_tokens / output_tokens / cache_*
messages     hội thoại user/assistant   id, model    để log và kiểm tra
tools        khuôn dữ liệu (schema)
tool_choice  có/phải/không gọi tool
```

# 02. `msg.content`: các block trong câu trả lời

`msg.content` **không phải chuỗi text** mà là **danh sách block**. Text chỉ là một loại block trong đó.

## Vì sao là danh sách block

Một câu trả lời có thể chứa nhiều loại nội dung cùng lúc: vừa viết text, vừa gọi tool, có khi có cả phần suy nghĩ (thinking). Một chuỗi `str` không chứa được những thứ đó một cách có cấu trúc. Vì vậy API trả về list, mỗi phần tử tự cho biết nó là loại gì qua trường `type`.

## Ví dụ theo từng tình huống

**Không có tool, hỏi đáp bình thường:**

```python
msg.content == [
    TextBlock(type="text", text="Xin chào! Tôi có thể giúp gì?"),
]
```

**Có tool, `tool_choice` là `auto`, model quyết định gọi tool:**

```python
msg.content == [
    TextBlock(type="text", text="Tôi sẽ lưu các chức năng tìm được."),
    ToolUseBlock(
        type="tool_use",
        id="toolu_01A...",
        name="save_feature",
        input={"features": [{"name": "Đăng nhập", "actor": "Người dùng", "evidence": "..."}]},
    ),
]
```

Model có thể viết một câu trước khi gọi tool.

**Ép gọi tool bằng `tool_choice={"type": "tool", "name": ...}`** (`ch3_eval.py`, `ch4_extract.py`):

```python
msg.content == [
    ToolUseBlock(type="tool_use", name="save_feature", input={...}),
]
```

Bị ép thì model gọi tool ngay, **không viết text**. Code chỉ tìm `TextBlock` sẽ không thấy gì.

## Các loại block thường gặp

| `type` | Class | Thuộc tính chính |
|---|---|---|
| `text` | `TextBlock` | `.text`: đoạn văn model viết |
| `tool_use` | `ToolUseBlock` | `.name`: tên tool, `.input`: dữ liệu điền vào tool (dict), `.id`: mã để gửi `tool_result` lại |
| `thinking` | `ThinkingBlock` | `.thinking`: phần suy nghĩ, chỉ có khi bật `thinking` |

## Nhiều block cùng `type`

Một response **có thể có nhiều block cùng `type`**:

| Tình huống | Ví dụ |
|---|---|
| Nhiều `tool_use`: gọi tool song song (parallel tool use) | Hỏi thời tiết 2 thành phố → 2 block `get_weather` với 2 `id` khác nhau |
| Nhiều `text` xen kẽ với block khác | `text` → `tool_use` → `text` → `tool_use` |
| Nhiều `text` khi dùng citations | Mỗi đoạn text gắn với nguồn trích dẫn riêng |
| Nhiều `thinking` | Suy nghĩ → gọi tool → suy nghĩ tiếp |

```python
[
    TextBlock(type="text", text="Tôi sẽ tra cả hai thành phố."),
    ToolUseBlock(type="tool_use", id="toolu_01", name="get_weather", input={"city": "Hà Nội"}),
    ToolUseBlock(type="tool_use", id="toolu_02", name="get_weather", input={"city": "TP.HCM"}),
]
```

Khi gửi kết quả tool lại cho model, phải có **đủ một `tool_result` cho mỗi `id`**.

### Ảnh hưởng tới `next(...)`

```python
next(b for b in msg.content if b.type == "tool_use")
```

`next` chỉ lấy block **đầu tiên** khớp điều kiện. Nếu model gọi tool nhiều lần, các block sau **bị bỏ qua mà không có cảnh báo**. Hai cách xử lý:

```python
# Cách 1: tắt gọi song song, bảo đảm tối đa 1 block tool_use
tool_choice={"type": "tool", "name": "save_feature", "disable_parallel_tool_use": True}

# Cách 2: gom kết quả từ mọi block tool_use
features = []
for b in msg.content:
    if b.type == "tool_use":
        features += SrsExtract.model_validate(b.input).features
```

Với bài trích xuất chỉ cần một lần gọi tool, cách 1 gọn và chắc chắn hơn.

## Đọc một dòng xử lý `content`

```python
data = SrsExtract.model_validate(
    next(b for b in msg.content if b.type == "tool_use").input
)
```

Đọc từ trong ra ngoài:

1. `(b for b in msg.content if b.type == "tool_use")`: generator, chỉ giữ các block `tool_use`.
2. `next(...)`: lấy block đầu tiên. Không có block nào thì báo `StopIteration`.
3. `.input`: dict model điền theo `input_schema`, ví dụ `{"features": [...]}`.
4. `SrsExtract.model_validate(...)`: Pydantic kiểm tra dict đúng cấu trúc, trả về object `SrsExtract`. Sai thì báo `ValidationError`.

Lỗi hay gặp: truyền **cả block** vào `model_validate` thay vì `block.input`.

## `b.type == ...` hay `isinstance(...)`

Cả hai đều lọc được block và đều giúp Pylance biết kiểu của `b`, nên dùng được `.text`, `.input`:

```python
from anthropic.types import ToolUseBlock

next(b for b in msg.content if b.type == "tool_use")
next(b for b in msg.content if isinstance(b, ToolUseBlock))
```

## Mẫu lấy dữ liệu an toàn

| Muốn lấy | Cách viết |
|---|---|
| Toàn bộ text | `"".join(b.text for b in msg.content if b.type == "text")` |
| Text, có giá trị mặc định | `next((b.text for b in msg.content if b.type == "text"), "")` |
| Mọi lần gọi tool | `[b for b in msg.content if b.type == "tool_use"]` |
| Một tool, khi chắc chắn chỉ có một | `next(b for b in msg.content if b.type == "tool_use")` |

Trước khi đọc `content`, kiểm tra `stop_reason`:

```python
if msg.stop_reason == "max_tokens":
    ...  # câu trả lời bị cắt, input của tool_use có thể thiếu trường
```

- `stop_reason == "tool_use"`: tìm block `tool_use`.
- `stop_reason == "end_turn"`: lấy block `text`.
