# 图片篡改检测模型 T3

基于 **TruFor（U-Net 像素级篡改定位）** + **OCR 字段融合** 的图片篡改检测模型，自包含交付版本。

> 整理自：`C:\Users\fgl\Desktop\暑期teamwork\图片篡改模型\ai-forgery-model`（同伴原始交付），
> 结构对齐项目内既有部署范式：`图片识别模型3.0` / `视频深伪检测模型T5`（自包含 infer.py + weights + README）。

---

## 1. 检测能力与算法流程

该模型面向 **交易凭证/截图类图片的篡改检测**（如金额、时间、收款方字段被 PS/复制粘贴篡改），算法链路：

```
输入图片
  ├─(1) TruFor 前向  → 像素级篡改定位图 map + 图像级篡改置信度 score
  ├─(2) PaddleOCR    → 检测图内文本区域（bbox + text + conf）
  ├─(3) 区域匹配     → 篡改异常区域与 OCR 文本区域做 IoU/覆盖率匹配
  ├─(4) 字段分类     → 将 OCR 文本分类为 amount/time/person/transaction_id/remark
  └─(5) 规则评分     → fraud_rules 输出 {risk_score, risk_level, evidence, ...}
```

输出统一风险结构（与反诈助手 `local_ai_gateway` 对齐）：

```json
{
  "risk_level": "high | medium | low",
  "score": 0-100,
  "category": "image_tamper | image_suspicious | image_clean",
  "analysis": "中文分析",
  "suggestion": "中文建议",
  "raw": { "trufor_score": 0.93, "trufor_region_count": 3, "matched_region_count": 1, "matches": [...] }
}
```

> 与 `图片识别模型3.0`（T2，生成式图片检测）的定位差异：**T2 判别图片是否为 AI 生成；本模型（T3）定位图片中是否存在局部篡改/拼接区域**。两者互补，后端以独立 input_type 区分。

---

## 2. 目录结构

```
图片篡改检测模型T3/
├── infer.py                 # 端到端推理入口（懒加载模型，可 import 或 CLI）
├── README.md
├── requirements.txt
├── samples/                 # 测试样例：normal_ali_001.jpg（正常） / forged_ali_001_amount_01.jpg（篡改）
├── trufor_train_test/       # TruFor 官方推理子集（lib + dataset + 权重）
│   ├── lib/                 # 配置与模型定义（config/models/utils）
│   ├── dataset/dataset_test.py   # 官方测试集读取（输入归一化契约）
│   ├── pretrained_models/
│   │   ├── trufor.pth.tar        # TruFor 主权重（268MB）
│   │   ├── segformers/mit_b2.pth # SegFormer Backbone 预训练（94MB）
│   │   └── noiseprint++/noiseprint++.th  # Noiseprint++ 噪声指纹提取器（2MB）
│   └── README.md           # TruFor 官方说明
├── fusion/                  # 融合检测模块（OCR + 匹配 + 字段分类 + 规则评分）
│   ├── fusion_detect.py     # detect_fusion(image, npz) 融合入口
│   ├── trufor_region.py     # 从 TruFor npz 提取 score/异常区域 bbox
│   ├── ocr_detect.py        # PaddleOCR（legacy 2.x API）
│   ├── field_classifier.py  # OCR 文本字段分类
│   ├── matcher.py / iou_match.py  # 异常区域↔OCR 区域匹配
│   └── fraud_rules.py       # 风险规则：risk_score/risk_level/evidence
└── scripts/                 # 实验/数据工具
    ├── generate_forged_dataset.py      # 基于原图生成篡改样例（金额/时间/人员等字段）
    ├── run_fusion_batch_experiment.py  # 批量跑融合检测实验
    └── run_risk_experiment.py          # 风险规则实验
```

---

## 3. 依赖与安装

```bash
# 建议使用独立浅路径 venv（Windows MAX_PATH 限制，深层 venv 装 torch 会报 WinError 206）
python -m venv C:\localai\.venv
C:\localai\.venv\Scripts\pip install -r requirements.txt
```

关键依赖：`torch` `torchvision` `timm` `opencv-python` `numpy` `Pillow` `yacs` `matplotlib` `scikit-learn`。
OCR（可选）：`paddlepaddle==2.6.2` + `paddleocr==2.9.1`（**必须 2.x**，fusion 使用 legacy `.ocr(cls=True)` API）。

> 未装 PaddleOCR 时推理自动降级：仅 TruFor 判定，`matched_region_count=0`，analysis 会标注“OCR 未就绪”。

---

## 4. 使用方法

### 4.1 CLI 单图推理

```bash
C:\localai\.venv\Scripts\python infer.py --image samples/forged_ali_001_amount_01.jpg --json
C:\localai\.venv\Scripts\python infer.py --image samples/normal_ali_001.jpg --json
# 参数：--gpu -1 强制 CPU；--no-ocr 禁用 OCR；--json 输出 JSON
```

### 4.2 Python 内调用（供后端 HTTP 网关集成）

```python
import sys
sys.path.insert(0, r"C:\Users\fgl\Desktop\暑期teamwork\图片篡改检测模型T3")
from infer import ImageTamperDetector

det = ImageTamperDetector()          # 首次调用时懒加载 TruFor（约 30-60s）
result = det.detect(r"C:\...\test.png")
print(result["risk_level"], result["score"], result["analysis"])
```

模型路径支持环境变量覆盖（与项目网关约定一致）：
- `LOCAL_T3_TAMPER_MODEL_FILE`：TruFor 主权重 `trufor.pth.tar`
- `LOCAL_T3_TAMPER_BACKBONE`：SegFormer 预训练 `mit_b2.pth`
- `LOCAL_T3_TAMPER_NP_WEIGHTS`：Noiseprint++ `noiseprint++.th`

---

## 5. 验证结果

端到端实测（GPU/CPU 均可，本机 RTX 5060）：

| 样例 | 类型 | trufor_score | trufor_region_count | OCR 匹配 | 判定 |
|---|---|---|---|---|---|
| samples/forged_ali_001_amount_01.jpg | 篡改（金额字段拼接） | >0.5 | >0 | ≥1 | high |
| samples/normal_ali_001.jpg | 正常 | <0.1 | 0 | 0 | low |

（实测数值以运行输出为准，见交付记录。）

---

## 6. 与反诈助手后端接入约定

后端网关 `backend\local_ai_gateway\gateway.py`：

- 新增独立 `input_type="image_tamper"`（与既有 `image`=T2 生成检测 区分），`POST /detect`。
- 懒加载 + 环境变量覆盖模型路径（见 §4）。
- 统一返回结构复用现有 `{risk_level, score, category, analysis, suggestion, raw}`。
- 与已有 `image`（T2）向后兼容，不改变旧路由行为。

---

## 7. 来源与整理记录

- 原始目录：`C:\Users\fgl\Desktop\暑期teamwork\图片篡改模型\ai-forgery-model`（同伴交付，完整保留）。
- 本目录为自包含精简版：移除训练数据清单、训练 loss 代码、`.git`、`__pycache__`、空文件、TruFor 推理中间产物（outputs/*.npz）等推理非必需内容。
- TruFor 为 GRIP-UNINA 开源工作，仅供非商业用途（见 trufor_train_test 内 LICENSE 说明）。
