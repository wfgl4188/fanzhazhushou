# -*- coding: utf-8 -*-
"""
4-seed 集成 EfficientNet-B0 蒸馏模型 —— 图片 AI 生成检测推理脚本。

懒加载设计：模块顶层不加载任何模型，首次调用 detect() 时才加载 4 个
half 权重并缓存，便于被其他模块 import 复用。

标签约定：real -> 0, fake -> 1。ai_rate 为 4 个模型 sigmoid 输出的平均概率
（0~1），判定阈值 0.5。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torch.nn.functional as F
import timm
from PIL import Image
from torchvision import transforms

# ---------------- 路径与常量 ----------------
HERE = Path(__file__).resolve().parent
WEIGHTS_DIR = HERE / "weights"

MODEL_FILES = [
    "b0_seed2026_half.pth",
    "b0_seed2027_half.pth",
    "b0_seed2028_half.pth",
    "b0_seed2029_half.pth",
]

IMAGE_MEAN = [0.485, 0.456, 0.406]
IMAGE_STD = [0.229, 0.224, 0.225]
IMG_SIZE = 224
THRESHOLD = 0.5

_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=IMAGE_MEAN, std=IMAGE_STD),
])

# ---------------- 懒加载模型 ----------------
_MODELS = None  # (list[model], device)


def _load_state_dict(checkpoint: dict):
    """从训练保存的 checkpoint dict 中提取 student 状态字典。"""
    if isinstance(checkpoint, dict) and "student" in checkpoint:
        return checkpoint["student"]
    if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
        return checkpoint["model_state_dict"]
    return checkpoint


def _get_models(device: str | None = None):
    """首次调用时加载 4 个 half 权重模型并缓存。"""
    global _MODELS
    if _MODELS is not None:
        return _MODELS
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    models = []
    for name in MODEL_FILES:
        path = WEIGHTS_DIR / name
        if not path.exists():
            raise FileNotFoundError(f"权重文件不存在: {path}")
        model = timm.create_model(
            "efficientnet_b0", pretrained=False, num_classes=1
        )
        ckpt = torch.load(str(path), map_location="cpu", weights_only=False)
        model.load_state_dict(_load_state_dict(ckpt))
        model = model.half().to(device).eval()
        models.append(model)
    _MODELS = (models, device)
    return _MODELS


# ---------------- 推理 API ----------------
def detect(image_path: str | Path) -> dict:
    """
    检测单张图片是否为 AI 生成。

    参数:
        image_path: 图片路径（支持 jpg/png 等 PIL 可读格式）

    返回:
        {"is_fake": bool, "ai_rate": float}
        - is_fake: 是否判定为 AI 生成（ai_rate >= 0.5）
        - ai_rate: 4 个模型 sigmoid 平均概率（0~1，越接近 1 越可能是 AI 生成）
    """
    models, device = _get_models()

    img = Image.open(str(image_path)).convert("RGB")
    x = _transform(img).unsqueeze(0).to(device).half()

    with torch.no_grad():
        probs = []
        for model in models:
            logit = model(x)
            probs.append(F.sigmoid(logit).item())
    ai_rate = float(sum(probs) / len(probs))
    return {"is_fake": ai_rate >= THRESHOLD, "ai_rate": ai_rate}


# ---------------- 命令行入口 ----------------
def main() -> None:
    parser = argparse.ArgumentParser(description="4-seed EfficientNet-B0 集成图片 AI 生成检测")
    parser.add_argument("image_path", help="待检测图片路径")
    parser.add_argument("--device", default=None, help="运行设备，默认自动选择 cuda/cpu")
    args = parser.parse_args()

    _get_models(args.device)
    result = detect(args.image_path)
    verdict = "AI生成" if result["is_fake"] else "真实"
    print(f"图片: {args.image_path}")
    print(f"ai_rate: {result['ai_rate']:.4f}")
    print(f"判定: {verdict}")


if __name__ == "__main__":
    main()
