/* ============================================================
   AI 能力中心 — Mock 数据
   模型 · 检测 · 聊天 · RAG · Prompt
   ============================================================ */

import type {
  AiModel, AiDetectionTask, ModelCallLog, AiChatRecord,
  HotQuestion, ReplyQuality, RagKnowledgeBase, RagDocument,
  RagIndexStatus, AiPrompt
} from '../types'

/* ===================================================================
   AI 模型管理
   =================================================================== */

export const modelPool: AiModel[] = [
  /* 文本检测 */
  { id: 'M-001', type: 'text', name: 'TextGuard-7B', version: 'v3.2.1', provider: '自研',
    accuracy: 98.7, avgLatency: 120, qps: 850,
    status: 'online', description: '基于自研7B参数大语言模型微调，专门针对中文诈骗文本检测。支持识别冒充客服、刷单、公检法等12类诈骗文本。',
    lastTrained: '2024-08-08', createdAt: '2024-03-15' },
  { id: 'M-002', type: 'text', name: 'BERT-Fraud-v2', version: 'v2.1.0', provider: '开源微调',
    accuracy: 95.4, avgLatency: 45, qps: 2200,
    status: 'online', description: '基于BERT-base-chinese微调的诈骗文本分类模型，轻量高效。支持85种诈骗关键词组合识别，适合高并发场景。',
    lastTrained: '2024-07-30', createdAt: '2024-04-10' },
  /* 图片检测 */
  { id: 'M-003', type: 'image', name: 'VisionFraud-XL', version: 'v1.8.0', provider: '自研',
    accuracy: 96.2, avgLatency: 340, qps: 420,
    status: 'online', description: '多模态视觉检测模型，支持OCR文字提取+图像特征匹配+二维码解析。可识别钓鱼页面截图、虚假证件、诈骗APP界面。',
    lastTrained: '2024-08-01', createdAt: '2024-05-20' },
  { id: 'M-004', type: 'image', name: 'OCR-Security-Pro', version: 'v2.0.3', provider: '合作开发',
    accuracy: 93.8, avgLatency: 180, qps: 680,
    status: 'online', description: '专注安全领域的OCR检测模型，支持模糊文字恢复、印章鉴别、PS痕迹检测。与公安部反诈中心联合训练。',
    lastTrained: '2024-07-28', createdAt: '2024-06-01' },
  /* 音频检测 */
  { id: 'M-005', type: 'audio', name: 'VoiceShield-ASR', version: 'v2.5.0', provider: '自研',
    accuracy: 89.5, avgLatency: 580, qps: 280,
    status: 'degraded', description: '语音识别+诈骗意图分析模型。支持普通话及7种方言的ASR转写，结合关键词+语气+情绪多维度判断。当前延迟偏高，优化中。',
    lastTrained: '2024-07-15', createdAt: '2024-04-25' },
  { id: 'M-006', type: 'audio', name: 'DeepVoice-Detect', version: 'v1.2.1', provider: '自研',
    accuracy: 82.3, avgLatency: 920, qps: 120,
    status: 'online', description: 'AI合成语音检测模型(Beta)。通过声纹特征分析识别TTS/语音克隆痕迹。目前准确率待提升，建议作为辅助检测手段。',
    lastTrained: '2024-08-05', createdAt: '2024-07-01' },
  /* 视频检测 */
  { id: 'M-007', type: 'video', name: 'VideoGuard-Deepfake', version: 'v1.5.2', provider: '自研',
    accuracy: 94.8, avgLatency: 820, qps: 80,
    status: 'online', description: '视频深度伪造检测模型。分析面部运动、光影一致性、帧间连续性等特征。支持主流Deepfake工具生成内容的识别。',
    lastTrained: '2024-08-03', createdAt: '2024-05-15' },
  { id: 'M-008', type: 'video', name: 'LiveStream-Scan', version: 'v1.0.5', provider: '合作开发',
    accuracy: 88.1, avgLatency: 450, qps: 150,
    status: 'offline', description: '直播内容实时检测模型。通过帧采样+OCR+语音识别实现直播间的违规内容检测。当前因模型升级暂时下线。',
    lastTrained: '2024-06-20', createdAt: '2024-04-01' }
]

export function queryModels(params: {
  page?: number; pageSize?: number; type?: string; status?: string; keyword?: string
}): { list: AiModel[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, status, keyword } = params
  let filtered = [...modelPool]
  if (type && type !== 'all') filtered = filtered.filter((m) => m.type === type)
  if (status && status !== 'all') filtered = filtered.filter((m) => m.status === status)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((m) => m.name.toLowerCase().includes(kw) || m.description.toLowerCase().includes(kw))
  }
  filtered.sort((a, b) => b.lastTrained.localeCompare(a.lastTrained))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getModelStats(type?: string) {
  const pool = type && type !== 'all' ? modelPool.filter((m) => m.type === type) : modelPool
  return {
    total: pool.length,
    online: pool.filter((m) => m.status === 'online').length,
    degraded: pool.filter((m) => m.status === 'degraded').length,
    avgAccuracy: pool.length ? +(pool.reduce((s, m) => s + m.accuracy, 0) / pool.length).toFixed(1) : 0
  }
}

/* ===================================================================
   AI 检测任务 & 结果
   =================================================================== */

export const taskPool: AiDetectionTask[] = [
  { id: 'TASK-001', type: 'text', modelName: 'TextGuard-7B', inputPreview: '【紧急通知】您的社保卡出现异常，请点击...', riskLevel: 'high', riskScore: 88, fraudType: '冒充公检法', result: '确认诈骗：冒充社保局钓鱼短信，链接指向仿冒网站', status: 'completed', startedAt: '2024-08-09 14:32', completedAt: '2024-08-09 14:32' },
  { id: 'TASK-002', type: 'image', modelName: 'VisionFraud-XL', inputPreview: '微信截图_可疑链接.png', riskLevel: 'high', riskScore: 92, fraudType: '冒充客服', result: '确认诈骗：仿冒京东客服退款页面，域名注册仅3天', status: 'completed', startedAt: '2024-08-09 14:30', completedAt: '2024-08-09 14:31' },
  { id: 'TASK-003', type: 'audio', modelName: 'VoiceShield-ASR', inputPreview: '电话录音_20240809_003.mp3', riskLevel: 'medium', riskScore: 65, fraudType: '冒充熟人', result: '疑似诈骗：语音中含"妈我出事了快转钱"话术，声纹匹配度32%', status: 'completed', startedAt: '2024-08-09 13:15', completedAt: '2024-08-09 13:16' },
  { id: 'TASK-004', type: 'video', modelName: 'VideoGuard-Deepfake', inputPreview: '短视频_投资理财广告.mp4', riskLevel: 'medium', riskScore: 72, fraudType: '虚假投资', result: '疑似诈骗：存在AI生成痕迹，承诺月收益30%', status: 'completed', startedAt: '2024-08-09 12:10', completedAt: '2024-08-09 12:12' },
  { id: 'TASK-005', type: 'text', modelName: 'BERT-Fraud-v2', inputPreview: '专业办理大额信用卡，额度5-50万...', riskLevel: 'high', riskScore: 89, fraudType: '虚假贷款', result: '确认诈骗：虚假信用卡代办广告', status: 'completed', startedAt: '2024-08-09 11:45', completedAt: '2024-08-09 11:45' },
  { id: 'TASK-006', type: 'image', modelName: 'OCR-Security-Pro', inputPreview: '宣传单_保健品.jpg', riskLevel: 'medium', riskScore: 60, fraudType: '养老诈骗', result: '疑似违规：夸大宣传保健品功效，声称可治愈糖尿病', status: 'completed', startedAt: '2024-08-09 10:30', completedAt: '2024-08-09 10:31' },
  { id: 'TASK-007', type: 'text', modelName: 'TextGuard-7B', inputPreview: '哥哥，我在这个平台赚了好多，你也来...', riskLevel: 'medium', riskScore: 58, fraudType: '交友诈骗', result: '疑似杀猪盘引流：以赚钱分享诱导下载虚假平台', status: 'completed', startedAt: '2024-08-09 09:20', completedAt: '2024-08-09 09:20' },
  { id: 'TASK-008', type: 'audio', modelName: 'DeepVoice-Detect', inputPreview: '语音消息_20240809.wav', riskLevel: 'low', riskScore: 22, fraudType: '其他', result: '正常：未检测到AI合成痕迹，声纹特征自然', status: 'completed', startedAt: '2024-08-09 08:55', completedAt: '2024-08-09 08:56' },
  { id: 'TASK-009', type: 'video', modelName: 'VideoGuard-Deepfake', inputPreview: '直播回放_投资推介_2.mp4', riskLevel: 'high', riskScore: 86, fraudType: '虚假投资', result: '确认诈骗：多人晒收益诱导跟投，疑似庞氏骗局', status: 'completed', startedAt: '2024-08-09 08:10', completedAt: '2024-08-09 08:12' },
  { id: 'TASK-010', type: 'text', modelName: 'TextGuard-7B', inputPreview: '你好，我是你儿子的朋友，他出车祸了...', riskLevel: 'high', riskScore: 91, fraudType: '冒充熟人', result: '确认诈骗：经典"猜猜我是谁"升级版', status: 'completed', startedAt: '2024-08-09 07:30', completedAt: '2024-08-09 07:30' },
  /* running */
  { id: 'TASK-011', type: 'image', modelName: 'VisionFraud-XL', inputPreview: 'APP截图_贷款界面_2.png', riskLevel: '-', riskScore: -1, fraudType: '-', result: '检测中...', status: 'running', startedAt: '2024-08-09 15:00', completedAt: '-' },
  { id: 'TASK-012', type: 'audio', modelName: 'VoiceShield-ASR', inputPreview: '电话录音_实时检测.mp3', riskLevel: '-', riskScore: -1, fraudType: '-', result: '检测中...', status: 'running', startedAt: '2024-08-09 15:01', completedAt: '-' }
]

export function queryTasks(params: {
  page?: number; pageSize?: number; type?: string; riskLevel?: string; status?: string; keyword?: string
}): { list: AiDetectionTask[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, riskLevel, status, keyword } = params
  let filtered = [...taskPool]
  if (type && type !== 'all') filtered = filtered.filter((t) => t.type === type)
  if (riskLevel && riskLevel !== 'all') filtered = filtered.filter((t) => t.riskLevel === riskLevel)
  if (status && status !== 'all') filtered = filtered.filter((t) => t.status === status)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((t) => t.inputPreview.toLowerCase().includes(kw) || t.fraudType.toLowerCase().includes(kw) || t.result.toLowerCase().includes(kw))
  }
  filtered.sort((a, b) => b.startedAt.localeCompare(a.startedAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getTaskStats() {
  return {
    today: taskPool.filter((t) => t.startedAt.startsWith('2024-08-09')).length,
    completed: taskPool.filter((t) => t.status === 'completed').length,
    running: taskPool.filter((t) => t.status === 'running').length,
    highRisk: taskPool.filter((t) => t.riskLevel === 'high').length
  }
}

/* ===================================================================
   模型调用记录
   =================================================================== */

export const callLogPool: ModelCallLog[] = [
  { id: 'LOG-001', modelName: 'TextGuard-7B', type: 'text', caller: '检测服务', inputTokens: 256, outputTokens: 128, latency: 118, success: true, createdAt: '2024-08-09 14:32:15' },
  { id: 'LOG-002', modelName: 'VisionFraud-XL', type: 'image', caller: '检测服务', inputTokens: 1024, outputTokens: 256, latency: 335, success: true, createdAt: '2024-08-09 14:31:00' },
  { id: 'LOG-003', modelName: 'VoiceShield-ASR', type: 'audio', caller: '检测服务', inputTokens: 2048, outputTokens: 512, latency: 575, success: true, createdAt: '2024-08-09 13:16:00' },
  { id: 'LOG-004', modelName: 'VideoGuard-Deepfake', type: 'video', caller: '检测服务', inputTokens: 8192, outputTokens: 1024, latency: 815, success: true, createdAt: '2024-08-09 12:12:00' },
  { id: 'LOG-005', modelName: 'BERT-Fraud-v2', type: 'text', caller: '检测服务', inputTokens: 128, outputTokens: 64, latency: 42, success: true, createdAt: '2024-08-09 11:45:00' },
  { id: 'LOG-006', modelName: 'TextGuard-7B', type: 'text', caller: '聊天助手', inputTokens: 512, outputTokens: 256, latency: 125, success: true, createdAt: '2024-08-09 11:30:00' },
  { id: 'LOG-007', modelName: 'VoiceShield-ASR', type: 'audio', caller: '检测服务', inputTokens: 1536, outputTokens: 384, latency: 610, success: false, errorMsg: '音频格式不支持(OGG→WAV转码失败)', createdAt: '2024-08-09 10:45:00' },
  { id: 'LOG-008', modelName: 'TextGuard-7B', type: 'text', caller: '检测服务', inputTokens: 320, outputTokens: 160, latency: 115, success: true, createdAt: '2024-08-09 10:20:00' },
  { id: 'LOG-009', modelName: 'VisionFraud-XL', type: 'image', caller: '检测服务', inputTokens: 2048, outputTokens: 512, latency: 348, success: true, createdAt: '2024-08-09 09:55:00' },
  { id: 'LOG-010', modelName: 'LiveStream-Scan', type: 'video', caller: '直播监控', inputTokens: 4096, outputTokens: 768, latency: 452, success: false, errorMsg: '模型已下线', createdAt: '2024-08-09 09:30:00' },
  { id: 'LOG-011', modelName: 'TextGuard-7B', type: 'text', caller: '聊天助手', inputTokens: 384, outputTokens: 192, latency: 122, success: true, createdAt: '2024-08-09 09:10:00' },
  { id: 'LOG-012', modelName: 'DeepVoice-Detect', type: 'audio', caller: '检测服务', inputTokens: 3072, outputTokens: 640, latency: 918, success: true, createdAt: '2024-08-09 08:56:00' },
  { id: 'LOG-013', modelName: 'BERT-Fraud-v2', type: 'text', caller: '检测服务', inputTokens: 96, outputTokens: 48, latency: 38, success: true, createdAt: '2024-08-09 08:30:00' },
  { id: 'LOG-014', modelName: 'TextGuard-7B', type: 'text', caller: 'RAG检索', inputTokens: 768, outputTokens: 384, latency: 130, success: true, createdAt: '2024-08-09 08:00:00' },
  { id: 'LOG-015', modelName: 'VideoGuard-Deepfake', type: 'video', caller: '检测服务', inputTokens: 6144, outputTokens: 896, latency: 828, success: true, createdAt: '2024-08-09 07:45:00' }
]

export function queryCallLogs(params: {
  page?: number; pageSize?: number; modelName?: string; type?: string; success?: string; keyword?: string
}) {
  const { page = 1, pageSize = 10, modelName, type, success, keyword } = params
  let filtered = [...callLogPool]
  if (modelName && modelName !== 'all') filtered = filtered.filter((l) => l.modelName === modelName)
  if (type && type !== 'all') filtered = filtered.filter((l) => l.type === type)
  if (success === 'true') filtered = filtered.filter((l) => l.success)
  else if (success === 'false') filtered = filtered.filter((l) => !l.success)
  if (keyword) filtered = filtered.filter((l) => l.modelName.toLowerCase().includes(keyword.toLowerCase()) || l.caller.toLowerCase().includes(keyword.toLowerCase()))
  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getCallLogStats() {
  return {
    total: callLogPool.length,
    success: callLogPool.filter((l) => l.success).length,
    failed: callLogPool.filter((l) => !l.success).length,
    avgLatency: +(callLogPool.reduce((s, l) => s + l.latency, 0) / callLogPool.length).toFixed(0)
  }
}

export const MODEL_NAMES = [...new Set(callLogPool.map((l) => l.modelName))]

/* ===================================================================
   AI 聊天管理
   =================================================================== */

export const chatPool: AiChatRecord[] = [
  { id: 'CHAT-001', userId: 'U-1001', userName: '张大爷', question: '我收到一条短信说我的社保卡异常，需要点击链接验证，这是诈骗吗？', answer: '是的，这是典型的冒充社保局的诈骗短信。正规社保部门不会通过短信链接要求您验证身份。建议您：\n1. 不要点击链接\n2. 删除该短信\n3. 通过官方渠道12333查询社保信息', fraudType: '冒充公检法', feedback: 'positive', rating: 5, createdAt: '2024-08-09 14:30' },
  { id: 'CHAT-002', userId: 'U-1003', userName: '王奶奶', question: '有人打电话说是我孙子，说在外面出事了需要钱，我该怎么办？', answer: '王奶奶，请不要慌张！这是"冒充亲友"诈骗的常见手法。请务必做到：\n1. 不要立即转账\n2. 挂断电话后，用您自己存的号码打给您孙子确认\n3. 如果联系不上，联系其他家人核实\n4. 真警察不会阻止您告诉家人', fraudType: '冒充熟人', feedback: 'positive', rating: 5, createdAt: '2024-08-09 13:15' },
  { id: 'CHAT-003', userId: 'U-1010', userName: '郑先生', question: '网上有人说可以帮我追回被骗的钱，但要先付2000元"办案费"，可信吗？', answer: '千万不要相信！这是"二次诈骗"——专门针对已被骗受害人的诈骗手法。\n\n重要提醒：\n1. 任何声称能"百分百追回"的都是骗子\n2. 真正的警方和律师不会要求先行收费\n3. 追回被骗资金请直接联系警方\n4. 不要向任何"追款机构"转账', fraudType: '二次诈骗', feedback: 'positive', rating: 4, createdAt: '2024-08-09 11:20' },
  { id: 'CHAT-004', userId: 'U-1005', userName: '刘阿姨', question: 'AI换脸诈骗是什么？我该怎么防范？', answer: 'AI换脸诈骗是利用人工智能技术，将诈骗分子的面部替换为您亲友面部，制作逼真的视频通话来实施诈骗。\n\n防范建议：\n1. 视频通话中涉及转账时，通过其他方式二次确认\n2. 注意观察面部边缘是否有模糊或抖动\n3. 要求对方做出特定动作（如转头、挥手）\n4. 与家人提前约定转账暗号\n5. 减少在社交平台公开分享高清照片和视频', fraudType: 'AI换脸诈骗', feedback: 'positive', rating: 5, createdAt: '2024-08-09 10:05' },
  { id: 'CHAT-005', userId: 'U-1002', userName: '李明', question: '我在直播间看到"内部消息，稳赚不赔"的投资广告，可信吗？', answer: '绝对不能信！任何承诺"稳赚不赔"的投资宣传都是诈骗。正规投资理财：\n1. 必须进行风险提示\n2. 收益率与风险成正比\n3. 不存在"内部消息"\n\n建议：\n- 投资请通过银行、证券公司等正规渠道\n- 年化收益超过6%就要高度警惕\n- 下载国家反诈中心APP', fraudType: '虚假投资', feedback: 'none', rating: 0, createdAt: '2024-08-09 09:45' },
  { id: 'CHAT-006', userId: 'U-1012', userName: '韩阿姨', question: '快递丢了要加微信退款，我已经加了，现在对方要我扫码，我该扫吗？', answer: '韩阿姨，请立即停止操作！这是典型的"快递理赔"诈骗。\n\n紧急处理：\n1. 绝对不要扫码！\n2. 删除对方微信\n3. 如果已经扫码但未转账，立即修改支付密码\n4. 如果已经转账，立即拨打110和银行客服\n\n正规快递理赔通过购物APP或快递公司官方渠道处理，不会要求加微信。', fraudType: '冒充客服', feedback: 'positive', rating: 5, createdAt: '2024-08-09 08:30' },
  { id: 'CHAT-007', userId: 'U-1007', userName: '周女士', question: '我妈妈最近经常参加"健康讲座"，每次回来都买几千块的保健品，怎么办？', answer: '这是专门针对老年人的"保健品会销"诈骗套路。建议您：\n\n1. 耐心沟通，不要指责\n2. 陪妈妈去正规医院体检，用真实数据说话\n3. 向市场监管部门举报虚假宣传\n4. 帮妈妈安装国家反诈中心APP\n5. 多陪伴，减少老人被"情感营销"钻空子的机会\n\n法律依据：《食品安全法》规定保健品不能宣传治疗功效。', fraudType: '养老诈骗', feedback: 'positive', rating: 4, createdAt: '2024-08-08 18:20' },
  { id: 'CHAT-008', userId: 'U-1015', userName: '蒋女士', question: '我在交友软件上认识了一个人，聊了两周了，他让我在一个平台上投资，我该投吗？', answer: '请立即停止！这是经典的"杀猪盘"诈骗！\n\n识别信号：\n- 认识不久就"谈情说爱"\n- 对方总是拒绝视频通话\n- "无意中"提到投资/赚钱\n- 推荐"稳赚"的理财平台\n\n正确做法：\n1. 立即停止一切转账\n2. 保存聊天记录作为证据\n3. 拉黑对方并举报\n4. 如已投入资金，立即报警', fraudType: '交友诈骗', feedback: 'positive', rating: 5, createdAt: '2024-08-08 15:10' }
]

export const hotQuestions: HotQuestion[] = [
  { id: 'HQ-001', question: '如何识别冒充客服的诈骗电话？', category: '冒充客服', askCount: 2340, lastAsked: '2024-08-09 14:55' },
  { id: 'HQ-002', question: '国家反诈中心APP怎么用？', category: '防骗工具', askCount: 1980, lastAsked: '2024-08-09 14:30' },
  { id: 'HQ-003', question: '96110是什么电话？一定要接吗？', category: '防骗知识', askCount: 1870, lastAsked: '2024-08-09 14:10' },
  { id: 'HQ-004', question: 'AI换脸诈骗有哪些特征？如何防范？', category: 'AI诈骗', askCount: 1650, lastAsked: '2024-08-09 13:45' },
  { id: 'HQ-005', question: '老年人最容易被哪种方式诈骗？', category: '养老诈骗', askCount: 1520, lastAsked: '2024-08-09 13:20' },
  { id: 'HQ-006', question: '刷单兼职为什么是违法的？', category: '刷单诈骗', askCount: 1410, lastAsked: '2024-08-09 12:50' },
  { id: 'HQ-007', question: '被骗后第一时间应该做什么？', category: '应急处理', askCount: 1380, lastAsked: '2024-08-09 11:30' },
  { id: 'HQ-008', question: '什么是"杀猪盘"？怎么识别？', category: '交友诈骗', askCount: 1250, lastAsked: '2024-08-09 10:15' },
  { id: 'HQ-009', question: '公检法机关会通过电话办案吗？', category: '冒充公检法', askCount: 1180, lastAsked: '2024-08-09 09:40' },
  { id: 'HQ-010', question: '收到"安全账户"转账要求怎么办？', category: '冒充公检法', askCount: 1050, lastAsked: '2024-08-09 08:55' },
  { id: 'HQ-011', question: '虚拟货币投资靠谱吗？', category: '虚假投资', askCount: 980, lastAsked: '2024-08-08 22:10' },
  { id: 'HQ-012', question: 'FaceTime诈骗是怎么回事？', category: '新型诈骗', askCount: 890, lastAsked: '2024-08-08 20:30' }
]

export const replyQualityPool: ReplyQuality[] = [
  { date: '08/03', totalReplies: 845, accurateReplies: 792, inaccurateReplies: 53, accuracyRate: 93.7 },
  { date: '08/04', totalReplies: 902, accurateReplies: 851, inaccurateReplies: 51, accuracyRate: 94.3 },
  { date: '08/05', totalReplies: 768, accurateReplies: 721, inaccurateReplies: 47, accuracyRate: 93.9 },
  { date: '08/06', totalReplies: 920, accurateReplies: 873, inaccurateReplies: 47, accuracyRate: 94.9 },
  { date: '08/07', totalReplies: 1035, accurateReplies: 978, inaccurateReplies: 57, accuracyRate: 94.5 },
  { date: '08/08', totalReplies: 890, accurateReplies: 845, inaccurateReplies: 45, accuracyRate: 94.9 },
  { date: '08/09', totalReplies: 756, accurateReplies: 722, inaccurateReplies: 34, accuracyRate: 95.5 }
]

/* ===================================================================
   RAG 知识库管理
   =================================================================== */

export const kbPool: RagKnowledgeBase[] = [
  { id: 'KB-001', name: '反诈案例库', description: '收录近3年来的典型诈骗案例，包含冒充客服、刷单、虚假投资等12大类，共计5000+案例', docCount: 5230, chunkCount: 41840, vectorDim: 1536, embeddingModel: 'text-embedding-3-large', status: 'ready', lastIndexed: '2024-08-09 08:00', createdAt: '2024-03-01' },
  { id: 'KB-002', name: '法律法规库', description: '涵盖《反电信网络诈骗法》《刑法》《个人信息保护法》等相关法律法规及司法解释', docCount: 1860, chunkCount: 29760, vectorDim: 1536, embeddingModel: 'text-embedding-3-large', status: 'ready', lastIndexed: '2024-08-08 20:00', createdAt: '2024-03-15' },
  { id: 'KB-003', name: '防骗技巧库', description: '面向不同人群（老年人、学生、白领等）的防骗指南和实用技巧，包含图文和视频脚本', docCount: 3120, chunkCount: 24960, vectorDim: 1536, embeddingModel: 'text-embedding-3-large', status: 'indexing', lastIndexed: '2024-08-09 13:00', createdAt: '2024-04-20' },
  { id: 'KB-004', name: '诈骗话术库', description: '收集各类诈骗话术模板、关键词组合、心理操控手法分析，用于模型训练和规则匹配', docCount: 8450, chunkCount: 50700, vectorDim: 1536, embeddingModel: 'text-embedding-3-large', status: 'ready', lastIndexed: '2024-08-09 06:00', createdAt: '2024-05-10' },
  { id: 'KB-005', name: '客服FAQ库', description: 'AI反诈助手对话系统的FAQ知识库，包含常见问题及其标准回答模板', docCount: 680, chunkCount: 4080, vectorDim: 1536, embeddingModel: 'text-embedding-3-small', status: 'error', lastIndexed: '2024-08-08 15:00', createdAt: '2024-06-01' }
]

export const docPool: RagDocument[] = [
  { id: 'DOC-001', kbId: 'KB-001', kbName: '反诈案例库', fileName: '冒充客服案例集_2024Q2.pdf', fileType: 'PDF', fileSize: 1280, chunkCount: 85, status: 'indexed', uploadedAt: '2024-08-09 08:00' },
  { id: 'DOC-002', kbId: 'KB-001', kbName: '反诈案例库', fileName: 'AI换脸诈骗案例分析.docx', fileType: 'DOCX', fileSize: 640, chunkCount: 42, status: 'indexed', uploadedAt: '2024-08-08 14:30' },
  { id: 'DOC-003', kbId: 'KB-002', kbName: '法律法规库', fileName: '反电信网络诈骗法全文.pdf', fileType: 'PDF', fileSize: 520, chunkCount: 68, status: 'indexed', uploadedAt: '2024-08-08 10:00' },
  { id: 'DOC-004', kbId: 'KB-003', kbName: '防骗技巧库', fileName: '老年人防骗手册_2024版.docx', fileType: 'DOCX', fileSize: 890, chunkCount: 55, status: 'indexed', uploadedAt: '2024-08-07 16:20' },
  { id: 'DOC-005', kbId: 'KB-004', kbName: '诈骗话术库', fileName: '刷单诈骗话术模板.xlsx', fileType: 'XLSX', fileSize: 340, chunkCount: 120, status: 'indexed', uploadedAt: '2024-08-07 11:00' },
  { id: 'DOC-006', kbId: 'KB-001', kbName: '反诈案例库', fileName: '养老诈骗典型案例汇编.pdf', fileType: 'PDF', fileSize: 2100, chunkCount: 142, status: 'parsing', uploadedAt: '2024-08-09 14:00' },
  { id: 'DOC-007', kbId: 'KB-005', kbName: '客服FAQ库', fileName: '常见问题FAQ_v3.md', fileType: 'MD', fileSize: 180, chunkCount: 28, status: 'failed', uploadedAt: '2024-08-08 15:00' },
  { id: 'DOC-008', kbId: 'KB-003', kbName: '防骗技巧库', fileName: '青少年网络安全指南.docx', fileType: 'DOCX', fileSize: 560, chunkCount: 38, status: 'indexed', uploadedAt: '2024-08-06 09:30' },
  { id: 'DOC-009', kbId: 'KB-004', kbName: '诈骗话术库', fileName: '冒充公检法话术分析.pdf', fileType: 'PDF', fileSize: 750, chunkCount: 96, status: 'indexed', uploadedAt: '2024-08-05 14:00' },
  { id: 'DOC-010', kbId: 'KB-002', kbName: '法律法规库', fileName: '个人信息保护法解读.docx', fileType: 'DOCX', fileSize: 420, chunkCount: 52, status: 'indexed', uploadedAt: '2024-08-05 10:00' },
  { id: 'DOC-011', kbId: 'KB-001', kbName: '反诈案例库', fileName: '跨境电信诈骗案例分析.pdf', fileType: 'PDF', fileSize: 1680, chunkCount: 110, status: 'parsing', uploadedAt: '2024-08-09 15:00' },
  { id: 'DOC-012', kbId: 'KB-004', kbName: '诈骗话术库', fileName: '虚假投资话术分类.xlsx', fileType: 'XLSX', fileSize: 280, chunkCount: 95, status: 'indexed', uploadedAt: '2024-08-04 16:00' }
]

export const indexStatusPool: RagIndexStatus[] = [
  { id: 'IDX-001', kbId: 'KB-001', kbName: '反诈案例库', totalDocs: 5230, indexedDocs: 5230, pendingDocs: 0, failedDocs: 0, status: 'completed', lastIndexed: '2024-08-09 08:00' },
  { id: 'IDX-002', kbId: 'KB-002', kbName: '法律法规库', totalDocs: 1860, indexedDocs: 1860, pendingDocs: 0, failedDocs: 0, status: 'completed', lastIndexed: '2024-08-08 20:00' },
  { id: 'IDX-003', kbId: 'KB-003', kbName: '防骗技巧库', totalDocs: 3120, indexedDocs: 2890, pendingDocs: 230, failedDocs: 0, status: 'indexing', lastIndexed: '2024-08-09 13:00' },
  { id: 'IDX-004', kbId: 'KB-004', kbName: '诈骗话术库', totalDocs: 8450, indexedDocs: 8450, pendingDocs: 0, failedDocs: 0, status: 'completed', lastIndexed: '2024-08-09 06:00' },
  { id: 'IDX-005', kbId: 'KB-005', kbName: '客服FAQ库', totalDocs: 680, indexedDocs: 650, pendingDocs: 0, failedDocs: 30, status: 'error', lastIndexed: '2024-08-08 15:00' }
]

/* ===================================================================
   Prompt 管理
   =================================================================== */

export const promptPool: AiPrompt[] = [
  /* 检测 Prompt */
  { id: 'P-001', type: 'detection', name: '文本诈骗检测-v3', fraudType: '通用',
    systemPrompt: '你是一个专业的反诈检测专家。请分析以下文本内容，判断是否存在诈骗风险。请关注：1) 是否有诱导转账/点击链接的话术 2) 是否有冒充官方机构 3) 是否有紧迫性威胁 4) 是否有不合理的承诺/回报。请输出风险等级、诈骗类型和详细分析。',
    userPromptTemplate: '请分析以下文本的诈骗风险：\n{content}',
    version: 'v3.1', results: 45200, status: 'published',
    updatedAt: '2024-08-09 10:00', createdAt: '2024-06-01' },
  { id: 'P-002', type: 'detection', name: '图片OCR检测-v2', fraudType: '通用',
    systemPrompt: '你是图片内容安全检测专家。请对上传的图片进行OCR识别和内容分析，检测是否存在：1) 钓鱼网站截图 2) 虚假法律文书 3) 诈骗二维码 4) 仿冒APP界面。输出风险等级和详细说明。',
    userPromptTemplate: '请分析图片中的文字和视觉元素，检测诈骗风险。',
    version: 'v2.4', results: 28300, status: 'published',
    updatedAt: '2024-08-08 14:00', createdAt: '2024-06-15' },
  { id: 'P-003', type: 'detection', name: '音频诈骗检测-v1', fraudType: '通用',
    systemPrompt: '你是音频内容安全检测专家。请根据ASR转写文本分析通话/语音内容，检测是否存在诈骗话术。重点关注：冒充身份、转账要求、威胁恐吓、信息索取等行为。',
    userPromptTemplate: 'ASR转写文本：\n{transcript}\n\n通话时长：{duration}\n来电号码：{phone}',
    version: 'v1.8', results: 12100, status: 'published',
    updatedAt: '2024-08-05 11:00', createdAt: '2024-07-01' },
  { id: 'P-004', type: 'detection', name: '视频Deepfake检测-v2', fraudType: 'AI换脸诈骗',
    systemPrompt: '你是视频深度伪造检测专家。请分析视频中的人脸区域，检测AI换脸/深度伪造痕迹。关注：面部边缘融合、眨眼频率、光影一致性、头部运动轨迹。输出伪造概率和详细分析。',
    userPromptTemplate: '请分析该视频是否存在AI换脸/深度伪造痕迹。特别注意面部区域。',
    version: 'v2.1', results: 8900, status: 'draft',
    updatedAt: '2024-08-09 09:00', createdAt: '2024-07-15' },
  /* 聊天 Prompt */
  { id: 'P-005', type: 'chat', name: '反诈助手对话-v4', fraudType: undefined,
    systemPrompt: '你是"反诈小助手"，一个专业的防诈骗咨询AI助手。你的任务：1) 用通俗易懂的语言回答用户的防骗问题 2) 识别用户描述的场景中的诈骗风险 3) 提供具体可操作的防范建议 4) 对老年用户使用更简单耐心的语气。回复要求：先判断是否有风险，再解释原因，最后给出建议。',
    userPromptTemplate: '用户问题：{question}\n用户身份：{userRole}（{age}岁）',
    version: 'v4.2', results: undefined, status: 'published',
    updatedAt: '2024-08-09 08:00', createdAt: '2024-05-01' },
  { id: 'P-006', type: 'chat', name: '紧急劝阻对话-v2', fraudType: undefined,
    systemPrompt: '你是一个紧急反诈劝阻员。用户可能正在遭遇诈骗，你需要：1) 用坚定但温和的语气劝阻 2) 明确指出这是诈骗及原因 3) 给出"不要转账、挂断电话、拨打110"等紧急指令 4) 安抚用户情绪。语气要求：果断但不恐吓，专业但不冷漠。',
    userPromptTemplate: '用户当前行为：{userAction}\n疑似诈骗类型：{fraudType}\n已投入金额：{amount}',
    version: 'v2.0', results: undefined, status: 'published',
    updatedAt: '2024-08-03 15:00', createdAt: '2024-06-10' },
  /* 风险解释 Prompt */
  { id: 'P-007', type: 'explanation', name: '风险报告生成-v3', fraudType: '通用',
    systemPrompt: '你是反诈风险分析报告生成专家。请根据检测结果生成一份结构化的风险报告。报告需包含：1) 风险概述（一段话） 2) 风险等级和评分 3) 检测到的诈骗特征列表 4) 详细的防范建议 5) 相关案例参考。语言要求专业、准确、可操作。',
    userPromptTemplate: '检测结果：\n{detectionResult}\n\n请生成风险报告。',
    version: 'v3.0', results: undefined, status: 'published',
    updatedAt: '2024-08-07 10:00', createdAt: '2024-05-20' },
  { id: 'P-008', type: 'explanation', name: '老年人版风险说明-v2', fraudType: '养老诈骗',
    systemPrompt: '你是一个面向老年用户的风险解释助手。请用最简单、最贴近生活的语言解释检测到的诈骗风险。要求：1) 用比喻和生活例子 2) 大字分段，每段不超过3行 3) 重点突出"要做什么"和"不要做什么" 4) 语气要亲切有耐心。',
    userPromptTemplate: '检测到以下风险：{riskSummary}\n请用老年人能理解的语言解释。',
    version: 'v2.1', results: undefined, status: 'published',
    updatedAt: '2024-08-01 09:00', createdAt: '2024-06-20' }
]

export function queryPrompts(params: {
  page?: number; pageSize?: number; type?: string; status?: string; keyword?: string
}): { list: AiPrompt[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, status, keyword } = params
  let filtered = [...promptPool]
  if (type && type !== 'all') filtered = filtered.filter((p) => p.type === type)
  if (status && status !== 'all') filtered = filtered.filter((p) => p.status === status)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((p) => p.name.toLowerCase().includes(kw) || p.systemPrompt.toLowerCase().includes(kw))
  }
  filtered.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getPromptStats() {
  return {
    total: promptPool.length,
    detection: promptPool.filter((p) => p.type === 'detection').length,
    chat: promptPool.filter((p) => p.type === 'chat').length,
    explanation: promptPool.filter((p) => p.type === 'explanation').length
  }
}

/* 通用查询辅助 */
export function queryDocs(params: { page?: number; pageSize?: number; kbId?: string; status?: string; keyword?: string }) {
  const { page = 1, pageSize = 10, kbId, status, keyword } = params
  let filtered = [...docPool]
  if (kbId && kbId !== 'all') filtered = filtered.filter((d) => d.kbId === kbId)
  if (status && status !== 'all') filtered = filtered.filter((d) => d.status === status)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((d) => d.fileName.toLowerCase().includes(kw))
  }
  filtered.sort((a, b) => b.uploadedAt.localeCompare(a.uploadedAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}
