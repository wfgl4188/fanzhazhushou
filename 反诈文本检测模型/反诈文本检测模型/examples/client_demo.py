# -*- coding: utf-8 -*-
"""Python 调用示例：python examples/client_demo.py"""
import json
import sys

import requests

BASE_URL = "http://127.0.0.1:8000"
API_KEY = ""  # config.json 开启鉴权后填写


def text_detect(text: str, explain: bool = True, guard: bool = True):
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["X-API-Key"] = API_KEY
    resp = requests.post(
        f"{BASE_URL}/api/text-detect",
        json={"text": text, "explain": explain, "guard": guard},
        headers=headers,
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    sample = sys.argv[1] if len(sys.argv) > 1 else "您的快递丢失可赔付200元请点击链接填写银行卡信息"
    result = text_detect(sample)
    print(json.dumps(result, ensure_ascii=False, indent=2))