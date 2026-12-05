# -*- coding: utf-8 -*-
"""
微调分类模型：python scripts/train.py

训练完成后，把产物复制到 models/text_fraud_classifier 即可被服务使用：
    xcopy /E /I model_output models\text_fraud_classifier
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from datasets import Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)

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


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {"accuracy": float((preds == labels).mean())}


def main():
    if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="微调诈骗文本分类器")
    parser.add_argument("--train_data", default="data/sample_train.csv")
    parser.add_argument("--model_path", default=r"D:\文本类模型\chinese-macbert-base")
    parser.add_argument("--output_dir", default="model_output")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--max_len", type=int, default=128)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    df = pd.read_csv(root / args.train_data, encoding="utf-8")
    df = df.dropna(subset=["text", "label"]).reset_index(drop=True)
    df["label"] = df["label"].astype(int)
    assert df["label"].max() < len(LABELS), "标签超出 LABELS 范围"
    print(f"加载数据 {len(df)} 条，类别分布：")
    print(df["label"].value_counts().sort_index().to_string())

    tokenizer = AutoTokenizer.from_pretrained(args.model_path)
    dataset = Dataset.from_pandas(df[["text", "label"]])

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, max_length=args.max_len)

    dataset = dataset.map(tokenize, batched=True)
    unused = [c for c in dataset.column_names if c not in ("input_ids", "attention_mask", "token_type_ids", "label")]
    dataset = dataset.remove_columns(unused)
    split = dataset.train_test_split(test_size=0.1, seed=42)

    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_path, num_labels=len(LABELS), ignore_mismatched_sizes=True
    )

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.lr,
        warmup_steps=50,
        weight_decay=0.01,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="accuracy",
        logging_steps=20,
        fp16=torch.cuda.is_available(),
        report_to=[],
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=split["train"],
        eval_dataset=split["test"],
        processing_class=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer),
        compute_metrics=compute_metrics,
    )

    trainer.train()
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"训练完成，模型已保存到 {args.output_dir}")
    print("标签顺序:", LABELS)


if __name__ == "__main__":
    main()