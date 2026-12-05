# -*- coding: utf-8 -*-
"""
语音深伪检测后端服务（FastAPI）

运行方式：
    1. pip install -r requirements.txt
    2. python serve_api.py
    3. 默认监听 http://0.0.0.0:8000

接口：
    GET  /health            健康检查
    POST /api/voice/detect  上传音频，返回是否为 AI 合成语音

小程序端调用示例（上传录音文件）：
    POST /api/voice/detect
    Content-Type: multipart/form-data，字段名 file
"""
import io
import os

import numpy as np
import torch
import librosa
from fastapi import FastAPI, UploadFile, File, HTTPException

from model import AASIST

# ============ 配置 ============
SAMPLE_RATE = 16000          # 采样率
AUDIO_SECONDS = 3.0          # 固定时长
AUDIO_LENGTH = int(SAMPLE_RATE * AUDIO_SECONDS)  # 48000 采样点

# 模型文件选择：
#   - best_model_phone_robust_adv.pth : 对抗训练版（默认，抗攻击能力强，推荐生产环境使用）
#   - best_model_phone_robust.pth     : 基线版（无对抗训练，增强合成检出率略高 0.97→1.00）
# 切换方式：修改下面 MODEL_FILE 变量即可
MODEL_FILE = "best_model_phone_robust.pth"
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), MODEL_FILE)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ============ 启动时加载模型 ============
model = AASIST().to(DEVICE)
checkpoint = torch.load(MODEL_PATH, map_location=DEVICE, weights_only=False)
model.load_state_dict(checkpoint["model_state_dict"])
model.eval()
print("模型加载成功，设备: %s" % DEVICE)

app = FastAPI(title="语音深伪检测服务")


@app.get("/health")
def health():
    return {"status": "ok", "device": str(DEVICE)}


@app.post("/api/voice/detect")
async def detect(file: UploadFile = File(...)):
    """上传音频文件，返回 AI 合成检测结果"""
    # 读取上传内容（先读进内存，兼容各种上传方式）
    content = await file.read()

    try:
        audio, _ = librosa.load(io.BytesIO(content), sr=SAMPLE_RATE, mono=True)
    except Exception as e:
        raise HTTPException(status_code=400, detail="音频解析失败: %s" % str(e))

    # 统一长度：截断或补零
    if len(audio) > AUDIO_LENGTH:
        audio = audio[:AUDIO_LENGTH]
    else:
        audio = np.pad(audio, (0, AUDIO_LENGTH - len(audio)), "constant")

    # 推理
    x = torch.FloatTensor(audio).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        prob = torch.softmax(model(x), dim=1)[0][1].item()  # 合成概率

    # 判断
    is_fake = prob > 0.5
    confidence = prob if is_fake else 1 - prob

    if is_fake:
        if prob > 0.9:
            risk_level = "高风险"
            message = "检测到明显的 AI 合成语音特征，疑似诈骗语音，请勿相信！"
        else:
            risk_level = "中风险"
            message = "该语音可能为 AI 合成，建议谨慎核实对方身份"
    else:
        risk_level = "低风险"
        message = "未检测到 AI 合成特征，语音为真实人声"

    return {
        "is_fake": is_fake,
        "confidence": round(confidence, 4),
        "risk_level": risk_level,
        "message": message,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
