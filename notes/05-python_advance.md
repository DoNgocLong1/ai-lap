# 05. Python nâng cao

## I. collections

Module `collections` (có sẵn trong Python) cung cấp các kiểu dữ liệu chuyên dụng, mạnh hơn `list`, `dict`, `tuple` thông thường.

```python
from collections import Counter, defaultdict, deque, namedtuple, OrderedDict, ChainMap
```

### 1. `Counter`: đếm số lần xuất hiện

Là một dict con: khóa là phần tử, giá trị là số lần xuất hiện. Truy cập khóa không tồn tại trả về `0` thay vì lỗi.

```python
from collections import Counter

c = Counter("abracadabra")      # Counter({'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1})
c["a"]                          # 5
c["z"]                          # 0 (không lỗi KeyError)
c.most_common(2)                # [('a', 5), ('b', 2)]
c.update("aaa")                 # cộng thêm số lần
c + Counter("ab")               # cộng hai Counter
c - Counter("a")                # trừ (bỏ phần tử <= 0)
```

Lưu ý: `most_common()` giữ thứ tự xuất hiện đầu tiên khi bằng số lần, **không** sắp theo chữ cái. Muốn sắp theo chữ cái khi bằng số lần, dùng:

```python
sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
```

### 2. `defaultdict`: dict có giá trị mặc định

Khi truy cập khóa chưa có, nó tự tạo giá trị bằng hàm bạn truyền vào (`list`, `int`, `set`...), nên không cần kiểm tra `if key in d`.

```python
from collections import defaultdict

# Nhóm theo khóa
nhom = defaultdict(list)
for ten, lop in [("An", "A"), ("Binh", "B"), ("Chi", "A")]:
    nhom[lop].append(ten)
# {'A': ['An', 'Chi'], 'B': ['Binh']}

# Đếm
dem = defaultdict(int)
for ch in "hello":
    dem[ch] += 1                # lần đầu tự là 0
```

Hợp cho việc nhóm và cộng dồn theo khóa.

### 3. `deque`: hàng đợi hai đầu

Thêm/xóa ở cả hai đầu đều nhanh O(1). `list.pop(0)` thì chậm O(n).

```python
from collections import deque

d = deque([1, 2, 3])
d.append(4)          # [1, 2, 3, 4]
d.appendleft(0)      # [0, 1, 2, 3, 4]
d.pop()              # 4
d.popleft()          # 0
d.rotate(1)          # xoay phải: [3, 1, 2]

# Giữ N phần tử gần nhất
gan_day = deque(maxlen=3)
for i in range(5):
    gan_day.append(i)
# deque([2, 3, 4], maxlen=3)
```

Dùng cho hàng đợi (BFS), lịch sử gần nhất, cửa sổ trượt.

### 4. `namedtuple`: tuple có tên trường

Truy cập bằng tên thay vì chỉ số. Nhẹ và bất biến.

```python
from collections import namedtuple

Diem = namedtuple("Diem", ["x", "y"])
p = Diem(3, 4)
p.x, p.y             # 3, 4
p[0]                 # 3 (vẫn dùng chỉ số được)
p._replace(x=10)     # Diem(x=10, y=4), tạo bản mới
p._asdict()          # {'x': 3, 'y': 4}
```

### 5. `OrderedDict`: dict nhớ thứ tự

Từ Python 3.7, dict thường đã giữ thứ tự chèn. `OrderedDict` còn hữu ích khi cần `move_to_end` hoặc so sánh có tính thứ tự.

```python
from collections import OrderedDict

od = OrderedDict(a=1, b=2, c=3)
od.move_to_end("a")              # a xuống cuối
od.popitem(last=False)           # lấy phần tử đầu (kiểu FIFO)
```

Thường dùng để làm bộ nhớ đệm LRU đơn giản.

### 6. `ChainMap`: gộp nhiều dict thành một "cái nhìn"

Tra cứu lần lượt từng dict, không sao chép dữ liệu.

```python
from collections import ChainMap

mac_dinh = {"theme": "sang", "ngon_ngu": "vi"}
nguoi_dung = {"theme": "toi"}
cfg = ChainMap(nguoi_dung, mac_dinh)
cfg["theme"]       # 'toi' (ưu tiên dict đứng trước)
cfg["ngon_ngu"]    # 'vi' (rơi xuống dict sau)
```

Hay dùng cho cấu hình có nhiều tầng ưu tiên.

### Chọn nhanh

| Nhu cầu | Dùng |
|---|---|
| Đếm tần suất, top-N | `Counter` |
| Gom nhóm, cộng dồn theo khóa | `defaultdict` |
| Hàng đợi, thêm/xóa hai đầu | `deque` |
| Bản ghi nhỏ, truy cập theo tên | `namedtuple` (hoặc `dataclass`) |
| Cache LRU, đổi thứ tự | `OrderedDict` |
| Cấu hình nhiều tầng | `ChainMap` |
