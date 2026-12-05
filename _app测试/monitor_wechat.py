# -*- coding: utf-8 -*-
"""
微信采集持续监听（轮询模式）：
- 记录数据库基线 id
- 每 5 秒轮询一次新增记录，抓到立即输出
- 同时持续抓取采集/上传日志
用法: python monitor_wechat.py [监控秒数]   默认 600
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
DURATION = int(sys.argv[1]) if len(sys.argv) > 1 else 600
POLL = 5


def adb(*args):
    try:
        r = subprocess.run([ADB, "-s", DEV, *args], capture_output=True,
                           text=True, errors="replace", timeout=60)
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return f"<err {e}>"


def query(sql):
    conn = pymysql.connect(**DB)
    try:
        cur = conn.cursor()
        cur.execute(sql)
        return cur.fetchall()
    finally:
        conn.close()


def main():
    print("=" * 68)
    print(f"微信采集持续监听启动  {datetime.now():%H:%M:%S}  时长 {DURATION}s")
    print("=" * 68, flush=True)

    adb("start-server"); time.sleep(1); adb("connect", DEV); time.sleep(2)
    adb("logcat", "-c")

    base_id = query("SELECT COALESCE(MAX(id),0) FROM fraud_messages")[0][0]
    print(f"基线 id = {base_id}", flush=True)

    bind = "WeChatAccessibilityService" in adb("shell", "dumpsys", "accessibility")
    print(f"无障碍服务绑定: {'是' if bind else '否（异常）'}", flush=True)
    print("-" * 68, flush=True)

    end = time.time() + DURATION
    found = 0
    while time.time() < end:
        time.sleep(POLL)
        try:
            rows = query(
                f"SELECT id, source, sender, LEFT(content,80), risk_level, created_at "
                f"FROM fraud_messages WHERE id > {base_id} ORDER BY id"
            )
        except Exception as e:
            print(f"[{datetime.now():%H:%M:%S}] 查询失败: {e}", flush=True)
            continue

        if len(rows) > found:
            for r in rows[found:]:
                print(f"\n>>> [{datetime.now():%H:%M:%S}] 捕获新记录", flush=True)
                print(f"    id=#{r[0]}  source={r[1]}  sender={r[2]}", flush=True)
                print(f"    risk={r[4]}  time={r[5]}", flush=True)
                print(f"    内容: {r[3]}", flush=True)
            found = len(rows)

            log = adb("logcat", "-d", "-s", "WeChatA11y:*", "DetectManager:*")
            lines = [l for l in log.splitlines() if l.strip()]
            if lines:
                print("    --- 相关日志 ---", flush=True)
                for l in lines[-15:]:
                    print("    " + l, flush=True)
            print("-" * 68, flush=True)

    print(f"\n监听结束 {datetime.now():%H:%M:%S}，共捕获 {found} 条新记录", flush=True)
    if found == 0:
        print("未捕获到任何新消息。", flush=True)


if __name__ == "__main__":
    main()
