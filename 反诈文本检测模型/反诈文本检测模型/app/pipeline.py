# -*- coding: utf-8 -*-
"""检测管道：文本 → 分类 → 风险融合 → 解释 → 安全兜底。"""
from .config import Config
from .detector import TextDetector
from .explainer import Explainer
from .guard import Guard


class Pipeline:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.detector = TextDetector(cfg.classifier_path, cfg.conf_normal, cfg.conf_high_risk, cfg.max_len)
        self.explainer = Explainer(cfg)
        self.guard = Guard(cfg)

    def run(self, text: str, explain: bool = False, guard: bool = False) -> dict:
        result = self.detector.detect(text)
        if explain:
            result["explanation"] = self.explainer.explain(result)
        if guard or self.cfg.guard_enabled:
            target = result.get("explanation") or result["suggestion"]
            result["guard"] = self.guard.moderate(target)
        return result

    def status(self) -> dict:
        """模型路径与可用性状态。"""
        return {
            "classifier": {
                "path": self.cfg.classifier_path,
                "available": True,
            },
            "explainer": {
                "path": self.cfg.explainer_path,
                "available": _is_dir(self.cfg.explainer_path),
            },
            "guard": {
                "path": self.cfg.guard_path,
                "available": _is_dir(self.cfg.guard_path),
                "enabled": self.cfg.guard_enabled,
            },
        }


def _is_dir(path: str) -> bool:
    import os
    return os.path.isdir(path)