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


TEXT = {
    "Giữ vật phẩm": ("Keep items", "Giữ vật phẩm", "消耗品不减"),
    "Dùng vật phẩm tiêu hao mà không mất số lượng.": (
        "Keep consumables when used.",
        "Dùng vật phẩm tiêu hao mà không mất số lượng.",
        "使用消耗品时不减少数量。",
    ),
    "Không áp dụng cho bán đồ, giao nhiệm vụ hoặc QTE.": (
        "Does not cover sales, quest hand-ins or QTE items.",
        "Không áp dụng cho bán đồ, giao nhiệm vụ hoặc QTE.",
        "不适用于出售、任务上交或 QTE 道具。",
    ),
    "Mod vẫn bật khi đóng trainer. Nên dùng ô lưu riêng.": (
        "Stays active after closing the trainer. Use a separate save.",
        "Mod vẫn bật khi đóng trainer. Nên dùng ô lưu riêng.",
        "关闭修改器后仍生效。建议另存存档。",
    ),
    "Đã bật giữ vật phẩm.": (
        "Keep items enabled.",
        "Đã bật giữ vật phẩm.",
        "已开启消耗品不减。",
    ),
    "Đã tắt giữ vật phẩm.": (
        "Keep items disabled.",
        "Đã tắt giữ vật phẩm.",
        "已关闭消耗品不减。",
    ),
    "Action": ("Action", "Action", "行动力"),
    "Tiền": ("Money", "Tiền", "金钱"),
    "Thể lực": ("Stamina", "Thể lực", "体能"),
    "Trí tuệ": ("Intelligence", "Trí tuệ", "智慧"),
    "Sức hút": ("Charm", "Sức hút", "魅力"),
    "Đạo đức": ("Morality", "Đạo đức", "道德"),
    "Áp lực": ("Pressure", "Áp lực", "压力"),
    "Tửu lượng": ("Alcohol tolerance", "Tửu lượng", "酒量"),
    "Giới hạn áp lực": ("Pressure limit", "Giới hạn áp lực", "压力上限"),
    "Trần áp lực": ("Pressure cap", "Trần áp lực", "压力上限值"),
    "Giới hạn Action": ("Action cap", "Giới hạn Action", "行动力上限"),
    "Hồi Action": ("Action recovery", "Hồi Action", "行动力恢复"),
    "Điểm kỹ năng": ("Skill points", "Điểm kỹ năng", "技能点"),
    "Điểm kỹ năng (2)": ("Skill points (2)", "Điểm kỹ năng (2)", "技能点 (2)"),
    "Máu nhân vật": ("Player HP", "Máu nhân vật", "生命值"),
    "Máu tạm thời": ("Temporary HP", "Máu tạm thời", "临时生命值"),
    "Tiền phụ": ("Secondary money", "Tiền phụ", "备用金钱"),
    "Điểm kỹ năng tạm thời": (
        "Temporary skill points",
        "Điểm kỹ năng tạm thời",
        "临时技能点",
    ),
    "Tỷ lệ tửu lượng": ("Tolerance ratio", "Tỷ lệ tửu lượng", "酒量比例"),
    "Tửu lượng tạm thời": ("Temporary tolerance", "Tửu lượng tạm thời", "临时酒量"),
    "Thiện cảm · ": ("Affinity · ", "Thiện cảm · ", "好感度 · "),
    "Đã dừng khóa. Giá trị trong game được giữ nguyên.": (
        "Locks stopped. Current values retained.",
        "Đã dừng khóa. Giá trị trong game được giữ nguyên.",
        "已解除锁定，保留当前数值。",
    ),
    "Tắt": ("Off", "Tắt", "关闭"),
    "Giữ": ("Lock", "Giữ", "锁定"),
    "Sàn": ("Floor", "Sàn", "下限"),
    "Trainer đang chạy. Hãy chọn cửa sổ RE2 trên thanh tác vụ.": (
        "Trainer already running. Select RE2 on the taskbar.",
        "Trainer đang chạy. Hãy chọn cửa sổ RE2 trên thanh tác vụ.",
        "修改器已运行，请在任务栏选择 RE2。",
    ),
    "Đang chờ mở game": ("Waiting for game", "Đang chờ mở game", "等待启动游戏"),
    "Đang chờ GameAssembly": (
        "Waiting for GameAssembly",
        "Đang chờ GameAssembly",
        "等待 GameAssembly",
    ),
    "Không thể kết nối game": (
        "Cannot connect",
        "Không thể kết nối game",
        "无法连接游戏",
    ),
    "Đang chờ vào bản đồ": ("Waiting for map", "Đang chờ vào bản đồ", "等待进入地图"),
    "Không nhận diện được bản game": (
        "Unsupported game version",
        "Không nhận diện được bản game",
        "不支持此游戏版本",
    ),
    "Đang chờ tải save": ("Waiting for save", "Đang chờ tải save", "等待读档"),
    "Đang chờ bảng chỉ số": (
        "Waiting for stats",
        "Đang chờ bảng chỉ số",
        "等待属性数据",
    ),
    "Đang tải dữ liệu": ("Loading data", "Đang tải dữ liệu", "正在加载数据"),
    "Chưa có chỉ số trong save": (
        "No stats yet",
        "Chưa có chỉ số trong save",
        "存档暂无属性",
    ),
    "Nhập số nguyên từ 0 đến 99999": (
        "Enter up to eight digits",
        "Nhập số nguyên từ 0 đến 99999",
        "最多输入八位数字",
    ),
    "Bảng vừa thay đổi, hãy thử lại": (
        "Stats changed. Try again.",
        "Bảng vừa thay đổi, hãy thử lại",
        "属性已变化，请重试。",
    ),
    "Chỉ số đã chuyển vị trí": (
        "Stat location changed",
        "Chỉ số đã chuyển vị trí",
        "属性位置已变化",
    ),
    "Dữ liệu không hợp lệ": ("Invalid data", "Dữ liệu không hợp lệ", "数据无效"),
    "Đang đổi cảnh": ("Scene changing", "Đang đổi cảnh", "正在切换场景"),
    "Đang tìm game…": ("Looking for game…", "Đang tìm game…", "正在查找游戏…"),
    "Chọn Giữ để khóa số hoặc Sàn để chỉ bù khi bị trừ.": (
        "Lock fixes a value. Floor refills it below a minimum.",
        "Chọn Giữ để khóa số hoặc Sàn để chỉ bù khi bị trừ.",
        "锁定保持数值，下限仅在数值过低时补足。",
    ),
    "Action 20 + Áp lực 0": (
        "Action 20 + Pressure 0",
        "Action 20 + Áp lực 0",
        "行动力 20 + 压力 0",
    ),
    "Tăng chỉ số": ("Boost stats", "Tăng chỉ số", "提升属性"),
    "Bỏ mọi khóa": ("Unlock all stats", "Bỏ mọi khóa", "解除全部锁定"),
    "Xuất .CT": ("Export .CT", "Xuất .CT", "导出 .CT"),
    "Chỉ số": ("Stat", "Chỉ số", "属性"),
    "Hiện tại": ("Current", "Hiện tại", "当前值"),
    "Đặt số": ("Target", "Đặt số", "目标值"),
    "Chế độ": ("Mode", "Chế độ", "模式"),
    "Đã xuất RE2-Fixed.CT cạnh trainer. Mở lại bảng trong Cheat Engine.": (
        "Saved RE2-Fixed.CT beside the trainer. Reopen it in Cheat Engine.",
        "Đã xuất RE2-Fixed.CT cạnh trainer. Mở lại bảng trong Cheat Engine.",
        "已导出 RE2-Fixed.CT，请在 Cheat Engine 中重新打开。",
    ),
    " chữ số.": (" digits.", " chữ số.", " 位。"),
    "Không ghi được ": ("Cannot write ", "Không ghi được ", "无法写入 "),
    "BẢNG CHỈ SỐ    •    Chỉ hiện các giá trị đã có trong bản lưu": (
        "STATS    •    Only values present in your save appear here",
        "BẢNG CHỈ SỐ    •    Chỉ hiện các giá trị đã có trong bản lưu",
        "属性面板    •    仅显示存档中已有的数值",
    ),
    "Đóng cửa sổ để dừng khóa.": (
        "Close to stop stat locks.",
        "Đóng cửa sổ để dừng khóa.",
        "关闭窗口即可停止属性锁定。",
    ),
    "Nhập số nguyên không âm.": (
        "Enter a nonnegative integer.",
        "Nhập số nguyên không âm.",
        "请输入非负整数。",
    ),
    "Giữ = khóa đúng số    •    Sàn = chỉ bù khi thấp hơn    •    Áp dụng = ghi số mới": (
        "Lock = fixed value    •    Floor = minimum    •    Apply = write once",
        "Giữ = khóa đúng số    •    Sàn = chỉ bù khi thấp hơn    •    Áp dụng = ghi số mới",
        "锁定 = 固定数值    •    下限 = 最低值    •    应用 = 写入一次",
    ),
    "●   Đã kết nối   /   ": (
        "●   Connected   /   ",
        "●   Đã kết nối   /   ",
        "●   已连接   /   ",
    ),
    "Chuỗi hiện tại chỉ đủ chỗ cho ": (
        "Current limit is ",
        "Chuỗi hiện tại chỉ đủ chỗ cho ",
        "当前最多可输入 ",
    ),
    "Đã áp dụng • ": ("Applied • ", "Đã áp dụng • ", "已应用 • "),
    "Tạm dừng tất cả khóa. Vào bản đồ rồi chọn lại chế độ.": (
        "Locks paused. Return to the map and reselect a mode.",
        "Tạm dừng tất cả khóa. Vào bản đồ rồi chọn lại chế độ.",
        "锁定已暂停，请回到地图重新选择模式。",
    ),
    "Áp dụng": ("Apply", "Áp dụng", "应用"),
    "Không ghi được .CT. Hãy đặt trainer trong thư mục có quyền ghi.": (
        "Cannot save .CT. Move trainer to a writable folder.",
        "Không ghi được .CT. Hãy đặt trainer trong thư mục có quyền ghi.",
        "无法写入 .CT，请使用可写目录。",
    ),
    "Que cay": ("Spicy strip", "Que cay", "辣条"),
    "Thoát game trước khi đổi mod.": (
        "Close the game before changing this mod.",
        "Thoát game trước khi đổi mod.",
        "请先退出游戏再更改模组。",
    ),
    "Chọn tệp chạy game": (
        "Select game executable",
        "Chọn tệp chạy game",
        "选择游戏程序",
    ),
    "Bật mod": ("Enable", "Bật mod", "开启模组"),
    "Tắt mod": ("Disable", "Tắt mod", "关闭模组"),
    "Tiền mỗi lần dùng Que cay (1 – 50.000.000)": (
        "Money per spicy strip (1 – 50,000,000)",
        "Tiền mỗi lần dùng Que cay (1 – 50.000.000)",
        "每次使用辣条获得的金钱（1 – 50,000,000）",
    ),
    "Tắt khóa tiền trước khi dùng. Mod vẫn bật khi đóng trainer.": (
        "Turn off money locks before use. This mod persists after closing.",
        "Tắt khóa tiền trước khi dùng. Mod vẫn bật khi đóng trainer.",
        "使用前请解除金钱锁定。关闭修改器后此模组仍生效。",
    ),
    "Dùng ô lưu riêng. Mức 50 triệu chưa được thử trong game.": (
        "Use a separate save. 50 million is untested in game.",
        "Dùng ô lưu riêng. Mức 50 triệu chưa được thử trong game.",
        "请另存存档。五千万尚未经过游戏内测试。",
    ),
    "Đã tắt mod Que cay.": (
        "Spicy strip mod disabled.",
        "Đã tắt mod Que cay.",
        "辣条模组已关闭。",
    ),
    "Đã đặt tiền mỗi lần dùng Que cay": (
        "Money per spicy strip set to",
        "Đã đặt tiền mỗi lần dùng Que cay",
        "辣条每次使用金额已设为",
    ),
    "Tệp game không khớp. Hãy gỡ mod tiền cũ nếu có.": (
        "Unsupported files. Disable any previous money mod first.",
        "Tệp game không khớp. Hãy gỡ mod tiền cũ nếu có.",
        "文件不匹配。请先关闭旧版金钱模组。",
    ),
    "Kiểm tra bản sao lưu thất bại.": (
        "Backup verification failed.",
        "Kiểm tra bản sao lưu thất bại.",
        "备份校验失败。",
    ),
    "Chỉ nhập số nguyên từ 1 đến 50.000.000.": (
        "Enter a whole number from 1 to 50,000,000.",
        "Chỉ nhập số nguyên từ 1 đến 50.000.000.",
        "请输入 1 到 50,000,000 之间的整数。",
    ),
}
language = {0x2A: 1, 0x04: 2}.get(
    c.windll.kernel32.GetUserDefaultUILanguage() & 1023, 0
)


def tr(key):
    return TEXT[key][language]


def label(n):
    if n in LABEL:
        return tr(LABEL[n]) if LABEL[n] in TEXT else LABEL[n]
    return tr("Thiện cảm · ") + n.split("avorability")[0].removesuffix("F")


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
            raise ValueError(tr("Đang chờ mở game"))
        self.base = snapshot(self.pid).get("gameassembly.dll")
        if not self.base:
            raise ValueError(tr("Đang chờ GameAssembly"))
        self.h = P(K.OpenProcess(0x438, 0, self.pid))
        if not self.h:
            raise ValueError(tr("Không thể kết nối game"))
        self.identity = None

    def close(self):
        if self.h:
            K.CloseHandle(self.h)
            self.h = None

    def read(self, a, n):
        buf = c.create_string_buffer(n)
        if a < 65536 or not K.ReadProcessMemory(self.h, P(a), buf, n, None):
            raise ValueError(tr("Đang chờ vào bản đồ"))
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
            raise ValueError(tr("Không nhận diện được bản game"))
        save = q(manager + 32)
        if self.kind(save) != b"SavedData":
            raise ValueError(tr("Đang chờ tải save"))
        dic = q(save + 64)
        arr = q(dic + 24)
        if (
            self.kind(dic) != b"Dictionary" + bytes([96]) + b"2"
            or self.kind(arr) != b"Entry[]"
        ):
            raise ValueError(tr("Đang chờ bảng chỉ số"))
        return dic, arr

    def rows(self):
        dic, arr = self.root()
        count = int.from_bytes(self.read(dic + 32, 4), "little")
        if not 0 < count <= min(100000, self.q(arr + 24)):
            raise ValueError(tr("Đang tải dữ liệu"))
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
            raise ValueError(tr("Chưa có chỉ số trong save"))
        self.identity = dic, arr
        return dict(
            sorted(
                result.items(),
                key=lambda it: list(LABEL).index(it[0]) if it[0] in LABEL else 100,
            )
        )

    def set(self, n, offset, v):
        if not allowed(n) or not re.fullmatch("[0-9]{1,8}", v):
            raise ValueError(tr("Nhập số nguyên từ 0 đến 99999"))
        dic, arr = self.root()
        if (dic, arr) != self.identity:
            raise ValueError(tr("Bảng vừa thay đổi, hãy thử lại"))
        p = arr + offset
        x = self.q(p)
        if self.string(self.q(p - 8)) != TAG + n:
            raise ValueError(tr("Chỉ số đã chuyển vị trí"))
        old = self.string(x)
        if old == v:
            return
        if not re.fullmatch("-?[0-9]{1,8}", old):
            raise ValueError(tr("Dữ liệu không hợp lệ"))
        if len(v) > max(5, len(old)):
            raise ValueError(
                tr("Chuỗi hiện tại chỉ đủ chỗ cho ")
                + str(max(5, len(old)))
                + tr(" chữ số.")
            )
        raw = struct.pack("<I", len(v)) + (v + "\0").encode("utf-16le")
        if self.q(p) != x or self.root() != (dic, arr):
            raise ValueError(tr("Đang đổi cảnh"))
        if (
            not K.WriteProcessMemory(self.h, P(x + 16), raw, len(raw), None)
            or self.string(x) != v
        ):
            raise ValueError(tr("Không ghi được ") + n)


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
        tmp = path.with_suffix(".CT.tmp")
        tmp.write_bytes(raw)
        os.replace(tmp, path)


TABLE = HERE / "RE2-Fixed.CT"


class Panel:
    def __init__(self, w):
        self.w = w
        w.title("RE2   •   I Rise Alone   v1.0.0")
        w.geometry("940x650")
        w.minsize(900, 510)
        w.configure(bg="#101d30")
        w.option_add("*Font", "{Segoe UI} 10")
        self.g = None
        self.controls = {}
        self.last = None
        self.layout = None
        self.tick = 0
        self.started = time.time()
        self.status = tk.StringVar(value=tr("Đang tìm game…"))
        self.notice = tk.StringVar(
            value=tr("Chọn Giữ để khóa số hoặc Sàn để chỉ bù khi bị trừ.")
        )

        self.rows = {}
        self.render(w)
        self.loop()

    def render(self, w):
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
        picker = ttk.Combobox(
            head,
            values=["English", "Tiếng Việt", "简体中文"],
            width=12,
            state="readonly",
        )
        picker.current(language)
        picker.pack(side="right", padx=(10, 0))
        picker.bind("<<ComboboxSelected>>", lambda e: self.switch(picker.current()))
        text(head, "", "#65e2c3", 10).pack(side="right")
        head.winfo_children()[-1].config(textvariable=self.status)
        text(
            w,
            tr("BẢNG CHỈ SỐ    •    Chỉ hiện các giá trị đã có trong bản lưu"),
            "#b0c5dd",
            10,
        ).pack(anchor="w", padx=24, pady=(0, 13))
        footer = tk.Frame(w, bg="#101d30")
        footer.pack(side="bottom", fill="x", padx=22, pady=(9, 15))
        bar = tk.Frame(footer, bg="#101d30")
        bar.pack(fill="x")
        for title, fn in [
            (tr("Action 20 + Áp lực 0"), self.combo),
            (tr("Tăng chỉ số"), self.boost),
            (tr("Bỏ mọi khóa"), self.clear),
            (tr("Xuất .CT"), self.save),
            (tr("Que cay"), self.reward),
            (tr("Giữ vật phẩm"), lambda: self.reward(True)),
        ]:
            ttk.Button(bar, text=title, command=fn, padding=(5, 5)).pack(
                side="left", padx=(0, 7)
            )
        text(footer, tr("Đóng cửa sổ để dừng khóa."), "#aebfd4", 10).pack(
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

    def build(self):
        f = self.frame
        prev = self.controls
        self.controls = {}
        for child in f.winfo_children():
            child.destroy()
        f.columnconfigure(0, weight=1)
        for j, s in enumerate(
            [tr("Chỉ số"), tr("Hiện tại"), tr("Đặt số"), tr("Chế độ"), ""]
        ):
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
                n,
                (tk.StringVar(), tk.StringVar(value=v), tk.StringVar(value=tr("Tắt"))),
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
                values=(tr("Tắt"), tr("Giữ"), tr("Sàn")),
                textvariable=mode,
                state="readonly",
                width=7,
            )
            cb.grid(row=i, column=3, padx=10)
            cb.bind("<<ComboboxSelected>>", lambda e, n=n: self.arm(n))
            ttk.Button(f, text=tr("Áp dụng"), command=lambda n=n: self.apply(n)).grid(
                row=i, column=4, padx=12
            )

    def switch(self, index):
        global language
        if index == language:
            return
        modes = [tr("Tắt"), tr("Giữ"), tr("Sàn")]
        choices = [(m, modes.index(m.get())) for _, _, m in self.controls.values()]
        language = index
        for m, i in choices:
            m.set([tr("Tắt"), tr("Giữ"), tr("Sàn")][i])
        for child in self.w.winfo_children():
            child.destroy()
        self.notice.set(tr("Đóng cửa sổ để dừng khóa."))
        self.status.set(tr("Đang tìm game…"))
        self.layout = None
        self.render(self.w)
        self.build()

    def reward(self, items=False):
        from tkinter import filedialog, messagebox
        import money

        win = tk.Toplevel(self.w)
        win.title(tr("Giữ vật phẩm" if items else "Que cay"))
        win.transient(self.w)
        win.grab_set()
        box = ttk.Frame(win, padding=18)
        box.pack()
        for s in (
            [
                "Thoát game trước khi đổi mod.",
                "Dùng vật phẩm tiêu hao mà không mất số lượng.",
                "Không áp dụng cho bán đồ, giao nhiệm vụ hoặc QTE.",
                "Mod vẫn bật khi đóng trainer. Nên dùng ô lưu riêng.",
            ]
            if items
            else [
                "Thoát game trước khi đổi mod.",
                "Tắt khóa tiền trước khi dùng. Mod vẫn bật khi đóng trainer.",
                "Dùng ô lưu riêng. Mức 50 triệu chưa được thử trong game.",
                "Tiền mỗi lần dùng Que cay (1 – 50.000.000)",
            ]
        ):
            ttk.Label(box, text=tr(s)).pack(anchor="w", pady=4)
        field = ttk.Combobox(
            box, values=["5000000", "10000000", "25000000", "50000000"]
        )
        field.set("5000000")
        if not items:
            field.pack(fill="x", pady=8)

        def check():
            procs = snapshot()
            if not procs or GAME in procs:
                raise ValueError("running")

        def run(on):
            try:
                check()
                v = field.get().strip()
                if (
                    on
                    and not items
                    and (
                        not re.fullmatch("[0-9]{1,8}", v) or not 1 <= int(v) <= 50000000
                    )
                ):
                    raise ValueError("number")
                path = filedialog.askopenfilename(
                    parent=win,
                    title=tr("Chọn tệp chạy game"),
                    filetypes=[("RE2", GAME)],
                )
                if not path:
                    return
                if Path(path).name != GAME:
                    raise ValueError("unsupported")
                win.config(cursor="watch")
                win.update_idletasks()
                if items:
                    money.update(Path(path).parent, None, check, keep=on)
                    msg = tr("Đã bật giữ vật phẩm." if on else "Đã tắt giữ vật phẩm.")
                else:
                    money.update(Path(path).parent, int(v) if on else 0, check)
                    msg = (
                        tr("Đã đặt tiền mỗi lần dùng Que cay")
                        + "  "
                        + format(int(v), ",")
                        if on
                        else tr("Đã tắt mod Que cay.")
                    )
                self.notice.set(msg)
                messagebox.showinfo("RE2", msg, parent=win)
                win.destroy()
            except Exception as e:
                win.config(cursor="")
                messages = {
                    "running": "Thoát game trước khi đổi mod.",
                    "unsupported": "Tệp game không khớp. Hãy gỡ mod tiền cũ nếu có.",
                    "backup": "Kiểm tra bản sao lưu thất bại.",
                    "number": "Chỉ nhập số nguyên từ 1 đến 50.000.000.",
                }
                messagebox.showerror(
                    "RE2",
                    tr(messages[str(e)])
                    if str(e) in messages
                    else str(e) or type(e).__name__,
                    parent=win,
                )

        ttk.Button(box, text=tr("Bật mod"), command=lambda: run(True)).pack(
            side="left", expand=True, fill="x"
        )
        ttk.Button(box, text=tr("Tắt mod"), command=lambda: run(False)).pack(
            side="right", expand=True, fill="x"
        )

    def clear(self):
        for cur, val, m in self.controls.values():
            m.set(tr("Tắt"))
        self.notice.set(tr("Đã dừng khóa. Giá trị trong game được giữ nguyên."))

    def arm(self, n):
        cur, val, m = self.controls[n]
        if m.get() == tr("Tắt"):
            return
        if not self.apply(n, True):
            m.set(tr("Tắt"))
        else:
            self.notice.set(label(n) + "  •  " + m.get() + " " + val.get())

    def apply(self, n, auto=False):
        cur, val, m = self.controls[n]
        try:
            target = val.get().strip()
            if not re.fullmatch("[0-9]{1,8}", target):
                raise ValueError(tr("Nhập số nguyên không âm."))
            target = str(int(target))
            off, v = self.rows[n]
            if not (auto and m.get() == tr("Sàn") and int(v) >= int(target)):
                self.g.set(n, off, target)
            self.limits[n] = target
            if not auto:
                self.notice.set(tr("Đã áp dụng • ") + label(n))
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
                m.set(tr("Giữ"))
                self.arm(n)

    def save(self):
        if not self.controls:
            return
        try:
            export(self.g.rows(), TABLE)
            self.notice.set(
                tr("Đã xuất RE2-Fixed.CT cạnh trainer. Mở lại bảng trong Cheat Engine.")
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
                    self.controls["Execution"][2].set(tr("Tắt"))
            rows = self.g.rows()
            dic = self.g.identity[0]
            if self.last != dic:
                self.clear()
                self.controls = {}
                self.last = dic
                self.limits = {}
                self.notice.set(
                    tr(
                        "Giữ = khóa đúng số    •    Sàn = chỉ bù khi thấp hơn    •    Áp dụng = ghi số mới"
                    )
                )
            self.rows = rows
            if list(rows) != list(self.controls):
                self.build()
            self.status.set(tr("●   Đã kết nối   /   ") + str(self.g.pid))
            for n, (off, v) in rows.items():
                cur, _, mode = self.controls[n]
                cur.set(v)
                target = self.limits.get(n)
                if target and (
                    (mode.get() == tr("Giữ") and v != target)
                    or (mode.get() == tr("Sàn") and int(v) < int(target))
                ):
                    try:
                        self.g.set(n, off, target)
                    except ValueError as err:
                        mode.set(tr("Tắt"))
                        self.notice.set(str(err))
            layout = [(n, o, len(v)) for n, (o, v) in rows.items()]
            if layout != self.layout:
                try:
                    export(rows, TABLE)
                    self.layout = layout
                except OSError:
                    self.notice.set(
                        tr(
                            "Không ghi được .CT. Hãy đặt trainer trong thư mục có quyền ghi."
                        )
                    )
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
                self.notice.set(
                    tr("Tạm dừng tất cả khóa. Vào bản đồ rồi chọn lại chế độ.")
                )
        self.w.after(delay, self.loop)


if __name__ == "__main__":
    K.CreateMutexW.restype = P
    mutex = K.CreateMutexW(None, False, "Local\\RE2RiseAloneStatsPanel")
    if c.get_last_error() == 183:
        from tkinter import messagebox

        messagebox.showinfo(
            "RE2", tr("Trainer đang chạy. Hãy chọn cửa sổ RE2 trên thanh tác vụ.")
        )
        sys.exit()
    root = tk.Tk()
    app = Panel(root)
    root.mainloop()
