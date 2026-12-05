# -*- coding: utf-8 -*-
"""点击设置页「模拟微信消息自测」按钮，验证 设备->后端->落库 全链路。"""
import re
import subprocess
import sys
import time

ADB = r"C:\Program Files\Netease\MuMu\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
MARK = "自测"


def sh(*args):
    return subprocess.run([ADB, "-s", DEV] + list(args),
                          capture_output=True, timeout=30,
                          encoding="utf-8", errors="replace").stdout


def ui_dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")


def center(bounds):
    m = re.findall(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if not m:
        return None
    x1, y1, x2, y2 = map(int, m[0])
    return (x1 + x2) // 2, (y1 + y2) // 2


def main():
    subprocess.run([ADB, "start-server"], capture_output=True, timeout=30)
    time.sleep(1)
    subprocess.run([ADB, "connect", DEV], capture_output=True, timeout=30)
    time.sleep(2)
    # 确保在设置页
    sh("shell", "am", "start", "-n", "com.fanzha.app/.MainActivity")
    time.sleep(3)
    xml = ui_dump()
    if "设置" not in xml:
        print("未找到设置页，退出; dump长度=", len(xml))
        print(xml[:500])
        sys.exit(1)

    # 切到设置 tab（底部导航最后一个）
    tabs = re.findall(r'text="([^"]*)"[^>]*bounds="(\[[^"]*\])"', xml)
    tx, ty = None, None
    for text, b in tabs:
        if text == "设置":
            c = center(b)
            if c:
                tx, ty = c
    if tx:
        sh("shell", "input", "tap", str(tx), str(ty))
        time.sleep(2)

    xml = ui_dump()
    btn = None
    m = re.search(r'text="([^"]*' + MARK + r'[^"]*)"[^>]*bounds="(\[[^"]*\])"', xml)
    if not m:
        # text 可能在 content-desc
        m = re.search(r'content-desc="([^"]*' + MARK + r'[^"]*)"[^>]*bounds="(\[[^"]*\])"', xml)
    if m:
        btn = center(m.group(2))
    else:
        # 滚动找
        sh("shell", "input", "swipe", "540", "1500", "540", "700")
        time.sleep(1.5)
        xml = ui_dump()
        m = re.search(r'text="([^"]*' + MARK + r'[^"]*)"[^>]*bounds="(\[[^"]*\])"', xml)
        if m:
            btn = center(m.group(2))
    if not btn:
        print("未找到自测按钮")
        sys.exit(2)

    print(f"点击自测按钮 at {btn}")
    sh("shell", "input", "tap", str(btn[0]), str(btn[1]))
    time.sleep(20)  # 等上传+检测+落库
    print("已点击并等待 20s，请查库")


if __name__ == "__main__":
    main()
