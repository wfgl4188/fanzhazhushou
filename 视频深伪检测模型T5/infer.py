# -*- coding: utf-8 -*-
"""T5 视频深伪检测模型 · 预测入口（自包含）
用法:
    python infer.py --image <path>            # 单张图片
    python infer.py --video <path> --frames N # 视频: 抽 N 帧取最大人脸做均值
返回 JSON: {"label": "fake|real", "fake_prob": 0.xx, ...}
"""
import os, sys, glob, argparse, json, io
import numpy as np
import torch
import timm
from timm.data import create_transform
from PIL import Image

MODEL = "efficientnet_b0"
SIZE = 224
THRESH = 0.5

_HERE = os.path.dirname(os.path.abspath(__file__))
CKPT = sorted(glob.glob(os.path.join(_HERE, "weights", "best_epoch_*.pth")))


class DeepFakeDetector:
    def __init__(self, ckpt=None, device="auto"):
        ckpt = ckpt or (CKPT[-1] if CKPT else None)
        if ckpt is None:
            raise FileNotFoundError("weights/best_epoch_*.pth not found")
        self.device = torch.device("cuda" if (device == "auto" and torch.cuda.is_available()) else "cpu")
        self.model = timm.create_model(MODEL, pretrained=False, num_classes=2)
        state = torch.load(ckpt, map_location="cpu")
        self.model.load_state_dict(state)
        self.model.eval().to(self.device)
        self.tf = create_transform(input_size=(3, SIZE, SIZE), is_training=False,
                                   mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225))
        print("[DeepFakeDetector] loaded", ckpt, "on", self.device)

    def predict_np(self, bgr_or_rgb):
        """输入: numpy HWC (BGR 或 RGB 均可，统一按 RGB 处理) """
        if isinstance(bgr_or_rgb, np.ndarray):
            img = bgr_or_rgb
            if img.ndim == 2:
                img = np.stack([img] * 3, axis=-1)
            # 若为 BGR（cv2 默认），转 RGB
            import cv2
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            pil = Image.fromarray(img)
        else:
            pil = Image.open(io.BytesIO(bgr_or_rgb)).convert("RGB")
        x = self.tf(pil).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(x)
        p = torch.softmax(logits, dim=1)[0]     # class0=fake, class1=real
        return {"label": "fake" if p[0] >= THRESH else "real", "fake_prob": round(p[0].item(), 6)}

    def predict_rgb_pil(self, pil_rgb):
        x = self.tf(pil_rgb.convert("RGB")).unsqueeze(0).to(self.device)
        with torch.no_grad():
            p = torch.softmax(self.model(x), dim=1)[0]
        return {"label": "fake" if p[0] >= THRESH else "real", "fake_prob": round(p[0].item(), 6)}

    def predict_video(self, video_path, num_frames=8, expand=0.3):
        """抽帧 -> 最大人脸 Haar(外扩 expand) -> 逐帧均值概率"""
        import cv2
        cap = cv2.VideoCapture(video_path)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if total <= 0:
            total = num_frames
        idxs = np.linspace(0, max(total - 1, 0), num_frames).astype(int)
        cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        probs = []
        for i in idxs:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
            ok, frame = cap.read()
            if not ok:
                continue
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = cascade.detectMultiScale(gray, 1.1, 5)
            if len(faces):
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                cx, cy = x + w / 2, y + h / 2
                s = max(w, h) * (1 + expand) / 2
                x0 = max(int(cx - s), 0); y0 = max(int(cy - s), 0)
                x1 = min(int(cx + s), frame.shape[1]); y1 = min(int(cy + s), frame.shape[0])
                crop = frame[y0:y1, x0:x1]
            else:
                crop = frame
            probs.append(self.predict_np(crop)["fake_prob"])
        cap.release()
        if not probs:
            raise RuntimeError("no frames decoded")
        p = float(np.mean(probs))
        return {"label": "fake" if p >= THRESH else "real", "fake_prob": round(p, 6),
                "frames": len(probs), "per_frame": [round(v, 4) for v in probs]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image")
    ap.add_argument("--video")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--ckpt", default=None)
    args = ap.parse_args()
    det = DeepFakeDetector(ckpt=args.ckpt)
    if args.image:
        r = det.predict_rgb_pil(Image.open(args.image))
        print(json.dumps(r, ensure_ascii=False))
    elif args.video:
        r = det.predict_video(args.video, num_frames=args.frames)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        ap.error("need --image or --video")


if __name__ == "__main__":
    main()
