# -*- coding: utf-8 -*-
"""
图片篡改检测（T3）端到端推理入口
=================================

基于 TruFor（U-Net 像素级篡改定位）+ OCR 字段融合的图片篡改检测：
  图片 -> [TruFor] -> 异常区域(score/map) -> [PaddleOCR] -> OCR 文本
       -> [区域匹配 IoU/覆盖率] -> [字段分类] -> [规则评分] -> 风险结论

输出统一结构（与反诈助手 local_ai_gateway 对齐）：
  {
    "risk_level": "high" | "medium" | "low" | "none",
    "score": float(0-100),
    "category": str,
    "analysis": str,
    "suggestion": str,
    "raw": { ...fusion 明细... }
  }

依赖：
  torch / torchvision / timm / opencv-python / numpy / Pillow / yacs / matplotlib
  paddleocr + paddlepaddle（可选；缺失时自动降级为纯 TruFor 判定，OCR 匹配为 0）

用法：
  python infer.py --image <图片路径> [--gpu -1] [--no-ocr] [--json]
  # 或 Python 内调用：
  #   from infer import ImageTamperDetector
  #   det = ImageTamperDetector()
  #   print(det.detect("sample.jpg"))
"""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

# ============================================================
# 路径与环境
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
TRUFOR_DIR = BASE_DIR / "trufor_train_test"
FUSION_DIR = BASE_DIR / "fusion"
DEFAULT_MODEL_FILE = os.environ.get(
    "LOCAL_T3_TAMPER_MODEL_FILE",
    str(TRUFOR_DIR / "pretrained_models" / "trufor.pth.tar"),
)
DEFAULT_BACKBONE = os.environ.get(
    "LOCAL_T3_TAMPER_BACKBONE",
    str(TRUFOR_DIR / "pretrained_models" / "segformers" / "mit_b2.pth"),
)
DEFAULT_NP_WEIGHTS = os.environ.get(
    "LOCAL_T3_TAMPER_NP_WEIGHTS",
    str(TRUFOR_DIR / "pretrained_models" / "noiseprint++" / "noiseprint++.th"),
)

if str(TRUFOR_DIR) not in sys.path:
    sys.path.insert(0, str(TRUFOR_DIR))
if str(FUSION_DIR) not in sys.path:
    sys.path.insert(0, str(FUSION_DIR))

# 只读缓存（懒加载，首次调用后常驻）
_config = None
_model_cache = None


# ============================================================
# TruFor 配置与模型加载（懒加载）
# ============================================================

def _load_config(trufor_model_file=None, backbone_path=None, np_weights_path=None):
    """构建 TruFor 推理配置（绝对路径，不依赖 cwd）。传入覆盖参数时不走缓存。"""
    global _config
    if _config is not None and not any((trufor_model_file, backbone_path, np_weights_path)):
        return _config
    from lib.config import config
    cfg = config.clone()
    cfg.defrost()
    cfg.merge_from_file(str(TRUFOR_DIR / "lib" / "config" / "trufor_ph3.yaml"))
    # 覆盖为交付目录内权重（绝对路径），支持环境变量/构造参数覆盖
    cfg.MODEL.PRETRAINED = backbone_path or DEFAULT_BACKBONE
    cfg.MODEL.EXTRA.NP_WEIGHTS = np_weights_path or DEFAULT_NP_WEIGHTS
    cfg.TEST.MODEL_FILE = trufor_model_file or DEFAULT_MODEL_FILE
    cfg.freeze()
    if not any((trufor_model_file, backbone_path, np_weights_path)):
        _config = cfg
    return cfg


def _load_model(device=None, trufor_model_file=None, backbone_path=None, np_weights_path=None):
    """懒加载 TruFor 模型（首次调用后常驻）。"""
    global _model_cache
    if _model_cache is not None:
        return _model_cache

    import torch
    from lib.utils import get_model

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    cfg = _load_config(trufor_model_file, backbone_path, np_weights_path)
    if not Path(cfg.TEST.MODEL_FILE).exists():
        raise FileNotFoundError(f"TruFor 权重不存在: {cfg.TEST.MODEL_FILE}")
    checkpoint = torch.load(
        str(cfg.TEST.MODEL_FILE),
        map_location=device,
        weights_only=False,
    )
    model = get_model(cfg)
    model.load_state_dict(checkpoint["state_dict"])
    model.to(device).eval()
    _model_cache = (model, device)
    return _model_cache


def trufor_predict(image_path, **model_kwargs):
    """对单张图片执行 TruFor 前向，返回 npz 兼容字典。"""
    import torch
    from torch.nn import functional as F
    from dataset.dataset_test import TestDataset

    model, device = _load_model(**model_kwargs)

    dataset = TestDataset(list_img=[str(image_path)])
    rgb, _ = dataset[0]
    rgb = rgb.unsqueeze(0).to(device)

    with torch.no_grad():
        pred, conf, det, npp = model(rgb, save_np=False)

    out = {"map": None, "score": None, "conf": None, "imgsize": tuple(rgb.shape[2:])}
    pred = torch.squeeze(pred, 0)
    out["map"] = F.softmax(pred, dim=0)[1].cpu().numpy()
    if det is not None:
        out["score"] = float(torch.sigmoid(det).item())
    if conf is not None:
        conf = torch.squeeze(conf, 0)
        out["conf"] = torch.sigmoid(conf)[0].cpu().numpy()
    return out


# ============================================================
# OCR 可用性探测（缺失时降级）
# ============================================================

def _ocr_available():
    try:
        import paddleocr  # noqa: F401
        return True
    except Exception:
        return False


# ============================================================
# 端到端检测
# ============================================================

class ImageTamperDetector:
    """图片篡改检测器：TruFor 定位 + OCR 字段融合 + 规则评分。"""

    def __init__(self, device=None, use_ocr=None,
                 trufor_model_file=None, backbone_path=None, np_weights_path=None):
        # 先加载 torch：后续 _ocr_available() 会导入 paddleocr，若 paddle 先于 torch
        # 进入进程，会导致 torch\lib\shm.dll 加载失败（WinError 127，DLL 冲突）。
        import torch
        self.device = device if device is not None else torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.use_ocr = _ocr_available() if use_ocr is None else bool(use_ocr)
        # 权重路径覆盖（None 时用环境变量/交付目录默认值）
        self.trufor_model_file = trufor_model_file
        self.backbone_path = backbone_path
        self.np_weights_path = np_weights_path

    def detect(self, image_path, tmp_dir=None, trufor_threshold=0.5, min_area=50):
        """对一张图片执行端到端篡改检测，返回统一风险结构。"""
        image_path = Path(image_path)
        if not image_path.exists():
            raise FileNotFoundError(f"图片不存在: {image_path}")

        # 1. TruFor 前向 -> 临时 npz
        pred = trufor_predict(
            image_path,
            trufor_model_file=self.trufor_model_file,
            backbone_path=self.backbone_path,
            np_weights_path=self.np_weights_path,
        )
        tmp_root = Path(tmp_dir) if tmp_dir else (BASE_DIR / "temp_cache")
        tmp_root.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(dir=str(tmp_root)) as td:
            npz_path = Path(td) / "pred.npz"
            np.savez(str(npz_path), **pred)

            # 2. 融合检测（TruFor + OCR + 匹配 + 字段分类）
            from fusion_detect import detect_fusion
            fusion = detect_fusion(
                image_path,
                npz_path,
                trufor_threshold=trufor_threshold,
                min_area=min_area,
            )
            if not self.use_ocr:
                fusion["matches"] = []
                fusion["matched_region_count"] = 0
                fusion["ocr_count"] = 0

            # 3. 规则评分
            from fraud_rules import calculate_risk
            risk = calculate_risk(fusion)

        # 4. 组装统一返回
        risk_level = risk["risk_level"]
        score = int(round(risk["risk_score"]))
        is_high = risk_level == "high"
        is_medium = risk_level == "medium"
        category = "image_tamper" if score >= 60 else ("image_suspicious" if is_medium else "image_clean")
        ocr_note = "" if self.use_ocr else "（OCR 未就绪，仅 TruFor 判定，匹配为 0）"
        evidence = list(risk.get("evidence") or [])
        analysis = (
            f"图片篡改检测完成{ocr_note}：TruFor 篡改置信度 {fusion['trufor_score']:.2%}，"
            f"异常区域 {fusion['trufor_region_count']} 个，OCR 匹配 {fusion['matched_region_count']} 处，"
            f"风险评分 {score}（{risk_level}）。"
        )
        if evidence:
            analysis += " 证据：" + "；".join(evidence)

        return {
            "risk_level": "high" if is_high else ("medium" if is_medium else "low"),
            "score": score,
            "category": category,
            "analysis": analysis,
            "suggestion": "该图片存在明显篡改痕迹，请勿轻信并核验原始凭证。" if is_high else (
                "图片存在可疑篡改特征，建议人工复核原始凭证。" if is_medium else "未发现明显篡改特征。"
            ),
            "raw": {
                "trufor_score": fusion["trufor_score"],
                "ocr_count": fusion["ocr_count"],
                "trufor_region_count": fusion["trufor_region_count"],
                "matched_region_count": fusion["matched_region_count"],
                "matches": fusion["matches"],
                "risk": risk,
                "use_ocr": self.use_ocr,
            },
        }


def detect(image_path, **kwargs):
    """便捷函数：单张图片端到端检测。"""
    return ImageTamperDetector().detect(image_path, **kwargs)


# ============================================================
# CLI
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="图片篡改检测（T3）推理")
    parser.add_argument("--image", required=True, help="待检测图片路径")
    parser.add_argument("--gpu", type=int, default=None, help="GPU 编号，-1 表示 CPU（默认自动）")
    parser.add_argument("--no-ocr", action="store_true", help="禁用 PaddleOCR（纯 TruFor 判定）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    device = None
    if args.gpu is not None:
        import torch
        device = torch.device("cpu" if args.gpu < 0 else f"cuda:{args.gpu}")

    det = ImageTamperDetector(device=device, use_ocr=not args.no_ocr)
    result = det.detect(args.image)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"risk_level: {result['risk_level']}")
        print(f"score:      {result['score']}")
        print(f"category:   {result['category']}")
        print(f"analysis:   {result['analysis']}")
        print(f"suggestion: {result['suggestion']}")


if __name__ == "__main__":
    main()
