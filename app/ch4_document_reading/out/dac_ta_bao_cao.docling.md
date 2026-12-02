# Đặc tả yêu cầu phần mềm – Module Báo cáo thống kê

**Dự án:** Hệ thống quản lý hồ sơ một cửa **Phiên bản tài liệu:** 1.1 · **Trạng thái:** Đã duyệt nội bộ **Người soạn:** Nhóm BA

## 1. Mục đích

Tài liệu mô tả các yêu cầu đối với module Báo cáo thống kê, giúp lãnh đạo và các phòng ban theo dõi tình hình tiếp nhận, xử lý hồ sơ theo thời gian. Tài liệu dùng làm căn cứ cho nhóm phát triển, kiểm thử và nghiệm thu.

## 2. Đối tượng sử dụng

| Vai trò       | Mô tả                                                                |
|---------------|----------------------------------------------------------------------|
| Chuyên viên   | Người trực tiếp tiếp nhận và xử lý hồ sơ                             |
| Trưởng phòng  | Người phụ trách một phòng, duyệt hồ sơ và theo dõi tiến độ của phòng |
| Lãnh đạo      | Ban giám đốc, theo dõi số liệu toàn đơn vị                           |
| Quản trị viên | Người cấu hình hệ thống                                              |

## 3. Yêu cầu chức năng

### 3.1. Xem báo cáo tháng

Trưởng phòng có thể xem báo cáo tổng hợp số hồ sơ đã tiếp nhận, đang xử lý, đã hoàn thành và quá hạn của phòng mình trong một tháng bất kỳ. Báo cáo hiển thị dạng bảng, có dòng tổng cộng ở cuối.

### 3.2. Lọc báo cáo theo khoảng thời gian

Màn hình báo cáo cho phép chọn ngày bắt đầu và ngày kết thúc để lọc số liệu. Khoảng thời gian tối đa là 12 tháng. Nếu ngày kết thúc nhỏ hơn ngày bắt đầu, hệ thống hiển thị thông báo lỗi và không thực hiện lọc.

### 3.3. Xem biểu đồ tỷ lệ hồ sơ đúng hạn

Lãnh đạo xem được biểu đồ cột thể hiện tỷ lệ hồ sơ xử lý đúng hạn của từng phòng theo từng tháng. Di chuột vào cột sẽ hiển thị số liệu chi tiết.

### 3.4. Xuất báo cáo

Từ màn hình báo cáo tháng, Trưởng phòng có thể:

- Xuất báo cáo ra tệp PDF để gửi lãnh đạo;
- Xuất báo cáo ra tệp Excel để tiếp tục xử lý số liệu.

Tệp xuất ra giữ nguyên bộ lọc đang chọn trên màn hình.

### 3.5. Các chức năng bổ sung

| Mã    | Chức năng                    | Người dùng    | Ghi chú                           |
|-------|------------------------------|---------------|-----------------------------------|
| BC-06 | Lập lịch gửi báo cáo định kỳ | Quản trị viên | Gửi tự động vào ngày 1 hằng tháng |
| BC-07 | Xem danh sách hồ sơ quá hạn  | Chuyên viên   | Chỉ thấy hồ sơ do mình xử lý      |

## 4. Yêu cầu phi chức năng

- Báo cáo tháng phải hiển thị trong vòng 5 giây với dữ liệu 100.000 hồ sơ.
- Số liệu báo cáo được cập nhật mỗi đêm lúc 2 giờ sáng.
- Giao diện hiển thị đúng trên Chrome, Edge và Firefox bản mới nhất.

## 5. Lịch sử thay đổi

|   Phiên bản | Ngày       | Nội dung                                                                  |
|-------------|------------|---------------------------------------------------------------------------|
|         1.0 | 15/09/2026 | Bản đầu tiên                                                              |
|         1.1 | 20/10/2026 | Bỏ chức năng **In báo cáo trực tiếp** (thay bằng xuất PDF); bổ sung BC-07 |

## 6. Câu hỏi mở (chưa chốt)

1. Phòng Kế hoạch đề xuất thêm chức năng gửi báo cáo qua Zalo. Chưa thống nhất, chờ ý kiến lãnh đạo.
2. Có cần so sánh số liệu cùng kỳ năm trước không? Nhóm BA sẽ trao đổi lại với khách hàng.