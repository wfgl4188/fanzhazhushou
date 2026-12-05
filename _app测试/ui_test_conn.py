# -*- coding: utf-8 -*-
"""通过 UI 自动化点击 APP 设置页的「测试连接」按钮，验证模拟器到后端的连通性。"""
import io
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ADB = r"C:\Program Files\Netease\MuMu\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
TMP = r"C:\Users\fgl\Desktop\暑期teamwork\_app测试\_ui"


def adb(*args, capture=True):
    cmd = [ADB, "-s", DEV, *args]
    r = subprocess.run(cmd, capture_output=capture, text=True,
                       errors="replace", timeout=60)
    return (r.stdout or "") + (r.stderr or "")


def dump(tag):
    """dump 当前界面控件树，返回本地 xml 路径"""
    remote = f"/sdcard/ui_{tag}.xml"
    adb("shell", "uiautomator", "dump", remote)
    local = os.path.join(TMP, f"ui_{tag}.xml")
    adb("pull", remote, local)
    return local


def nodes(path):
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return []
    return list(root.iter("node"))


def find(nodes_list, text=None, rid=None):
    for n in nodes_list:
        t = n.attrib.get("text", "")
        r = n.attrib.get("resource-id", "")
        if text and t == text:
            return n
        if rid and rid in r:
            return n
    return None


def center(node):
    m = re.findall(r"\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
    if len(m) != 2:
        return None
    pts = [(int(a), int(b)) for a, b in m]
    (x1, y1), (x2, y2) = pts[0], pts[1]
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap(pt):
    if not pt:
        return False
    adb("shell", "input", "tap", str(pt[0]), str(pt[1]))
    return True


def main():
    os.makedirs(TMP, exist_ok=True)
    print("=" * 60)
    print("APP 设置页「测试连接」自动化验证")
    print("=" * 60)

    adb("start-server")
    time.sleep(1)
    adb("connect", DEV)
    time.sleep(2)
    print("[0] 设备:", adb("shell", "getprop", "ro.product.model").strip()
          or adb("devices").strip().splitlines()[-1])

    # 回到主界面
    adb("shell", "am", "start", "-n", "com.fanzha.app/.MainActivity")
    time.sleep(3)

    # 1. 进入设置页
    p = dump("1")
    ns = nodes(p)
    n = find(ns, text="设置")
    if n is None:  # 英文/其他文案兜底：用 resource-id
        n = find(ns, rid="nav_settings")
    print(f"[1] 定位底部「设置」: {'成功' if n is not None else '失败'}")
    if n is None:
        print("    可用文本:", [x.attrib.get("text") for x in ns if x.attrib.get("text")][:20])
        return
    tap(center(n))
    time.sleep(2)

    # 2. 点击测试连接
    p = dump("2")
    n = find(nodes(p), rid="btn_test_conn")
    print(f"[2] 定位「测试连接」按钮: {'成功' if n is not None else '失败'}")
    if n is None:
        return
    tap(center(n))
    print("    已点击，等待响应…")
    time.sleep(6)

    # 3. 读取结果
    p = dump("3")
    n = find(nodes(p), rid="tv_conn_result")
    print("[3] 连接测试结果:")
    if n is not None:
        print("    " + (n.attrib.get("text", "(空)") or "(空)").replace("\n", "\n    "))
    else:
        print("    未找到结果控件")

    # 4. 顺带读取当前后端地址
    n2 = find(nodes(p), rid="et_server")
    if n2 is not None:
        print(f"[4] 当前后端地址: {n2.attrib.get('text')}")

    # 截图留存
    shot = os.path.join(TMP, "settings_conn.png")
    adb("shell", "screencap", "-p", "/sdcard/conn.png")
    adb("pull", "/sdcard/conn.png", shot)
    print(f"[5] 截图: {shot}")


if __name__ == "__main__":
    main()
