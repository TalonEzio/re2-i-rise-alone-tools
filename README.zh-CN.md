# 重生2我独自逆袭 · 越南语补丁与修改器

[English](README.md) · [Tiếng Việt](README.vi.md) · **简体中文**

本项目包含两个独立的 Windows 64 位程序。软件界面为越南语，以下说明保留了按钮原文，方便对照。

| 程序 | 运行时机 | 功能 |
| --- | --- | --- |
| RE2-VietHoa.exe | 退出游戏后 | 安装 V3 越南语补丁，沿用 V2 的 Roboto Condensed 字体，可开关金钱模组或还原文件 |
| RE2-Trainer.exe | 读取存档后 | 修改或锁定已有属性，导出 Cheat Engine 表格 |

GitHub 源码包不含游戏、存档或编译好的 EXE。请自备匹配的游戏版本。[versions.json](versions.json) 列出了七个文件的 SHA-256 值，顺序为原版、V2、开启金钱模组的 V2。修改器的内存偏移也取决于游戏版本。建议仅在离线单机模式下使用，修改前另存一个存档。

## 从源码构建

在项目目录打开 PowerShell。需要 64 位 Python（含 Tk 和 pip，已用 3.15 测试）以及 .NET Framework 4.x 的 x64 C# 编译器。构建安装器时，请将示例路径替换为未安装任何补丁的游戏目录，其中应包含 **重生2我独自逆袭.exe**。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

如果只需要修改器，将最后一行换成 `.\build.ps1 -TrainerOnly`。已安装 Tk 时也可以直接运行 `python RE2-Trainer.pyw`。生成的程序位于 `dist`，运行时无需安装 Python 或 Cheat Engine。完整构建后可运行 `.\test.ps1`，在临时副本上测试安装、开关模组和还原。请勿公开包含游戏数据的 `work` 和 `dist` 目录。

## 安装与还原

1. 保存并退出游戏。打开 **RE2-VietHoa.exe**，点击 **Chọn thư mục**，选择游戏的 EXE 文件。
2. **V3 · Tắt mod tiền** 仅安装越南语补丁。**V3 · Bật mod tiền** 同时开启金钱模组。两者都会安装 V3。如有需要，请在游戏中切换至越南语。补丁也会替换英文界面文字。图片或视频中的中文可能会保留。
3. 开启模组后，先关闭所有工具的金钱锁定。在便利店花 2 元购买 **Que cay（辣条）**，然后在背包中使用。每次使用设定为增加 5,000,000 金钱并降低 2 点压力。请在保存前核对余额。
4. 如果只想关闭模组，退出游戏后选择 **V3 · Tắt mod tiền**。点击 **Khôi phục ban đầu** 可还原首次安装前的七个文件。请保留游戏目录下的 **RE2-Backup-VietHoa** 文件夹。还原文件不会撤销存档中的金钱和属性变化。

## 修改器

读档进入地图后，从可写目录运行 **RE2-Trainer.exe**。修改前核对显示值，换档后也要重新检查。如有不符，请关闭修改器。

| 按钮 | 功能 |
| --- | --- |
| Áp dụng | 写入一次 |
| Giữ / Sàn / Tắt | 锁定数值 / 低于下限时补足 / 停止锁定 |
| Action 20 + Áp lực 0 | 将行动力锁定为 20，压力锁定为 0 |
| Tăng chỉ số | 提升金钱、人物属性和已出现的好感度，可能影响剧情选项 |
| Bỏ mọi khóa | 解除所有锁定，保留已写入的数值 |
| Xuất .CT | 在程序旁生成 RE2-Fixed.CT，程序也可能自动更新该文件 |

只有存档中已有的属性才会显示。通常最多可输入五位数，当前数值更长时可输入相同位数，上限为八位。避免用两个工具同时锁定同一属性。关闭修改器会解除锁定，已修改的数值可能随游戏存档保留。

## 源码结构

- [vi.json](vi.json) 只收录相对原版有改动的越南语文本。编辑时请保留 ID、占位符、格式标签和换行符。
- [prepare.py](prepare.py) 校验输入文件。[language.py](language.py)、[fontpatch.py](fontpatch.py) 和 [shared.py](shared.py) 生成 V3。[money.py](money.py) 修改辣条效果及说明。
- [pack.py](pack.py) 为 [Portable.cs](Portable.cs) 打包资源。[RE2-Trainer.pyw](RE2-Trainer.pyw) 独立运行。
- 本项目为非官方项目。[Roboto Condensed](RobotoCondensed-OFL.txt) 字体采用 SIL Open Font License。
