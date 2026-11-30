V1_ZERO_SHOT_PROMPT = "Phân loại ticket phần mềm thành bug, feature hoặc question."
V2_DEFINITIONS_PROMP = """Phân loại ticket phần mềm. Định nghĩa:
- bug: chức năng đã có nhưng chạy sai, báo lỗi, sai dữ liệu, chậm bất thường.
- feature: yêu cầu chức năng mới hoặc thay đổi cách chức năng đang chạy.
- question: người dùng hỏi cách dùng, không có gì hỏng.
Mức độ: high = chặn công việc của nhiều người; medium = có cách đi vòng; low = ảnh hưởng nhỏ.
module: tên màn hình hoặc chức năng bị ảnh hưởng, viết thường, không dấu."""
V3_FEW_SHOST = (
    V2_DEFINITIONS_PROMP
    + """
Ví dụ:
<ticket>Báo cáo tháng chạy 5 phút mới ra</ticket> -> bug, medium, bao_cao
<ticket>Muốn báo cáo tháng có thêm cột người duyệt</ticket> -> feature, low,bao_cao
<ticket>Sao tôi không thấy nút duyệt?</ticket> -> question, low, duyet_ho_so
"""
)
