# -*- coding: utf-8 -*-
"""FastAPI 服务入口：python -m app.server [--preload]

可选鉴权：config.json 中 server.api_key 非空时，请求需带 X-API-Key 请求头。
"""
import argparse
import sys
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import load_config
from .pipeline import Pipeline

_CFG = load_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not hasattr(app.state, "pipeline"):
        app.state.cfg = _CFG
        app.state.pipeline = Pipeline(_CFG)
    yield


app = FastAPI(title="反诈文本检测服务", version="1.1.0", lifespan=lifespan,
              description="MacBERT 分类 + Qwen3 解释 + Qwen3Guard 兜底")

if _CFG.cors:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )


class DetectRequest(BaseModel):
    text: str
    explain: bool = False
    guard: bool = False


def get_pipeline() -> Pipeline:
    return app.state.pipeline


def _check_key(x_api_key: str = Header(default="")):
    cfg = app.state.cfg
    if cfg.api_key and x_api_key != cfg.api_key:
        raise HTTPException(status_code=401, detail="invalid api key")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/models", dependencies=[Depends(_check_key)])
def models():
    return get_pipeline().status()


@app.post("/api/text-detect", dependencies=[Depends(_check_key)])
def text_detect(req: DetectRequest):
    return get_pipeline().run(req.text, explain=req.explain, guard=req.guard)


def main():
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="启动反诈文本检测服务")
    parser.add_argument("--host", type=str, default=None)
    parser.add_argument("--port", type=int, default=None)
    parser.add_argument("--preload", action="store_true", help="启动时预加载全部模型（首次请求更快）")
    args = parser.parse_args()

    host = args.host or _CFG.host
    port = args.port or _CFG.port

    if args.preload:
        print("预加载模型，请稍候...")
        app.state.cfg = _CFG
        app.state.pipeline = Pipeline(_CFG)
        print("模型预加载完成")

    import uvicorn
    print(f"反诈文本检测服务已启动: http://{host}:{port}/docs")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()