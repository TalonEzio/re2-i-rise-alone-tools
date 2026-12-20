# 重生2我独自逆袭 · 越南语补丁与修改器

[English](README.md) · [Tiếng Việt](README.vi.md) · **简体中文**

[v1.0.0 · 下载 Windows 64 位版本](https://github.com/TalonEzio/re2-i-rise-alone-tools/releases/download/v1.0.0/RE2-Tools-v1.0.0-win-x64.zip)

请解压 ZIP。两个程序右上角均可选择英文、越南语或简体中文。工具版本为 V1，游戏越南语补丁仍为 V3。下表保留越南语按钮原文以便对照。

**RE2-VietHoa.exe** 仅安装或还原越南语补丁。**RE2-Trainer.exe** 用于属性修改、导出 .CT、消耗品不减和金钱模组。

GitHub 源码包不含游戏、存档或编译好的 EXE。请自备匹配的游戏版本。[versions.json](versions.json) 列出了七个文件的 SHA-256 值，顺序为原版、V2、开启金钱模组的 V2。修改器的内存偏移也取决于游戏版本。建议仅在离线单机模式下使用，修改前另存一个存档。

## 快速上手

1. 保存并退出游戏。若使用旧版金钱模组，请先用旧版安装器关闭。需要越南语补丁时，运行 **RE2-VietHoa.exe**，选择 重生2我独自逆袭.exe 并安装 V3。补丁也会替换英文界面，部分图片和视频仍显示中文。请保留 RE2-Backup-VietHoa 以便还原。
2. 退出游戏后，打开 **RE2-Trainer.exe → 辣条**。输入 1 到 50,000,000 的整数，不加分隔符（默认五百万）。点击开启模组并选择游戏 EXE。启动游戏并解除金钱锁定，在便利店花 2 元购买辣条（Que cay），在背包中使用。每次增加设定金额并降低 2 点压力。
3. **五千万只经过文件测试。** 请另存存档并核对余额。修改器最多读取八位数，总额请保持在一亿以下。关闭修改器后此模组仍生效。调整金额前请退出游戏，更换补丁前请关闭模组。请保留 RE2-ItemBackup。恢复文件不会扣除已保存的金钱。

### 消耗品不减

退出游戏，选择 **RE2-Trainer.exe → 消耗品不减 → 开启模组**，然后选择游戏程序。为另外 58 件消耗品开启无限使用标记，原有 1 件已可无限使用。关闭修改器后仍生效，点击 **关闭模组** 可撤销。辣条奖励可单独设置。更换越南语补丁前请关闭这两个模组。部分道具会生成其他物品，建议另存。此功能不涵盖出售、任务上交及 QTE 道具。已用副本验证文件和还原，尚未在游戏内实测。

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

## 从源码构建

在项目目录打开 PowerShell。需要 64 位 Python（含 Tk 和 pip，已用 3.15 测试）以及 .NET Framework 4.x 的 x64 C# 编译器。构建安装器时，请将示例路径替换为未安装任何补丁的游戏目录，其中应包含 **重生2我独自逆袭.exe**。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

如果只需要修改器，将最后一行换成 `.\build.ps1 -TrainerOnly`。已安装 Tk 时也可以直接运行 `python RE2-Trainer.pyw`。生成的程序位于 `dist`，运行时无需安装 Python 或 Cheat Engine。完整构建后可运行 `.\test.ps1`，在临时副本上测试安装、开关模组和还原。请勿公开包含游戏数据的 `work` 和 `dist` 目录。

## 源码结构

- [vi.json](vi.json) 只收录相对原版有改动的越南语文本。编辑时请保留 ID、占位符、格式标签和换行符。
- [prepare.py](prepare.py) 校验输入文件。[language.py](language.py)、[fontpatch.py](fontpatch.py) 和 [shared.py](shared.py) 生成 V3。[money.py](money.py) 修改辣条效果及说明。
- [pack.py](pack.py) 为 [Portable.cs](Portable.cs) 打包资源。[RE2-Trainer.pyw](RE2-Trainer.pyw) 独立运行。
- 本项目为非官方项目。[Roboto Condensed](RobotoCondensed-OFL.txt) 字体采用 SIL Open Font License。
