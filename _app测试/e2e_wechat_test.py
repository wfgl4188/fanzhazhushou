# -*- coding: utf-8 -*-
"""
微信采集端到端验证：
1) 记录数据库基线（当前最大 id）
2) 清空 logcat
3) 等待用户发送真实微信消息（默认 60s）
4) 抓取 APP 采集/上传日志
5) 对比数据库新增记录，判定端到端是否打通
"""
import io
import subprocess
import sys
import time
from datetime import datetime

import pymysql

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ADB = r"C:\Program Files\Netease\MuMu\nx_main\adb.exe"
DEV = "127.0.0.1:16384"
DB = dict(host="127.0.0.1", port=3306, user="root", password="root",
          database="anti_fraud", charset="utf8mb4")
WAIT = int(sys.argv[1]) if len(sys.argv) > 1 else 60


def adb(*args):
    r = subprocess.run([ADB, "-s", DEV, *args], capture_output=True,
                       text=True, errors="replace", timeout=120)
    return (r.stdout or "") + (r.stderr or "")


def db_query(sql):
    conn = pymysql.connect(**DB)
    try:
        cur = conn.cursor()
        cur.execute(sql)
        return cur.fetchall()
    finally:
        conn.close()


def main():
    print("=" * 68)
    print(f"微信采集端到端验证   开始于 {datetime.now():%H:%M:%S}")
    print("=" * 68)

    adb("start-server")
    time.sleep(1)
    adb("connect", DEV)
    time.sleep(2)

    # 基线
    row = db_query("SELECT COALESCE(MAX(id),0) FROM fraud_messages")
    base_id = row[0][0]
    print(f"\n[基线] 当前最大 id = {base_id}")

    # 清 logcat
    adb("logcat", "-c")
    print("[准备] logcat 已清空")

    # 预检
    bind = "WeChatAccessibilityService" in adb("shell", "dumpsys", "accessibility")
    print(f"[预检] 无障碍服务已绑定: {'是' if bind else '否 ← 异常'}")

    print(f"\n>>> 请在模拟器的微信中，让另一个账号给本机发一条消息（等待 {WAIT} 秒）")
    for i in range(WAIT, 0, -10):
        print(f"    剩余 {i}s ...", flush=True)
        time.sleep(min(10, i))

    # 日志
    log = adb("logcat", "-d", "-s", "WeChatA11y:*", "DetectManager:*",
              "WeChatAccessibility:*")
    print("\n" + "=" * 68)
    print("[日志] 采集/上传相关")
    print("=" * 68)
    lines = [l for l in log.splitlines() if l.strip()]
    if lines:
        for l in lines[-40:]:
            print("  " + l)
    else:
        print("  (无) —— 未捕获到采集日志")

    # 新增记录
    rows = db_query(f"""
        SELECT id, source, sender, LEFT(content,70), risk_level, created_at
        FROM fraud_messages WHERE id > {base_id} ORDER BY id
    """)
    print("\n" + "=" * 68)
    print(f"[结果] 数据库新增 {len(rows)} 条")
    print("=" * 68)
    for r in rows:
        print(f"  #{r[0]} [{r[1]}] {r[2]} | {r[4]} | {r[5]}\n      {r[3]}")

    # 判定
    print("\n" + "=" * 68)
    ok = len(rows) > 0
    print("结论:", "端到端打通 ✔ 微信消息已采集并落库" if ok
          else "未捕获到新消息 ✘")
    if not ok:
        print("  排查建议：")
        print("   1) 微信是否在前台/后台正常运行、消息是否真的到达")
        print("   2) 无障碍服务是否仍绑定（见上方预检）")
        print("   3) 微信通知权限是否开启（设置→通知）")
        print("   4) APP 总开关与微信开关是否打开")
    print("=" * 68)


if __name__ == "__main__":
    main()
