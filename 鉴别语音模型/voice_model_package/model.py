# -*- coding: utf-8 -*-
"""
语音深伪检测模型结构（AASIST 简化版）

这是从训练脚本中抽取出来的"模型结构"定义。
队友部署时只需要这个文件 + 模型权重文件（best_model_phone_robust_adv.pth），
不需要任何训练相关代码。

模型输入：原始波形 (batch, 48000)  —— 3 秒 @ 16kHz
模型输出：二分类 logits (batch, 2)  —— [真实概率, 合成概率]
"""
import torch
import torch.nn as nn


class AASIST(nn.Module):
    def __init__(self, num_classes=2):
        super().__init__()

        # 前端：原始波形 -> 特征图
        self.frontend = nn.Sequential(
            nn.Conv1d(1, 64, kernel_size=512, stride=256, padding=256),
            nn.BatchNorm1d(64),
            nn.LeakyReLU(0.3),
            nn.MaxPool1d(2),
        )

        # 编码器（多层卷积）
        self.encoder = nn.Sequential(
            nn.Conv1d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm1d(128),
            nn.LeakyReLU(0.3),
            nn.MaxPool1d(2),

            nn.Conv1d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm1d(256),
            nn.LeakyReLU(0.3),
            nn.MaxPool1d(2),

            nn.Conv1d(256, 256, kernel_size=3, padding=1),
            nn.BatchNorm1d(256),
            nn.LeakyReLU(0.3),
            nn.MaxPool1d(2),

            nn.Conv1d(256, 512, kernel_size=3, padding=1),
            nn.BatchNorm1d(512),
            nn.LeakyReLU(0.3),
            nn.MaxPool1d(2),
        )

        # 注意力池化
        self.attention = nn.Sequential(
            nn.Linear(512, 128),
            nn.Tanh(),
            nn.Linear(128, 1),
        )

        # 分类头
        self.classifier = nn.Sequential(
            nn.Linear(512, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        x = x.unsqueeze(1)              # (batch, 1, L)
        x = self.frontend(x)            # (batch, 64, T)
        x = self.encoder(x)             # (batch, 512, T)
        x = x.transpose(1, 2)           # (batch, T, 512)

        # 注意力池化
        weights = torch.softmax(self.attention(x), dim=1)  # (batch, T, 1)
        x = (x * weights).sum(dim=1)    # (batch, 512)

        out = self.classifier(x)        # (batch, 2)
        return out
