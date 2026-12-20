# RE2 I Rise Alone · Windows tools

**English** · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md)

Two independent Windows x64 apps for **重生2我独自逆袭**. The app controls are in Vietnamese. These guides cover all three languages.

| App | When to run | Purpose |
| --- | --- | --- |
| RE2-VietHoa.exe | Game closed | Install Vietnamese V3 with the V2 Roboto Condensed fonts, toggle the money mod or restore files |
| RE2-Trainer.exe | Game running, save loaded | Edit or lock available stats and export a Cheat Engine table |

This is a source repository. GitHub's source ZIP contains no game, saves or compiled installers. Use your own matching Windows build. [versions.json](versions.json) lists SHA-256 values for seven files in original, V2 and V2 with money mod order. The trainer uses version-specific offsets. Keep a separate save slot and use it offline.

## Build locally

Use PowerShell in the project folder, 64-bit CPython with Tk and pip (tested with 3.15), and Windows with the .NET Framework 4.x x64 C# compiler. Use a clean game copy to build the installer. Replace the sample path with the folder containing **重生2我独自逆袭.exe**.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

For just the trainer, replace the final command with `.\build.ps1 -TrainerOnly`. You can also run `python RE2-Trainer.pyw` directly with Tk. The build writes to `dist` and stages game data in `work`. Keep those folders private. The two built apps run without Python or Cheat Engine installed. After a full build, `.\test.ps1` checks install, toggle and restore against a disposable copy under `work`.

## Install and restore

1. Save and exit the game. Open **RE2-VietHoa.exe**, click **Chọn thư mục** and select the game executable.
2. Choose **V3 · Tắt mod tiền** for Vietnamese only or **V3 · Bật mod tiền** to include the money mod. Both options install V3. If needed, choose Vietnamese in the game. The patch also uses the English UI column. Text baked into images or videos may remain Chinese.
3. With the mod enabled, turn off any money lock. Buy **Que cay** (辣条) for 2 at the convenience store and use it from inventory. The item is configured to add 5,000,000 money and reduce pressure by 2. Check the balance before saving.
4. To disable the mod, exit and choose **V3 · Tắt mod tiền**. **Khôi phục ban đầu** restores the files from before the first install. Keep **RE2-Backup-VietHoa** beside the game. Restoring files leaves saved money and stats unchanged.

## Trainer

Load a save and open the map. Start **RE2-Trainer.exe** from a writable folder. Check the displayed stats against the game before editing. If they differ, close the trainer. Recheck after changing saves.

| Control | Effect |
| --- | --- |
| Áp dụng | Write the entered value once |
| Giữ / Sàn / Tắt | Lock exactly / refill below a minimum / stop locking |
| Action 20 + Áp lực 0 | Lock action at 20 and pressure at 0 |
| Tăng chỉ số | Raise money, character stats and available relationship values. Story choices may change |
| Bỏ mọi khóa | Stop all locks without undoing edits |
| Xuất .CT | Export RE2-Fixed.CT beside the app. It may also refresh automatically |

Only existing stats appear. New values are limited to five digits or the current length if longer, up to eight digits. Avoid locking the same field in two tools. Closing the trainer stops locks. The game can save edited values.

## Source map

- [vi.json](vi.json) contains only Vietnamese overrides keyed by game ID. Keep placeholders, markup and escaped line breaks intact. The original supplies the remaining rows.
- [prepare.py](prepare.py) checks inputs. [language.py](language.py), [fontpatch.py](fontpatch.py) and [shared.py](shared.py) build V3. [money.py](money.py) changes the item and its description.
- [pack.py](pack.py) prepares installer resources for [Portable.cs](Portable.cs). [RE2-Trainer.pyw](RE2-Trainer.pyw) runs independently.
- [Roboto Condensed](RobotoCondensed-OFL.txt) is distributed under the SIL Open Font License. This is an unofficial project.
