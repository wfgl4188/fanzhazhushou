# -*- coding: utf-8 -*-
"""文本诈骗检测：规则层 + MacBERT 分类 + 风险融合。"""
import re

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

LABELS = [
    "正常",
    "刷单返利诈骗",
    "冒充公检法诈骗",
    "杀猪盘/交友诱导诈骗",
    "冒充客服退款诈骗",
    "贷款/代办信用卡诈骗",
    "中奖/积分/钓鱼链接诈骗",
    "虚假投资理财诈骗",
    "冒充熟人/领导诈骗",
    "其他诈骗",
]

TYPE_RISK = {
    "正常": "安全",
    "刷单返利诈骗": "中",
    "冒充公检法诈骗": "高",
    "杀猪盘/交友诱导诈骗": "高",
    "冒充客服退款诈骗": "中",
    "贷款/代办信用卡诈骗": "中",
    "中奖/积分/钓鱼链接诈骗": "中",
    "虚假投资理财诈骗": "高",
    "冒充熟人/领导诈骗": "中",
    "其他诈骗": "中",
}

SUGGESTIONS = {
    "正常": "未发现明显诈骗特征，请继续留意陌生来电与链接。",
    "刷单返利诈骗": "刷单返利均为诈骗，请勿垫付任何资金，立即删除并拉黑。",
    "冒充公检法诈骗": "公检法不会通过电话/微信办案，也不会要求转账到安全账户，请直接挂断并报警。",
    "杀猪盘/交友诱导诈骗": "网络交友涉及转账、垫付、投资均需警惕，切勿向网友汇款。",
    "冒充客服退款诈骗": "官方客服不会要求点击链接填写银行卡/验证码，请通过官方渠道核实。",
    "贷款/代办信用卡诈骗": "正规贷款不会要求先交手续费/保证金，请通过持牌机构办理。",
    "中奖/积分/钓鱼链接诈骗": "任何要求先缴费后领奖的都是诈骗，请勿点击陌生链接。",
    "虚假投资理财诈骗": "承诺稳赚不赔的投资都是骗局，请勿向陌生平台转账。",
    "冒充熟人/领导诈骗": "接到借钱/转账请求请先电话或当面核实身份。",
    "其他诈骗": "该内容存在诈骗风险，请勿转账、勿点击链接、勿泄露验证码。",
}

RULES = [
    (r"https?://|www\.|\.top\b|\.xyz\b|\.cc\b|二维码|点击链接|链接", "可疑链接/二维码", "包含可疑链接或诱导点击"),
    (r"保证金|手续费|解冻|验资|安全账户|转账|垫付|押金|激活费", "转账/缴费话术", "要求转账或缴纳费用"),
    (r"验证码|银行卡|卡号|密码|身份证|账号", "索要敏感信息", "索取验证码/银行卡等敏感信息"),
    (r"日赚|稳赚|翻倍|秒到账|高回报|内幕|内部消息|免费领|中奖|抽奖", "高回报诱惑", "以高收益或中奖为诱饵"),
    (r"公安|法院|检察院|涉嫌|违法|通缉|洗钱|冻结|立即|否则", "公检法施压", "冒充执法机关施加压力"),
    (r"加QQ|加微信|加V|添加好友|私聊|扫一扫", "引流联系方式", "诱导脱离平台私下联系"),
]


def rule_scan(text: str) -> list:
    hits = []
    for pattern, name, desc in RULES:
        if re.search(pattern, text):
            hits.append({"rule": name, "desc": desc})
    return hits


class TextDetector:
    def __init__(self, model_path: str, conf_normal: float = 0.5, conf_high_risk: float = 0.9, max_len: int = 128):
        self.model_path = model_path
        self.conf_normal = conf_normal
        self.conf_high_risk = conf_high_risk
        self.max_len = max_len
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.model.eval()

    def calc_risk(self, fraud_type: str, conf: float, hits: list) -> str:
        if fraud_type == "正常":
            return "低" if hits else "安全"
        base = TYPE_RISK[fraud_type]
        if base == "高":
            return "高"
        if conf >= self.conf_high_risk or len(hits) >= 2:
            return "高"
        if hits or conf >= 0.5:
            return "中"
        return "低"

    @torch.no_grad()
    def detect(self, text: str) -> dict:
        hits = rule_scan(text)
        inputs = self.tokenizer(text, truncation=True, max_length=self.max_len, return_tensors="pt")
        logits = self.model(**inputs).logits
        probs = torch.softmax(logits, dim=-1)[0]
        conf, idx = probs.max(dim=-1)
        conf, idx = float(conf), int(idx)

        # 低置信度且无规则命中时，保守判为正常，避免误报
        if conf < self.conf_normal and not hits:
            idx = 0

        fraud_type = LABELS[idx]
        risk = self.calc_risk(fraud_type, conf, hits)

        top_values, top_indices = torch.topk(probs, k=min(3, len(LABELS)))
        top_k = [{"label": LABELS[int(i)], "prob": round(float(p), 3)}
                 for p, i in zip(top_values, top_indices)]

        reasons = [f"模型判定为「{fraud_type}」（置信度 {conf:.0%}）"]
        reasons += [f"命中规则：{h['rule']}（{h['desc']}）" for h in hits]

        return {
            "text": text,
            "risk_level": risk,
            "is_risk": risk != "安全",
            "fraud_type": fraud_type,
            "confidence": round(conf, 3),
            "top_k": top_k,
            "rule_hits": [h["rule"] for h in hits],
            "reasons": reasons,
            "suggestion": SUGGESTIONS[fraud_type],
        }