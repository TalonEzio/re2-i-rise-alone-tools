# RE2 I Rise Alone · Việt hóa V3 và trainer

[English](README.md) · **Tiếng Việt** · [简体中文](README.zh-CN.md)

[v1.0.0 · Tải bản Windows 64-bit](https://github.com/TalonEzio/re2-i-rise-alone-tools/releases/download/v1.0.0/RE2-Tools-v1.0.0-win-x64.zip)

Giải nén ZIP. Hai ứng dụng đều có bộ chọn English, Tiếng Việt và 简体中文 ở góc trên phải. V1 là phiên bản công cụ. Bản dịch game vẫn là V3.

**RE2-VietHoa.exe** chỉ cài và gỡ Việt hóa. **RE2-Trainer.exe** chỉnh chỉ số, xuất .CT và quản lý mod vật phẩm, mod tiền.

ZIP mã nguồn trên GitHub không kèm game, bản lưu hay EXE. Cần dùng đúng phiên bản game. [versions.json](versions.json) lưu mã SHA-256 của 7 tệp theo thứ tự bản gốc, V2 và V2 bật mod tiền. Trainer cũng phụ thuộc phiên bản game. Nên chơi ngoại tuyến và tạo một ô lưu riêng trước khi chỉnh.

## Cách dùng

1. Lưu và thoát game. Nếu dùng mod tiền của bản cũ, tắt bằng bộ cài cũ trước. Để cài tiếng Việt, chạy **RE2-VietHoa.exe**, chọn 重生2我独自逆袭.exe rồi bấm Cài Việt hóa V3. Bản vá cũng thay cột tiếng Anh. Một số ảnh và video vẫn còn tiếng Trung. Giữ RE2-Backup-VietHoa để khôi phục.
2. Khi game đã tắt, mở **RE2-Trainer.exe → Que cay**. Nhập số từ 1 đến 50.000.000, không gõ dấu phân cách (mặc định 5 triệu). Bấm Bật mod và chọn EXE của game. Mở game, tắt khóa tiền, mua Que cay (辣条) giá 2 ở cửa hàng tiện lợi rồi dùng trong túi đồ. Mỗi lần dùng cộng số tiền đã chọn và giảm 2 áp lực.
3. **50 triệu mới được thử trên tệp.** Dùng ô lưu riêng, kiểm tra số dư và giữ tổng dưới 100 triệu vì trainer đọc tối đa 8 chữ số. Mod vẫn bật khi đóng trainer. Thoát game trước khi đổi số và tắt mod trước khi đổi bản dịch. Giữ RE2-ItemBackup. Khôi phục không trừ tiền đã lưu.

### Giữ vật phẩm

Thoát game, chọn **RE2-Trainer.exe → Giữ vật phẩm → Bật mod** rồi chọn EXE của game. Trainer bật chế độ dùng vô hạn cho 58 vật phẩm tiêu hao, thêm vào 1 món vốn đã dùng được vô hạn. Đóng trainer vẫn giữ hiệu lực. Chọn **Tắt mod** để hoàn tác. Mod Que cay hoạt động độc lập. Tắt cả hai trước khi đổi bản dịch. Nên dùng ô lưu riêng vì vài món khi dùng sẽ sinh thêm vật phẩm. Tùy chọn này không hỗ trợ bán đồ, giao nhiệm vụ hay vật phẩm QTE. Đã kiểm tra tệp và khôi phục trên bản sao, chưa thử trực tiếp trong game.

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

## Tạo EXE từ mã nguồn

Dùng PowerShell trong thư mục dự án. Cần Python 64-bit có Tk và pip (đã thử với 3.15) cùng trình biên dịch C# x64 của .NET Framework 4.x. Để tạo bộ cài, thay đường dẫn ví dụ bằng thư mục game gốc chưa cài mod, nơi có **重生2我独自逆袭.exe**.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

Nếu chỉ cần trainer, thay lệnh cuối bằng `.\build.ps1 -TrainerOnly`. Có thể chạy thẳng `python RE2-Trainer.pyw` khi có Tk. Hai EXE trong `dist` chạy độc lập, không cần cài Python hay Cheat Engine trên máy đích. Sau khi tạo cả hai EXE, chạy `.\test.ps1` để thử cài, bật, tắt và khôi phục trên bản sao. Giữ riêng thư mục `work` và `dist` vì có dữ liệu lấy từ game.

## Cấu trúc mã nguồn

- [vi.json](vi.json) chỉ chứa những dòng thay đổi so với bản gốc. Giữ nguyên ID, biến, thẻ định dạng và ký hiệu xuống dòng.
- [prepare.py](prepare.py) kiểm tra dữ liệu đầu vào. [language.py](language.py), [fontpatch.py](fontpatch.py) và [shared.py](shared.py) tạo bản V3. [money.py](money.py) sửa Que cay và mô tả.
- [pack.py](pack.py) đóng gói dữ liệu cho [Portable.cs](Portable.cs). [RE2-Trainer.pyw](RE2-Trainer.pyw) chạy riêng.
- Dự án cộng đồng. Phông [Roboto Condensed](RobotoCondensed-OFL.txt) dùng giấy phép SIL Open Font License.
