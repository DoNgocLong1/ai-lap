## Đặc tả yêu cầu phần mềm - Module Quản lý hồ sơ

Dự án: Hệ thống quản lý hồ sơ một cửa · Phiên bản 1.2 · Ngày 05/11/2026 · Người soạn: Nhóm BA

## 1. Giới thiệu

Tài liệu này mô tả các yêu cầu đối với module Quản lý hồ sơ: từ lúc hồ sơ được tiếp nhận, xử lý, trình duyệt cho tới khi được duyệt hoặc trả lại. Tài liệu là căn cứ để nhóm phát triển xây dựng, nhóm kiểm thử viết kịch bản kiểm thử và khách hàng nghiệm thu.

Phạm vi của phiên bản này chỉ gồm hồ sơ giấy đã được số hóa và nhập tay. Hồ sơ nộp trực tuyến sẽ được đặc tả trong tài liệu riêng.

## 2. Tác nhân

Bảng dưới liệt kê các tác nhân sử dụng module. Một số tác nhân được gom theo nhóm.

| Nhóm      | Vai trò                  | Mô tả                                                                                                            |
|-----------|--------------------------|------------------------------------------------------------------------------------------------------------------|
| Nghiệp vụ | Chuyên viên Trưởng phòng | Tiếp nhận, nhập liệu và xử lý hồ sơ được phân công. Phụ trách một phòng, duyệt hoặc trả lại hồ sơ do chuyên viên |
| Kỹ thuật  | Quản trị viên            | trình. Cấu hình danh mục và tham số hệ thống.                                                                    |

## 3. Yêu cầu chức năng

## 3.1. Tạo hồ sơ

Chuyên viên tạo mới một hồ sơ bằng cách nhập thông tin người nộp, loại hồ sơ và ngày tiếp nhận. Hệ thống tự sinh mã hồ sơ theo định dạng HS-năm-số thứ tự, ví dụ HS-2026-0001. Hồ sơ mới tạo có trạng thái Nháp.

## 3.2. Tra cứu hồ sơ

Chuyên viên và Trưởng phòng tra cứu hồ sơ theo mã hồ sơ, tên người nộp hoặc trạng thái. Kết quả hiển thị dạng danh sách, phân trang 20 dòng mỗi trang. Chuyên viên chỉ thấy hồ sơ của mình; Trưởng phòng thấy toàn bộ hồ sơ của phòng.

## 3.3. Cập nhật hồ sơ

Chuyên viên được sửa thông tin hồ sơ khi hồ sơ đang ở trạng thái Nháp hoặc Bị trả lại. Hồ sơ đã trình duyệt thì không được sửa.

## 3.4. Trình duyệt hồ sơ

Sau khi hoàn tất nhập liệu, Chuyên viên bấm nút Trình để gửi hồ sơ lên Trưởng phòng. Hồ sơ chuyển sang trạng thái Chờ duyệt và Trưởng phòng nhận được thông báo trên hệ thống.

## 3.5. Xử lý hồ sơ chờ duyệt

Trưởng phòng mở hồ sơ ở trạng thái Chờ duyệt và chọn một trong hai thao tác. Thao tác thứ nhất là duyệt hồ sơ: hồ sơ chuyển sang trạng thái Đã duyệt và không thể chỉnh sửa. Thao tác thứ hai là trả lại hồ sơ cho chuyên viên, bắt buộc nhập lý do; hồ sơ chuyển sang trạng thái Bị trả lại.

## 3.6. Lưu vết lịch sử thay đổi

Mọi thao tác tạo, sửa, trình, duyệt và trả lại đều được hệ thống tự động ghi nhận gồm: thời điểm, tài khoản thực hiện, giá trị trước và sau khi thay đổi. Lịch sử này không cho phép xóa.

## 3.7. Chức năng bổ sung

Các chức năng nhỏ được liệt kê trong bảng sau, chi tiết màn hình xem tài liệu thiết kế giao diện.

| Mã    | Chức năng                     | Tác nhân      | Ghi chú                                        |
|-------|-------------------------------|---------------|------------------------------------------------|
| HS-08 | Đính kèm tệp                  | Chuyên viên   | Mỗi tệp tối đa 20 MB, định dạng PDF, DOCX, JPG |
| HS-09 | Xuất danh sách hồ sơ ra Excel | -             | Xuất theo bộ lọc tra cứu đang chọn             |
| HS-10 | Quản lý danh mục loại hồ sơ   | Quản trị viên | Thêm, sửa, ngừng sử dụng loại hồ sơ            |

## 4. Yêu cầu phi chức năng

## 4.1. Hiệu năng

Màn hình tra cứu phải trả kết quả trong vòng 3 giây với kho dữ liệu 200.000 hồ sơ. Thao tác lưu hồ sơ phải hoàn tất trong vòng 2 giây, không tính thời gian tải tệp đính kèm lên máy chủ.

## 4.2. Bảo mật

Mật khẩu người dùng được lưu dưới dạng băm, không lưu bản rõ. Phiên đăng nhập tự hết hạn sau 30 phút không thao tác. Mọi kết nối giữa trình duyệt và máy chủ dùng HTTPS.

## 4.3. Khả dụng

Hệ thống hoạt động 24/7, thời gian dừng có kế hoạch không quá 4 giờ mỗi tháng và phải thông báo trước ít nhất 2 ngày làm việc.

## 4.4. Tương thích

Giao diện hiển thị đúng trên Chrome, Edge và Firefox phiên bản mới nhất, độ phân giải màn hình từ 1366×768 trở lên.

## 4.5. Sao lưu

Cơ sở dữ liệu được sao lưu toàn bộ mỗi đêm và giữ bản sao trong 30 ngày. Tệp đính kèm được sao lưu sang kho lưu trữ riêng.

## 5. Ngoài phạm vi

Các nội dung sau không thuộc phiên bản này và sẽ được xem xét ở giai đoạn 2:

- Phân quyền theo phòng ban.
- Ký số trên hồ sơ đã duyệt.
- Tích hợp với Cổng dịch vụ công quốc gia.

## 6. Thuật ngữ

Hồ sơ: bộ giấy tờ người dân hoặc doanh nghiệp nộp để yêu cầu giải quyết một thủ tục.

Trạng thái: giai đoạn hiện tại của hồ sơ trong quy trình: Nháp, Chờ duyệt, Đã duyệt, Bị trả lại.