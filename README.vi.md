# RE2 I Rise Alone · Việt hóa V3 và trainer

[English](README.md) · **Tiếng Việt** · [简体中文](README.zh-CN.md)

Hai ứng dụng độc lập dành cho **重生2我独自逆袭** trên Windows 64-bit. Giao diện ứng dụng dùng tiếng Việt.

| Ứng dụng | Thời điểm chạy | Chức năng |
| --- | --- | --- |
| RE2-VietHoa.exe | Sau khi thoát game | Cài Việt hóa V3 với phông Roboto Condensed V2, bật hoặc tắt mod tiền, khôi phục |
| RE2-Trainer.exe | Sau khi tải bản lưu | Chỉnh và khóa chỉ số, xuất bảng Cheat Engine |

ZIP mã nguồn trên GitHub không kèm game, bản lưu hay EXE. Cần dùng đúng phiên bản game. [versions.json](versions.json) lưu mã SHA-256 của 7 tệp theo thứ tự bản gốc, V2 và V2 bật mod tiền. Trainer cũng phụ thuộc phiên bản game. Nên chơi ngoại tuyến và tạo một ô lưu riêng trước khi chỉnh.

## Tạo EXE từ mã nguồn

Dùng PowerShell trong thư mục dự án. Cần Python 64-bit có Tk và pip (đã thử với 3.15) cùng trình biên dịch C# x64 của .NET Framework 4.x. Để tạo bộ cài, thay đường dẫn ví dụ bằng thư mục game gốc chưa cài mod, nơi có **重生2我独自逆袭.exe**.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

Nếu chỉ cần trainer, thay lệnh cuối bằng `.\build.ps1 -TrainerOnly`. Có thể chạy thẳng `python RE2-Trainer.pyw` khi có Tk. Hai EXE trong `dist` chạy độc lập, không cần cài Python hay Cheat Engine trên máy đích. Sau khi tạo cả hai EXE, chạy `.\test.ps1` để thử cài, bật, tắt và khôi phục trên bản sao. Giữ riêng thư mục `work` và `dist` vì có dữ liệu lấy từ game.

## Việt hóa và mod Que cay

1. Lưu và thoát game. Chạy **RE2-VietHoa.exe**, bấm **Chọn thư mục** rồi chọn tệp chạy game.
2. Chọn **V3 · Tắt mod tiền** nếu chỉ cần Việt hóa hoặc **V3 · Bật mod tiền** nếu muốn thêm mod. Cả hai đều cài V3. Chọn tiếng Việt trong game nếu cần. Bản vá cũng dùng cột tiếng Anh cho giao diện. Chữ trong ảnh hoặc video có thể vẫn là tiếng Trung.
3. Khi đã bật mod, tắt khóa tiền ở mọi công cụ. Mua **Que cay** giá 2 tại cửa hàng tiện lợi rồi dùng trong túi đồ. Mỗi lần dùng được thiết lập cộng 5.000.000 tiền và giảm 2 áp lực. Kiểm tra số dư trước khi lưu.
4. Muốn giữ V3 và bỏ mod, thoát game rồi chọn **V3 · Tắt mod tiền**. Nút **Khôi phục ban đầu** đưa 7 tệp về trạng thái trước lần cài đầu tiên. Giữ thư mục **RE2-Backup-VietHoa** cạnh game. Tiền và chỉ số đã lưu vẫn còn sau khi khôi phục.

## Trainer

Vào bản đồ và mở **RE2-Trainer.exe** trong thư mục có quyền ghi. Đối chiếu chỉ số, kể cả sau khi đổi bản lưu. Nếu số liệu lệch, hãy đóng trainer.

| Nút | Tác dụng |
| --- | --- |
| Áp dụng | Ghi số đã nhập một lần |
| Giữ / Sàn / Tắt | Khóa đúng số / chỉ bù khi thấp hơn / ngừng khóa |
| Action 20 + Áp lực 0 | Khóa đồng thời hai chỉ số |
| Tăng chỉ số | Tăng tiền, thuộc tính và thiện cảm đã xuất hiện. Có thể ảnh hưởng lựa chọn cốt truyện |
| Bỏ mọi khóa | Ngừng khóa, giữ số đã ghi |
| Xuất .CT | Tạo RE2-Fixed.CT cạnh trainer. Tệp cũng có thể tự cập nhật |

Chỉ số chưa phát sinh sẽ chưa hiện. Có thể nhập tối đa 5 chữ số hoặc bằng độ dài hiện tại nếu dài hơn, tối đa 8 chữ số. Tránh khóa cùng chỉ số ở hai công cụ. Đóng trainer sẽ ngừng khóa. Game có thể lưu lại số đã chỉnh.

## Cấu trúc mã nguồn

- [vi.json](vi.json) chỉ chứa những dòng thay đổi so với bản gốc. Giữ nguyên ID, biến, thẻ định dạng và ký hiệu xuống dòng.
- [prepare.py](prepare.py) kiểm tra dữ liệu đầu vào. [language.py](language.py), [fontpatch.py](fontpatch.py) và [shared.py](shared.py) tạo bản V3. [money.py](money.py) sửa Que cay và mô tả.
- [pack.py](pack.py) đóng gói dữ liệu cho [Portable.cs](Portable.cs). [RE2-Trainer.pyw](RE2-Trainer.pyw) chạy riêng.
- Dự án cộng đồng. Phông [Roboto Condensed](RobotoCondensed-OFL.txt) dùng giấy phép SIL Open Font License.
