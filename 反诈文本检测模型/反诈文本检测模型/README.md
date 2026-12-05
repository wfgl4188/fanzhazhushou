# 反诈文本检测服务（独立服务包）

将 PRD「文本诈骗检测」流程封装为独立可部署服务：
**规则层 → MacBERT 分类 → 风险融合 → 解释（模板/可选 Qwen3） → 安全兜底（可选）**

> 精简版：仅内置分类模型（约 390MB）；解释默认用模板，需要 AI 解释时运行 `download_models.bat` 或配置云端 API Key，详见 `交付对接文档.md`。

## 目录结构

```text
反诈文本检测服务/
├── start.bat            # 一键启动 HTTP 服务（首次自动装依赖）
├── detect.bat           # 命令行检测（Windows）
├── config.json          # 模型路径与参数配置
├── requirements.txt
├── app/
│   ├── config.py        # 配置加载（支持环境变量覆盖）
│   ├── detector.py      # 规则层 + MacBERT 分类 + 风险融合
│   ├── explainer.py     # 本地 Qwen3 离线解释 / API / 模板
│   ├── guard.py         # Qwen3Guard 安全兜底
│   ├── pipeline.py      # 流程编排
│   ├── server.py        # FastAPI 服务
│   └── cli.py           # 命令行入口
├── scripts/train.py     # 重新训练分类模型
├── data/sample_train.csv
└── models/text_fraud_classifier   # 内置已训练分类模型
```

## 快速开始

```bat
start.bat
```

启动后：
- 接口文档：http://127.0.0.1:8000/docs
- 健康检查：GET /health
- 模型状态：GET /api/models
- 文本检测：POST /api/text-detect

请求示例：

```json
POST /api/text-detect
{
  "text": "您的快递丢失可赔付200元请点击链接填写银行卡信息",
  "explain": true,
  "guard": true
}
```

响应包含：风险等级、诈骗类型、置信度、命中规则、解释、建议、安全兜底结果。

命令行检测：

```bat
detect.bat --text "您的快递丢失可赔付200元请点击链接填写银行卡信息" --explain
```

## 模型配置（config.json）

| 配置项 | 默认路径 | 说明 |
|---|---|---|
| models.classifier | models/text_fraud_classifier | 分类模型（内置训练好的） |
| models.explainer | models/explainer | 本地解释模型（已内置，离线） |
| models.guard | models/guard | 安全兜底模型（已内置） |

- 全部为服务包内相对路径，移动整个文件夹即可，不依赖任何绝对路径
- 可用环境变量 `LLM_LOCAL_MODEL` / `LLM_API_KEY` 覆盖
- 未配置本地解释模型时自动回退：云端 API → 模板
- 详细交付说明见 `交付对接文档.md`

## 重新训练分类模型

```bat
python scripts/train.py --train_data data/sample_train.csv --epochs 20
xcopy /E /I model_output models\text_fraud_classifier
```

训练脚本默认使用 `D:\文本类模型\chinese-macbert-base` 作为基座，每类样本建议 300-1000 条。

## 部署说明

- 首次请求会加载模型（分类器约 10s；解释/兜底模型按需加载）
- 建议 `start.bat` 启动时带 `--preload` 参数（已默认），开机加载全部模型
- CPU 环境单条检测约 15-30s（解释为主）；GPU 环境可到毫秒级
- 服务为单进程部署，Qwen3 生成已加线程锁，避免并发冲突