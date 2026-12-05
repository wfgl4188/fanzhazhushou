---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: de4241b32a41faadea461ac94ca1a39e_5b2fa01ba22711f192a2525400287e28
    ReservedCode1: HVbGgIQLU86frGkssEcO3IKbXtBxQD6CKzPnc19LhOAeeoP5bkK1VOcuF/CWD1mnsqXvSBVyQxOxmEqtjtn5zZG8KORD970X8Mi+9XTVCnzoPR1DO5T3CCQPcL9JypijBJoSoo/G1cEYmKoM2zzIR6zTP+028E3yrgYd4jNSGNlI2NEope/rktbra6k=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: de4241b32a41faadea461ac94ca1a39e_5b2fa01ba22711f192a2525400287e28
    ReservedCode2: HVbGgIQLU86frGkssEcO3IKbXtBxQD6CKzPnc19LhOAeeoP5bkK1VOcuF/CWD1mnsqXvSBVyQxOxmEqtjtn5zZG8KORD970X8Mi+9XTVCnzoPR1DO5T3CCQPcL9JypijBJoSoo/G1cEYmKoM2zzIR6zTP+028E3yrgYd4jNSGNlI2NEope/rktbra6k=
---

# 视频深伪检测模型 T5（反诈助手）

基于 timm `EfficientNet-B0` 的伪造/真实二分类模型，小规模自构造数据集训练，全链路已跑通。
采用与「图片识别模型3.0」一致的自包含交付模式：**权重 + infer.py + README**。

## 一、数据集

- 基础素材：`MesoNet/test_images`（df 伪造 2 张、real 真实 2 张，共 4 张）
- 增强方式（OpenCV 多路增强，逐样本随机组合）：旋转 ±18°、水平翻转、仿射、平移 ±8%、亮度/对比度、HSV 色相/饱和度、高斯噪声、高斯模糊、JPEG 压缩伪影、随机裁剪缩放（256×256）
- 规模：每类 262 张，共 **524 张**
- 划分：8:1:1 → **train 419 / val 52 / test 53**（分层划分，`dataset/split.csv` 可查）

## 二、训练环境

| 项 | 值 |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Laptop（CUDA 12.8，cu128） |
| 框架 | torch 2.11.0+cu128 / torchvision 0.26.0+cu128 / timm 1.0.28 / Python 3.11 |
| 模型 | timm `efficientnet_b0`（ImageNet 预训练，2 分类输出，输入 224×224） |
| 优化 | AdamW lr=1e-3, wd=1e-4，余弦退火（T_max=30），早停 patience=8 |
| 训练耗时 | GPU 39.5s / 30 epoch（CPU 版本约 192s，约 5× 加速） |

## 三、训练曲线摘要

见 `training_metrics.csv`（epoch / train_loss / val_acc / val_auc / lr）。要点：

- epoch 1 起 val_acc=1.0，val_auc=1.0（同源小样本，收敛极快）
- epoch 7 val_acc 抖动至 0.9423，epoch 8 恢复 1.0
- **epoch 9 早停**（连续 8 epoch 无提升），train_loss 由 0.27 降至 ~0.0001
- 最优 checkpoint：`weights/best_epoch_9.pth`

## 四、评测指标（test 集，53 张，真实模型预测）

- **Accuracy = 100.0%**（53/53）
- **AUC = 1.0000**
- 混淆矩阵（行=真实标签 fake/real，列=预测）：

```
         预测 fake   预测 real
fake 真实      26          0
real 真实       0         27
```

- val 集同样 accuracy 100%（52/52），AUC 1.0
- 原始素材 4 张实测（`MesoNet/test_images`）：df 2 张判 fake、real 2 张判 real，全部正确

## 五、目录结构

```
视频深伪检测模型T5/
├── infer.py                  # 预测入口（predict API + CLI，支持图片/视频）
├── weights/
│   └── best_epoch_9.pth      # 最优权重（16.3MB）
├── scripts/
│   ├── train_t5.py           # 可复现训练脚本
│   └── make_t5_dataset.py    # 数据集构造脚本（增强+划分）
├── dataset/                  # 训练数据集（train/val/test + split.csv）
├── training_metrics.csv      # 逐 epoch 训练指标
└── train_log.txt             # 训练过程日志
```

## 六、使用方式

```bash
# 单张图片
python infer.py --image 图片路径.jpg

# 视频：抽 8 帧-最大人脸(外扩0.3)-逐帧均值
python infer.py --video 视频.mp4 --frames 8

# 代码调用
from infer import DeepFakeDetector
det = DeepFakeDetector()               # 自动加载 weights/best_epoch_9.pth
print(det.predict_rgb_pil(pil_image))  # -> {"label":"fake|real","fake_prob":0.xx}
print(det.predict_video("v.mp4"))      # -> 含 per_frame 明细
```

类顺序：`class0=fake, class1=real`，`fake_prob` 为 class0 概率（≥0.5 判伪造）。

## 七、复现训练

```bash
# 1) 构造数据集（幂等，重建 dataset/）
python scripts/make_t5_dataset.py
# 2) 训练
python scripts/train_t5.py --epochs 30 --batch 16 --lr 1e-3
# 3) 实测
python infer.py --image <测试图>
```

## 八、已知局限

- 数据集由 4 张基础图同源增强而来，训练/验证/测试分布高度相似，指标属"流程跑通"级表现；上线前需用真实多样化的伪造/真实视频帧扩充数据并重新训练。
- 人脸外扩采用 0.3（MesoNet 接入历史踩坑结论），crop 范围过小会导致真实人脸误判。
- cv2 读图须先 BGR→RGB 再送网络（历史踩坑结论），`infer.py` 已内置。
*（内容由AI生成，仅供参考）*
