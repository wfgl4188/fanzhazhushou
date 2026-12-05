# -*- coding: utf-8 -*-
"""解释层：本地 Qwen3 离线解释（默认）> 云端 API > 模板兜底。"""
import json
import os
import re
import threading

import requests
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from .config import Config

_TEMPLATES = {
    "正常": "经检测，该内容未发现典型诈骗特征，请保持警惕，继续留意陌生来电与链接。",
    "刷单返利诈骗": "刷单返利是典型诈骗：先用小额返利获取信任，再诱导你垫付大额资金后卷款跑路。任何要求先垫钱再返利的工作都不要相信。",
    "冒充公检法诈骗": "公检法机关不会通过电话、短信或社交软件办案，更不会要求你转账到安全账户。遇到这类说辞请直接挂断并拨打 110 核实。",
    "杀猪盘/交友诱导诈骗": "网络交友后诱导投资、借钱、垫付，是杀猪盘典型套路。对方会长期培养感情后以各种理由要钱，切勿向从未见面的网友汇款。",
    "冒充客服退款诈骗": "骗子冒充客服，以退款、理赔为名发送钓鱼链接，骗取银行卡号和验证码。官方客服不会要求你点击陌生链接填写信息。",
    "贷款/代办信用卡诈骗": "正规贷款机构不会在放款前收取保证金、手续费。凡是先交钱再放款的贷款都是诈骗。",
    "中奖/积分/钓鱼链接诈骗": "这是以中奖、积分兑换为诱饵的钓鱼诈骗，点击链接填写个人信息会导致银行卡被盗刷。",
    "虚假投资理财诈骗": "承诺稳赚不赔、内幕消息、高额回报的都是骗局，资金一旦转入陌生平台将很难追回。",
    "冒充熟人/领导诈骗": "骗子冒充熟人、领导，以急事借钱、垫付款项为由要求转账。转账前务必通过电话或当面核实身份。",
    "其他诈骗": "该内容存在诈骗风险。请勿转账、勿点击链接、勿泄露验证码和银行卡信息，必要时报警处理。",
}

_SYSTEM_PROMPT = (
    "你是反诈安全助手。请用通俗易懂、简洁的语言（适合老年用户）解释："
    "为什么这条内容存在诈骗风险，以及用户应该怎么做。控制在 100 字以内。"
)


class Explainer:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._lock = threading.Lock()
        self._tokenizer = None
        self._model = None

    def _load_local(self):
        if self._model is None:
            with self._lock:
                if self._model is None:
                    if torch.cuda.is_available():
                        self._tokenizer = AutoTokenizer.from_pretrained(self.cfg.explainer_path)
                        self._model = AutoModelForCausalLM.from_pretrained(
                            self.cfg.explainer_path, dtype="auto", device_map="auto"
                        )
                    else:
                        self._tokenizer = AutoTokenizer.from_pretrained(self.cfg.explainer_path)
                        self._model = AutoModelForCausalLM.from_pretrained(
                            self.cfg.explainer_path, dtype=torch.float32
                        )
                    self._model.eval()
        return self._tokenizer, self._model

    @staticmethod
    def _clean_output(content: str) -> str:
        """去掉 Qwen3 的 <think> 思考过程，只保留最终回答。"""
        match = re.search(r"</think>\s*(.*)", content, re.S)
        if match and match.group(1).strip():
            return match.group(1).strip()
        return content.strip()

    @torch.no_grad()
    def _local_explain(self, result: dict) -> str:
        tokenizer, model = self._load_local()
        prompt = _SYSTEM_PROMPT + "\n检测结果：" + json.dumps(result, ensure_ascii=False)
        messages = [{"role": "user", "content": prompt}]
        chat = tokenizer.apply_chat_template(messages, tokenize=False)
        inputs = tokenizer([chat], return_tensors="pt").to(model.device)
        with self._lock:
            generated_ids = model.generate(
                **inputs,
                max_new_tokens=self.cfg.explain_max_tokens,
                do_sample=True,
                temperature=self.cfg.explain_temperature,
                top_p=0.9,
            )
        output_ids = generated_ids[0][inputs.input_ids.shape[1]:].tolist()
        return self._clean_output(tokenizer.decode(output_ids, skip_special_tokens=True))

    def _template(self, result: dict) -> str:
        text = _TEMPLATES.get(result["fraud_type"], _TEMPLATES["其他诈骗"])
        hits = "；".join(result["rule_hits"]) if result["rule_hits"] else "无"
        return (
            f"{text}（模型判定置信度 {result['confidence']:.0%}，命中规则：{hits}）\n"
            f"建议：{result['suggestion']}"
        )

    def _api(self, result: dict) -> str:
        prompt = (
            "你是反诈安全助手。请根据以下检测结果，用 3-5 句话向普通用户（含老年人）"
            "通俗解释为什么这条内容有风险，并给出具体行动建议：\n"
            + json.dumps(result, ensure_ascii=False)
        )
        resp = requests.post(
            f"{self.cfg.api_base}/chat/completions",
            headers={"Authorization": f"Bearer {self.cfg.api_key}", "Content-Type": "application/json"},
            json={"model": self.cfg.api_model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.3},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    def explain(self, result: dict) -> str:
        """优先级：本地模型 > API > 模板。"""
        if self.cfg.explain_local and os.path.isdir(self.cfg.explainer_path):
            try:
                text = self._local_explain(result)
                if len(text) >= 15:
                    return text
                print("[explainer] 本地模型输出过短，回退其他方式")
            except Exception as exc:  # noqa: BLE001
                print(f"[explainer] 本地模型调用失败，回退其他方式: {exc}")
        if self.cfg.api_key:
            try:
                return self._api(result)
            except Exception as exc:  # noqa: BLE001
                print(f"[explainer] API 调用失败，使用模板兜底: {exc}")
        return self._template(result)