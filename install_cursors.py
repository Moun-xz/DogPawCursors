# -*- coding: utf-8 -*-
"""
汪汪指针 一键安装 / 卸载
    python install_cursors.py --scheme A          # 安装 A · 黄金拉布拉多 并立即生效
    python install_cursors.py --restore-default   # 恢复 Windows 默认指针
安装即写入当前用户注册表并调用 SystemParametersInfo(SPI_SETCURSORS) 立即刷新，无需注销。
"""
import argparse
import ctypes
import os
import shutil
import winreg

SCHEMES = {
    "A": ("DogPawCursors_A", "汪汪指针 · 黄金拉布拉多"),
    "B": ("DogPawCursors_B", "汪汪指针 · 巧克力拉布拉多"),
    "C": ("DogPawCursors_C", "汪汪指针 · 黑色拉布拉多"),
}
REG_MAP = [("Arrow", "arrow.cur"), ("Help", "help.cur"), ("AppStarting", "work.ani"),
           ("Wait", "busy.ani"), ("Crosshair", "cross.cur"), ("IBeam", "text.cur"),
           ("NWPen", "pen.cur"), ("No", "no.cur"), ("SizeNS", "vResize.cur"),
           ("SizeWE", "hResize.cur"), ("SizeNWSE", "d1Resize.cur"), ("SizeNESW", "d2Resize.cur"),
           ("SizeAll", "move.cur"), ("UpArrow", "up.cur"), ("Hand", "link.cur")]
KEY_PATH = r"Control Panel\Cursors"
SPI_SETCURSORS = 0x0057
# SetSystemCursor 的光标槽位（NWPen 无对应槽位，注销/重登后由注册表生效）
OCR_MAP = [("Arrow", "arrow.cur", 32512), ("IBeam", "text.cur", 32513), ("Wait", "busy.ani", 32514),
           ("Crosshair", "cross.cur", 32515), ("UpArrow", "up.cur", 32516),
           ("SizeNWSE", "d1Resize.cur", 32642), ("SizeNESW", "d2Resize.cur", 32643),
           ("SizeWE", "hResize.cur", 32644), ("SizeNS", "vResize.cur", 32645),
           ("SizeAll", "move.cur", 32646), ("No", "no.cur", 32648), ("Hand", "link.cur", 32649),
           ("AppStarting", "work.ani", 32650), ("Help", "help.cur", 42658)]


def apply_cursors(dst=None):
    u32 = ctypes.WinDLL("user32", use_last_error=True)
    # 首选：重载光标 + 广播设置更改（鼠标属性面板同步刷新）
    if not u32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, 0x0003):
        # 降级：某些环境拦截设置广播，仅重载光标，再尽力广播一次
        u32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, 0x0000)
        HWND_BROADCAST, WM_SETTINGCHANGE = 0xFFFF, 0x001A
        u32.SendMessageTimeoutW(HWND_BROADCAST, WM_SETTINGCHANGE, 0, None, 0x0002, 1000, None)
    if dst:
        # 双保险：部分 Win11 上 SPI 返回成功却不真正切换，用 SetSystemCursor 直接替换系统光标表
        n = 0
        for _, fname, ocr in OCR_MAP:
            h = u32.LoadCursorFromFileW(os.path.join(dst, fname))
            if h and u32.SetSystemCursor(h, ocr):
                n += 1
        print(f"SetSystemCursor 即时替换 {n}/{len(OCR_MAP)} 枚（手写笔 NWPen 注销后生效）")


def install(scheme):
    folder, scheme_name = SCHEMES[scheme]
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", folder)
    dst = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
                       "DogPawCursors", folder)
    os.makedirs(dst, exist_ok=True)
    n = 0
    for _, fname in REG_MAP:
        shutil.copy2(os.path.join(src, fname), os.path.join(dst, fname))
        n += 1
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY_PATH) as key:
        for name, fname in REG_MAP:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, os.path.join(dst, fname))
        winreg.SetValueEx(key, None, 0, winreg.REG_SZ, scheme_name)  # 方案显示名
    apply_cursors(dst)
    print(f"已安装「{scheme_name}」：{n} 枚指针（复制到 {dst}）")


def restore_default():
    """恢复系统默认指针：清空注册表方案值 + 从 C:\Windows\Cursors 重新套用系统默认"""
    sys_cursors = os.path.join(os.environ.get("SystemRoot", os.path.join("C:", os.sep, "Windows")), "Cursors")
    defaults = {"Arrow": "aero_arrow.cur", "Help": "aero_helpsel.cur",
                "AppStarting": "aero_working.ani", "Wait": "aero_busy.ani",
                "Crosshair": "cross.cur", "IBeam": "ibeam.cur", "NWPen": "aero_pen.cur",
                "No": "aero_unavail.cur", "SizeNS": "aero_ns.cur", "SizeWE": "aero_ew.cur",
                "SizeNWSE": "aero_nwse.cur", "SizeNESW": "aero_nesw.cur",
                "SizeAll": "aero_move.cur", "UpArrow": "aero_up.cur", "Hand": "aero_link.cur"}
    # SetSystemCursor 的即时还原槽位
    ocr = {"aero_arrow.cur": 32512, "ibeam.cur": 32513, "aero_busy.ani": 32514,
           "cross.cur": 32515, "aero_up.cur": 32516, "aero_nwse.cur": 32642,
           "aero_nesw.cur": 32643, "aero_ew.cur": 32644, "aero_ns.cur": 32645,
           "aero_move.cur": 32646, "aero_unavail.cur": 32648, "aero_link.cur": 32649,
           "aero_working.ani": 32650, "aero_helpsel.cur": 42658}
    u32 = ctypes.WinDLL("user32", use_last_error=True)
    n = 0
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY_PATH) as key:
        for name, fname in REG_MAP:
            src = os.path.join(sys_cursors, defaults.get(name, ""))
            val = src if os.path.exists(src) else ""
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, val)
            if os.path.exists(src):
                h = u32.LoadCursorFromFileW(src)
                ocr_id = ocr.get(defaults.get(name))
                if h and ocr_id:
                    u32.SetSystemCursor(h, ocr_id)
                    n += 1
    winreg.SetValueEx(winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY_PATH), None, 0,
                      winreg.REG_SZ, "Windows 标准(系统方案)")
    print(f"已恢复 Windows 默认指针（{n} 枚立即生效，手写笔 NWPen 注销后生效）")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scheme", default="A", choices=["A", "B", "C"])
    ap.add_argument("--restore-default", action="store_true")
    args = ap.parse_args()
    if args.restore_default:
        restore_default()
    else:
        install(args.scheme)
