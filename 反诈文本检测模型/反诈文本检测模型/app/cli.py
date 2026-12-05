# -*- coding: utf-8 -*-
"""命令行检测：python -m app.cli --text "..." [--explain] [--guard]"""
import argparse
import json
import sys

from .config import load_config
from .pipeline import Pipeline


def main():
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="反诈文本检测（命令行）")
    parser.add_argument("--text", required=True, help="待检测文本")
    parser.add_argument("--explain", action="store_true", help="生成风险解释（本地 Qwen3）")
    parser.add_argument("--guard", action="store_true", help="启用 Qwen3Guard 安全兜底")
    args = parser.parse_args()

    pipeline = Pipeline(load_config())
    result = pipeline.run(args.text, explain=args.explain, guard=args.guard)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()