# RE2 I Rise Alone · Windows tools

**English** · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md)

[v1.0.0 · Download Windows x64](https://github.com/TalonEzio/re2-i-rise-alone-tools/releases/download/v1.0.0/RE2-Tools-v1.0.0-win-x64.zip)

Extract the ZIP. Each app has an English, Vietnamese and Simplified Chinese selector. V1 is the tools version. The game translation remains Vietnamese V3. The table below uses Vietnamese button labels.

**RE2-VietHoa.exe** · Vietnamese patch and restore only. **RE2-Trainer.exe** · Live stats, .CT export and independent item and money mods.

This is a source repository. GitHub's source ZIP contains no game, saves or compiled installers. Use your own matching Windows build. [versions.json](versions.json) lists SHA-256 values for seven files in original, V2 and V2 with money mod order. The trainer uses version-specific offsets. Keep a separate save slot and use it offline.

## Quick start

1. Save and exit the game. Disable the old money mod with the previous installer if applicable. For Vietnamese V3 only, open **RE2-VietHoa.exe**, click Browse, select 重生2我独自逆袭.exe and install. The patch replaces the English UI column too. Some images and videos remain Chinese. Keep RE2-Backup-VietHoa to restore the initial files.
2. For money, open **RE2-Trainer.exe → Spicy strip** with the game closed. Enter 1 to 50,000,000 without separators (default 5,000,000), enable and select the game EXE. Launch the game, turn off money locks and use a spicy strip (辣条, Que cay) from the convenience store, price 2. Each use adds the chosen amount and reduces pressure by 2.
3. **50 million is file-tested only.** Use a separate save, check the balance and keep it under 100 million. The trainer reads eight digits. This mod persists after closing. Exit the game to change or disable it before changing language files. Keep RE2-ItemBackup. Restoring files does not revert saved money.

### Keep items

Close the game, open **RE2-Trainer.exe → Keep items → Enable** and select the game executable. This switches on the game's reusable flag for 58 more consumables. One is already reusable. The setting persists after the trainer closes. Use **Disable** to undo it. The Spicy strip reward is independent. Disable both mods before changing the translation. Includes consumables that grant other items, so use a separate save. Sales, quest hand-ins and QTE items are outside this option. File changes and restoration were tested on copies, not in live gameplay.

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

## Build locally

Use PowerShell in the project folder, 64-bit CPython with Tk and pip (tested with 3.15), and Windows with the .NET Framework 4.x x64 C# compiler. Use a clean game copy to build the installer. Replace the sample path with the folder containing **重生2我独自逆袭.exe**.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
.\build.ps1 -GameDir "D:\Games\RE2"
```

For just the trainer, replace the final command with `.\build.ps1 -TrainerOnly`. You can also run `python RE2-Trainer.pyw` directly with Tk. The build writes to `dist` and stages game data in `work`. Keep those folders private. The two built apps run without Python or Cheat Engine installed. After a full build, `.\test.ps1` checks install, toggle and restore against a disposable copy under `work`.

## Source map

- [vi.json](vi.json) contains only Vietnamese overrides keyed by game ID. Keep placeholders, markup and escaped line breaks intact. The original supplies the remaining rows.
- [prepare.py](prepare.py) checks inputs. [language.py](language.py), [fontpatch.py](fontpatch.py) and [shared.py](shared.py) build V3. [money.py](money.py) changes the item and its description.
- [pack.py](pack.py) prepares installer resources for [Portable.cs](Portable.cs). [RE2-Trainer.pyw](RE2-Trainer.pyw) runs independently.
- [Roboto Condensed](RobotoCondensed-OFL.txt) is distributed under the SIL Open Font License. This is an unofficial project.
