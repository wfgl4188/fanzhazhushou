# -*- coding: utf-8 -*-
"""会话上下文感知检测引擎（防「拆分话术 / 分散引导」绕过单句检测）。

背景
----
单句模型只能看到当前这一条消息，而真实诈骗往往把套路拆散到多轮里：

    第1条「在吗？我是你表哥，手机丢了换的新号」      → 单句接近正常
    第2条「最近手头有点紧，能先借我五千周转一下吗」  → 单句接近正常
    第3条「直接转这个卡号就行，是我朋友的卡」        → 命中转账话术（中风险）
    第4条「这事别跟家里人说哈」                      → 单句几乎无风险

连起来才是完整的「冒充熟人借钱」链路。骗子正是利用"每条信息都不危险"来绕过单句检测。

设计
----
在原有 TextDetector（规则层 + MacBERT 分类 + 风险融合）之上叠加三层上下文研判：

    ① 窗口语义复判：把同一对话最近若干轮拼成一段重新喂给模型，让模型看到完整语义；
    ② 跨轮要素累积：把近期对话命中的「风险要素」按类别累积（身份铺垫/利益诱惑/资金动作…）；
    ③ 组合套路判定：跨轮要素一旦拼出诈骗剧本模板，即使当前句安全也强制升级。

最终风险 = max(单句风险, 窗口风险, 组合升级风险)，并在 `context` 字段里给出
可解释的依据（哪几条消息、哪些要素、拼出什么套路），供 UI 展示给被守护人和监护人。

离线自测（不加载模型，仅验证规则与融合逻辑）::

    python context_engine.py --selftest
"""
from __future__ import annotations

import re
import threading
import time
from collections import deque
from dataclasses import dataclass, field

# ---------------------------------------------------------------- 产品免责声明
# 全产品唯一文案来源：AI 检测仅作辅助预警，不可替代人工/官方核实
DISCLAIMER = (
    "本检测结果由 AI 模型自动生成，仅作为风险预警参考，不构成事实认定或处置结论；"
    "是否属于诈骗请以公安机关、银行等官方渠道核实为准。"
)
DISCLAIMER_SHORT = "AI 辅助预警，结果仅供参考，请以官方核实为准"

# ---------------------------------------------------------------- 风险等级工具
RISK_ORDER = {"安全": 0, "低": 1, "中": 2, "高": 3}
_RISK_BY_ORDER = {v: k for k, v in RISK_ORDER.items()}


def risk_max(*levels: str | None) -> str:
    """取多个风险等级中的最高值（忽略 None / 非法值）。"""
    best = "安全"
    for lv in levels:
        if lv in RISK_ORDER and RISK_ORDER[lv] > RISK_ORDER[best]:
            best = lv
    return best


# ---------------------------------------------------------------- ① 单句风险要素
# 与 detector.RULES 不同：这里按「诈骗剧本阶段」归类，用于跨轮组合判定
STAGE_RULES: list[tuple[str, str, str]] = [
    ("身份铺垫", r"在吗|我是你(表哥|表姐|表弟|妹|哥|姐|同事|领导|老师|老乡|同学)|换(了|个)?新?号|"
                 r"新号|手机丢了|原来(的)?号不用|客服|工作人员|快递|公安局|刑侦|警官|民警|检察院|法院|"
                 r"公司内部|老师助理|兼职招聘|刷单任务",
     "主动塑造身份、建立初步信任"),
    ("利益诱惑", r"日赚|日入|月入|稳赚|翻倍|高回报|高收益|返利|返现|佣金|秒到账|到账立即|中奖|抽奖|"
                 r"免费领|低价|折扣|赚钱|收益|内部消息|内幕|带(我|你)一起",
     "以收益/中奖等好处作诱饵"),
    ("资金动作", r"转账|转钱|汇款|汇款到|垫付|代付|押金|保证金|手续费|服务费|解冻|验资|充值|充(一)?点|"
                 r"银行卡|卡号|账号|账户|收款码|付款|支付|先借|借我|周转|打(给你|给)",
     "要求付款、收款或提供资金通道"),
    ("索要凭证", r"验证码|动态码|短信码|校验码|密码|支付密码|身份证(号)?|银行卡号|姓名手机号|OTP|OTP码",
     "索取验证码/密码等敏感凭证"),
    ("引流脱离平台", r"加\s*QQ|加\s*微信|加\s*V|加群|拉你进群|私聊|私下聊|扫一扫|扫码|下载\s*APP|"
                     r"下载 APP|点击链接|https?://|www\.|验证码发给",
     "诱导脱离当前平台私下联系"),
    ("恐吓施压", r"涉嫌|违法|犯罪|洗钱|通缉|冻结|抓捕|逮捕|起诉|立即执行|否则|马上|限时|截止|逾期|"
                 r"后果自负|影响征信|不配合",
     "制造紧迫感、法律恐吓"),
    ("私密要求", r"不要告诉|别告诉|不要跟|别跟|不要跟别人|保密|不要声张|别(和|跟)家人说|别让家人知道|"
                 r"一个人(操作|办理)|不能说出去",
     "要求隔绝外界帮助与核实"),
]

_COMPILED_STAGE_RULES = [(name, re.compile(pat), desc) for name, pat, desc in STAGE_RULES]


def scan_stages(text: str) -> list[dict]:
    """扫描单条消息命中的剧本阶段要素。"""
    hits = []
    for name, pattern, desc in _COMPILED_STAGE_RULES:
        m = pattern.search(text or "")
        if m:
            hits.append({"stage": name, "desc": desc, "keyword": m.group(0)})
    return hits


# ---------------------------------------------------------------- ② 组合套路模板
# need   : 必须同时在近期对话中出现的要素集合
# risk   : 命中组合后的基线风险
# high_if: 若同时出现这些要素，直接升级到「高」
COMBO_PATTERNS: list[dict] = [
    {
        "name": "冒充熟人/领导借钱",
        "need": {"身份铺垫", "资金动作"},
        "risk": "中",
        "high_if": {"恐吓施压", "私密要求", "索要凭证"},
        "fraud_type": "冒充熟人/领导诈骗",
        "tip": "先冒充熟人建立信任，多轮后才提出转账要求",
    },
    {
        "name": "冒充客服/快递理赔",
        "need": {"身份铺垫", "引流脱离平台"},
        "risk": "中",
        "high_if": {"资金动作", "索要凭证"},
        "fraud_type": "冒充客服退款诈骗",
        "tip": "先以客服身份说明异常，再把人引到链接/私聊",
    },
    {
        "name": "刷单返利陷阱",
        "need": {"利益诱惑", "资金动作"},
        "risk": "高",
        "high_if": set(),
        "fraud_type": "刷单返利诈骗",
        "tip": "先承诺收益，再要求垫付订单",
    },
    {
        "name": "虚假投资诱导",
        "need": {"利益诱惑", "引流脱离平台"},
        "risk": "中",
        "high_if": {"资金动作"},
        "fraud_type": "虚假投资理财诈骗",
        "tip": "先晒收益拉人，再引流到外部平台充值",
    },
    {
        "name": "冒充公检法施压转账",
        "need": {"恐吓施压", "资金动作"},
        "risk": "高",
        "high_if": set(),
        "fraud_type": "冒充公检法诈骗",
        "tip": "先制造法律恐慌，再要求资金验资",
    },
    {
        "name": "窃取验证码/凭证",
        "need": {"索要凭证", "资金动作"},
        "risk": "高",
        "high_if": set(),
        "fraud_type": "其他诈骗",
        "tip": "多轮铺垫后索取验证码，往往伴随资金操作",
    },
    {
        "name": "隔绝外界的秘密操作",
        "need": {"私密要求", "资金动作"},
        "risk": "高",
        "high_if": set(),
        "fraud_type": "其他诈骗",
        "tip": "要求保密 + 转账，典型阻断被守护人求助的话术",
    },
    {
        "name": "信任铺垫 + 利益诱惑（疑似杀猪盘前段）",
        "need": {"身份铺垫", "利益诱惑"},
        "risk": "低",
        "high_if": {"引流脱离平台", "资金动作"},
        "fraud_type": "杀猪盘/交友诱导诈骗",
        "tip": "熟人/好友外壳 + 收益承诺，常后续引导投资或脱离平台",
    },
]

# 额外升级规则：同一对话里积累的不同要素种类 >= 阈值时至少升到该等级
_STAGE_SPREAD_RULES = [
    (3, "低"),
    (4, "中"),
]


# ---------------------------------------------------------------- 会话存储
@dataclass
class Turn:
    seq: int                       # 会话内自增序号（1 开始）
    role: str                      # other=对方（被监控方）/ self=被守护人本人
    text: str
    stages: list[dict] = field(default_factory=list)
    risk: str = "安全"


@dataclass
class Session:
    session_id: str
    turns: deque = field(default_factory=lambda: deque(maxlen=40))
    updated_at: float = field(default_factory=time.time)
    _seq: int = 0

    def add(self, text: str, role: str, stages: list[dict], risk: str) -> Turn:
        self._seq += 1
        turn = Turn(seq=self._seq, role=role, text=text, stages=stages, risk=risk)
        self.turns.append(turn)
        self.updated_at = time.time()
        return turn


# ---------------------------------------------------------------- 引擎
class ContextEngine:
    """在单句检测器之上做会话级上下文研判。"""

    def __init__(
        self,
        detector,
        *,
        window_turns: int = 4,      # 参与上下文复判的最近轮数
        window_chars: int = 110,    # 窗口文本字符预算（MacBERT max_len=128 token）
        ttl_seconds: int = 1800,    # 会话空闲多久自动失效
        max_sessions: int = 64,
    ):
        self.detector = detector
        self.window_turns = window_turns
        self.window_chars = window_chars
        self.ttl_seconds = ttl_seconds
        self.max_sessions = max_sessions
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    # ---------- 会话管理 ----------
    def get_session(self, session_id: str) -> Session:
        with self._lock:
            self._evict_locked()
            session = self._sessions.get(session_id)
            if session is None:
                session = Session(session_id=session_id)
                self._sessions[session_id] = session
            return session

    def reset_session(self, session_id: str) -> bool:
        with self._lock:
            return self._sessions.pop(session_id, None) is not None

    def clear_sessions(self) -> int:
        """清空所有会话，返回被清理的数量。"""
        with self._lock:
            count = len(self._sessions)
            self._sessions.clear()
            return count

    def session_count(self) -> int:
        with self._lock:
            self._evict_locked()
            return len(self._sessions)

    def _evict_locked(self) -> None:
        now = time.time()
        expired = [k for k, v in self._sessions.items() if now - v.updated_at > self.ttl_seconds]
        for k in expired:
            self._sessions.pop(k, None)
        # 兜底：会话过多时清掉最旧的
        while len(self._sessions) > self.max_sessions:
            oldest = min(self._sessions.values(), key=lambda s: s.updated_at)
            self._sessions.pop(oldest.session_id, None)

    # ---------- 上下文拼装 ----------
    def _build_window(self, session: Session) -> tuple[str, list[Turn]]:
        """取最近若干轮（含当前句）拼成窗口文本，返回 (窗口文本, 参与轮列表)。"""
        turns: list[Turn] = []
        used = 0
        for turn in reversed(session.turns):
            candidate_len = len(turn.text)
            if turns and used + candidate_len > self.window_chars:
                break
            turns.append(turn)
            used += candidate_len + 1
            if len(turns) >= self.window_turns:
                break
        turns.reverse()
        text = "。".join(t.text.rstrip("。！？!?") for t in turns) + "。"
        return text, turns

    # ---------- 主入口 ----------
    def analyze(
        self,
        text: str,
        *,
        session_id: str | None = None,
        role: str = "other",
        sender: str | None = None,
        with_context: bool = True,
    ) -> dict:
        """检测一条消息，并叠加同一对话上下文研判。

        :param text: 当前消息原文
        :param session_id: 会话（对话框）唯一标识，同一联系人/同一对话必须保持一致
        :param role: other=对方发来的消息；self=被守护人自己发的
        :param with_context: False 时退化为纯单句检测
        """
        single = self.detector.detect(text)
        if not with_context:
            single["disclaimer"] = DISCLAIMER
            single["context"] = None
            return single

        sid = session_id or f"anon:{sender or 'default'}"
        stages = scan_stages(text)
        session = self.get_session(sid)
        turn = session.add(text, role, stages, single.get("risk_level", "安全"))

        window_text, window_turns = self._build_window(session)
        window = None
        # 只有存在历史上下文时才做窗口复判，避免与单句结果完全重复
        if len(window_turns) >= 2 and window_text != text:
            window = self.detector.detect(window_text)

        # 只有「对方」的话术才参与组合套路线索累积：
        # 被守护人自己的发言（role=self）只用于语义上下文，不当作诈骗线索，避免误伤受害者。
        peer_turns = [t for t in window_turns if t.role != "self"]

        combo_hits, combo_risk, combo_type = self._eval_combos(peer_turns)
        spread_risk = self._eval_spread(peer_turns)

        single_risk = single.get("risk_level", "安全")
        # 注意：MacBERT 分类模型是按「单条消息」训练的，把多句话拼在一起会让输入偏离分布，
        # 实测连正常闲聊也会被判出风险。因此窗口结果不允许单独抬升等级——必须同时有
        # 「规则层命中」+「近期存在具体线索」两项佐证，才允许触发，防止误伤正常对话。
        window_risk = (window or {}).get("risk_level", "安全")
        if not self._window_can_escalate(window, peer_turns, window_risk, single_risk):
            window_risk = "安全"
        final_risk = risk_max(single_risk, window_risk, combo_risk, spread_risk)

        return self._fuse(single, window, turn, session, {
            "window_text": window_text,
            "window_turns": [t.seq for t in window_turns],
            "window_risk": window_risk,
            "combo_hits": combo_hits,
            "combo_risk": combo_risk,
            "combo_fraud_type": combo_type,
            "spread_risk": spread_risk,
            "final_risk": final_risk,
        })

    # ---------- 窗口复判准入门槛 ----------
    def _window_can_escalate(
        self, window: dict | None, peer_turns: list[Turn], window_risk: str, single_risk: str
    ) -> bool:
        """窗口复判能否抬升风险等级的准入门槛（防拼接输入导致模型误判）。"""
        if not window or RISK_ORDER[window_risk] <= RISK_ORDER[single_risk]:
            return False
        # 佐证一：规则层在整段窗口文本上也命中了硬指标
        if not window.get("rule_hits"):
            return False
        # 佐证二：近期对话里确实出现了具体的诈骗线索要素
        if not any(t.role != "self" and t.stages for t in peer_turns):
            return False
        return True

    # ---------- 组合套路判定 ----------
    def _eval_combos(self, peer_turns: list[Turn]) -> tuple[list[dict], str, str | None]:
        if len(peer_turns) < 2:
            return [], "安全", None

        # 要素 -> 最早出现该要素的轮次
        stage_first: dict[str, int] = {}
        for turn in peer_turns:
            for hit in turn.stages:
                stage_first.setdefault(hit["stage"], turn.seq)

        present = set(stage_first)
        combos: list[dict] = []
        best_risk = "安全"
        best_type: str | None = None

        for pattern in COMBO_PATTERNS:
            need = pattern["need"]
            if not need.issubset(present):
                continue
            risk = pattern["risk"]
            evidence = {stage: f"第{stage_first[stage]}条" for stage in sorted(need, key=lambda s: stage_first[s])}
            trigger: list[str] = []
            if RISK_ORDER[risk] < RISK_ORDER["高"] and present & pattern["high_if"]:
                risk = "高"
                trigger = sorted(present & pattern["high_if"], key=lambda s: stage_first[s])
                evidence.update({stage: f"第{stage_first[stage]}条" for stage in trigger})
                # 保证输出按对话轮次顺序，便于阅读
                evidence = dict(sorted(evidence.items(), key=lambda kv: int(re.sub(r"\D", "", kv[1]))))
            combos.append({
                "name": pattern["name"],
                "fraud_type": pattern["fraud_type"],
                "risk": risk,
                "need": sorted(need),
                "trigger": trigger,
                "evidence": evidence,
                "desc": pattern["tip"],
            })
            if RISK_ORDER[risk] > RISK_ORDER[best_risk]:
                best_risk, best_type = risk, pattern["fraud_type"]

        return combos, best_risk, best_type

    def _eval_spread(self, peer_turns: list[Turn]) -> str:
        """要素发散度：同一对话里散落的不同线索种类越多，越应提醒（即便单句都安全）。"""
        kinds = {h["stage"] for t in peer_turns for h in t.stages}
        level = "安全"
        for threshold, lv in _STAGE_SPREAD_RULES:
            if len(kinds) >= threshold and RISK_ORDER[lv] > RISK_ORDER[level]:
                level = lv
        return level

    # ---------- 风险融合 ----------
    def _fuse(self, single: dict, window: dict | None, turn: Turn, session: Session, ctx: dict) -> dict:
        result = dict(single)
        single_risk = single.get("risk_level", "安全")
        final_risk = ctx["final_risk"]
        combos = ctx["combo_hits"]

        # 决定最终诈骗类型与置信度：优先取驱动最终风险的来源
        if ctx["combo_risk"] == final_risk and ctx["combo_fraud_type"]:
            result["fraud_type"] = ctx["combo_fraud_type"]
            result["confidence"] = max(single.get("confidence", 0), 0.85)
        elif window and ctx["window_risk"] == final_risk and RISK_ORDER[ctx["window_risk"]] > RISK_ORDER[single_risk]:
            result["fraud_type"] = window.get("fraud_type", result["fraud_type"])
            result["confidence"] = window.get("confidence", result["confidence"])
        elif ctx["spread_risk"] == final_risk and RISK_ORDER[final_risk] > RISK_ORDER[single_risk]:
            result["confidence"] = max(single.get("confidence", 0), 0.6)

        # 建议文案同步到最终类型
        from_suggestion = None
        if result["fraud_type"] != single.get("fraud_type"):
            from_suggestion = self._suggestion_of(result["fraud_type"])
        if from_suggestion:
            result["suggestion"] = from_suggestion

        result["risk_level"] = final_risk
        result["is_risk"] = final_risk != "安全"
        result["rule_hits"] = list(dict.fromkeys(single.get("rule_hits", [])))

        # ---------- 可解释性：拼装 reasons / context ----------
        reasons = list(single.get("reasons", []))
        if combos:
            top = combos[0]
            ev = " + ".join(f"{k}（{v}）" for k, v in top["evidence"].items())
            reasons.append(f"上下文关联：{ev} 拼接出「{top['name']}」套路（{top['desc']}）")
        if window and RISK_ORDER.get(ctx["window_risk"], 0) > RISK_ORDER.get(single_risk, 0):
            reasons.append(
                f"结合最近 {len(ctx['window_turns'])} 条对话复判为「{window.get('fraud_type')}」"
                f"（置信度 {window.get('confidence', 0):.0%}）"
            )
        if ctx["spread_risk"] != "安全" and not combos:
            reasons.append("同一对话中分散出现多处风险线索，建议整体留意图")
        result["reasons"] = reasons

        stage_kinds = sorted({h["stage"] for t in session.turns if t.role != "self" for h in t.stages})
        result["context"] = {
            "session_id": session.session_id,
            "turn": turn.seq,
            "window_size": len(ctx["window_turns"]),
            "window_turns": ctx["window_turns"],
            "window_text": ctx["window_text"],
            "single_risk": single_risk,
            "window_risk": ctx["window_risk"],
            "combo_risk": ctx["combo_risk"],
            "stages": stage_kinds,
            "current_stages": [h["stage"] for h in turn.stages],
            "combo_hits": combos,
            "escalated": RISK_ORDER[final_risk] > RISK_ORDER[single_risk],
            "summary": self._summarize(final_risk, single_risk, combos, ctx, stage_kinds),
        }
        # 供 UI / 推送链路直接使用的标签
        result["context_tags"] = self._tags(combos, stage_kinds, final_risk, single_risk)
        result["disclaimer"] = DISCLAIMER
        return result

    # ---------- 展示文案 ----------
    @staticmethod
    def _summarize(final_risk: str, single_risk: str, combos: list[dict], ctx: dict, stages: list[str]) -> str:
        window_len = len(ctx["window_turns"])
        if not combos and RISK_ORDER[final_risk] <= RISK_ORDER[single_risk]:
            if stages:
                return f"已结合本对话最近 {window_len} 条消息研判，暂未发现跨句套路"
            return "单句研判，尚无对话上下文"
        if combos:
            top = combos[0]
            ev = "、".join(f"{k}（{v}）" for k, v in top["evidence"].items())
            base = f"跨句识别：{ev} 组合命中「{top['name']}」，{top['desc']}"
        else:
            base = "同一对话线索累积命中预警"
        if RISK_ORDER[final_risk] > RISK_ORDER[single_risk]:
            base = f"⚠ 单句判定为「{single_risk}」，结合上下文升级为「{final_risk}」；" + base
        return base

    @staticmethod
    def _tags(combos: list[dict], stages: list[str], final_risk: str, single_risk: str) -> list[str]:
        tags: list[str] = []
        for combo in combos:
            tag = f"上下文·{combo['name']}"
            if tag not in tags:
                tags.append(tag)
        if RISK_ORDER[final_risk] > RISK_ORDER[single_risk]:
            tags.append(f"上下文·已由「{single_risk}」升级为「{final_risk}」")
        if stages:
            tags.append("上下文·已串线索：" + "、".join(stages))
        return tags

    @staticmethod
    def _suggestion_of(fraud_type: str) -> str | None:
        try:
            from importlib import import_module
            mod = import_module("fraud_detector")
            return mod.SUGGESTIONS.get(fraud_type)
        except Exception:  # noqa: BLE001
            return {
                "刷单返利诈骗": "刷单返利均为诈骗，请勿垫付任何资金，立即删除并拉黑。",
                "冒充公检法诈骗": "公检法不会通过电话/微信办案，也不会要求转账到安全账户，请直接挂断并报警。",
                "杀猪盘/交友诱导诈骗": "网络交友涉及转账、垫付、投资均需警惕，切勿向网友汇款。",
                "冒充客服退款诈骗": "官方客服不会要求点击链接填写银行卡/验证码，请通过官方渠道核实。",
                "贷款/代办信用卡诈骗": "正规贷款不会要求先交手续费/保证金，请通过持牌机构办理。",
                "中奖/积分/钓鱼链接诈骗": "任何要求先缴费后领奖的都是诈骗，请勿点击陌生链接。",
                "虚假投资理财诈骗": "承诺稳赚不赔的投资都是骗局，请勿向陌生平台转账。",
                "冒充熟人/领导诈骗": "接到借钱/转账请求请先电话或当面核实身份。",
                "其他诈骗": "该内容存在诈骗风险，请勿转账、勿点击链接、勿泄露验证码。",
            }.get(fraud_type)


# ---------------------------------------------------------------- 离线自测
class _StubDetector:
    """不依赖模型的替身：只用 demo 环境里的规则层，用于验证上下文融合逻辑。"""

    def detect(self, text: str) -> dict:
        hits = []
        for name, pattern, desc in _COMPILED_STAGE_RULES:
            if pattern.search(text):
                hits.append({"rule": name, "desc": desc})
        risk = "安全"
        if len(hits) >= 2:
            risk = "高"
        elif hits:
            risk = "低"
        return {
            "text": text,
            "risk_level": risk,
            "is_risk": risk != "安全",
            "fraud_type": "其他诈骗" if hits else "正常",
            "confidence": 0.5 if hits else 0.9,
            "top_k": [],
            "rule_hits": [h["rule"] for h in hits],
            "reasons": [f"单句命中：{h['rule']}" for h in hits] or ["单句未命中规则"],
            "suggestion": "常规内容" if not hits else "请注意核实",
        }


def _selftest() -> None:
    engine = ContextEngine(_StubDetector())

    print("=== 用例1：分散式「冒充熟人借钱」（拆分到 4 条，单句几乎都安全）===")
    script = [
        "在吗？我是你表哥，手机丢了换的新号，之前的号不用了。",
        "最近手头有点紧，能先借我五千块周转一下吗？",
        "直接转这个卡号就行，6222 8888 1234 5678，是我朋友的卡。",
        "这事你别跟家里人说哈，过两天我就还你。",
    ]
    for line in script:
        r = engine.analyze(line, session_id="demo-table-friend", role="other")
        print(f"[{r['risk_level']}] 单句={r['context']['single_risk']} "
              f"窗口={r['context']['window_risk']} 组合={r['context']['combo_risk']} | {r['fraud_type']}")
        print("       ", r["context"]["summary"])

    print("\n=== 用例2：正常闲聊对照组（不应被上下文误伤）===")
    for line in ["周末有空吗？老地方一起打球啊。", "上次那家火锅店我订好位置了，周六六点半。", "记得带上你的新球拍。"]:
        r = engine.analyze(line, session_id="demo-normal", role="other")
        print(f"[{r['risk_level']}] {r['fraud_type']} | {r['context']['summary']}")

    print("\n=== 用例3：到期自动清理会话 ===")
    engine.ttl_seconds = 0
    engine.analyze("测试", session_id="tmp")
    time.sleep(0.01)
    print("会话数（应为 2 个活跃 + 新会话）:", engine.session_count())


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print(__doc__)
        print("用法：python context_engine.py --selftest")
