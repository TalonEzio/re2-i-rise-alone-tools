# RE2 I Rise Alone | Windows x64 • Python 3.10+
import ctypes as c
import os
import re
import struct
import sys
import time
import tkinter as tk
import xml.etree.ElementTree as ET
from pathlib import Path
from tkinter import ttk

HERE = (
    Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
)
GAME = "重生2我独自逆袭.exe"
ROOT = 0x1A53630
TAG = "property_Property_"
LABEL = {
    "Execution": "Action",
    "Money": "Tiền",
    "Stamina": "Thể lực",
    "Wisdom": "Trí tuệ",
    "Charm": "Sức hút",
    "Morality": "Đạo đức",
    "Pressure": "Áp lực",
    "CapacityForLiquor": "Tửu lượng",
    "YaLiShangXian": "Giới hạn áp lực",
    "UpperPressureLimit": "Trần áp lực",
    "XinDonLiShangXian": "Giới hạn Action",
    "XinDonLiHuiFu": "Hồi Action",
    "SkillPoint": "Điểm kỹ năng",
    "JiNengDian": "Điểm kỹ năng (2)",
    "PlayerHp": "Máu nhân vật",
    "TmpPlayerHp": "Máu tạm thời",
    "Money2": "Tiền phụ",
    "KPI": "KPI",
    "TmpJiNengDian": "Điểm kỹ năng tạm thời",
    "JiuLianBiLi": "Tỷ lệ tửu lượng",
    "TmpJiuLian": "Tửu lượng tạm thời",
}


def label(n):
    return LABEL.get(n, "Thiện cảm · " + n.split("avorability")[0].removesuffix("F"))


def allowed(n):
    return n in LABEL or re.fullmatch("[A-Z]{2,8}Favorability|LXYavorability", n)


K = c.WinDLL("kernel32", use_last_error=True)
P = c.c_void_p
K.OpenProcess.restype = P
K.CreateToolhelp32Snapshot.restype = P


def snapshot(pid=0):
    # Win64 PROCESSENTRY32W / MODULEENTRY32W
    h = K.CreateToolhelp32Snapshot(8 if pid else 2, pid)
    if h in (None, P(-1).value):
        return {}
    buf = c.create_string_buffer(1080 if pid else 568)
    struct.pack_into("I", buf, 0, len(buf))
    api = "Module32" if pid else "Process32"
    out = {}
    try:
        ok = getattr(K, api + "FirstW")(P(h), buf)
        while ok:
            name = c.wstring_at(c.addressof(buf) + (48 if pid else 44))
            out[name.lower()] = struct.unpack_from(
                "Q" if pid else "I", buf, 24 if pid else 8
            )[0]
            ok = getattr(K, api + "NextW")(P(h), buf)
    finally:
        K.CloseHandle(P(h))
    return out


class Game:
    def __init__(self):
        self.pid = snapshot().get(GAME)
        if not self.pid:
            raise ValueError("Đang chờ mở game")
        self.base = snapshot(self.pid).get("gameassembly.dll")
        if not self.base:
            raise ValueError("Đang chờ GameAssembly")
        self.h = P(K.OpenProcess(0x438, 0, self.pid))
        if not self.h:
            raise ValueError("Không thể kết nối game")
        self.identity = None

    def close(self):
        if self.h:
            K.CloseHandle(self.h)
            self.h = None

    def read(self, a, n):
        buf = c.create_string_buffer(n)
        if a < 65536 or not K.ReadProcessMemory(self.h, P(a), buf, n, None):
            raise ValueError("Đang chờ vào bản đồ")
        return buf.raw

    def q(self, a):
        return int.from_bytes(self.read(a, 8), "little")

    def kind(self, x):
        return self.read(self.q(self.q(x) + 16), 32).split(b"\0")[0]

    def string(self, x):
        if self.kind(x) != b"String":
            return ""
        n = int.from_bytes(self.read(x + 16, 4), "little")
        return (
            self.read(x + 20, n * 2).decode("utf-16le", "replace")
            if 0 < n <= 80
            else ""
        )

    def root(self):
        q = self.q
        manager = q(q(q(self.base + ROOT) + 184))
        if self.kind(manager) != b"GameDataMrg":
            raise ValueError("Không nhận diện được bản game")
        save = q(manager + 32)
        if self.kind(save) != b"SavedData":
            raise ValueError("Đang chờ tải save")
        dic = q(save + 64)
        arr = q(dic + 24)
        if (
            self.kind(dic) != b"Dictionary" + bytes([96]) + b"2"
            or self.kind(arr) != b"Entry[]"
        ):
            raise ValueError("Đang chờ bảng chỉ số")
        return dic, arr

    def rows(self):
        dic, arr = self.root()
        count = int.from_bytes(self.read(dic + 32, 4), "little")
        if not 0 < count <= min(100000, self.q(arr + 24)):
            raise ValueError("Đang tải dữ liệu")
        result = {}
        for i, (hashcode, _, key, val) in enumerate(
            struct.iter_unpack("<iiQQ", self.read(arr + 32, count * 24))
        ):
            if hashcode < 0 or not key or not val:
                continue
            if (
                self.read(key + 16, 4)[0] < len(TAG)
                or self.read(key + 20, 6) != b"p\x00r\x00o\x00"
            ):
                continue
            s = self.string(key)
            if not s.startswith(TAG):
                continue
            n = s[len(TAG) :]
            if not allowed(n):
                continue
            v = self.string(val)
            if re.fullmatch("-?[0-9]{1,8}", v):
                result[n] = (48 + 24 * i, v)
        if not result:
            raise ValueError("Chưa có chỉ số trong save")
        self.identity = dic, arr
        return dict(
            sorted(
                result.items(),
                key=lambda it: list(LABEL).index(it[0]) if it[0] in LABEL else 100,
            )
        )

    def set(self, n, offset, v):
        if not allowed(n) or not re.fullmatch("[0-9]{1,8}", v):
            raise ValueError("Nhập số nguyên từ 0 đến 99999")
        dic, arr = self.root()
        if (dic, arr) != self.identity:
            raise ValueError("Bảng vừa thay đổi, hãy thử lại")
        p = arr + offset
        x = self.q(p)
        if self.string(self.q(p - 8)) != TAG + n:
            raise ValueError("Chỉ số đã chuyển vị trí")
        old = self.string(x)
        if old == v:
            return
        if not re.fullmatch("-?[0-9]{1,8}", old):
            raise ValueError("Dữ liệu không hợp lệ")
        if len(v) > max(5, len(old)):
            raise ValueError(
                "Chuỗi hiện tại chỉ đủ chỗ cho " + str(max(5, len(old))) + " chữ số."
            )
        raw = struct.pack("<I", len(v)) + (v + "\0").encode("utf-16le")
        if self.q(p) != x or self.root() != (dic, arr):
            raise ValueError("Đang đổi cảnh")
        if (
            not K.WriteProcessMemory(self.h, P(x + 16), raw, len(raw), None)
            or self.string(x) != v
        ):
            raise ValueError("Không ghi được " + n)


def export(rows, path):
    root = ET.Element("CheatTable", CheatEngineTableVersion="45")
    entries = ET.SubElement(root, "CheatEntries")
    for i, (n, (offset, value)) in enumerate(rows.items()):
        e = ET.SubElement(entries, "CheatEntry")
        for field, val in [
            ("ID", i),
            ("Description", '"' + label(n) + " / " + n + '"'),
            ("VariableType", "String"),
            ("Length", len(value)),
            ("Unicode", 1),
            ("CodePage", 0),
            ("ZeroTerminate", 1),
            ("Address", "GameAssembly.dll+1A53630"),
        ]:
            ET.SubElement(e, field).text = str(val)
        chain = ET.SubElement(e, "Offsets")
        for off in (20, offset, 24, 64, 32, 0, 184):
            ET.SubElement(chain, "Offset").text = f"{off:X}"
    ET.SubElement(root, "UserdefinedSymbols")
    ET.indent(root)
    raw = (
        (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            + ET.tostring(root, encoding="unicode").replace(" />", "/>")
            + "\n"
        )
        .replace("\n", "\r\n")
        .encode()
    )
    if not path.exists() or path.read_bytes() != raw:
        previous = path.read_bytes() if path.exists() else None
        tmp = path.with_suffix(".CT.tmp")
        tmp.write_bytes(raw)
        os.replace(tmp, path)


TABLE = HERE / "RE2-Fixed.CT"


class Panel:
    def __init__(self, w):
        self.w = w
        w.title("RE2   •   I Rise Alone")
        w.geometry("740x650")
        w.minsize(710, 510)
        w.configure(bg="#101d30")
        w.option_add("*Font", "{Segoe UI} 10")
        self.g = None
        self.controls = {}
        self.last = None
        self.layout = None
        self.tick = 0
        self.started = time.time()
        self.status = tk.StringVar(value="Đang tìm game…")
        self.notice = tk.StringVar(
            value="Chọn Giữ để khóa số hoặc Sàn để chỉ bù khi bị trừ."
        )

        def text(parent, s, fg, size, bold=False):
            return tk.Label(
                parent,
                text=s,
                bg="#101d30",
                fg=fg,
                font=("Segoe UI", size, "bold" if bold else "normal"),
            )

        head = tk.Frame(w, bg="#101d30")
        head.pack(fill="x", padx=23, pady=(17, 3))
        text(head, "RE2   /   I Rise Alone", "#f4f7fb", 18, True).pack(side="left")
        text(head, "", "#65e2c3", 10).pack(side="right")
        head.winfo_children()[-1].config(textvariable=self.status)
        text(
            w,
            "BẢNG CHỈ SỐ    •    Chỉ hiện các giá trị đã có trong bản lưu",
            "#b0c5dd",
            10,
        ).pack(anchor="w", padx=24, pady=(0, 13))
        footer = tk.Frame(w, bg="#101d30")
        footer.pack(side="bottom", fill="x", padx=22, pady=(9, 15))
        bar = tk.Frame(footer, bg="#101d30")
        bar.pack(fill="x")
        for title, fn in [
            ("Action 20 + Áp lực 0", self.combo),
            ("Tăng chỉ số", self.boost),
            ("Bỏ mọi khóa", self.clear),
            ("Xuất .CT", self.save),
        ]:
            ttk.Button(bar, text=title, command=fn, padding=(10, 5)).pack(
                side="left", padx=(0, 7)
            )
        text(footer, "Đóng cửa sổ để dừng khóa.", "#aebfd4", 10).pack(
            anchor="w", pady=(8, 0)
        )
        msg = text(footer, "", "#78e8cb", 10)
        msg.config(textvariable=self.notice)
        msg.pack(anchor="w")
        box = tk.Frame(w, bg="white")
        box.pack(fill="both", expand=True, padx=21)
        cv = tk.Canvas(box, bg="white", highlightthickness=0)
        sc = ttk.Scrollbar(box, orient="vertical", command=cv.yview)
        sc.pack(side="right", fill="y")
        cv.configure(yscrollcommand=sc.set)
        cv.pack(fill="both", expand=True)
        self.frame = tk.Frame(cv, bg="white")
        item = cv.create_window((0, 0), window=self.frame, anchor="nw")
        cv.bind("<Configure>", lambda e: cv.itemconfigure(item, width=e.width))
        self.frame.bind(
            "<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all"))
        )
        w.bind_all(
            "<MouseWheel>",
            lambda e: (
                cv.yview_scroll(-int(e.delta / 120), "units")
                if self.frame.winfo_height() > cv.winfo_height()
                else None
            ),
        )
        self.loop()

    def build(self):
        f = self.frame
        prev = self.controls
        self.controls = {}
        for child in f.winfo_children():
            child.destroy()
        f.columnconfigure(0, weight=1)
        for j, s in enumerate(["Chỉ số", "Hiện tại", "Đặt số", "Chế độ", ""]):
            tk.Label(
                f,
                text=s,
                bg="#dce7f2",
                fg="#26435d",
                font=("Segoe UI", 10, "bold"),
                anchor="w",
                padx=12,
                pady=8,
            ).grid(row=0, column=j, sticky="ew")
        for i, (n, (off, v)) in enumerate(self.rows.items(), 1):
            bg = "white" if i % 2 else "#f1f5f9"
            cur, val, mode = prev.get(
                n, (tk.StringVar(), tk.StringVar(value=v), tk.StringVar(value="Tắt"))
            )
            self.controls[n] = (cur, val, mode)
            tk.Label(
                f, text=label(n), bg=bg, anchor="w", padx=12, pady=10, fg="#193450"
            ).grid(row=i, column=0, sticky="nsew")
            tk.Label(
                f,
                textvariable=cur,
                bg=bg,
                fg="#006757",
                font=("Consolas", 11, "bold"),
                width=10,
            ).grid(row=i, column=1, sticky="nsew")
            entry = ttk.Entry(f, textvariable=val, width=10, justify="center")
            entry.grid(row=i, column=2, padx=10)
            entry.bind("<Return>", lambda e, n=n: self.apply(n))
            cb = ttk.Combobox(
                f,
                values=("Tắt", "Giữ", "Sàn"),
                textvariable=mode,
                state="readonly",
                width=7,
            )
            cb.grid(row=i, column=3, padx=10)
            cb.bind("<<ComboboxSelected>>", lambda e, n=n: self.arm(n))
            ttk.Button(f, text="Áp dụng", command=lambda n=n: self.apply(n)).grid(
                row=i, column=4, padx=12
            )

    def clear(self):
        for cur, val, m in self.controls.values():
            m.set("Tắt")
        self.notice.set("Đã dừng khóa. Giá trị trong game được giữ nguyên.")

    def arm(self, n):
        cur, val, m = self.controls[n]
        if m.get() == "Tắt":
            return
        if not self.apply(n, True):
            m.set("Tắt")
        else:
            self.notice.set(label(n) + "  •  " + m.get() + " " + val.get())

    def apply(self, n, auto=False):
        cur, val, m = self.controls[n]
        try:
            target = val.get().strip()
            if not re.fullmatch("[0-9]{1,8}", target):
                raise ValueError("Nhập số nguyên không âm.")
            target = str(int(target))
            off, v = self.rows[n]
            if not (auto and m.get() == "Sàn" and int(v) >= int(target)):
                self.g.set(n, off, target)
            self.limits[n] = target
            if not auto:
                self.notice.set("Đã áp dụng • " + label(n))
            return True
        except (OSError, ValueError) as ex:
            self.notice.set(str(ex))
            return False

    def boost(self):
        for n, (off, v) in self.rows.items():
            if n in (
                "Stamina",
                "Wisdom",
                "Charm",
                "CapacityForLiquor",
                "Morality",
                "Money",
            ) or n.endswith("avorability"):
                target = "99999" if n == "Money" else "99"
                if int(v) < int(target):
                    _, val, m = self.controls[n]
                    val.set(target)
                    self.apply(n)

    def combo(self):
        for n, v in [("Execution", "20"), ("Pressure", "0")]:
            if n in self.controls:
                _, val, m = self.controls[n]
                val.set(v)
                m.set("Giữ")
                self.arm(n)

    def save(self):
        if not self.controls:
            return
        try:
            export(self.g.rows(), TABLE)
            self.notice.set(
                "Đã xuất RE2-Fixed.CT cạnh trainer. Mở lại bảng trong Cheat Engine."
            )
        except (ValueError, OSError) as e:
            self.notice.set(str(e))

    def loop(self):
        delay = 140
        try:
            if not self.g:
                self.g = Game()
            flag = HERE / "stop-action.flag"
            if flag.exists() and flag.stat().st_mtime > self.started:
                self.started = time.time()
                if "Execution" in self.controls:
                    self.controls["Execution"][2].set("Tắt")
            rows = self.g.rows()
            dic = self.g.identity[0]
            if self.last != dic:
                self.clear()
                self.controls = {}
                self.last = dic
                self.limits = {}
                self.notice.set(
                    "Giữ = khóa đúng số    •    Sàn = chỉ bù khi thấp hơn    •    Áp dụng = ghi số mới"
                )
            self.rows = rows
            if list(rows) != list(self.controls):
                self.build()
            self.status.set(f"●   Đã kết nối   /   {self.g.pid}")
            for n, (off, v) in rows.items():
                cur, _, mode = self.controls[n]
                cur.set(v)
                target = self.limits.get(n)
                if target and (
                    (mode.get() == "Giữ" and v != target)
                    or (mode.get() == "Sàn" and int(v) < int(target))
                ):
                    try:
                        self.g.set(n, off, target)
                    except ValueError as err:
                        mode.set("Tắt")
                        self.notice.set(str(err))
            layout = [(n, o, len(v)) for n, (o, v) in rows.items()]
            if layout != self.layout:
                try:
                    export(rows, TABLE)
                    self.layout = layout
                except OSError:
                    self.notice.set(
                        "Không ghi được .CT. Hãy đặt trainer trong thư mục có quyền ghi."
                    )
            if self.tick == 0 and "--active" in sys.argv:
                self.combo()
                self.boost()
            self.tick += 1
        except (ValueError, OSError) as err:
            if self.g:
                self.g.close()
                self.g = None
            self.status.set(str(err))
            delay = 1200
            if self.controls:
                self.controls = {}
                self.rows = {}
                self.last = None
                self.build()
                self.notice.set("Tạm dừng tất cả khóa. Vào bản đồ rồi chọn lại chế độ.")
        self.w.after(delay, self.loop)


if __name__ == "__main__":
    K.CreateMutexW.restype = P
    mutex = K.CreateMutexW(None, False, "Local\\RE2RiseAloneStatsPanel")
    if c.get_last_error() == 183:
        from tkinter import messagebox

        messagebox.showinfo(
            "RE2", "Trainer đang chạy. Hãy chọn cửa sổ RE2 trên thanh tác vụ."
        )
        sys.exit()
    root = tk.Tk()
    app = Panel(root)
    root.mainloop()
