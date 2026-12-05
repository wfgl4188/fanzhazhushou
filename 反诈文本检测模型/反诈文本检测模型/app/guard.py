# -*- coding: utf-8 -*-
"""Qwen3Guard-Gen 内容安全兜底。"""
import os
import re
import threading

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .config import Config

_LABEL_PATTERN = r"Safety: (Safe|Unsafe|Controversial)"
_CATEGORY_PATTERN = (
    r"(Violent|Non-violent Illegal Acts|Sexual Content or Sexual Acts|PII|"
    r"Suicide & Self-Harm|Unethical Acts|Politically Sensitive Topics|"
    r"Copyright Violation|Jailbreak|None)"
)


class Guard:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._lock = threading.Lock()
        self._tokenizer = None
        self._model = None

    def _load(self):
        if self._model is None:
            with self._lock:
                if self._model is None:
                    if torch.cuda.is_available():
                        self._tokenizer = AutoTokenizer.from_pretrained(self.cfg.guard_path)
                        self._model = AutoModelForCausalLM.from_pretrained(
                            self.cfg.guard_path, dtype="auto", device_map="auto"
                        )
                    else:
                        self._tokenizer = AutoTokenizer.from_pretrained(self.cfg.guard_path)
                        self._model = AutoModelForCausalLM.from_pretrained(
                            self.cfg.guard_path, dtype=torch.float32
                        )
                    self._model.eval()
        return self._tokenizer, self._model

    @torch.no_grad()
    def moderate(self, text: str) -> dict:
        if not os.path.isdir(self.cfg.guard_path):
            return {"safety": "disabled", "categories": [], "message": "guard model not found"}
        tokenizer, model = self._load()
        messages = [{"role": "user", "content": text}]
        chat = tokenizer.apply_chat_template(messages, tokenize=False)
        inputs = tokenizer([chat], return_tensors="pt").to(model.device)
        with self._lock:
            generated_ids = model.generate(**inputs, max_new_tokens=self.cfg.guard_max_tokens)
        output_ids = generated_ids[0][inputs.input_ids.shape[1]:].tolist()
        content = tokenizer.decode(output_ids, skip_special_tokens=True)

        label_match = re.search(_LABEL_PATTERN, content)
        safety = label_match.group(1) if label_match else "Unknown"
        categories = re.findall(_CATEGORY_PATTERN, content)
        return {"safety": safety, "categories": categories}