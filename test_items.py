"""Exercise item options on disposable copies of supported game files."""

from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
from money import BASES, FILES, hashes, update


def check_case(folder):
    with TemporaryDirectory() as tmp:
        game = Path(tmp)
        aa = game / "重生2我独自逆袭_Data/StreamingAssets/aa"
        (aa / "StandaloneWindows64").mkdir(parents=True)
        paths = [aa / "StandaloneWindows64" / FILES[0], aa / FILES[1]]
        for f in paths:
            shutil.copyfile(folder / f.name, f)
        original = hashes(paths)

        def change(amount=None, keep=None):
            update(game, amount, lambda: None, keep=keep)

        def verify(amount, enabled):
            b = paths[0].read_bytes()
            raw = b[(64 + int.from_bytes(b[40:44], "big") + 15) & ~15 :]
            start = 15252
            rows = [
                s.split("|")
                for s in raw[
                    start : start + int.from_bytes(raw[start - 4 : start], "little")
                ]
                .decode()
                .splitlines()[3:]
            ]
            assert len(rows) == 198
            assert sum(r[8] == "6" and r[18] == "1" for r in rows) == (
                59 if enabled else 1
            )
            assert all(not r[18] for r in rows if r[8] != "6")
            spicy = next(r for r in rows if r[0] == "LaTiao")
            assert spicy[16:18] == (
                ["Pressure,Money", f"-2,{amount}"] if amount else ["Pressure", "-2"]
            )

        change(keep=True)
        verify(5000000 if folder.name.startswith("money") or folder.name == "updated5" else 0, True)
        change(keep=False)
        assert hashes(paths) == original
        change(50000000)
        change(keep=True)
        verify(50000000, True)
        change(0)
        verify(0, True)
        change(keep=False)
        assert (
            hashes(paths)
            == BASES[
                {"original": 0, "v2": 1, "v3": 3, "prev3": 2, "updated5": 3, "moneyV2": 1, "moneyV3": 2}[
                    folder.name
                ]
            ]
        )
        assert not (game / "RE2-ItemBackup/active.json").exists()
        print(folder, "OK", flush=True)


if __name__ == "__main__":
    for name in ["original", "v3", "v2", "moneyV2", "moneyV3", "prev3", "updated5"]:
        folder = Path("work") / name
        if name in ("original", "v3") or folder.exists():
            check_case(folder)
