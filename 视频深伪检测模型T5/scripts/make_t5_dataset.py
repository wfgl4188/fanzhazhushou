# -*- coding: utf-8 -*-
"""T5 视频深伪模型 · 小规模自构造数据集生成
- 基础素材: MesoNet/test_images  df x2 + real x2
- 多路 OpenCV 数据增强扩到每类 ~262，按 8:1:1 划分 train/val/test
- 输出: <OUT>/dataset/train|val|test/{fake,real}/*.jpg + split.csv
"""
import os, random, shutil, csv, sys
import cv2
import numpy as np
from sklearn.model_selection import train_test_split

random.seed(2026)
np.random.seed(2026)

BASE = r"C:\Users\fgl\Desktop\暑期teamwork\MesoNet\test_images"
OUT = r"C:\Users\fgl\Desktop\暑期teamwork\视频深伪检测模型T5\dataset"
PER_SRC = 130          # 每张基础图的增强样本数（不含原图） -> 每类 2*(130+1)=262
IMG_SIZE = (256, 256)


def log(*a):
    print(*a)
    sys.stdout.flush()


def read_bgr(p):
    img = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(p)
    return img


def random_crop_resize(img):
    h, w = img.shape[:2]
    s = random.uniform(0.75, 1.0)
    th, tw = int(h * s), int(w * s)
    y = random.randint(0, h - th)
    x = random.randint(0, w - tw)
    return cv2.resize(img[y:y + th, x:x + tw], IMG_SIZE, interpolation=cv2.INTER_LINEAR)


def augment(img):
    out = img.copy()
    tags = []
    ang = random.uniform(-18, 18)
    if abs(ang) > 0.5:
        M = cv2.getRotationMatrix2D((out.shape[1] / 2, out.shape[0] / 2), ang, 1.0)
        out = cv2.warpAffine(out, M, (out.shape[1], out.shape[0]), borderMode=cv2.BORDER_REFLECT)
        tags.append("rot%.0f" % ang)
    if random.random() < 0.5:
        out = cv2.flip(out, 1)
        tags.append("hflip")
    if random.random() < 0.4:
        h, w = out.shape[:2]
        pts1 = np.float32([[0, 0], [w - 1, 0], [0, h - 1]])
        pts2 = pts1 + np.float32([[random.uniform(-8, 8), random.uniform(-8, 8)],
                                  [random.uniform(-8, 8), random.uniform(-8, 8)],
                                  [random.uniform(-8, 8), random.uniform(-8, 8)]])
        out = cv2.warpAffine(out, cv2.getAffineTransform(pts1, pts2), (w, h), borderMode=cv2.BORDER_REFLECT)
        tags.append("aff")
    if random.random() < 0.4:
        h, w = out.shape[:2]
        tx = random.uniform(-0.08, 0.08) * w
        ty = random.uniform(-0.08, 0.08) * h
        M = np.float32([[1, 0, tx], [0, 1, ty]])
        out = cv2.warpAffine(out, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        tags.append("shift")
    if random.random() < 0.6:
        out = cv2.convertScaleAbs(out, alpha=random.uniform(0.85, 1.15), beta=random.uniform(-25, 25))
        tags.append("bc")
    if random.random() < 0.5:
        hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 0] = np.clip(hsv[..., 0] + random.uniform(-8, 8), 0, 179)
        hsv[..., 1] = np.clip(hsv[..., 1] * random.uniform(0.85, 1.15), 0, 255)
        out = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        tags.append("hsv")
    if random.random() < 0.4:
        noise = np.random.normal(0, random.uniform(2, 8), out.shape).astype(np.int16)
        out = np.clip(out.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        tags.append("noise")
    if random.random() < 0.4:
        k = random.choice([3, 5])
        out = cv2.GaussianBlur(out, (k, k), 0)
        tags.append("blur%d" % k)
    if random.random() < 0.4:
        ok, enc = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, random.randint(65, 95)])
        if ok:
            out = cv2.imdecode(enc, cv2.IMREAD_COLOR)
        tags.append("jpeg")
    out = random_crop_resize(out)
    tags.append("crop")
    if out.shape[:2] != IMG_SIZE:
        out = cv2.resize(out, IMG_SIZE, interpolation=cv2.INTER_LINEAR)
    if out.ndim != 3 or out.shape[2] != 3:
        out = cv2.imdecode(cv2.imencode(".jpg", out)[1], cv2.IMREAD_COLOR)
    return out, "+".join(tags)


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for split in ("train", "val", "test"):
        for cls in ("fake", "real"):
            os.makedirs(os.path.join(OUT, split, cls), exist_ok=True)

    items = []  # (label, bgr_img, name)
    for cls, classdir in (("fake", "df"), ("real", "real")):
        cls_dir = os.path.join(BASE, classdir)
        srcs = sorted(os.listdir(cls_dir))
        srcs = [s for s in srcs if s.lower().endswith((".jpg", ".png", ".jpeg"))]
        srcs = [os.path.join(cls_dir, s) for s in srcs]
        log("[%s] base images: %d" % (cls, len(srcs)))
        idx = 0
        for sp in srcs:
            base = read_bgr(sp)
            items.append((cls, cv2.resize(base, IMG_SIZE), "%s_%04d_raw.jpg" % (cls, idx)))
            for _ in range(PER_SRC):
                aug_img, tags = augment(base)
                idx += 1
                name = "%s_%04d_%s.jpg" % (cls, idx, tags.replace("+", "_")[:80])
                items.append((cls, aug_img, name))

    labels = [c for c, _, _ in items]
    idxs = list(range(len(items)))
    tr, tt = train_test_split(idxs, test_size=0.2, stratify=labels, random_state=2026)
    va, te = train_test_split(tt, test_size=0.5, stratify=[labels[i] for i in tt], random_state=2026)

    cnt = {"train": {}, "val": {}, "test": {}}
    with open(os.path.join(OUT, "split.csv"), "w", newline="", encoding="utf-8") as f:
        wcsv = csv.writer(f)
        wcsv.writerow(["split", "label", "file"])
        for split, splits in (("train", tr), ("val", va), ("test", te)):
            for i in splits:
                cls, img, name = items[i]
                dst = os.path.join(OUT, split, cls, name)
                ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])
                buf.tofile(dst)
                cnt[split][cls] = cnt[split].get(cls, 0) + 1
                wcsv.writerow([split, cls, name])
    for k, v in cnt.items():
        log(k, v)
    log("TOTAL", sum(sum(v.values()) for v in cnt.values()), "->", OUT)


if __name__ == "__main__":
    build()
