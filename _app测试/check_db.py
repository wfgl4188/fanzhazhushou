# -*- coding: utf-8 -*-
"""查询 fraud_messages 采集结果，用于验证 APP 端到端上传链路。"""
import sys
import io
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import pymysql

CONF = dict(host="127.0.0.1", port=3306, user="root", password="root",
            database="anti_fraud", charset="utf8mb4")


def main():
    conn = pymysql.connect(**CONF)
    cur = conn.cursor()

    print("=" * 70)
    print(f"查询时间: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print("=" * 70)

    # 1. 最近记录
    cur.execute("""
        SELECT id, source, sender, LEFT(content, 60), risk_level, created_at
        FROM fraud_messages ORDER BY id DESC LIMIT 20
    """)
    rows = cur.fetchall()
    print(f"\n[1] 最近 {len(rows)} 条采集记录")
    if rows:
        for r in rows:
            print(f"  #{r[0]:<5} {str(r[1]):<8} {str(r[2])[:14]:<16} "
                  f"[{str(r[4])}] {r[5]}  {r[3]}")
    else:
        print("  (空)")

    # 2. 按来源统计
    cur.execute("SELECT source, COUNT(*) FROM fraud_messages GROUP BY source")
    print("\n[2] 按来源统计")
    for s, c in cur.fetchall():
        print(f"  {str(s):<10} {c}")

    # 3. 总数
    cur.execute("SELECT COUNT(*) FROM fraud_messages")
    print(f"\n[3] 总记录数: {cur.fetchone()[0]}")

    # 4. 最近 5 分钟内新增（判断本次测试是否落库）
    cur.execute("""
        SELECT COUNT(*) FROM fraud_messages
        WHERE created_at >= NOW() - INTERVAL 5 MINUTE
    """)
    print(f"[4] 最近 5 分钟新增: {cur.fetchone()[0]}")

    conn.close()


if __name__ == "__main__":
    main()
