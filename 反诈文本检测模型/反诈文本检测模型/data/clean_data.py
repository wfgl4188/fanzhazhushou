# -*- coding: utf-8 -*-
"""
诈骗文本数据：清洗 + 脱敏 + 二元标签转 10 类 + 稀疏类增强 + 平衡采样。

用法:
    python data/clean_data.py --input 原始目录 --output data/train_clean.csv

原始数据格式：CSV，含 label(0正常/1诈骗) 与 text 列（兼容 text_a）。
输出：data/train_clean.csv（text,label,source 三列，直接可用于 scripts/train.py）
"""
import argparse
import random
import re
import sys
from pathlib import Path

import pandas as pd

LABELS = [
    "正常", "刷单返利诈骗", "冒充公检法诈骗", "杀猪盘/交友诱导诈骗",
    "冒充客服退款诈骗", "贷款/代办信用卡诈骗", "中奖/积分/钓鱼链接诈骗",
    "虚假投资理财诈骗", "冒充熟人/领导诈骗", "其他诈骗",
]

# ---------- 清洗 ----------
def clean_text(text: str) -> str:
    text = str(text)
    text = re.sub(r"\s+", "", text)  # 还原分词空格
    text = re.sub(r"[●◆■□▲△★☆◎※]", "", text)
    text = re.sub(r"([，。！？；：、,.!?;:])\1+", r"\1", text)  # 压缩重复标点
    return text.strip()


def is_valid(text: str) -> bool:
    if not (8 <= len(text) <= 200):
        return False
    if not re.search(r"[\u4e00-\u9fff]", text):  # 必须含中文
        return False
    return True


# ---------- 脱敏 ----------
def desensitize(text: str) -> str:
    text = re.sub(r"1[3-9]\d{9}", "PHONE", text)          # 手机号
    text = re.sub(r"(?<!\d)\d{11}(?!\d)", "PHONE", text)  # 11位数字
    text = re.sub(r"[Qq]{1,2}[号:：]?\s*\d{5,12}", "QQ", text)  # QQ
    text = re.sub(r"(?<!\d)\d{16,19}(?!\d)", "BANKCARD", text)  # 银行卡
    text = re.sub(r"\d{17}[\dXx]", "IDCARD", text)        # 身份证
    text = re.sub(r"https?://\S+", "URL", text)
    text = re.sub(r"www\.\S+", "URL", text)
    text = re.sub(r"\d{5,}", "DIGIT", text)               # 长数字兜底
    return text


# ---------- 二元诈骗 → 10 类关键词打标（优先级从高到低）----------
TAG_RULES = [
    (2, r"公安|法院|检察院|涉嫌|洗钱|通缉|传票|拘留|安全账户|警官|办案"),
    (8, r"房东|房租|银行卡变更|新卡号|出车祸|出事了|急用钱|救命|转到我同学|转我同学|领导办公室|我是王总|我是李总|回公司"),
    (1, r"刷单|兼职|点赞|返利|日赚|佣金|好评|销量|打字员|手工活"),
    (5, r"贷款|信用卡|额度|下卡|秒批|套现|信贷|办卡|放款|借款|无抵押"),
    (6, r"中奖|彩票|积分|兑换|抽奖|博彩|百家乐|六合|时时彩|ETC|幸运用户|娱乐城|电子密码器|升级|失效|停用"),
    (7, r"投资|理财|股票|期货|基金|原油|币|收益|稳赚|内幕|跟单|带单"),
    (4, r"退款|理赔|客服|订单|快递|赔偿|质量问题|退货"),
    (3, r"婚恋|交友|网恋|宝贝|亲爱的|感情|回国|机票|垫付|杀猪盘|对象"),
]
DEFAULT_LABEL = 9


def tag_fraud(text: str) -> int:
    for label, pattern in TAG_RULES:
        if re.search(pattern, text):
            return label
    return DEFAULT_LABEL


# ---------- 稀疏类模板增强（确定性随机）----------
def gen_augmented(n_per_class: int, seed: int = 42) -> list:
    rng = random.Random(seed)
    out = []

    platforms = ["淘宝", "京东", "拼多多", "抖音", "快手", "美团"]
    contacts = ["QQ群", "微信", "客服QQ", "扫码加群"]
    amounts = ["5", "10", "20", "30", "50", "80", "100"]
    cities = ["上海", "北京", "广州", "深圳", "杭州", "武汉", "成都"]
    crimes = ["洗钱", "电信诈骗", "非法集资", "网络赌博", "传销"]

    t1 = [
        "{p}刷单兼职，一单{a}元，日结佣金，先到先得，加{c}详聊",
        "亲，{p}店铺冲销量，{a}元一单，佣金{b}%，做完立结，联系{c}",
        "{p}点赞员招募，点赞{b}条得{a}元，工资日结，加{c}报名",
        "宝妈兼职首选，{p}刷单日赚{a}00元，无押金，加{c}领取任务",
        "急招{from}推广员，{a}元一单秒结，多劳多得，详情加{c}",
    ]
    t2 = [
        "你好，这里是{c}市公安局，你涉嫌{crime}，请配合调查，将资金转入安全账户",
        "【{c}法院】你有一张传票未领取，涉嫌{crime}，请速联系民警{phone}，否则强制执行",
        "你的银行卡涉嫌{crime}已被冻结，请立即联系办案民警{phone}处理",
        "{c}检察院提醒：你名下账户涉嫌{crime}，请于今日内将资金转入安全账户接受审查",
    ]
    t3 = [
        "我是{role}，认识你很开心，{plat}有内部消息稳赚，跟我投{a}试试",
        "亲爱的，等我回国就见面，你先帮我垫付{a}元机票钱好吗？",
        "哥哥，家里出事了急用{a}元，下周一定还你，转我{s}",
        "老公，我在国外回不来，帮我交{a}元保证金，回去还你",
    ]
    t7 = [
        "{plat}带单群，老师一对一指导，{prod}月收益{b}%，稳赚不赔",
        "内幕消息：{stock}明天涨停，跟上操作名额有限，加{c}",
        "区块链数字货币投资，翻倍收益，{a}元起投，提现秒到账",
        "{plat}原油期货，跟单一个月翻三倍，先到先得加{c}",
    ]
    t8 = [
        "我是{who}，手机丢了换号，这是新号，明天来我办公室一趟",
        "爸，我出车祸了急需{a}元，转我同学卡里，卡号{c}",
        "{who}，领导急用钱，先帮我转{a}元到{s}，回公司还你",
        "妈，我手机丢了，这是新号，急需{a}元交学费，转我朋友卡",
    ]

    def fill(tmpl, slots):
        return tmpl.format(**slots)

    for _ in range(n_per_class):
        out.append((fill(rng.choice(t1), {"p": rng.choice(platforms), "a": rng.choice(amounts),
                                          "b": rng.choice(["10", "15", "20", "30"]), "c": rng.choice(contacts),
                                          "from": rng.choice(["学生", "宝妈", "兼职"])}), 1))
        out.append((fill(rng.choice(t2), {"c": rng.choice(cities), "crime": rng.choice(crimes),
                                          "phone": "PHONE"}), 2))
        out.append((fill(rng.choice(t3), {"role": rng.choice(["金融高管", "证券公司分析师", "海归", "军官"]),
                                          "plat": rng.choice(["数字货币平台", "外汇平台", "原油期货平台"]),
                                          "a": rng.choice(amounts), "s": "BANKCARD"}), 3))
        out.append((fill(rng.choice(t7), {"plat": rng.choice(["某某财富", "某某国际", "某某资管", "XX环球"]),
                                          "prod": rng.choice(["原油期货", "数字货币", "贵金属", "外汇"]),
                                          "b": rng.choice(["20", "30", "50", "80"]), "a": rng.choice(amounts), "c": rng.choice(contacts),
                                          "stock": rng.choice(["XX科技", "XX能源", "XX医药"])}), 7))
        out.append((fill(rng.choice(t8), {"who": rng.choice(["王总", "李经理", "张主任"]),
                                          "a": rng.choice(amounts), "c": "BANKCARD", "s": "BANKCARD"}), 8))
    return out


# ---------- 主流程 ----------
def main():
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="诈骗文本数据清洗与脱敏")
    parser.add_argument("--input", default="data/raw_farud", help="原始 CSV 目录")
    parser.add_argument("--output", default="data/train_clean.csv", help="输出 CSV")
    parser.add_argument("--aug", type=int, default=120, help="稀疏类每类模板增强条数")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    # 加载各来源：farud(真实二分类) + self_normal/self_phish(自建直标)
    frames = []
    for csv_file in sorted(Path(args.input).glob("*.csv")):
        df = pd.read_csv(csv_file)
        text_col = "text" if "text" in df.columns else "text_a"
        df = df[["label", text_col]].rename(columns={text_col: "text"})
        df["source"] = "farud"
        df["direct"] = False
        frames.append(df)
    for self_dir, src_name in [("raw_self_normal", "self_normal"), ("raw_self_phish", "self_phish")]:
        pdir = Path(__file__).resolve().parent / self_dir
        for csv_file in sorted(pdir.glob("*.csv")):
            df = pd.read_csv(csv_file)
            text_col = "text" if "text" in df.columns else "text_a"
            df = df[["label", text_col]].rename(columns={text_col: "text"})
            df["source"] = src_name
            df["direct"] = True
            frames.append(df)
    raw = pd.concat(frames, ignore_index=True)

    print(f"原始数据: {len(raw)} 条")

    # 清洗 + 脱敏
    raw["text"] = raw["text"].map(clean_text).map(desensitize)
    raw = raw[raw["text"].map(is_valid)]
    raw = raw.drop_duplicates(subset="text").reset_index(drop=True)
    print(f"清洗+脱敏+去重后: {len(raw)} 条")

    # 二元 → 10 类
    rows = []
    for _, r in raw.iterrows():
        if r["direct"] or r["label"] == 0:
            rows.append((r["text"], int(r["label"]), r["source"]))
        else:
            rows.append((r["text"], tag_fraud(r["text"]), r["source"]))
    sample_file = Path("data/sample_train.csv")
    if sample_file.exists():
        sdf = pd.read_csv(sample_file)
        for _, r in sdf.iterrows():
            t = clean_text(r["text"])
            rows.append((t, int(r["label"]), "sample_train"))

    # 稀疏类增强
    aug_rows = gen_augmented(args.aug, seed=args.seed)
    rows += [(t, l, "template_aug") for t, l in aug_rows]

    df = pd.DataFrame(rows, columns=["text", "label", "source"])
    df = df[df["text"].map(is_valid)].drop_duplicates(subset="text").reset_index(drop=True)

    # 平衡采样：正常类取上限，常规诈骗类取上限，稀疏类保持增强后数量
    # 正常类：自建真实风格通知全部保留，其余用 farud 正常样本补足（上限 2000）
    normal_all = df[df["label"] == 0]
    self_norm = normal_all[normal_all["source"] == "self_normal"]
    farud_norm = normal_all[normal_all["source"] != "self_normal"]
    normal_cap = 2000
    if len(self_norm) >= normal_cap:
        normal = self_norm.sample(n=normal_cap, random_state=args.seed)
    else:
        fill = min(normal_cap - len(self_norm), len(farud_norm))
        normal = pd.concat([self_norm, farud_norm.sample(n=fill, random_state=args.seed)])
    parts = [normal]
    for cls, cap in [(1, 160), (2, 160), (3, 160), (4, 500), (5, 500), (6, 500), (7, 160), (8, 160), (9, 500)]:
        sub = df[df["label"] == cls]
        if len(sub) <= cap:
            parts.append(sub)
            continue
        keep = sub[sub["source"].isin(["self_phish", "sample_train"])]
        rest = sub[~sub["source"].isin(["self_phish", "sample_train"])]
        need_rest = max(0, cap - len(keep))
        parts.append(pd.concat([keep, rest.sample(n=min(need_rest, len(rest)), random_state=args.seed)]))
    out_df = pd.concat(parts, ignore_index=True).sample(frac=1, random_state=args.seed)

    out_path = Path(args.output)
    out_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"输出: {out_path}（{len(out_df)} 条）")
    print("类别分布:")
    for cls in range(10):
        c = int((out_df["label"] == cls).sum())
        print(f"  {cls} {LABELS[cls]}: {c}")
    print("来源分布:")
    print(out_df["source"].value_counts().to_string())


if __name__ == "__main__":
    main()