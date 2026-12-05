---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: de4241b32a41faadea461ac94ca1a39e_746cf3e6ae8f11f1b128525400f8a581
    ReservedCode1: ZJoasGj0umRCDeaHOWl+Gz+5U73jto3dyEJighGZoB5EWUbFuy0Bzrdxk+QP+T4HBfwJS3DKRrma58+VU+iwG3V3kZg9q6D/CHUXUAotCE3iexhNowEMzT6SsNqve3Z7TT4oVc4CCz8AToFe+0vzkJKBA9eqaAIPMCd+Pj9KUVzQEGiGCWYGKSzBURQ=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: de4241b32a41faadea461ac94ca1a39e_746cf3e6ae8f11f1b128525400f8a581
    ReservedCode2: ZJoasGj0umRCDeaHOWl+Gz+5U73jto3dyEJighGZoB5EWUbFuy0Bzrdxk+QP+T4HBfwJS3DKRrma58+VU+iwG3V3kZg9q6D/CHUXUAotCE3iexhNowEMzT6SsNqve3Z7TT4oVc4CCz8AToFe+0vzkJKBA9eqaAIPMCd+Pj9KUVzQEGiGCWYGKSzBURQ=
---

# 智能守护改造方案：聊天内容自动检测与告警闭环

- 日期：2026-09-12
- 项目：反诈助手（FastAPI + uni-app 小程序 + Vue3 管理后台，五大 AI 模块本地部署）
- 状态：设计稿（待评审）

## 1. 背景与目标

当前产品为「被动检测 + 守护」形态：被守护人主动携带内容到分析页检测，家庭守护只展示检测历史与安全分，无主动告警能力。

本改造将产品主线调整为「以智能检测为主的主动守护」：

> 老人/普通用户开通权限后，其聊天内容（转发/粘贴，二期扩展为自动采集）进入自动分析；命中诈骗风险时，立即通知绑定的管理员（监护人），并形成可审计的告警闭环。

### 目标拆解

- P0（一期）：聊天内容手动转发/粘贴 → 自动分析 → 命中即告警 + 通知管理员 → 管理员处理闭环。
- P1（二期）：轻量安卓采集 App 自动捕获消息 → 复用同一告警链路。
- 约束：五大模块保持本地模型；不接云端大模型 API。

## 2. 核心约束（方案成立的边界）

微信小程序运行在微信沙箱内，**无法**：
- 读取用户短信/微信/QQ 等其他应用数据（无系统级权限）；
- 后台常驻自动运行（生命周期受微信控制）；
- 通用屏幕共享/录屏被 AI 自动分析（无该能力，TRTC 为付费实时流且读不到历史）。

因此「自动读取」只能发生在小程序之外（安卓采集 App 的通知监听/无障碍通道），小程序承担：分析展示端 + 权限开关 + 管理员告警接收端。

## 3. 总体架构与数据流

```
[被守护人]
  一期：小程序内 转发/粘贴 聊天片段
  二期：安卓采集App(通知监听/无障碍) ──POST──▶ 后端 /api/v1/intake/messages
                    │                                     │
                    └──(自动上传新消息)─────────────────────┤
                                                          ▼
                                                后端 自动分析服务
                                          (入 det_records → 调 /api/ai/detect 本地模型)
                                                          │
                                          命中 high/medium？
                                                          │ 是
                                                          ▼
                                                生成 GuardianAlert 告警
                                                          │
                          ┌───────────────────────────────┼───────────────┐
                          ▼                               ▼               ▼
                    通知管理员(监护人)               小程序「守护·告警」  管理后台「告警记录」
                 订阅消息/短信/站内推送               待办列表与处理      GuardianManageView 做实
```

关键点：**告警判定统一在检测完成后台链路触发**（detection 完成 hook），与被守护人主动/自动上传无关，一份逻辑同时服务一期与二期。

## 4. 数据模型改动（backend/app/models/）

### 4.1 新增 `GuardianAlert`（告警表，并入 models/guardian.py，与 GuardianRelation 同文件）

字段设计：

| 字段 | 类型 | 说明 |
|---|---|---|
| id | pk | 主键 |
| relation_id | FK guardian_relations.id | 触发告警的守护关系 |
| ward_id | FK sys_users.id | 被守护人 |
| guardian_id | FK sys_users.id | 管理员（冗余，方便查询） |
| det_record_id | FK det_records.id | 关联检测记录（可审计回溯原文） |
| risk_level | ENUM(high, medium) | 触发等级 |
| risk_score | DECIMAL(5,2) | 评分快照 |
| fraud_type | String(64) | 诈骗类型快照 |
| content_preview | String(512) | 涉事内容脱敏摘要（原文存 det_records.content） |
| status | ENUM(new, read, handled, ignored) | 告警处理状态，默认 new |
| notify_channel | String(32) | 实际推送通道：subscribe/sms/app/None |
| notified_at | DateTime, null | 推送时间 |
| read_at / handled_at | DateTime, null | 处理时间 |
| handle_note | Text, null | 管理员处理备注 |

索引：`idx_guardian_status(status)`、`(guardian_id, status)`、`(ward_id)`。

### 4.2 `sys_users` 或 `sys_user_profiles` 增加守护权限字段

JSON 字段 `guardian_perms`（存于 `sys_user_profiles`，避免改 sys_users 主表）：
```json
{"auto_analyze_chat": true, "auto_capture_sms": false, "capture_channels": ["wechat_notify","sms"]}
```
- `auto_analyze_chat`：被守护人是否授权「聊天内容自动分析」（一期转发粘贴与二期自动采集共用此开关，二期时需在此 base 之上二次授权系统权限）。

### 4.3 复用现有资产

- `guardian_relations`（bind/relations/respond/remove 已实现，无需重建）；
- `risk_rules` 规则表（二期可扩展自定义关键词规则加权）；
- `det_records.status` 现含 pending/running/completed/failed/reviewed/dismissed，够用；
- `sys_notification_templates` 通知模板表 + `sys_config` 配置表（短信/订阅消息参数落位）。

## 5. 后端改动清单（backend/app/api/v1/）

### 5.1 检测完成 → 告警 Hook（核心）

- 位置：`app/api/v1/detection.py` 的 `submit` / `app/api/ai/router.py` 的 `detect` 成功后。
- 逻辑：risk_level ∈ {high, medium} 时，查该用户 `guardian_relations` 中 status=active 且监护人为他人（guardian ≠ user）的关系；有则创建 GuardianAlert，并异步触发 NotificationService。
- 抽象为 `app/services/guardian/alarm.py`：`maybe_raise_alarm(db, user_id, det_record)` 单一入口，一期与二期数据流都调用它。

### 5.2 告警接口（小程序 + 后台共用语义）

| 接口 | 方法/路径 | 作用 |
|---|---|---|
| 告警列表（监护人视角） | GET `/guardian/alerts?status=&page=` | 我守护的告警，含被守护人/风险/时间/处理态 |
| 告警详情 | GET `/guardian/alerts/{id}` | 完整信息 + 关联检测记录 |
| 标记已读 | POST `/guardian/alerts/{id}/read` | 消除红点 |
| 处理告警 | PUT `/guardian/alerts/{id}/handle` | handled/ignored + 备注 |
| 守护权限查询/更新 | GET/PUT `/guardian/perms` | 被守护人读写 `guardian_perms` |
| 收藏到分析（管理员） | POST `/guardian/alerts/{id}/reanalyze` | 告警内容一键再检测 |
| 内容上报入口（二期前置） | POST `/intake/messages` | 采集端统一入库（见 §8） |
| 绑定关系内主动检测 | POST `/guardian/analyze` | 被守护人或管理员转发聊天片段：入 det_records + 复用 §5.1 hook |

### 5.3 通知服务抽象 `app/services/notify/`

- 接口 `NotificationService.notify_guardian(alert)`。
- 一期实现：
  - **站内/小程序订阅消息**：`wx.requestSubscribeMessage` 协议由小程序端发起订阅授权，后端保存订阅态（存 `sys_user_profiles.subscription`）；发送借助微信订阅消息 API（需正式 AppID，见 §9 风险）。
  - **短信**：抽象 provider，配置阿里云/腾讯云短信签名与模板到 `sys_config`，`send_sms(guardian.phone, ...)`，未配置 provider 时降级为站内。
- 降级策略：任一通道失败 → 记录 notify_channel=None，告警仍以站内待办可见。

## 6. 小程序改动清单（反诈助手/）

| 文件/位置 | 改动 |
|---|---|
| `pages/guardian/guardian.vue` | 增加「告警」Tab（列表/已读/处理），对接 §5.2 接口；绑定关系列表保留 |
| `pages/analysis/analysis.vue` | 增加「粘贴/转发聊天内容快速分析」入口（长按粘贴），复用现有 submit 链路并自动带出告警结果 |
| `pages/chat/chat.vue` | 文本对话侧增加「发送内容将同步 AI 反诈分析」提示与一键直达分析（媒体输入一期维持文本，二期接入真实上传） |
| `pages/mine/mine.vue` | 新增「智能守护」设置项：`auto_analyze_chat` 开关 + 授权说明（谁可见/用途/可随时关闭） |
| `pages/guardian/guardian.vue` 告警详情 | 被守护人/风险分级/涉事摘要/原文查看（需二次确认）/处理按钮 |
| `utils/api.js` / `adapter.js` | 新增告警与权限接口、字段适配（告警状态、风险分级中文映射） |
| `pages.json` | 如告警独立页则新增路由 `pages/guardian/alerts` 或 `pages/guardian/alert-detail` |

授权交互设计：首次开启 `auto_analyze_chat` 时弹《聊天内容自动分析授权说明》：仅用于反诈风险判定、涉事内容可能同步至监护人、可随时关闭；关闭后停止产生新告警，历史告警保留可删。

## 7. 管理后台改动清单（反诈助手后台/）

| 文件/位置 | 改动 |
|---|---|
| `src/views/guardian/GuardianManageView.vue` | 「告警记录」Tab 由"开发中"做实：告警列表（表头：被守护人/风险级/诈骗类型/时间/状态/操作），对接告警管理接口（GET 列表 / PUT 处理），支持按状态筛选、忽略/处理、备注 |
| 告警列表接口 | 新增管理侧 `GET /api/v1/admin/alerts` 复用告警核心逻辑（权限鉴权 admin token） |
| 路由 | 如拆独立页则挂 `Router`；当前 4 个孤儿后台页（AiRules/DataAnalysis/RiskCases/StatsOverview）不在本需求内，可选顺带挂载 |

## 8. 二期：安卓采集 App（预留，本轮不实现）

- 独立 Android 工程（Kotlin，minSdk 26）。
- 能力：短信通过 `RECEIVE_SMS` 监听；微信等 IM 新消息通过通知监听（NotificationListenerService）捕获摘要；可选无障碍读屏采集当前聊天界面文本。
- 鉴权与链路：设备级实名/二维码绑定被守护人账号 → `POST /api/v1/intake/messages`（携带 user_id + 设备 token + 消息片段，后端验签 + `auto_capture_sms` 开关校验）→ 复用 §5.1 告警 hook。
- 合规要点：仅采集用户明确授权的消息类型；本地脱敏；提供"停止采集"与数据删除入口。
- 上架评估：应用商店对无障碍/短信权限审核严格，可能需企业主体与隐私说明文档；可先侧载分发试用。

## 9. 合规与安全

1. **最小化**：只采集/分析明确授权的聊天片段，原文落库 `det_records.content`（已有），告警仅存脱敏摘要 `content_preview`。
2. **授权可撤销**：`guardian_perms` 支持随时关闭；关闭即停新告警。
3. **可审计**：告警全部关联 det_record_id，管理员可回溯原始检测记录与处理轨迹。
4. **数据生命周期**：一期数据删改沿用 det_records 既有规则；二期采集数据需额外提供清理定时任务（保留 N 天后删除原文）。
5. **不采集**：不读取通讯录、位置、相册等与反诈判定无关的数据。
6. 短信/订阅消息通道涉及正式商户资质，见 §10 风险。

## 10. 风险与待确认

| 编号 | 风险/待定 | 影响 | 应对 |
|---|---|---|---|
| R1 | 订阅消息需**正式 AppID** 且需申请消息模板；当前用 touristappid 游客模式 | 一期真机通知不可达 | 先落地站内告警列表，订阅/SMS 抽象为 provider，无凭据时优雅降级 |
| R2 | 短信通道需云厂商签名/模板审核 | 通知延迟 | 配置化，未开通前用站内替代 |
| R3 | 检测耗时（实测 ~34s）较长 | 告警即时性打折 | 通知在落库后立刻触发，分析耗时不影响告警语义；后续优化异步队列 |
| R4 | 二期采集 App 权限上架合规 | 分发受限 | 一期先把接口与告警闭环做好，二期侧载试点 |
| R5 | 聊天原文属敏感数据 | 合规风险 | 最小化+脱敏+可撤销+删除入口 |

## 11. 实施顺序（一期）

1. 数据模型：GuardianAlert 表 + guardian_perms 字段（迁移）→ 重启后端。
2. 后端：告警 hook（§5.1）→ 告警接口（§5.2）→ 通知服务抽象（§5.3）。
3. 输入端打通：`/guardian/analyze` 转发分析接口。
4. 小程序：guardian 告警 Tab → mine 权限开关 → analysis 粘贴入口。
5. 后台：GuardianManageView 告警 Tab 做实。
6. 联调：转发内容 → 命中 high → 告警生成 → 管理员处理 → 状态回填全链路。
7. 二期（另开）：intake 接口加固 + 安卓采集 App。

## 12. 验收标准（一期）

- 被守护人开启授权后，转发一段含钓鱼链接/索要验证码的聊天文本 → 分析命中 high → 守护关系中的管理员在小程序与后台看到新告警，可标记已读/处理并留备注。
- 关闭授权后不再产生新告警，历史告警保留。
- 管理后台「告警记录」页可筛选、处理、查看关联检测原文。
- 通知通道未配置 SMS/订阅时站内告警仍完整可用（降级无异常）。
*（内容由AI生成，仅供参考）*
