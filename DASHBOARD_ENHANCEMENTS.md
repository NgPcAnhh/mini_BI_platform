# Tài liệu các sửa đổi Dashboard Whiteboard

Tài liệu này tổng hợp các thay đổi và cải tiến đã thực hiện cho hệ thống Dashboard Whiteboard.

## 1. Chức năng Dashboard Frame Preview (Full Frame)

**Vấn đề:** Trước đây khi preview dashboard, hệ thống hiển thị toàn bộ màn hình chỉnh sửa, bao gồm cả khoảng đệm dư thừa, làm cho nội dung chính bị nhỏ lại.

**Giải pháp:**
- **Tập trung vào Main Frame:** Khi mở preview với tham số `mainFrameId`, hệ thống sẽ tự động tính toán vùng bao (`tabBoundingBox`) chỉ dựa trên kích thước của frame đó.
- **Loại bỏ khoảng đệm:** Thiết lập padding về `0px` khi focus vào một frame cụ thể, giúp nội dung hiển thị tràn khung (full frame).
- **Tăng giới hạn Zoom:** Nâng giới hạn zoom tối đa lên **4x** để các frame có kích thước nhỏ vẫn hiển thị rõ nét trên màn hình lớn.
- **Ẩn UI Editor:** Khi ở chế độ `isPreviewMode`, các thành phần như Header, Grid (lưới chấm), Zoom Controls, và các nút chuyển đổi View/Edit sẽ tự động ẩn đi để tạo giao diện preview sạch sẽ nhất.

---

## 2. Cấu hình chi tiết thanh Tab (Tab Bar)

Hệ thống cấu hình thanh Tab đã được mở rộng với các tùy chọn chuyên sâu hơn:

- **Border Radius:** Cho phép điều chỉnh độ bo góc của thanh Tab (đặc biệt hữu ích cho chế độ Floating/Custom Tab Bar).
- **Opacity:** Cho phép điều chỉnh độ trong suốt của thanh Tab để không che mất các chart nằm bên dưới.
- **Vị trí đa dạng:** Hỗ trợ Top, Bottom, Left, Right và **Custom (Floating)** - thanh tab tự do di chuyển và thay đổi kích thước trên canvas.
- **Style tùy biến:** Bao gồm các phong cách hiển thị như Pills (viên thuốc), Underline (gạch chân), và Flat (phẳng).

---

## 3. Tính năng Ctrl+C và Ctrl+V (Clipboard)

Cải tiến hệ thống phím tắt để tăng hiệu suất làm việc mà không ảnh hưởng đến thao tác copy code:

- **Hỗ trợ đa thành phần:** Sao chép được cả Chart (với dữ liệu liên kết) và các Widget (Text, Image, Shape, Frame, Filter).
- **Độc lập dữ liệu:** Khi dán (Paste) một chart, hệ thống tự động tạo một bản sao độc lập của chart đó trong database, tránh việc thay đổi một nơi ảnh hưởng đến nơi khác.
- **Offset thông minh:** Thành phần được dán sẽ tự động lệch đi 20px so với bản gốc để dễ dàng nhận biết và di chuyển.
- **Không xung đột Code Editor:** Hệ thống kiểm tra `e.target` để đảm bảo nếu người dùng đang thao tác trong Monaco Editor hoặc các ô input/textarea, tính năng copy/paste của hệ thống sẽ nhường chỗ cho thao tác copy/paste văn bản chuẩn.

---

## 4. Điều chỉnh tốc độ di chuột (Interaction Speed)

Tăng cường độ nhạy khi tương tác trên whiteboard để mang lại cảm giác mượt mà và nhanh hơn:

- **Tăng độ nhạy kéo/thả:** Tăng hệ số `dx/dy` thêm **15%** khi di chuyển hoặc thay đổi kích thước các thành phần.
- **Tốc độ Zoom nhanh hơn:** Điều chỉnh `zoomFactor` trong sự kiện cuộn chuột (Wheel) để phóng to/thu nhỏ nhanh hơn với cùng một hành động cuộn.
- **Panning mượt mà:** Cải thiện logic di chuyển canvas (Space + Drag) để phản hồi tức thì với chuyển động chuột.

---

*Lưu ý: Các thay đổi trên được áp dụng trực tiếp trong file `frontend/src/app/hub/page.tsx`.*