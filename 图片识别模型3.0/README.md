---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: de4241b32a41faadea461ac94ca1a39e_ae6164b09e0111f1a413525400287e28
    ReservedCode1: ESYNsEiwQHaXv+XThi7togkaC5xA2rzjwMXeqXrZ3FFNZiHvIz4TQIVKC3okuF1lxgAxMoraGx83e9TW3AmcMpE0ujzKF4dV4u/WOVBhUqhmrSBgKHbJnffIjUAAANCMfSktFkQVZg5QdEHK7e3J4IpzZ6LbdPm+JWY9bxPgzoTtFx6/Gnoj7WGOQZo=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: de4241b32a41faadea461ac94ca1a39e_ae6164b09e0111f1a413525400287e28
    ReservedCode2: ESYNsEiwQHaXv+XThi7togkaC5xA2rzjwMXeqXrZ3FFNZiHvIz4TQIVKC3okuF1lxgAxMoraGx83e9TW3AmcMpE0ujzKF4dV4u/WOVBhUqhmrSBgKHbJnffIjUAAANCMfSktFkQVZg5QdEHK7e3J4IpzZ6LbdPm+JWY9bxPgzoTtFx6/Gnoj7WGOQZo=
---

# 图片识别模型3.0 —— 4-seed EfficientNet-B0 蒸馏集成

检测图片是否为 AI 生成的本地推理模型封装（round12 CLIP-L/14 教师蒸馏集成）。

## 模型说明

- 架构：4 个独立训练的 **EfficientNet-B0**（timm，`pretrained=False, num_classes=1`）蒸馏模型做集成
- 蒸馏来源：round12，以 **CLIP-L/14** 教师 soft label 蒸馏（`_teacher_soft_r12`）
- 每个模型输出单 logit（sigmoid 概率），标签约定：**real -> 0，fake -> 1**
- 推理时对 4 个模型的 sigmoid 输出取**平均**作为最终概率 `ai_rate`（0~1），**阈值 0.5** 判定 `is_fake`
- 权重以 half（float16）存储，加载后同样以 half 推理，节省显存/内存
- 图片预处理：`Resize((224, 224))` + ImageNet 归一化（mean=[0.485,0.456,0.406]，std=[0.229,0.224,0.225]）

### 蒸馏集成指标（4-seed 实测，n=2000）

| 指标 | 数值 |
| --- | --- |
| TEST acc@0.5 | 0.9030 |
| AUC | 0.9600 |
| EER | 0.0990 |
| F1 | 0.8974 |

## 目录结构

```
图片识别模型3.0/
├── infer.py          # 推理脚本，提供懒加载 detect() API 与命令行入口
├── README.md         # 本文件
└── weights/          # 4 个 seed 的 half 权重
    ├── b0_seed2026_half.pth
    ├── b0_seed2027_half.pth
    ├── b0_seed2028_half.pth
    └── b0_seed2029_half.pth
```

## 依赖

- Python 3.x
- `torch`
- `timm`
- `torchvision`
- `pillow`

安装示例：

```bash
pip install torch timm torchvision pillow
```

## 使用方式

### 1. 命令行

```bash
python infer.py /path/to/image.jpg
```

输出示例：

```
图片: /path/to/image.jpg
ai_rate: 0.9721
判定: AI生成
```

### 2. 作为模块复用（懒加载 API）

`infer.py` 采用懒加载设计：`import` 时不会加载任何模型，首次调用 `detect()` 才加载 4 个 half 权重并缓存，适合嵌入其他程序。

```python
from infer import detect

result = detect("path/to/image.jpg")
print(result)
# {"is_fake": True, "ai_rate": 0.9721}
```

返回字段：

- `is_fake`：`bool`，`ai_rate >= 0.5` 判定为 AI 生成
- `ai_rate`：`float`，4 模型平均概率（0~1），越接近 1 越可能是 AI 生成
*（内容由AI生成，仅供参考）*
