# -*- coding: utf-8 -*-
"""T5 视频深伪检测模型 · EfficientNet-B0 二分类训练脚本
数据: dataset/train|val|test/{fake,real}
模型: timm EfficientNet-B0, 224 预处理, 余弦退火, 最优 checkpoint
输出: weights/best_epoch*.pth + training_metrics.csv + train_log.txt
"""
import os, time, math, json, argparse, random
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import timm
from timm.data import resolve_data_config, create_transform
from PIL import Image
from sklearn.metrics import accuracy_score, roc_auc_score, confusion_matrix

random.seed(2026); np.random.seed(2026); torch.manual_seed(2026)

IMG_MODE = "both"  # 'face' | 'full' | 'both'（本项目对整图做二分类，统一用整图）
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def log(*a):
    print(*a, flush=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(" ".join(map(str, a)) + "\n")


IMG_CLASSES = ["fake", "real"]


def make_transform(size, is_train):
    return create_transform(
        input_size=(3, size, size), is_training=is_train,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        hflip=0.5, vflip=0.0, scale=(0.8, 1.0), ratio=(0.9, 1.1),
        color_jitter=0.3, interpolation="bicubic", auto_augment=None,
        re_prob=0.0, re_mode="pixel", crop_pct=0.95,
    )


class ImgDataset(Dataset):
    def __init__(self, split, transform):
        self.items = []
        root = os.path.join(DS_ROOT, split)
        for ci, cls in enumerate(IMG_CLASSES):
            d = os.path.join(root, cls)
            for fn in os.listdir(d):
                if fn.lower().endswith((".jpg", ".jpeg", ".png")):
                    self.items.append((os.path.join(d, fn), ci))
        self.tf = transform

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        p, label = self.items[i]
        img = Image.open(p).convert("RGB")
        return self.tf(img), label


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--size", type=int, default=224)
    ap.add_argument("--patience", type=int, default=8)
    ap.add_argument("--model", default="efficientnet_b0")
    args = ap.parse_args()

    log("== T5 EfficientNet-B0 训练 ==")
    log("device:", DEVICE, "| cuda avail:", torch.cuda.is_available())
    if torch.cuda.is_available():
        log("gpu:", torch.cuda.get_device_name(0))

    tf_tr = make_transform(args.size, True)
    tf_ev = make_transform(args.size, False)
    d_tr = ImgDataset("train", tf_tr)
    d_va = ImgDataset("val", tf_ev)
    d_te = ImgDataset("test", tf_ev)
    log("train=%d val=%d test=%d" % (len(d_tr), len(d_va), len(d_te)))
    dl_tr = DataLoader(d_tr, batch_size=args.batch, shuffle=True, num_workers=0, drop_last=True)
    dl_va = DataLoader(d_va, batch_size=args.batch, shuffle=False, num_workers=0)

    model = timm.create_model(args.model, pretrained=True, num_classes=2)
    model.to(DEVICE)
    crit = nn.CrossEntropyLoss()
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=args.epochs)

    best_va = 0.0
    best_state = None
    no_improve = 0
    metrics_rows = []
    start = time.time()
    for ep in range(1, args.epochs + 1):
        model.train()
        tl, tn = 0.0, 0
        for x, y in dl_tr:
            x, y = x.to(DEVICE), y.to(DEVICE)
            opt.zero_grad()
            loss = crit(model(x), y)
            loss.backward()
            opt.step()
            tl += loss.item() * y.size(0)
            tn += y.size(0)
        sched.step()
        model.eval()
        ps, ys = [], []
        with torch.no_grad():
            for x, y in dl_va:
                x = x.to(DEVICE)
                ps.append(torch.softmax(model(x), dim=1)[:, 1].cpu().numpy())
                ys.append(y.numpy())
        p = np.concatenate(ps); y = np.concatenate(ys)
        va_acc = accuracy_score(y, (p >= 0.5).astype(int))
        va_auc = roc_auc_score(y, p) if len(np.unique(y)) > 1 else float("nan")
        m = {"epoch": ep, "train_loss": tl / max(tn, 1),
             "val_acc": va_acc, "val_auc": va_auc,
             "lr": sched.get_last_lr()[0]}
        metrics_rows.append(m)
        log("ep %02d loss %.4f va_acc %.4f va_auc %.4f" % (ep, m["train_loss"], va_acc, va_auc))
        if va_acc > best_va:
            best_va = va_acc
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
            no_improve = 0
        else:
            no_improve += 1
            if no_improve >= args.patience:
                log("early stop @ epoch %d" % ep)
                break
    log("total time %.1fs" % (time.time() - start))

    # 评测最优模型
    model.load_state_dict(best_state)
    torch.save(best_state, os.path.join(OUT_DIR, "weights", "best_epoch_%d.pth" % m["epoch"]))
    log("saved weights/best_epoch_%d.pth" % m["epoch"])

    model.eval()
    for split, dl in (("val", dl_va), ("test",
                      DataLoader(d_te, batch_size=args.batch, shuffle=False, num_workers=0))):
        ps, ys = [], []
        with torch.no_grad():
            for x, y in dl:
                ps.append(torch.softmax(model(x.to(DEVICE)), dim=1)[:, 1].cpu().numpy())
                ys.append(y.numpy())
        p = np.concatenate(ps); y = np.concatenate(ys)
        acc = accuracy_score(y, (p >= 0.5).astype(int))
        auc = roc_auc_score(y, p) if len(np.unique(y)) > 1 else float("nan")
        cm = confusion_matrix(y, (p >= 0.5).astype(int))
        log("== %s: acc %.4f auc %.4f ==\n%s" % (split, acc, auc, cm))

    # 写指标
    with open(os.path.join(OUT_DIR, "training_metrics.csv"), "w", newline="", encoding="utf-8") as f:
        import csv
        w = csv.DictWriter(f, fieldnames=list(metrics_rows[0].keys()))
        w.writeheader()
        w.writerows(metrics_rows)
    log("metrics saved")


if __name__ == "__main__":
    OUT_DIR = r"C:\Users\fgl\Desktop\暑期teamwork\视频深伪检测模型T5"
    DS_ROOT = os.path.join(OUT_DIR, "dataset")
    LOG_PATH = os.path.join(OUT_DIR, "train_log.txt")
    os.makedirs(os.path.join(OUT_DIR, "weights"), exist_ok=True)
    main()
