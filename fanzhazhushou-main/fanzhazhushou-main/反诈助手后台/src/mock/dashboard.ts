/* ============================================================
   Mock 数据 — Dashboard & 风险中心
   后续替换为真实 API 请求即可
   ============================================================ */

import type { DashboardStats, DetectionRecord, AppUser, MetricItem, FraudRankItem, AiCapabilityStatus, UserDetailData, UserDetectionHistory, UserRiskTimeline, GuardianRelation, ContentItem, FraudCase, Course, CourseChapter, CourseQuiz, AiRuleConfig, AiAnalysisStep, AdminProcessRecord, RiskCaseEntry, RiskRuleConfig } from '../types'

/* ===================================================================
   Dashboard 统计数据
   =================================================================== */

export const mockDashboardStats: DashboardStats = {
  totalUsers: 48231,
  activeUsersToday: 2156,
  totalDetections: 128934,
  detectionsToday: 847,
  pendingReviews: 163,
  highRiskToday: 42,

  userTrend: [
    { date: '08/03', value: 1820 },
    { date: '08/04', value: 1950 },
    { date: '08/05', value: 2100 },
    { date: '08/06', value: 1980 },
    { date: '08/07', value: 2230 },
    { date: '08/08', value: 2156 },
    { date: '08/09', value: 2410 }
  ],

  detectionTrend: [
    { date: '08/03', value: 720 },
    { date: '08/04', value: 680 },
    { date: '08/05', value: 810 },
    { date: '08/06', value: 750 },
    { date: '08/07', value: 890 },
    { date: '08/08', value: 847 },
    { date: '08/09', value: 920 }
  ],

  fraudTypeDistribution: [
    { name: '冒充客服', count: 32450 },
    { name: '刷单诈骗', count: 28120 },
    { name: '虚假投资', count: 23180 },
    { name: '冒充公检法', count: 18940 },
    { name: '交友诈骗', count: 12180 },
    { name: '虚假贷款', count: 8490 },
    { name: '其他', count: 5574 }
  ],

  riskLevelDistribution: [
    { level: 'high', count: 12840 },
    { level: 'medium', count: 45120 },
    { level: 'low', count: 58940 },
    { level: 'none', count: 12034 }
  ]
}

/* ===================================================================
   检测记录全量池（供列表 + 详情使用）
   =================================================================== */

const detectionPool: DetectionRecord[] = [
  {
    id: 'DET-20240809-001', userId: 'U-1001', userName: '张大爷', type: 'image',
    content: '微信截图_可疑链接.png', riskLevel: 'high', riskScore: 92,
    fraudType: '冒充客服',
    reason: '检测到冒充京东客服的退款链接，要求输入银行卡信息。链接域名注册仅3天，与京东官方域名不符。',
    suggestion: '立即停止操作，不要点击链接。建议联系京东官方客服950618核实。同时建议开启国家反诈中心APP预警功能。',
    status: 'pending', createdAt: '2024-08-09 14:32:10'
  },
  {
    id: 'DET-20240809-002', userId: 'U-1002', userName: '李明', type: 'text',
    content: '【紧急通知】您的社保卡出现异常，请点击链接验证身份，否则将停止使用...',
    riskLevel: 'high', riskScore: 88,
    fraudType: '冒充公检法',
    reason: '冒充社保局发送钓鱼短信，诱导点击钓鱼链接。短信中存在紧迫性话术"紧急""停止使用"等关键词。',
    suggestion: '社保部门不会通过短信链接要求验证身份。请通过官方渠道12333查询。',
    status: 'pending', createdAt: '2024-08-09 13:45:22'
  },
  {
    id: 'DET-20240809-003', userId: 'U-1003', userName: '王奶奶', type: 'audio',
    content: '录音_008_20240809.mp3', riskLevel: 'medium', riskScore: 65,
    fraudType: '冒充熟人',
    reason: '检测到语音中包含"妈，我出事了，快转钱"等冒充子女的紧急求助话术，但声音与本人声纹匹配度仅32%。',
    suggestion: '建议通过视频通话或当面确认身份后再操作。可设置家庭转账暗号作为二次验证。',
    status: 'pending', createdAt: '2024-08-09 12:18:05'
  },
  {
    id: 'DET-20240809-004', userId: 'U-1004', userName: '赵强', type: 'text',
    content: '【兼职招聘】日入300-500，手机操作，无需经验，适合宝妈学生，添加QQ：2847xxxx...',
    riskLevel: 'high', riskScore: 85,
    fraudType: '刷单诈骗',
    reason: '经典刷单诈骗文案，以"高薪兼职""无需经验"为诱饵，诱导添加社交账号进一步实施诈骗。',
    suggestion: '刷单属于违法行为，正规兼职不会要求先行垫付资金。请通过正规招聘平台求职。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '已标记为高风险刷单，已加入关键词监测库。',
    createdAt: '2024-08-09 11:05:40', reviewedAt: '2024-08-09 14:20:00'
  },
  {
    id: 'DET-20240809-005', userId: 'U-1005', userName: '刘阿姨', type: 'video',
    content: '短视频_投资理财广告.mp4', riskLevel: 'medium', riskScore: 72,
    fraudType: '虚假投资',
    reason: '视频中承诺"月收益30%""稳赚不赔"等高额回报话术，疑似虚假投资理财推广。视频画面存在多处AI生成痕迹。',
    suggestion: '警惕高收益承诺，正规投资需通过持牌机构。建议向银保监会官网核实平台资质。',
    status: 'dismissed', reviewer: '系统管理员', reviewNote: '经核实为正常理财广告（夸张宣传但无诈骗实质），已加入白名单。',
    createdAt: '2024-08-09 10:22:18', reviewedAt: '2024-08-09 15:10:00'
  },
  {
    id: 'DET-20240809-006', userId: 'U-1006', userName: '陈大爷', type: 'image',
    content: '短信截图_中奖通知.jpg', riskLevel: 'high', riskScore: 94,
    fraudType: '冒充客服',
    reason: '检测到"恭喜中奖"类诈骗短信截图，要求先缴纳手续费才能领奖，经典中奖诈骗手法。',
    suggestion: '正规中奖活动不会要求先行缴费。请删除短信并标记为垃圾信息。',
    status: 'pending', createdAt: '2024-08-09 09:55:30'
  },
  {
    id: 'DET-20240808-007', userId: 'U-1007', userName: '赵奶奶', type: 'text',
    content: '我是派出所民警，你涉嫌洗钱，请把资金转到安全账户配合调查...',
    riskLevel: 'high', riskScore: 96,
    fraudType: '冒充公检法',
    reason: '冒充警察实施诈骗，话术中使用"安全账户""涉嫌洗钱"等典型公检法诈骗关键词。',
    suggestion: '公检法机关不存在"安全账户"，不会通过电话要求转账。请立即挂断并拨打110核实。',
    status: 'pending', createdAt: '2024-08-08 18:30:00'
  },
  {
    id: 'DET-20240808-008', userId: 'U-1008', userName: '孙强', type: 'text',
    content: '哥哥，我在这个平台赚了好多，你也来试试吧，邀请码888888',
    riskLevel: 'medium', riskScore: 58,
    fraudType: '虚假投资',
    reason: '检测到疑似"杀猪盘"引流话术，以赚钱分享为名诱导下载虚假投资APP。',
    suggestion: '警惕网友推荐的投资平台。投资前请通过证监会官网核实平台资质。',
    status: 'pending', createdAt: '2024-08-08 16:42:15'
  },
  {
    id: 'DET-20240808-009', userId: 'U-1001', userName: '张大爷', type: 'image',
    content: '二维码_活动推广.png', riskLevel: 'low', riskScore: 22,
    fraudType: '其他',
    reason: '检测到普通商业推广二维码，未发现明显的诈骗特征。',
    suggestion: '扫描来源不明的二维码仍需谨慎，建议开启微信安全扫码功能。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '正常推广，已放行。',
    createdAt: '2024-08-08 15:10:00', reviewedAt: '2024-08-08 16:00:00'
  },
  {
    id: 'DET-20240808-010', userId: 'U-1009', userName: '周女士', type: 'audio',
    content: '电话录音_20240808_003.mp3', riskLevel: 'high', riskScore: 90,
    fraudType: '冒充客服',
    reason: '冒充淘宝客服，声称"误开会员"需要取消，诱导用户进行转账操作。',
    suggestion: '淘宝客服不会通过电话要求转账。请通过淘宝APP内联系官方客服核实。',
    status: 'pending', createdAt: '2024-08-08 14:25:00'
  },
  {
    id: 'DET-20240808-011', userId: 'U-1010', userName: '吴大爷', type: 'text',
    content: '你好，我是你儿子的朋友，他出车祸了在医院，急需手术费...',
    riskLevel: 'high', riskScore: 91,
    fraudType: '冒充熟人',
    reason: '经典"猜猜我是谁"升级版诈骗，利用老人关心子女的心理实施诈骗。',
    suggestion: '请立即拨打子女本人的电话号码核实情况，不要向陌生账户转账。',
    status: 'pending', createdAt: '2024-08-08 11:48:00'
  },
  {
    id: 'DET-20240807-012', userId: 'U-1003', userName: '王奶奶', type: 'image',
    content: '宣传单_保健品.jpg', riskLevel: 'medium', riskScore: 60,
    fraudType: '其他',
    reason: '检测到夸大宣传的保健品广告，声称可"治愈糖尿病"，存在欺诈老年消费者风险。',
    suggestion: '保健品不能替代药物治疗。购买前请咨询医生或子女意见。',
    status: 'pending', createdAt: '2024-08-07 10:30:00'
  },
  {
    id: 'DET-20240807-013', userId: 'U-1011', userName: '郑先生', type: 'video',
    content: '直播回放_投资推介.mp4', riskLevel: 'medium', riskScore: 68,
    fraudType: '虚假投资',
    reason: '直播间内多人"晒收益"诱导观众跟投，疑似庞氏骗局包装。',
    suggestion: '正规投资理财需通过持牌机构。请警惕直播间内的高收益承诺。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '已标记，加入监测列表。通知用户关注。',
    createdAt: '2024-08-07 09:15:00', reviewedAt: '2024-08-07 15:30:00'
  },
  {
    id: 'DET-20240807-014', userId: 'U-1012', userName: '韩阿姨', type: 'text',
    content: '你的快递丢了，加微信退你钱，微信号：xxxxxx',
    riskLevel: 'high', riskScore: 83,
    fraudType: '冒充客服',
    reason: '冒充快递客服实施"快递理赔"诈骗，诱导添加微信后发送钓鱼链接。',
    suggestion: '快递理赔通过官方渠道处理。不要添加陌生人微信进行理赔操作。',
    status: 'pending', createdAt: '2024-08-07 08:50:00'
  },
  {
    id: 'DET-20240806-015', userId: 'U-1002', userName: '李明', type: 'image',
    content: 'APP截图_贷款界面.png', riskLevel: 'high', riskScore: 87,
    fraudType: '虚假贷款',
    reason: '检测到仿冒正规贷款APP界面，要求先缴纳"保证金""解冻费"等，典型贷款诈骗手法。',
    suggestion: '正规贷款机构不会在放款前收取任何费用。请通过银行或持牌金融机构办理贷款。',
    status: 'dismissed', reviewer: '系统管理员', reviewNote: '用户已自行识破，提交后未进行任何操作。',
    createdAt: '2024-08-06 20:15:00', reviewedAt: '2024-08-07 09:00:00'
  },
  {
    id: 'DET-20240806-016', userId: 'U-1013', userName: '冯同学', type: 'text',
    content: '在校大学生可申请教育补助金5000元，点击链接填写信息...',
    riskLevel: 'medium', riskScore: 70,
    fraudType: '其他',
    reason: '冒充教育部门发送虚假助学补助信息，诱导填写个人敏感信息。',
    suggestion: '教育补助金申请需通过学校或教育局官方渠道，不会通过短信链接办理。',
    status: 'pending', createdAt: '2024-08-06 19:30:00'
  },
  {
    id: 'DET-20240806-017', userId: 'U-1014', userName: '褚奶奶', type: 'audio',
    content: '电话录音_20240806.mp3', riskLevel: 'low', riskScore: 28,
    fraudType: '其他',
    reason: '检测到正常家庭通话内容，未发现诈骗相关关键词。来电号码为已存联系人。',
    suggestion: '通话正常，无需担心。继续保持警惕，不轻信陌生来电即可。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '误触发检测，正常通话。已优化规则。',
    createdAt: '2024-08-06 16:00:00', reviewedAt: '2024-08-06 17:30:00'
  },
  {
    id: 'DET-20240806-018', userId: 'U-1001', userName: '张大爷', type: 'text',
    content: '【系统通知】您的微信账号存在异常登录，请点击链接验证...',
    riskLevel: 'high', riskScore: 93,
    fraudType: '冒充客服',
    reason: '仿冒微信官方系统通知，诱导点击钓鱼链接。链接域名与微信官方域名不符。',
    suggestion: '微信安全通知不会通过短信链接发送。请直接在微信APP内查看安全通知。',
    status: 'pending', createdAt: '2024-08-06 14:20:00'
  },
  {
    id: 'DET-20240805-019', userId: 'U-1015', userName: '蒋女士', type: 'image',
    content: '聊天截图_恋爱交友.jpg', riskLevel: 'medium', riskScore: 64,
    fraudType: '交友诈骗',
    reason: '检测到疑似"杀猪盘"话术，对方在短时间内建立情感联系并提及投资话题。',
    suggestion: '网络交友需谨慎，不要向未见过面的网友转账或投资。建议开启视频通话验证身份。',
    status: 'pending', createdAt: '2024-08-05 21:10:00'
  },
  {
    id: 'DET-20240805-020', userId: 'U-1016', userName: '沈先生', type: 'text',
    content: '专业办理大额信用卡，额度5-50万，无视黑白户，当天下卡...',
    riskLevel: 'high', riskScore: 89,
    fraudType: '虚假贷款',
    reason: '虚假信用卡代办广告，以"无视征信""当天下卡"为噱头，实则骗取手续费和个人信息。',
    suggestion: '信用卡办理需通过银行正规渠道申请。任何"代办""包下"均为诈骗。',
    status: 'pending', createdAt: '2024-08-05 18:45:00'
  },
  {
    id: 'DET-20240805-021', userId: 'U-1017', userName: '韩大爷', type: 'image',
    content: '快递包裹_扫码领奖.jpg', riskLevel: 'medium', riskScore: 55,
    fraudType: '其他',
    reason: '检测到快递包裹上的"扫码领奖"二维码，疑似个人信息收集类欺诈。',
    suggestion: '不要扫描来路不明的二维码。所谓的"领奖"往往是为了收集个人信息。',
    status: 'pending', createdAt: '2024-08-05 15:30:00'
  },
  {
    id: 'DET-20240804-022', userId: 'U-1005', userName: '刘阿姨', type: 'audio',
    content: '电话录音_20240804.mp3', riskLevel: 'low', riskScore: 18,
    fraudType: '其他',
    reason: '正常亲友通话，内容为家庭日常交流，未检测到诈骗风险。',
    suggestion: '通话安全。提醒：即使亲友来电，涉及转账也需多方核实。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '正常通话。',
    createdAt: '2024-08-04 12:10:00', reviewedAt: '2024-08-04 15:00:00'
  },
  {
    id: 'DET-20240804-023', userId: 'U-1018', userName: '杨先生', type: 'video',
    content: '短视频_刷单教程.mp4', riskLevel: 'high', riskScore: 86,
    fraudType: '刷单诈骗',
    reason: '视频内容为刷单操作教程，以"在家赚钱""日入千元"诱导用户参与虚假刷单。',
    suggestion: '刷单是违法行为，且绝大多数"刷单平台"实为诈骗。请向平台举报该视频。',
    status: 'pending', createdAt: '2024-08-04 10:35:00'
  },
  {
    id: 'DET-20240803-024', userId: 'U-1019', userName: '朱阿姨', type: 'text',
    content: '恭喜你被选为幸运用户，点击领取iPhone大奖...',
    riskLevel: 'medium', riskScore: 62,
    fraudType: '其他',
    reason: '典型"幸运转盘"类诈骗引流文案，诱导点击后进入虚假抽奖页面收集个人信息。',
    suggestion: '天上不会掉馅饼。不要点击来源不明的中奖链接。',
    status: 'dismissed', reviewer: '系统管理员', reviewNote: '低风险诈骗尝试，用户未点击。已记录。',
    createdAt: '2024-08-03 20:00:00', reviewedAt: '2024-08-04 09:00:00'
  },
  {
    id: 'DET-20240803-025', userId: 'U-1004', userName: '赵强', type: 'image',
    content: '诈骗网站截图_仿冒银行.png', riskLevel: 'high', riskScore: 95,
    fraudType: '冒充公检法',
    reason: '检测到高仿银行登录页面，页面UI与真实银行几乎一致，但域名存在细微差异。已确认该域名为钓鱼网站。',
    suggestion: '已向相关部门举报该钓鱼网站。请通知用户立即修改银行密码并开启双重验证。',
    status: 'reviewed', reviewer: '系统管理员', reviewNote: '高危钓鱼网站，已上报并加入黑名单。',
    createdAt: '2024-08-03 17:22:00', reviewedAt: '2024-08-03 18:45:00'
  }
]

/* ===================================================================
   导出函数
   =================================================================== */

/** 获取全量检测记录 */
export function getAllDetections(): DetectionRecord[] {
  return detectionPool
}

/** 按 ID 获取单条检测记录（含增强数据：模型名、置信度、AI分析步骤、处理记录） */
export function getDetectionById(id: string): DetectionRecord | undefined {
  const record = detectionPool.find((d) => d.id === id)
  if (!record) return undefined
  const enhanced = detectionEnhancements[id]
  if (!enhanced) return record
  return { ...record, ...enhanced }
}

/** 检测统计数据（按类型拆分） */
export function getDetectionStats() {
  const today = '2024-08-09'
  const todayRecords = detectionPool.filter((d) => d.createdAt.startsWith(today))
  return {
    today: todayRecords.length,
    highRisk: detectionPool.filter((d) => d.riskLevel === 'high' && d.status === 'pending').length,
    pending: detectionPool.filter((d) => d.status === 'pending').length,
    reviewed: detectionPool.filter((d) => d.status !== 'pending').length
  }
}

/** 分页 + 筛选 */
export function queryDetections(params: {
  page?: number
  pageSize?: number
  type?: string
  fraudType?: string
  riskLevel?: string
  status?: string
  keyword?: string
}): { list: DetectionRecord[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, fraudType, riskLevel, status, keyword } = params

  let filtered = [...detectionPool]

  if (type && type !== 'all') {
    filtered = filtered.filter((d) => d.type === type)
  }
  if (fraudType && fraudType !== 'all') {
    filtered = filtered.filter((d) => d.fraudType === fraudType)
  }
  if (riskLevel && riskLevel !== 'all') {
    filtered = filtered.filter((d) => d.riskLevel === riskLevel)
  }
  if (status && status !== 'all') {
    filtered = filtered.filter((d) => d.status === status)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (d) =>
        d.id.toLowerCase().includes(kw) ||
        d.userName.toLowerCase().includes(kw) ||
        d.fraudType.toLowerCase().includes(kw) ||
        d.content.toLowerCase().includes(kw)
    )
  }

  /* 按时间降序 */
  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* ---- 用户数据 ---- */

/* 全量用户池 */
const userPool: AppUser[] = [
  { id: 'U-1001', nickName: '张大爷', avatarUrl: '', role: 'elder', phone: '138****6789', riskLevel: 'high', totalDetections: 34, status: 'active', lastActiveAt: '2024-08-09 14:32', registeredAt: '2024-06-15' },
  { id: 'U-1002', nickName: '李明', avatarUrl: '', role: 'normal', phone: '139****1234', riskLevel: 'medium', totalDetections: 12, status: 'active', lastActiveAt: '2024-08-09 13:45', registeredAt: '2024-07-20' },
  { id: 'U-1003', nickName: '王奶奶', avatarUrl: '', role: 'elder', phone: '136****4567', riskLevel: 'medium', totalDetections: 28, status: 'active', lastActiveAt: '2024-08-09 12:18', registeredAt: '2024-05-10' },
  { id: 'U-1004', nickName: '赵强', avatarUrl: '', role: 'normal', phone: '137****7890', riskLevel: 'low', totalDetections: 8, status: 'active', lastActiveAt: '2024-08-09 11:05', registeredAt: '2024-08-01' },
  { id: 'U-1005', nickName: '刘阿姨', avatarUrl: '', role: 'elder', phone: '135****2345', riskLevel: 'high', totalDetections: 45, status: 'active', lastActiveAt: '2024-08-09 10:22', registeredAt: '2024-04-08' },
  { id: 'U-1006', nickName: '陈大爷', avatarUrl: '', role: 'elder', phone: '133****8901', riskLevel: 'high', totalDetections: 56, status: 'restricted', lastActiveAt: '2024-08-09 09:55', registeredAt: '2024-03-12' },
  { id: 'U-1007', nickName: '周女士', avatarUrl: '', role: 'guardian', phone: '158****3456', riskLevel: 'low', totalDetections: 3, status: 'active', lastActiveAt: '2024-08-09 14:10', registeredAt: '2024-06-20' },
  { id: 'U-1008', nickName: '孙强', avatarUrl: '', role: 'normal', phone: '150****5678', riskLevel: 'medium', totalDetections: 15, status: 'active', lastActiveAt: '2024-08-09 08:30', registeredAt: '2024-07-15' },
  { id: 'U-1009', nickName: '吴大爷', avatarUrl: '', role: 'elder', phone: '152****7890', riskLevel: 'high', totalDetections: 41, status: 'active', lastActiveAt: '2024-08-09 14:00', registeredAt: '2024-02-28' },
  { id: 'U-1010', nickName: '郑先生', avatarUrl: '', role: 'guardian', phone: '156****1234', riskLevel: 'low', totalDetections: 5, status: 'active', lastActiveAt: '2024-08-09 11:30', registeredAt: '2024-07-01' },
  { id: 'U-1011', nickName: '冯同学', avatarUrl: '', role: 'normal', phone: '151****4321', riskLevel: 'medium', totalDetections: 10, status: 'active', lastActiveAt: '2024-08-09 10:15', registeredAt: '2024-08-05' },
  { id: 'U-1012', nickName: '韩阿姨', avatarUrl: '', role: 'elder', phone: '157****6543', riskLevel: 'high', totalDetections: 62, status: 'restricted', lastActiveAt: '2024-08-09 08:50', registeredAt: '2024-01-15' },
  { id: 'U-1013', nickName: '蒋女士', avatarUrl: '', role: 'guardian', phone: '159****8765', riskLevel: 'low', totalDetections: 7, status: 'active', lastActiveAt: '2024-08-09 13:20', registeredAt: '2024-06-10' },
  { id: 'U-1014', nickName: '沈先生', avatarUrl: '', role: 'normal', phone: '153****0987', riskLevel: 'low', totalDetections: 6, status: 'active', lastActiveAt: '2024-08-09 16:30', registeredAt: '2024-07-28' },
  { id: 'U-1015', nickName: '褚奶奶', avatarUrl: '', role: 'elder', phone: '155****2109', riskLevel: 'low', totalDetections: 18, status: 'active', lastActiveAt: '2024-08-09 15:45', registeredAt: '2024-05-20' },
  { id: 'U-1016', nickName: '杨先生', avatarUrl: '', role: 'normal', phone: '138****5432', riskLevel: 'high', totalDetections: 22, status: 'active', lastActiveAt: '2024-08-09 12:00', registeredAt: '2024-06-25' },
  { id: 'U-1017', nickName: '朱阿姨', avatarUrl: '', role: 'elder', phone: '136****8765', riskLevel: 'medium', totalDetections: 30, status: 'active', lastActiveAt: '2024-08-09 09:20', registeredAt: '2024-04-18' },
  { id: 'U-1018', nickName: '秦大爷', avatarUrl: '', role: 'elder', phone: '139****1098', riskLevel: 'high', totalDetections: 51, status: 'restricted', lastActiveAt: '2024-08-08 17:30', registeredAt: '2024-02-10' },
  { id: 'U-1019', nickName: '吕女士', avatarUrl: '', role: 'guardian', phone: '158****6543', riskLevel: 'low', totalDetections: 4, status: 'active', lastActiveAt: '2024-08-09 10:45', registeredAt: '2024-07-05' },
  { id: 'U-1020', nickName: '许同学', avatarUrl: '', role: 'normal', phone: '150****3210', riskLevel: 'medium', totalDetections: 13, status: 'active', lastActiveAt: '2024-08-09 15:10', registeredAt: '2024-07-22' },
  { id: 'U-1021', nickName: '何奶奶', avatarUrl: '', role: 'elder', phone: '152****9876', riskLevel: 'medium', totalDetections: 25, status: 'active', lastActiveAt: '2024-08-09 11:15', registeredAt: '2024-05-08' },
  { id: 'U-1022', nickName: '马先生', avatarUrl: '', role: 'guardian', phone: '156****4321', riskLevel: 'low', totalDetections: 2, status: 'active', lastActiveAt: '2024-08-09 16:00', registeredAt: '2024-08-02' },
  { id: 'U-1023', nickName: '罗大爷', avatarUrl: '', role: 'elder', phone: '133****7654', riskLevel: 'high', totalDetections: 48, status: 'active', lastActiveAt: '2024-08-09 08:10', registeredAt: '2024-03-25' },
  { id: 'U-1024', nickName: '梁女士', avatarUrl: '', role: 'normal', phone: '151****1098', riskLevel: 'low', totalDetections: 5, status: 'active', lastActiveAt: '2024-08-09 14:55', registeredAt: '2024-08-08' },
  { id: 'U-1025', nickName: '宋大爷', avatarUrl: '', role: 'elder', phone: '157****5432', riskLevel: 'medium', totalDetections: 36, status: 'active', lastActiveAt: '2024-08-09 13:00', registeredAt: '2024-04-30' },
  { id: 'U-1026', nickName: '唐女士', avatarUrl: '', role: 'guardian', phone: '159****8765', riskLevel: 'low', totalDetections: 9, status: 'active', lastActiveAt: '2024-08-09 12:35', registeredAt: '2024-06-05' }
]

/* 查询 + 筛选 + 分页 */
export function queryUsers(params: {
  page?: number
  pageSize?: number
  role?: string
  riskLevel?: string
  status?: string
  keyword?: string
}): { list: AppUser[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, role, riskLevel, status, keyword } = params

  let filtered = [...userPool]

  if (role && role !== 'all') {
    filtered = filtered.filter((u) => u.role === role)
  }
  if (riskLevel && riskLevel !== 'all') {
    filtered = filtered.filter((u) => u.riskLevel === riskLevel)
  }
  if (status && status !== 'all') {
    filtered = filtered.filter((u) => u.status === status)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (u) =>
        u.nickName.toLowerCase().includes(kw) ||
        u.id.toLowerCase().includes(kw) ||
        (u.phone && u.phone.includes(kw))
    )
  }

  filtered.sort((a, b) => b.lastActiveAt.localeCompare(a.lastActiveAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* 用户统计 */
export function getUserStats(): {
  totalUsers: number
  newUsersToday: number
  highRiskUsers: number
  elderUsers: number
} {
  return {
    totalUsers: userPool.length,
    newUsersToday: 8,
    highRiskUsers: userPool.filter((u) => u.riskLevel === 'high').length,
    elderUsers: userPool.filter((u) => u.role === 'elder').length
  }
}

/* ---- 用户详情数据 ---- */

const detailDetectionPool: Record<string, UserDetectionHistory[]> = {
  'U-1001': [
    { id: 'DET-001', type: 'image', content: '微信截图_可疑链接.png', fraudType: '冒充客服', riskLevel: 'high', riskScore: 92, status: 'pending', createdAt: '2024-08-09 14:32' },
    { id: 'DET-002', type: 'image', content: '二维码_活动推广.png', fraudType: '其他', riskLevel: 'low', riskScore: 22, status: 'reviewed', createdAt: '2024-08-08 15:10' },
    { id: 'DET-003', type: 'text', content: '【系统通知】您的微信账号存在异常登录...', fraudType: '冒充客服', riskLevel: 'high', riskScore: 93, status: 'pending', createdAt: '2024-08-06 14:20' },
    { id: 'DET-004', type: 'audio', content: '电话录音_诈骗.mp3', fraudType: '冒充公检法', riskLevel: 'high', riskScore: 89, status: 'reviewed', createdAt: '2024-08-03 11:00' },
    { id: 'DET-005', type: 'text', content: '恭喜你中奖了，点击领取...', fraudType: '其他', riskLevel: 'medium', riskScore: 65, status: 'dismissed', createdAt: '2024-08-01 09:30' }
  ],
  'U-1005': [
    { id: 'DET-006', type: 'video', content: '短视频_投资理财广告.mp4', fraudType: '虚假投资', riskLevel: 'medium', riskScore: 72, status: 'dismissed', createdAt: '2024-08-09 10:22' },
    { id: 'DET-007', type: 'audio', content: '电话录音_20240804.mp3', fraudType: '其他', riskLevel: 'low', riskScore: 18, status: 'reviewed', createdAt: '2024-08-04 12:10' },
    { id: 'DET-008', type: 'image', content: '短信截图_投资.jpg', fraudType: '虚假投资', riskLevel: 'high', riskScore: 86, status: 'reviewed', createdAt: '2024-08-01 16:00' }
  ]
}

export function getUserDetail(userId: string): UserDetailData | null {
  const user = userPool.find((u) => u.id === userId)
  if (!user) return null

  const detections = detailDetectionPool[userId] || [
    { id: 'DET-DEF', type: 'text', content: '暂无详细检测记录', fraudType: '其他', riskLevel: 'low', riskScore: 10, status: 'reviewed', createdAt: user.lastActiveAt }
  ]

  const timeline: UserRiskTimeline[] = [
    { month: '03月', level: 'low', count: 2 },
    { month: '04月', level: 'medium', count: 4 },
    { month: '05月', level: 'medium', count: 5 },
    { month: '06月', level: 'high', count: 8 },
    { month: '07月', level: 'high', count: 11 },
    { month: '08月', level: 'high', count: 9 }
  ]

  const guardians: GuardianRelation[] = user.role === 'elder'
    ? [
      { id: 'G-001', guardianName: user.nickName === '张大爷' ? '张小明' : '李华', phone: '138****0001', relation: '子女', status: 'bound', boundAt: '2024-06-20 10:00' },
      { id: 'G-002', guardianName: user.nickName === '张大爷' ? '张小红' : '王芳', phone: '139****0002', relation: '子女', status: 'bound', boundAt: '2024-07-01 14:30' }
    ]
    : user.role === 'guardian'
      ? [
        { id: 'G-003', guardianName: user.nickName, phone: user.phone || '', relation: '监护人', status: 'bound', boundAt: user.registeredAt },
        { id: 'G-004', guardianName: '被监护人-A', phone: '135****1111', relation: '父母', status: 'bound', boundAt: '2024-07-15' }
      ]
    : []

  const scoreBase = user.riskLevel === 'high' ? 35 : user.riskLevel === 'medium' ? 55 : user.riskLevel === 'low' ? 78 : 90
  const jitter = (userId.charCodeAt(userId.length - 1) % 10) - 5

  return {
    user,
    securityScore: {
      total: Math.min(98, Math.max(20, scoreBase + jitter)),
      awareness: Math.min(98, Math.max(15, scoreBase + jitter - 8)),
      behavior: Math.min(98, Math.max(15, scoreBase + jitter + 5)),
      device: Math.min(98, Math.max(15, scoreBase + jitter + 12)),
      social: Math.min(98, Math.max(15, scoreBase + jitter - 3))
    },
    recentDetections: detections,
    riskTimeline: timeline,
    guardians
  }
}

/* 兼容旧导出 */
export const mockUsers: AppUser[] = userPool.slice(0, 5)
export const mockRecentDetections: DetectionRecord[] = detectionPool.slice(0, 5)
export { detectionPool, userPool }

/* ===================================================================
   新增 Dashboard 数据 — 指标卡片 / 30天趋势 / 诈骗排行 / AI状态
   =================================================================== */

/* ---- 6 核心指标卡片 ---- */
export const mockMetricCards: MetricItem[] = [
  {
    key: 'totalUsers', label: '累计用户', value: 48231, unit: '人',
    trend: 12.5, trendLabel: '较上月',
    icon: '👥', iconBg: '#eef4ff', iconColor: '#2868d8'
  },
  {
    key: 'newUsersToday', label: '今日新增', value: 386, unit: '人',
    trend: 8.2, trendLabel: '较昨日',
    icon: '➕', iconBg: '#edf9f3', iconColor: '#22a56f'
  },
  {
    key: 'detectionsToday', label: '今日检测', value: 847, unit: '次',
    trend: -3.1, trendLabel: '较昨日',
    icon: '🔍', iconBg: '#eef4ff', iconColor: '#5b8cce'
  },
  {
    key: 'riskEvents', label: '风险事件', value: 42, unit: '起',
    trend: 15.8, trendLabel: '较昨日',
    icon: '⚠️', iconBg: '#fff0f0', iconColor: '#e54545'
  },
  {
    key: 'knowledgeBase', label: '知识库数量', value: 12583, unit: '条',
    icon: '📚', iconBg: '#fff8ed', iconColor: '#f0a040'
  },
  {
    key: 'aiCalls', label: 'AI 调用次数', value: 36210, unit: '次',
    trend: 5.6, trendLabel: '较昨日',
    icon: '🤖', iconBg: '#edf4fc', iconColor: '#5b8cce'
  }
]

/* ---- 近30天风险事件趋势 ---- */
export const mock30DayRiskTrend: { date: string; riskCount: number; reviewCount: number }[] = [
  { date: '07/11', riskCount: 38, reviewCount: 35 },
  { date: '07/12', riskCount: 42, reviewCount: 40 },
  { date: '07/13', riskCount: 35, reviewCount: 33 },
  { date: '07/14', riskCount: 28, reviewCount: 28 },
  { date: '07/15', riskCount: 45, reviewCount: 41 },
  { date: '07/16', riskCount: 52, reviewCount: 48 },
  { date: '07/17', riskCount: 48, reviewCount: 50 },
  { date: '07/18', riskCount: 55, reviewCount: 51 },
  { date: '07/19', riskCount: 40, reviewCount: 42 },
  { date: '07/20', riskCount: 33, reviewCount: 30 },
  { date: '07/21', riskCount: 38, reviewCount: 36 },
  { date: '07/22', riskCount: 50, reviewCount: 47 },
  { date: '07/23', riskCount: 57, reviewCount: 54 },
  { date: '07/24', riskCount: 62, reviewCount: 58 },
  { date: '07/25', riskCount: 44, reviewCount: 46 },
  { date: '07/26', riskCount: 39, reviewCount: 37 },
  { date: '07/27', riskCount: 41, reviewCount: 39 },
  { date: '07/28', riskCount: 47, reviewCount: 45 },
  { date: '07/29', riskCount: 53, reviewCount: 50 },
  { date: '07/30', riskCount: 58, reviewCount: 55 },
  { date: '07/31', riskCount: 49, reviewCount: 51 },
  { date: '08/01', riskCount: 43, reviewCount: 41 },
  { date: '08/02', riskCount: 36, reviewCount: 34 },
  { date: '08/03', riskCount: 51, reviewCount: 48 },
  { date: '08/04', riskCount: 59, reviewCount: 55 },
  { date: '08/05', riskCount: 63, reviewCount: 60 },
  { date: '08/06', riskCount: 46, reviewCount: 48 },
  { date: '08/07', riskCount: 40, reviewCount: 38 },
  { date: '08/08', riskCount: 55, reviewCount: 52 },
  { date: '08/09', riskCount: 42, reviewCount: 44 }
]

/* ---- 诈骗类型排行 Top 5 ---- */
export const mockFraudRanking: FraudRankItem[] = [
  { name: '冒充客服', count: 32450, percentage: 25.2 },
  { name: '刷单诈骗', count: 28120, percentage: 21.8 },
  { name: '虚假投资', count: 23180, percentage: 18.0 },
  { name: 'AI 换脸诈骗', count: 15630, percentage: 12.1 },
  { name: '冒充公检法', count: 18940, percentage: 14.7 }
]

/* ---- AI 能力状态 ---- */
export const mockAiCapabilities: AiCapabilityStatus[] = [
  {
    name: '文本检测', type: 'text', status: 'online',
    successRate: 98.7, dailyCalls: 12450, avgLatency: 120,
    lastCheckAt: '2024-08-09 15:00:00'
  },
  {
    name: '图片检测', type: 'image', status: 'online',
    successRate: 96.2, dailyCalls: 8320, avgLatency: 340,
    lastCheckAt: '2024-08-09 15:00:00'
  },
  {
    name: '音频检测', type: 'audio', status: 'degraded',
    successRate: 89.5, dailyCalls: 4210, avgLatency: 580,
    lastCheckAt: '2024-08-09 14:55:00'
  },
  {
    name: '视频检测', type: 'video', status: 'online',
    successRate: 94.8, dailyCalls: 3180, avgLatency: 820,
    lastCheckAt: '2024-08-09 15:00:00'
  },
  {
    name: 'RAG 知识库', type: 'rag', status: 'online',
    successRate: 99.1, dailyCalls: 15680, avgLatency: 95,
    lastCheckAt: '2024-08-09 15:00:00'
  }
]

/* ===================================================================
   内容运营 — 反诈资讯 Mock 数据
   =================================================================== */

export const NEWS_CATEGORIES = ['反诈动态', '典型案例', '防骗技巧', '政策法规'] as const

export const NEWS_TAGS = ['冒充客服', '刷单诈骗', '投资理财', '电信诈骗', '养老诈骗', 'AI换脸', '网络交友', '虚假贷款', '冒充公检法', '个人信息保护']

const newsPool: ContentItem[] = [
  {
    id: 'N-001', type: 'news', title: '警惕"AI换脸"新骗局：一张照片就能合成视频通话',
    category: '反诈动态', summary: '近期多地出现利用AI换脸技术实施诈骗的案件。诈骗分子通过社交平台获取受害人照片，利用深度合成技术生成视频通话内容，冒充亲友实施诈骗。',
    content: '## 案件背景\n\n近期，全国多地公安机关接到群众报案，称遭遇了"AI换脸"视频通话诈骗。诈骗分子通过非法渠道获取受害人的照片和视频素材，利用深度合成（Deepfake）技术，生成极为逼真的视频通话内容。\n\n## 诈骗手法\n\n1. **素材获取**：诈骗分子从社交媒体、相亲网站等公开平台下载目标及其亲友的照片和视频。\n2. **深度合成**：使用AI换脸技术将诈骗分子的面部替换为受害者亲友的面部。\n3. **实施诈骗**：通过视频通话、语音消息等方式，冒充亲友以"急用钱""出事了"等理由要求转账。\n\n## 防范建议\n\n- 视频通话中如涉及转账，务必通过其他渠道（如电话、当面）二次确认\n- 注意视频中人物的面部细节，如眨眼频率、光线一致性等\n- 保护个人照片和视频隐私，避免在公开平台大量分享\n- 建议家庭成员之间设置转账暗号',
    cover: '', tags: ['AI换脸', '电信诈骗'], status: 'published', viewCount: 12580,
    publishedAt: '2024-08-08 10:00', createdAt: '2024-08-07 15:30'
  },
  {
    id: 'N-002', type: 'news', title: '公安部：2024年上半年破获电信网络诈骗案件同比上升28.5%',
    category: '政策法规', summary: '公安部召开新闻发布会通报，2024年上半年全国共破获电信网络诈骗案件19.4万起，抓获犯罪嫌疑人26.3万名，同比分别上升28.5%和31.2%。',
    content: '## 发布会要点\n\n公安部8月5日召开新闻发布会，通报2024年上半年打击治理电信网络诈骗犯罪工作情况。\n\n### 主要成果\n\n- 全国共破获电信网络诈骗案件**19.4万起**\n- 抓获犯罪嫌疑人**26.3万名**\n- 同比分别上升28.5%和31.2%\n- 紧急止付涉案资金**3285亿元**\n\n### 主要措施\n\n1. 持续开展"断卡"行动，清理涉诈手机卡、银行卡\n2. 强化预警劝阻，累计劝阻群众1.2亿人次\n3. 推进国际执法合作，打击境外诈骗窝点\n\n### 下一步工作\n\n- 持续高压严打态势\n- 深化行业治理\n- 加强反诈宣传教育',
    cover: '', tags: ['冒充公检法', '电信诈骗'], status: 'published', viewCount: 8920,
    publishedAt: '2024-08-06 09:00', createdAt: '2024-08-05 16:00'
  },
  {
    id: 'N-003', type: 'news', title: '老年人防骗指南：十大常见养老诈骗套路揭秘',
    category: '防骗技巧', summary: '针对老年人群体的诈骗手法不断翻新。本文梳理了十大常见养老诈骗套路，帮助老年人提高防范意识，守护好"养老钱"。',
    content: '## 十大养老诈骗套路\n\n### 1. "保健品"骗局\n以免费体检、健康讲座为名，夸大保健品功效，高价推销无效产品。\n\n### 2. "以房养老"骗局\n诱骗老人将房产抵押，声称每月可领取高额养老金，实则将房产据为己有。\n\n### 3. "投资理财"骗局\n以"高息""保本"为诱饵，诱导老人投资虚假理财项目。\n\n### 4. "冒充公检法"骗局\n冒充警察、检察官，声称老人涉嫌犯罪，要求将资金转入"安全账户"。\n\n## 防范要点\n\n- 不轻信陌生来电和短信\n- 不向陌生账户转账\n- 大额支出前与子女商议\n- 下载国家反诈中心APP\n- 如有疑问拨打96110咨询',
    cover: '', tags: ['养老诈骗', '个人信息保护'], status: 'published', viewCount: 23450,
    publishedAt: '2024-08-05 14:00', createdAt: '2024-08-04 10:00'
  },
  {
    id: 'N-004', type: 'news', title: '刷单返利诈骗新变种：以"短视频点赞"为名诱导下载APP',
    category: '典型案例', summary: '近日，一种以"短视频点赞赚钱"为名的新型刷单诈骗手法在多地出现。受害人最初确实收到小额返利，随后被诱导下载虚假APP进行大额充值。',
    content: '## 案例详情\n\n2024年7月，江苏南京的张女士在某微信群看到"短视频点赞赚钱"的广告，抱着试试看的心态进行了操作。\n\n### 诈骗过程\n\n1. 张女士按要求点赞了几个短视频，确实收到了20元"工资"。\n2. "客服"称想要更多收益需要下载专属APP。\n3. 下载APP后，"导师"指导张女士进行"垫付返利"任务。\n4. 最初几单几百元的任务都按时返还了本金和佣金。\n5. 当张女士投入5000元后，"系统故障"无法提现。\n6. "客服"称需要再充2万元"激活账户"。\n7. 张女士觉察被骗，立即报警。\n\n## 警方提醒\n\n所有要求"垫付资金"的兼职都是诈骗！正规兼职不会要求先行垫付。',
    cover: '', tags: ['刷单诈骗'], status: 'published', viewCount: 15630,
    publishedAt: '2024-08-04 11:00', createdAt: '2024-08-03 09:00'
  },
  {
    id: 'N-005', type: 'news', title: '开学季防骗提醒：警惕"培训班""助学金"类诈骗',
    category: '防骗技巧', summary: '开学季是涉学生群体诈骗高发期。诈骗分子冒充学校老师、教育部门工作人员，以"培训班报名""发放助学金"等名义实施诈骗。',
    cover: '', tags: ['电信诈骗', '个人信息保护'], status: 'published', viewCount: 6780,
    publishedAt: '2024-08-03 08:00', createdAt: '2024-08-02 14:00'
  },
  {
    id: 'N-006', type: 'news', title: '冒充京东客服诈骗案告破：涉案金额超2亿元',
    category: '典型案例', summary: '公安部组织全国多地公安机关开展集中收网行动，成功打掉一个冒充京东客服实施诈骗的犯罪团伙，抓获犯罪嫌疑人230余名。',
    content: '## 案件概述\n\n该诈骗团伙通过非法渠道获取网购用户信息，冒充京东客服以"取消会员""退款理赔"等为由，诱导受害人转账或提供验证码。\n\n## 诈骗手法\n\n1. 非法获取网购订单信息\n2. 冒充京东客服致电受害人\n3. 声称\"误开会员\"需要取消，否则每月扣费\n4. 引导受害人操作转账或屏幕共享\n5. 获取验证码后盗刷银行卡\n\n## 防范要点\n\n- 京东官方客服不会通过电话要求转账\n- 任何索要验证码的"客服"都是骗子\n- 有疑问直接通过京东APP联系官方客服',
    cover: '', tags: ['冒充客服', '电信诈骗'], status: 'published', viewCount: 18920,
    publishedAt: '2024-08-02 16:00', createdAt: '2024-08-01 11:00'
  },
  {
    id: 'N-007', type: 'news', title: '反诈中心提醒：FaceTime来电可能是诈骗电话',
    category: '反诈动态', summary: '近期利用苹果FaceTime功能实施诈骗的案件增多。诈骗分子通过FaceTime冒充客服、公检法人员，诱导受害人开启屏幕共享。',
    cover: '', tags: ['冒充客服', '冒充公检法'], status: 'published', viewCount: 11340,
    publishedAt: '2024-08-01 10:00', createdAt: '2024-07-31 16:00'
  },
  {
    id: 'N-008', type: 'news', title: '网络交友防骗指南：识别"杀猪盘"的五个信号',
    category: '防骗技巧', summary: '"杀猪盘"是近年来高发的网络交友诈骗类型。本文总结了识别杀猪盘的五个关键信号，帮助网民远离情感诈骗。',
    content: '## 什么是"杀猪盘"\n\n"杀猪盘"是诈骗分子对网络交友诈骗的称呼。诈骗分子将受害人称为"猪"，将建立感情关系的过程称为"养猪"，将最后实施诈骗称为"杀猪"。\n\n## 五个识别信号\n\n### 信号一：过快建立感情\n认识不到一周就说"爱你""你是我的唯一"，感情进展异常迅速。\n\n### 信号二：拒绝视频通话\n以"摄像头坏了""工作保密"等理由拒绝视频，实际可能是照片与本人不符。\n\n### 信号三：频繁提及投资\n有意无意识地将话题引向投资理财、博彩平台等。\n\n### 信号四：展示虚假财富\n频繁在朋友圈晒豪车、豪宅、高档消费，营造"成功人士"人设。\n\n### 信号五：诱导下载不明APP\n以"一起赚钱"为由，诱导下载非官方应用商店的APP。',
    cover: '', tags: ['网络交友', '投资理财'], status: 'published', viewCount: 9870,
    publishedAt: '2024-07-30 09:00', createdAt: '2024-07-29 14:00'
  },
  {
    id: 'N-009', type: 'news', title: '最新诈骗预警：假冒"12333"社保短信链接切勿点击',
    category: '反诈动态', summary: '国家反诈中心发布预警，近期出现大量假冒"12333"社保服务热线的诈骗短信，诱导点击钓鱼链接填写银行卡信息。',
    cover: '', tags: ['冒充公检法', '个人信息保护'], status: 'published', viewCount: 14560,
    publishedAt: '2024-07-28 15:00', createdAt: '2024-07-28 10:00'
  },
  {
    id: 'N-010', type: 'news', title: '投资理财防骗：如何辨别正规理财与虚假平台',
    category: '防骗技巧', summary: '投资理财类诈骗涉案金额巨大。本文介绍辨别正规理财平台和虚假诈骗平台的方法，帮助投资者避免财产损失。',
    cover: '', tags: ['投资理财'], status: 'published', viewCount: 7650,
    publishedAt: '2024-07-25 11:00', createdAt: '2024-07-24 16:00'
  },
  {
    id: 'N-011', type: 'news', title: '2024上半年虚假贷款类诈骗案件分析报告',
    category: '反诈动态', summary: '虚假贷款类诈骗同比上升42%，被骗人群以个体工商户和小微企业主为主，平均单案损失8.6万元。',
    cover: '', tags: ['虚假贷款', '电信诈骗'], status: 'published', viewCount: 5430,
    publishedAt: '2024-07-22 10:00', createdAt: '2024-07-21 15:00'
  },
  {
    id: 'N-012', type: 'news', title: '暑假工防骗：大学生兼职需要注意的五个陷阱',
    category: '防骗技巧', summary: '暑假期间，大学生兼职被骗案件增多。本文总结了五大常见兼职陷阱，提醒广大学生注意防范。',
    cover: '', tags: ['刷单诈骗', '个人信息保护'], status: 'published', viewCount: 11230,
    publishedAt: '2024-07-20 08:00', createdAt: '2024-07-19 14:00'
  },
  {
    id: 'N-013', type: 'news', title: 'AI技术在反诈领域的应用与实践（草稿）',
    category: '反诈动态', summary: '探讨人工智能技术在反诈领域的应用现状和未来发展方向。',
    content: '本文正在编辑中，将介绍AI技术在反诈领域的多方面应用...',
    cover: '', tags: ['AI换脸', '电信诈骗'], status: 'draft', viewCount: 0,
    publishedAt: '', createdAt: '2024-08-09 11:00'
  },
  {
    id: 'N-014', type: 'news', title: '新型诈骗手法揭秘：利用FaceTime共享屏幕盗刷银行卡（草稿）',
    category: '典型案例', summary: '详细分析近期高发的FaceTime共享屏幕诈骗手法。',
    cover: '', tags: ['冒充客服', '电信诈骗'], status: 'draft', viewCount: 0,
    publishedAt: '', createdAt: '2024-08-09 10:30'
  },
  {
    id: 'N-015', type: 'news', title: '关于进一步加强反电信网络诈骗宣传工作的通知',
    category: '政策法规', summary: '国务院反诈联席会议办公室发布通知，要求各地加大反诈宣传力度。',
    cover: '', tags: ['冒充公检法'], status: 'published', viewCount: 4520,
    publishedAt: '2024-07-15 09:00', createdAt: '2024-07-14 16:00'
  },
  {
    id: 'N-016', type: 'news', title: '"虚拟货币挖矿"骗局卷土重来，已有数百人被骗',
    category: '典型案例', summary: '一种以"云挖矿""矿机租赁"为名的新型骗局在多地出现，承诺高额收益诱骗投资。',
    cover: '', tags: ['投资理财'], status: 'published', viewCount: 8340,
    publishedAt: '2024-07-12 14:00', createdAt: '2024-07-11 10:00'
  },
  {
    id: 'N-017', type: 'news', title: '个人信息保护法实施两周年：反诈新利器',
    category: '政策法规', summary: '《个人信息保护法》实施两年来，为反诈工作提供了有力的法律武器。本文梳理了相关条款和典型案例。',
    cover: '', tags: ['个人信息保护'], status: 'published', viewCount: 3900,
    publishedAt: '2024-07-08 10:00', createdAt: '2024-07-07 16:00'
  },
  {
    id: 'N-018', type: 'news', title: '春节返乡防骗攻略（已下架）',
    category: '防骗技巧', summary: '春节期间高发的几种诈骗类型及防范建议。',
    cover: '', tags: ['电信诈骗', '个人信息保护'], status: 'archived', viewCount: 22100,
    publishedAt: '2024-02-01 08:00', createdAt: '2024-01-30 15:00'
  },
  {
    id: 'N-019', type: 'news', title: '警惕"注销校园贷"新型诈骗手法（已下架）',
    category: '典型案例', summary: '不法分子冒充网贷平台客服，以"注销校园贷账户"为由实施诈骗。',
    cover: '', tags: ['虚假贷款', '电信诈骗'], status: 'archived', viewCount: 18900,
    publishedAt: '2024-01-15 11:00', createdAt: '2024-01-14 09:00'
  },
  {
    id: 'N-020', type: 'news', title: '如何识别冒充快递客服诈骗（审核中）',
    category: '防骗技巧', summary: '快递理赔诈骗手法分析和防范建议。',
    cover: '', tags: ['冒充客服'], status: 'draft', viewCount: 0,
    publishedAt: '', createdAt: '2024-08-09 14:00'
  }
]

/* 新闻查询 */
export function queryNews(params: {
  page?: number
  pageSize?: number
  category?: string
  status?: string
  keyword?: string
}): { list: ContentItem[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, category, status, keyword } = params

  let filtered = [...newsPool]

  if (category && category !== 'all') {
    filtered = filtered.filter((n) => n.category === category)
  }
  if (status && status !== 'all') {
    filtered = filtered.filter((n) => n.status === status)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (n) =>
        n.title.toLowerCase().includes(kw) ||
        n.summary.toLowerCase().includes(kw) ||
        n.tags.some((t) => t.toLowerCase().includes(kw))
    )
  }

  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* 新闻统计 */
export function getNewsStats(): { total: number; published: number; draft: number; archived: number } {
  return {
    total: newsPool.length,
    published: newsPool.filter((n) => n.status === 'published').length,
    draft: newsPool.filter((n) => n.status === 'draft').length,
    archived: newsPool.filter((n) => n.status === 'archived').length
  }
}

/* 单条新闻查询 */
export function getNewsById(id: string): ContentItem | undefined {
  return newsPool.find((n) => n.id === id)
}

export { newsPool }

/* ===================================================================
   内容运营 — 诈骗案例 Mock 数据
   =================================================================== */

export const CASE_FRAUD_TYPES = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸诈骗', '冒充公检法', '交友诈骗', '虚假贷款', '养老诈骗', '其他']

const casePool: FraudCase[] = [
  {
    id: 'C-001', title: 'AI换脸冒充领导：某公司财务被骗286万元',
    fraudType: 'AI换脸诈骗', riskLevel: 'high', tags: ['AI换脸', '冒充领导', '企业诈骗'],
    status: 'published', viewCount: 35620,
    process: '2024年6月，某科技公司财务总监张女士收到"总经理"的微信视频通话。视频中"总经理"面容、声音与本人完全一致，指令张女士向指定账户转账286万元"项目保证金"。\n\n张女士考虑到视频通话中确认了对方身份，未加怀疑便完成转账。次日向总经理当面汇报时发现被骗，立即报警。\n\n警方调查发现，诈骗分子从公司官网获取了总经理的照片和公开演讲视频，利用AI深度合成技术制作了换脸视频。',
    tactics: '1. **信息收集**：从企业官网、社交平台搜集高管照片和视频素材\n2. **深度伪造**：使用Deepfake技术合成高仿真视频\n3. **社交工程**：通过企业通讯录获取财务人员联系方式\n4. **紧急施压**：以"商业机密""紧急付款"为由催促转账\n5. **时间差**：选择临近下班时间作案，减少核实机会',
    riskPoints: '1. 视频通话可以被AI伪造，不能作为唯一的身份验证方式\n2. 通讯录、组织架构等企业信息公开可被利用\n3. 大额转账缺少多人复核机制\n4. "紧急""保密"等话术是诈骗分子的常用手段',
    suggestions: '1. 企业内部建立大额转账双重验证机制（视频+电话+当面）\n2. 收到转账指令时，通过公司内部通讯系统或当面二次确认\n3. 与高管约定转账暗号或安全词\n4. 定期对财务人员进行反诈培训\n5. 限制企业高管照片、视频的公开范围',
    publishedAt: '2024-08-08 14:00', createdAt: '2024-08-07 10:00'
  },
  {
    id: 'C-002', title: '冒充京东客服取消会员：退休教师被骗52万元',
    fraudType: '冒充客服', riskLevel: 'high', tags: ['冒充客服', '屏幕共享', '老年人'],
    status: 'published', viewCount: 28900,
    process: '2024年7月，退休教师王先生接到自称"京东客服"的电话，称其账户被误开为"铂金会员"，每月需扣费500元。对方准确说出了王先生的姓名、地址和近期购物记录，取得了信任。\n\n"客服"引导王先生下载了"云会议"APP并开启了屏幕共享。在屏幕共享过程中，王先生按照指引操作了手机银行，输入了密码和验证码。\n\n事后发现，银行卡内52万元被悉数转走。',
    tactics: '1. **信息刺探**：通过快递单号、网购数据泄露获取用户真实购物信息\n2. **身份伪造**：冒充知名电商平台客服，利用真实购物信息建立信任\n3. **恐慌制造**：声称"误开会员将自动扣费"，制造紧迫感\n4. **技术操控**：诱导下载远程控制/屏幕共享APP\n5. **资金盗取**：通过屏幕共享获取密码和验证码，盗刷银行卡',
    riskPoints: '1. 电商平台"误开会员"不会主动致电要求取消\n2. 任何要求下载APP、开启屏幕共享的"客服"都是诈骗\n3. 验证码是资金的最后一道防线，绝对不能透露\n4. 个人信息泄露使诈骗更具迷惑性',
    suggestions: '1. 接到"客服"电话先挂断，通过官方APP或官网联系核实\n2. 绝对不要与陌生人开启屏幕共享功能\n3. 银行验证码、支付密码绝对不能告知任何人\n4. 为老年人手机安装国家反诈中心APP并开启预警',
    publishedAt: '2024-08-05 09:00', createdAt: '2024-08-03 16:00'
  },
  {
    id: 'C-003', title: '刷单返利连环套：大学生陷入网贷深渊',
    fraudType: '刷单诈骗', riskLevel: 'high', tags: ['刷单诈骗', '大学生', '网贷'],
    status: 'published', viewCount: 22300,
    process: '大学生小李在QQ群看到"短视频点赞日赚300"的兼职广告。添加"客服"后，按照指引完成了几个点赞任务，获得了30元"佣金"。\n\n此后"客服"称要赚更多需下载专属APP做"垫付任务"。小李试探性投入200元，很快收回260元。接着投入1000元，收回了1300元。\n\n第三次小李投入5000元后，"系统提示"任务超时需要补做一笔3万元的"冲单任务"。小李白掏空了积蓄还不够，"客服"又诱导其通过网贷平台借款。\n\n等小李反应过来时，已累计被骗8万余元。',
    tactics: '1. **小额诱惑**：前几单正常返款，建立信任\n2. **平台转移**：从正规平台引流至虚假APP\n3. **沉没成本**：利用"已投入的资金"逼迫追加\n4. **连环套路**：以"系统故障""任务超时""账户冻结"为由要求补单\n5. **债务陷阱**：诱导受害人通过网贷平台借款继续投入',
    riskPoints: '1. 所有要求"垫付资金"的兼职都是诈骗\n2. 正规兼职不会承诺"轻松日赚数百元"\n3. "系统故障""需要补单"是刷单诈骗的经典话术\n4. 引导学生网贷是诈骗的升级手段',
    suggestions: '1. 远离任何形式的网络刷单，刷单本身就属于违法行为\n2. 通过学校就业中心或正规招聘平台寻找兼职\n3. 一旦发现被要求垫付资金，立即停止并报警\n4. 家长和学校应加强对学生的反诈教育',
    publishedAt: '2024-08-03 10:00', createdAt: '2024-08-01 14:00'
  },
  {
    id: 'C-004', title: '"杀猪盘"网络交友：离异女士被"男友"骗走120万',
    fraudType: '交友诈骗', riskLevel: 'high', tags: ['交友诈骗', '杀猪盘', '投资理财'],
    status: 'published', viewCount: 31200,
    process: '刘女士在某婚恋平台认识了自称"金融分析师"的林某。两人迅速确立恋爱关系，每天微信聊天数小时，但林某始终以"工作涉密"为由拒绝视频通话。\n\n交往两周后，林某"无意中"提到他发现了一个"投资平台漏洞"可以稳赚。在林的带领下，刘女士尝试投入5万元，几天后账户显示盈利了2万元并成功提现。\n\n此后刘女士陆续投入了120万元。当她想要全额提现时，平台以"涉嫌洗钱""需要缴税"等理由拒绝，林某也随之失联。',
    tactics: '1. **人设打造**：包装"高富帅""金融精英"等完美人设\n2. **情感操控**：快速建立亲密关系，早晚问候、嘘寒问暖\n3. **拒绝视频**：以各种理由回避真实身份验证\n4. **利益诱惑**：以"内部消息""平台漏洞"诱骗投资\n5. **小额验证**：前期允许提现，制造"投资可靠"假象\n6. **大额收割**：受害人投入巨资后制造各种障碍阻止提现',
    riskPoints: '1. 网络上认识不久就"谈情说爱"要高度警惕\n2. 拒绝视频通话是重要危险信号\n3. 陌生人推荐的"稳赚"投资100%是诈骗\n4. "平台漏洞""内部消息"都是诈骗话术',
    suggestions: '1. 网络交友要验证对方身份，坚持视频通话\n2. 认识不久就谈"投资""赚钱"的要立即拉黑\n3. 投资理财通过正规金融机构，不下载不明APP\n4. 发现被骗后保存聊天记录，立即报警',
    publishedAt: '2024-07-30 11:00', createdAt: '2024-07-28 15:00'
  },
  {
    id: 'C-005', title: '冒充公检法：八旬老人险些转出毕生积蓄',
    fraudType: '冒充公检法', riskLevel: 'high', tags: ['冒充公检法', '老年人', '安全账户'],
    status: 'published', viewCount: 19800,
    process: '85岁的赵奶奶接到自称"市公安局"的电话，称其名下银行卡涉嫌洗钱，需要配合调查。对方通过微信发送了"通缉令"和"逮捕证"（均为伪造），并威胁"不得告诉家人，否则一同逮捕"。\n\n赵奶奶被吓住，按照"警官"指示前往银行准备将毕生积蓄80万元转入"安全账户"。银行柜员发现异常，询问转账用途时赵奶奶吞吞吐吐，柜员立即报警。\n\n派出所民警赶到后，耐心解释了公检法机关的办案流程，赵奶奶才意识到被骗。',
    tactics: '1. **身份冒充**：冒充公检法机关，利用权威性制造恐惧\n2. **信息伪造**：发送PS的"通缉令""逮捕证"增加可信度\n3. **信息隔离**：要求不得告知家人，切断受害人求助渠道\n4. **紧迫施压**：以"立即逮捕""冻结资产"制造恐慌\n5. **资金转移**：诱导将资金转入所谓的"安全账户"',
    riskPoints: '1. 公检法机关不存在"安全账户"\n2. 公检法不会通过电话、微信发送法律文书\n3. 真正的警察不会要求你"保密""不要告诉家人"\n4. 老年人独自去银行大额转账应引起关注',
    suggestions: '1. 公检法机关不会电话办案，不会要求转账\n2. 凡提到"安全账户"的都是诈骗\n3. 接到类似电话立即挂断并拨打110核实\n4. 银行对老年人异常大额转账应启动劝阻机制',
    publishedAt: '2024-07-25 08:00', createdAt: '2024-07-24 11:00'
  },
  {
    id: 'C-006', title: '虚假投资平台：退休干部被骗养老钱180万元',
    fraudType: '虚假投资', riskLevel: 'high', tags: ['虚假投资', '老年人', '养老诈骗'],
    status: 'published', viewCount: 24500,
    process: '退休干部陈先生在微信群看到"新能源投资项目"，宣传"国家扶持""稳赚不赔""年化收益18%"。陈先生被拉入"投资交流群"，群里每天有人晒收益截图。\n\n陈先生下载了推荐的"中能投资"APP，先投入10万元试水。APP显示每天收益稳定增长，一个月后账户显示本金加收益共12万。\n\n陈先生信心大增，先后投入了180万元。当他想要提现时，系统提示"需缴纳20%个人所得税"，随后APP无法登录，微信群也被解散。',
    tactics: '1. **权威包装**：打着"国家扶持""新能源"等政策旗号\n2. **虚假社群**：群内"投资者"均为托，晒出伪造的收益截图\n3. **虚假APP**：仿冒正规投资平台界面，后台可操控数据\n4. **高息诱惑**：承诺远高于市场的年化收益率\n5. **提现障碍**：以各种名目阻止提现，最终关站跑路',
    riskPoints: '1. 年化收益超过6%就要高度警惕\n2. "稳赚不赔""保本保息"是非法集资的典型话术\n3. 投资类APP应通过官方应用商店下载\n4. "国家扶持"被频繁用于虚假宣传',
    suggestions: '1. 投资理财请通过银行、证券公司等正规金融机构\n2. 不加入来源不明的"投资交流群"\n3. 大额投资前通过证监会官网核实平台资质\n4. 老年人投资前应与子女商议',
    publishedAt: '2024-07-20 15:00', createdAt: '2024-07-19 09:00'
  },
  {
    id: 'C-007', title: '虚假贷款APP：个体户"贷款"不成反被骗8万元',
    fraudType: '虚假贷款', riskLevel: 'high', tags: ['虚假贷款', '个体户', '保证金'],
    status: 'published', viewCount: 15300,
    process: '个体经营户马先生资金周转困难，收到一条"大额贷款"短信：\"最高50万，秒批秒到账\"。马先生点击链接下载了"XX金融"APP，填写了个人信息和银行卡号。\n\n"客服"联系马先生称贷款已审批通过，但需要先缴纳"保证金""解冻费""保险费"等。马先生急于用钱，先后转账8万余元。\n\n然而贷款始终未到账，"客服"又称"银行流水不足"需要再转5万。马先生这才发现被骗。',
    tactics: '1. **虚假广告**：以"秒批""秒到账""无视征信"为诱饵\n2. **仿冒APP**：仿冒正规贷款平台界面\n3. **前置收费**：以"保证金""解冻费""保险费"等名目收费\n4. **永无止境**：贷款永远"差一步"，不断要求追加费用\n5. **信息窃取**：收集身份证、银行卡等个人信息另作他用',
    riskPoints: '1. 正规贷款机构不会在放款前收取任何费用\n2. "无视征信""秒批"是不法分子的常用诱饵\n3. 贷款APP应通过银行官方渠道下载\n4. 银行卡号、身份证照片等信息的泄露风险巨大',
    suggestions: '1. 贷款请通过银行或持牌金融机构办理\n2. 凡是放款前要求缴费的都是诈骗\n3. 不点击短信中的贷款链接\n4. 发现被骗后立即挂失银行卡并报警',
    publishedAt: '2024-07-18 10:00', createdAt: '2024-07-17 14:00'
  },
  {
    id: 'C-008', title: '养老公寓预售诈骗：200多位老人被骗购房款',
    fraudType: '养老诈骗', riskLevel: 'high', tags: ['养老诈骗', '以房养老', '非法集资'],
    status: 'published', viewCount: 18500,
    process: '某"养老服务公司"在多地举办"养老公寓推介会"，宣称在风景区建设高端养老社区，预售"会员资格"可享受"交10万抵20万""终身居住权""每年10%返利"等优惠。\n\n推介会上，业务员一对一"亲情服务"，开车接送、送米送油，甚至认老人做"干爹干娘"。\n\n200余位老人缴纳了3万至50万不等的预付款，涉案金额超过3000万元。然而该项目从未开工建设，公司负责人卷款跑路。',
    tactics: '1. **高大上包装**：豪华推介会、精美宣传册、名人站台\n2. **情感攻势**：一对一服务、送礼品、认亲等建立感情\n3. **利益诱惑**：高额返利、超值优惠、稀缺名额制造抢购氛围\n4. **虚假工程**：展示假的施工照片和批文\n5. **专攻老人**：瞄准有积蓄、渴望关怀的老年人群体',
    riskPoints: '1. 养老项目预售需要核实政府部门审批文件\n2. "返利+养老服务"模式往往是庞氏骗局\n3. 销售人员过分热情、频繁送礼是危险信号\n4. 风景区养老公寓"交10万抵20万"过于美好',
    suggestions: '1. 大额养老消费前务必与子女充分商议\n2. 核实项目是否取得民政部门养老机构设立许可\n3. 警惕"高返利""终身制"等夸大宣传\n4. 养老消费选择已运营的成熟项目',
    publishedAt: '2024-07-12 09:00', createdAt: '2024-07-10 16:00'
  },
  {
    id: 'C-009', title: '冒充熟人紧急求助：微信群"老师"骗走家长8万元',
    fraudType: '冒充公检法', riskLevel: 'medium', tags: ['冒充熟人', '家长群', '教育诈骗'],
    status: 'published', viewCount: 14200,
    process: '某小学家长微信群中，"班主任李老师"发布通知称学校组织"暑期研学活动"，费用8000元，限今日内缴费。消息配发了"教育局红头文件"图片。\n\n10位家长在群内直接转账，共计8万元。第二天真正班主任发现群内异常后报警。经查，诈骗分子盗用班主任微信号，潜伏观察群内交流模式后实施诈骗。',
    tactics: '1. **账号盗取**：通过钓鱼链接或木马程序盗取微信账号\n2. **潜伏观察**：进入家长群后观察话术和互动模式\n3. **精准冒充**：模仿老师的语言风格和作息时间\n4. **时间压力**：制造"限今日""名额有限"的紧迫感\n5. **文件伪造**：PS假红头文件增强可信度',
    riskPoints: '1. 微信群中涉及缴费应先电话确认\n2. 教师账号被盗用是常见风险\n3. "限时缴费"是诈骗常用制造压力的手段\n4. 学校收费一般通过官方渠道通知而非微信群',
    suggestions: '1. 学校收费应通过官方APP或纸质通知发布\n2. 家长群收到缴费通知先与老师电话确认\n3. 教师应开启微信账号保护（设备锁、登录验证）\n4. 群内涉及大额转账应引起警惕',
    publishedAt: '2024-07-08 11:00', createdAt: '2024-07-07 09:00'
  },
  {
    id: 'C-010', title: '二手平台交易诈骗：卖家被"客服"诱导扫码被骗',
    fraudType: '冒充客服', riskLevel: 'medium', tags: ['冒充客服', '二手交易', '扫码支付'],
    status: 'published', viewCount: 12100,
    process: '黄女士在闲鱼发布了一台闲置相机。很快有"买家"联系表示想买，但称"平台提示卖家未开通消费者保障，无法付款"。\n\n黄女士扫描了对方发来的二维码，跳转到"闲鱼客服"页面。"客服"称需缴纳2000元"保证金"开通保障服务。黄女士转账后，又被以"账户异常""需要刷流水"等为由要求继续转账，总计被骗8000元。',
    tactics: '1. **制造障碍**：声称"无法付款"制造焦虑\n2. **冒充官方**：伪造"平台客服"身份和页面\n3. **诱导扫码**：用二维码绕过平台安全机制\n4. **反复收割**：以"保证金""刷流水""解冻"等不断索要',
    riskPoints: '1. 正规二手平台不会要求卖家缴纳保证金\n2. 不要扫描买家发来的任何二维码\n3. 平台交易应全程在APP内完成\n4. "无法付款"是常见的诈骗开场白',
    suggestions: '1. 二手平台交易全程在APP内完成，不跳转外部链接\n2. 不扫陌生人发来的二维码\n3. 有问题通过APP内官方客服核实\n4. 首次交易建议选择平台担保支付',
    publishedAt: '2024-07-05 14:00', createdAt: '2024-07-04 11:00'
  },
  {
    id: 'C-011', title: '保健品诈骗全链条：从免费讲座到高价推销',
    fraudType: '养老诈骗', riskLevel: 'medium', tags: ['养老诈骗', '保健品', '会销'],
    status: 'published', viewCount: 16800,
    process: '某"健康管理公司"在社区发放传单，邀请老年人参加"免费健康讲座"。讲座现场，"专家"为老人免费体检，结果无一例外显示"严重健康隐患"。\n\n"专家"随即推荐"特效保健品"，声称可治糖尿病、高血压、关节炎等慢性病。部分产品标价数千至上万元。\n\n许多老人在恐慌情绪下购买了产品。事后经药监部门检测，这些"保健品"实为普通食品，每瓶成本不足30元。',
    tactics: '1. **免费引流**：免费讲座、免费体检、送鸡蛋/大米吸引老人\n2. **权威伪装**：假专家、假教授、白大褂营造专业感\n3. **恐吓营销**：夸大体检结果，制造健康恐慌\n4. **伪科学包装**：用"纳米技术""细胞修复"等虚假概念\n5. **情感绑架**：业务员陪聊陪玩，建立"干爹干娘"关系',
    riskPoints: '1. 保健品不能替代药品治疗疾病\n2. 免费讲座后必有高价推销\n3. "包治百病"的产品100%是骗局\n4. 白大褂不等于医生，要核实其资质',
    suggestions: '1. 保健品不能治病，有病请去正规医院\n2. 不参加非正规机构组织的"免费体检""健康讲座"\n3. 购买保健品前咨询子女或社区医生\n4. 发现虚假宣传拨打12315举报',
    publishedAt: '2024-06-28 08:00', createdAt: '2024-06-26 15:00'
  },
  {
    id: 'C-012', title: '机票退改签诈骗：出差白领被骗2万元',
    fraudType: '冒充客服', riskLevel: 'medium', tags: ['冒充客服', '机票诈骗', '个人信息'],
    status: 'published', viewCount: 10800,
    process: '白领赵先生出差前一天收到短信："【XX航空】尊敬的赵XX旅客，您预订的8月5日CA1234航班已取消，请致电400-xxx-xxxx办理退改签，每位补偿300元。"\n\n短信准确说出了赵先生姓名和航班号。赵先生拨打短信中的电话后，"客服"引导他打开"支付宝理赔通道"，实际上是诱导他转账19980元到指定账户。',
    tactics: '1. **信息精准**：通过航班信息泄露获取旅客真实订票信息\n2. **仿冒短信号码**：使用改号软件伪装为航空公司客服号\n3. **小额补偿诱饵**：以"延误补偿金"吸引受害人主动联系\n4. **技术话术**：利用受害人不熟悉APP操作进行诱导转账',
    riskPoints: '1. 航班变动应通过官方APP或官网核实\n2. 航空公司不会通过短信链接/电话引导理赔操作\n3. 机票信息泄露是此类诈骗的源头\n4. "补偿金""理赔通道"是航空诈骗常见话术',
    suggestions: '1. 收到航班变动通知先通过航司官方APP确认\n2. 不拨打短信中的"客服电话"\n3. 退改签在购票平台APP内完成\n4. 任何要求"先转账再退款"的均为诈骗',
    publishedAt: '2024-06-20 16:00', createdAt: '2024-06-19 10:00'
  },
  {
    id: 'C-013', title: 'NFT数字藏品诈骗：年轻人跟风投资血本无归',
    fraudType: '虚假投资', riskLevel: 'medium', tags: ['虚假投资', 'NFT', '数字藏品', '年轻人'],
    status: 'published', viewCount: 13600,
    process: '25岁的小林在社交平台看到"数字藏品"投资，宣传"限量发行""买到就是赚到""转手赚10倍"。小林加入了"数字藏品交流群"，群内每天有人分享"低价抢到、高价卖出"的截图。\n\n小林在群友推荐下在某平台购买了多个"限量NFT"，共投入5万余元。但当他想要卖出时发现根本无人接盘，平台随后也停止运营。\n\n事后调查发现，平台上的"数字藏品"实际为随意生成的图片，毫无价值。群内活跃的"投资者"全是托。',
    tactics: '1. **概念炒作**：利用NFT/元宇宙等新概念吸引年轻人\n2. **稀缺性造假**：虚假"限量""绝版"制造抢购氛围\n3. **社媒造势**：在小红书/抖音等平台发布软文和假成交记录\n4. **群托配合**：在投资群内制造"大家都在赚钱"的假象\n5. **拉高出货**：项目方拉高价格后抛售跑路',
    riskPoints: '1. 新兴投资领域鱼龙混杂，需格外谨慎\n2. "群友都在赚钱"的群聊往往是托窝\n3. 无实际应用价值的数字藏品风险极高\n4. 非正规交易平台的藏品可能一文不值',
    suggestions: '1. 投资虚拟资产前充分了解项目背景和团队\n2. 不在非正规平台交易虚拟资产\n3. 切勿借贷投资高风险资产\n4. 警惕社交平台上夸大宣传的"投资机会"',
    publishedAt: '2024-06-15 10:00', createdAt: '2024-06-13 14:00'
  },
  {
    id: 'C-014', title: '微博高仿号诈骗：留学生家长被骗15万元',
    fraudType: '冒充熟人', riskLevel: 'medium', tags: ['冒充熟人', '留学生', '高仿号', '微博'],
    status: 'published', viewCount: 9800,
    process: '林女士的儿子在英国留学。一天，她收到"儿子"的微博私信，称手机掉水里了只能用微博联系。"儿子"说他在申请一个"剑桥交换生名额"，需要缴纳15万元费用，截止时间就在今天。\n\n林女士拨打了"儿子"给的"学校国际处"电话，对方确认了此事并催促尽快缴费。林女士转账后联系上儿子的微信才发现被骗——之前的微博是仿冒号。',
    tactics: '1. **账号高仿**：复制真实账号的头像、昵称、简介（仅细微差别）\n2. **场景构建**：编造"手机坏了""只能微博联系"限制验证渠道\n3. **时间压迫**：制造"今天截止"的紧迫感\n4. **团伙配合**：假冒"学校""老师"等多角色协同\n5. **信息收集**：通过公开信息了解目标家庭情况',
    riskPoints: '1. 社交平台高仿号极难一眼识别\n2. "手机坏了只能X联系"是阻断验证的常见借口\n3. 涉及大额转账需多途径确认\n4. 留学生家庭时差使当面核实更加困难',
    suggestions: '1. 子女出国前约定紧急联系方式和家庭暗号\n2. 涉及转账务必通过视频通话确认\n3. 注意辨别高仿号（粉丝数、历史微博、注册时间）\n4. 学校缴费通过官网或学校指定渠道',
    publishedAt: '2024-06-10 14:00', createdAt: '2024-06-09 09:00'
  },
  {
    id: 'C-015', title: 'ETC失效短信诈骗：车主点击链接被盗刷',
    fraudType: '冒充客服', riskLevel: 'low', tags: ['冒充客服', 'ETC', '钓鱼链接'],
    status: 'published', viewCount: 20100,
    process: '车主周先生收到短信："【ETC通知】您的ETC已失效，请24小时内登录xxx.com补录信息，以免影响通行。"周先生点击链接后进入一个与ETC官网极为相似的页面，输入了车牌号、身份证号、银行卡号和手机验证码。\n\n几分钟后，银行卡被盗刷了5000元。实际上，ETC设备并未失效，短信和网页均为诈骗分子伪造。',
    tactics: '1. **仿冒身份**：冒充ETC/交管/银行等官方机构\n2. **钓鱼网站**：制作高仿官方页面收集个人信息\n3. **紧迫话术**：以"失效""停用""影响出行"制造紧迫感\n4. **短信群发**：批量发送钓鱼短信，广撒网\n5. **即时盗刷**：实时获取验证码后进行盗刷',
    riskPoints: '1. ETC官方不会通过短信链接要求补录信息\n2. 高仿页面与官方网站外观难以区分\n3. 短信中的链接切勿直接点击\n4. 输入银行卡信息前务必核实网站真实性',
    suggestions: '1. ETC业务通过"ETC助手"官方小程序或银行APP办理\n2. 不点击短信中的链接，通过官方APP查看通知\n3. 任何要求输入银行卡信息和验证码的页面要警惕\n4. 开启银行短信提醒，发现异常交易立即挂失',
    publishedAt: '2024-06-05 09:00', createdAt: '2024-06-04 11:00'
  },
  {
    id: 'C-016', title: '直播带货售假：利用AI主播实施连环诈骗',
    fraudType: 'AI换脸诈骗', riskLevel: 'medium', tags: ['AI换脸', '直播带货', '售假'],
    status: 'published', viewCount: 11300,
    process: '某直播间使用AI生成的虚拟主播进行24小时不间断直播带货。主播声称为"品牌方内部渠道"，以"限量秒杀""1折清仓"为噱头销售"名牌包""高端护肤品"。\n\n消费者下单后收到的商品均为劣质仿品。要求退货时客服以"秒杀商品不退不换"为由拒绝。由于直播间使用了AI虚拟形象，消费者无法追溯到任何真实主体。',
    tactics: '1. **AI虚拟主播**：使用AI生成逼真人物形象，降低运营成本\n2. **24小时轮播**：全天候直播增加曝光和成交\n3. **品牌冒充**：宣称"内部渠道""品牌直供"等\n4. **低价诱惑**：以"限量秒杀""断码清仓"降低消费者防备\n5. **售后无门**：虚拟身份导致维权困难',
    riskPoints: '1. AI虚拟主播难以追责，维权风险高\n2. 远低于市场价的"名牌"极可能是假货\n3. "不以实物为准"的秒杀商品要谨慎\n4. 直播间缺乏真实主体信息的是危险信号',
    suggestions: '1. 在可信任的大平台直播间购物\n2. 警惕价格明显低于市场价的商品\n3. 下单前查看商家资质和用户评价\n4. 保存直播录屏和交易记录作为维权凭证',
    publishedAt: '2024-05-28 15:00', createdAt: '2024-05-26 16:00'
  },
  {
    id: 'C-017', title: 'AI语音合成实施绑架诈骗（草稿）',
    fraudType: 'AI换脸诈骗', riskLevel: 'high', tags: ['AI换脸', '语音合成', '绑架诈骗'],
    status: 'draft', viewCount: 0,
    process: '（草稿）利用AI语音合成技术模拟受害人子女声音，实施"虚拟绑架"诈骗。',
    tactics: '1. 收集目标子女的语音样本\n2. 使用AI语音合成技术生成求救语音\n3. 拨打家长电话播放合成语音\n4. 要求支付"赎金"',
    riskPoints: '1. AI合成语音听起来极为逼真\n2. 家长听到"子女"求救声容易慌乱',
    suggestions: '1. 接到绑架电话保持冷静，先核实子女安全\n2. 家庭约定紧急验证暗号',
    publishedAt: '', createdAt: '2024-08-09 14:00'
  },
  {
    id: 'C-018', title: '利用ChatGPT生成诈骗话术的新型犯罪手法分析（草稿）',
    fraudType: '其他', riskLevel: 'medium', tags: ['AI工具', '诈骗话术', 'ChatGPT'],
    status: 'draft', viewCount: 0,
    process: '（草稿）分析诈骗分子利用大语言模型生成更具迷惑性的诈骗话术的新趋势。',
    tactics: '1. 利用AI生成地道、无语法错误的诈骗文案\n2. 根据目标特征定制个性化话术\n3. 批量生成不同风格的诈骗脚本用于A/B测试\n4. 翻译诈骗话术用于跨境诈骗',
    riskPoints: '1. AI生成的诈骗信息更难识别\n2. 语法正确消除了"诈骗文案粗糙"的传统识别方法\n3. 个性化定制提高了诈骗成功率',
    suggestions: '1. 仍需保持警惕，不因语言规范而放松\n2. 关注信息内容的逻辑合理性而非文笔\n3. AI技术双刃剑属性需要持续关注',
    publishedAt: '', createdAt: '2024-08-09 11:00'
  }
]

/* 案例查询 */
export function queryCases(params: {
  page?: number
  pageSize?: number
  fraudType?: string
  riskLevel?: string
  status?: string
  keyword?: string
}): { list: FraudCase[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, fraudType, riskLevel, status, keyword } = params

  let filtered = [...casePool]

  if (fraudType && fraudType !== 'all') {
    filtered = filtered.filter((c) => c.fraudType === fraudType)
  }
  if (riskLevel && riskLevel !== 'all') {
    filtered = filtered.filter((c) => c.riskLevel === riskLevel)
  }
  if (status && status !== 'all') {
    filtered = filtered.filter((c) => c.status === status)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (c) =>
        c.title.toLowerCase().includes(kw) ||
        c.fraudType.toLowerCase().includes(kw) ||
        c.tags.some((t) => t.toLowerCase().includes(kw)) ||
        c.process.toLowerCase().includes(kw)
    )
  }

  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* 案例统计 */
export function getCaseStats(): { total: number; published: number; highRisk: number; fraudTypes: number; relatedDetections: number } {
  const published = casePool.filter((c) => c.status === 'published')
  return {
    total: casePool.length,
    published: published.length,
    highRisk: published.filter((c) => c.riskLevel === 'high').length,
    fraudTypes: new Set(published.map((c) => c.fraudType)).size,
    relatedDetections: Math.floor(Math.random() * 500) + 200
  }
}

/* 单条案例查询 */
export function getCaseById(id: string): FraudCase | undefined {
  return casePool.find((c) => c.id === id)
}

export { casePool }

/* ===================================================================
   内容运营 — 学习课程 Mock 数据
   =================================================================== */

export const COURSE_TYPES = ['反诈课程', '答题训练'] as const
export const COURSE_DIFFICULTIES = ['入门', '进阶', '高级'] as const
export const COURSE_TAGS = ['电信诈骗', '网络诈骗', '养老诈骗', '金融诈骗', 'AI防骗', '个人信息保护', '青少年防骗', '企业防骗']

function makeChapter(id: string, title: string, content: string, order: number): CourseChapter {
  return { id, title, content, order }
}

function makeQuiz(id: string, question: string, options: string[], correctIndex: number, explanation: string, order: number): CourseQuiz {
  return { id, question, options, correctIndex, explanation, order }
}

const coursePool: Course[] = [
  {
    id: 'CO-001', type: 'course', title: '电信诈骗防范基础：识别常见诈骗手法',
    difficulty: 'easy', description: '本课程面向防骗初学者，系统介绍电信诈骗的常见类型、识别方法和防范措施。适合老年用户和新用户学习。',
    cover: '', tags: ['电信诈骗', '网络诈骗'], chapters: [
      makeChapter('CH-001', '什么是电信诈骗', '电信诈骗是指犯罪分子通过电话、短信、网络等方式，编造虚假信息，设置骗局，对受害人实施远程、非接触式诈骗，诱使受害人打款或转账的犯罪行为。\n\n## 电信诈骗的三大特征\n\n1. **非接触性**：诈骗全程通过通讯工具完成，受害人看不到诈骗分子真实面目\n2. **虚构事实**：编造"中奖""涉案""退款"等虚假事由\n3. **远程转账**：诱导受害人通过网银、ATM、第三方支付等远程转账\n\n## 常见诈骗类型\n\n- 冒充客服退款诈骗\n- 冒充公检法诈骗\n- 刷单返利诈骗\n- 虚假投资理财诈骗\n- 网络交友杀猪盘\n- 虚假贷款诈骗', 1),
      makeChapter('CH-002', '十大高危诈骗手法详解', '## 1. 冒充客服诈骗\n\n诈骗分子冒充电商、快递、航空公司客服，以"退款""理赔""取消会员"为由实施诈骗。\n\n### 话术特征\n- "您购买的商品有质量问题，我们要给您双倍退款"\n- "您的快递丢了，加微信退钱"\n- "您被误开为会员，每月扣500元，需要取消吗"\n\n## 2. 冒充公检法诈骗\n\n诈骗分子冒充警察、检察官、法官，声称受害人涉嫌犯罪，要求配合调查。\n\n### 话术特征\n- "你涉嫌洗钱，需要把钱转到安全账户"\n- "你的身份证被冒用办理了信用卡"\n\n## 3. 刷单返利诈骗\n\n以"兼职刷单""点赞赚钱"为名，起初返还小额佣金，骗取信任后诱导大额投入。\n\n## 4. 虚假投资诈骗\n\n承诺高额回报，诱导在虚假平台投资。通常以"内部消息""平台漏洞"为诱饵。\n\n## 5. 杀猪盘\n\n通过网络交友建立感情后，诱导参与虚假投资或赌博。', 2),
      makeChapter('CH-003', '防范口诀与实用技巧', '## 防骗"三不一多"原则\n\n- **不轻信**：不轻信来历不明的电话和短信\n- **不透露**：不向陌生人透露个人身份信息、银行卡号、验证码\n- **不转账**：不向陌生账户转账汇款\n- **多核实**：遇到可疑情况多方核实确认\n\n## 六个"一律"\n\n1. 陌生电话谈到银行卡 → 一律挂断\n2. 陌生电话谈到中奖 → 一律挂断\n3. 陌生电话谈到"电话转接公检法" → 一律挂断\n4. 陌生短信/微信发来的链接 → 一律不点\n5. 陌生人发来的二维码 → 一律不扫\n6. 陌生电话谈到"安全账户" → 一律挂断\n\n## 安装防护工具\n\n- 下载"国家反诈中心"APP并开启预警功能\n- 关注"国家反诈中心"官方政务号\n- 遇到可疑情况拨打96110咨询', 3)
    ], quizzes: [
      makeQuiz('QZ-001', '以下哪项是电信诈骗的典型特征？', ['当面进行现金交易', '通过电话/网络远程实施，编造虚假信息', '通过正规投资渠道推荐理财产品', '政府部门工作人员上门办理业务'], 1, '电信诈骗的核心特征是"非接触性"——诈骗全程通过通讯工具完成，受害人看不到诈骗分子真实面目。', 1),
      makeQuiz('QZ-002', '接到自称"公安局"的电话说你涉嫌洗钱，应该怎么做？', ['按照对方要求转账到"安全账户"', '提供身份证号和银行卡号配合"调查"', '立即挂断并拨打110或96110核实', '按照对方指示不要告诉任何人'], 2, '公检法机关不存在"安全账户"，也不会通过电话要求转账。正确做法是立即挂断并拨打官方电话核实。', 2),
      makeQuiz('QZ-003', '"三不一多"防骗原则中不包括以下哪项？', ['不轻信', '不透露', '不转账', '不报警'], 3, '"三不一多"原则是：不轻信、不透露、不转账、多核实。遇到诈骗应该及时报警！', 3)
    ],
    studentCount: 12450, status: 'published',
    publishedAt: '2024-08-08 09:00', createdAt: '2024-08-05 14:00'
  },
  {
    id: 'CO-002', type: 'course', title: 'AI时代的新型诈骗防范',
    difficulty: 'medium', description: '随着AI技术的发展，深度伪造、语音合成等新型诈骗手法层出不穷。本课程帮助您识别AI诈骗的典型特征。',
    cover: '', tags: ['AI防骗', '电信诈骗'], chapters: [
      makeChapter('CH-004', 'AI诈骗的三种主要形式', '## 1. AI换脸视频诈骗\n\n诈骗分子获取目标亲友的照片和视频后，利用Deepfake技术合成视频通话内容，冒充亲友实施诈骗。\n\n## 2. AI语音合成诈骗\n\n通过收集目标的声音样本（如社交媒体上的语音消息），合成逼真的求救语音，实施"虚拟绑架"诈骗。\n\n## 3. AI生成诈骗话术\n\n利用ChatGPT等大语言模型批量生成语法正确、逻辑合理的诈骗文案，消除了传统诈骗文案"粗糙"的识别特征。', 1),
      makeChapter('CH-005', '如何识别AI伪造内容', '## 视频识别技巧\n\n1. **观察面部细节**\n   - 眨眼频率是否正常\n   - 面部边缘是否有模糊或抖动\n   - 光线和阴影是否一致\n\n2. **声音分析**\n   - 语气是否生硬、不自然\n   - 呼吸停顿是否异常\n   - 背景噪音是否连贯\n\n3. **行为验证**\n   - 要求做出特定动作（如转头、挥手）\n   - 要求回答只有真人知道的问题\n   - 通过其他渠道（电话、当面）确认', 2),
      makeChapter('CH-006', '建立家庭防骗机制', '## 家庭安全约定\n\n1. **设定家庭暗号**\n   约定一个只有家人知道的暗号，涉及转账时验证\n\n2. **多渠道确认**\n   任何涉及转账的请求，至少通过两种渠道确认\n\n3. **限制公开信息**\n   减少在社交平台公开分享高清照片和视频\n\n4. **定期沟通**\n   定期与家人（尤其是老人）沟通最新诈骗手法', 3)
    ], quizzes: [
      makeQuiz('QZ-004', 'AI换脸诈骗通常利用什么技术？', ['大数据分析', 'Deepfake深度合成', '云计算', '区块链'], 1, 'Deepfake（深度伪造）技术可以通过深度学习算法将一个人的面部替换到另一个人的视频中。', 1),
      makeQuiz('QZ-005', '收到"子女"微信视频说急需用钱，最安全的做法是？', ['直接转账', '挂断后拨打子女常用号码确认', '按对方提供的账号转账', '在视频中直接问"是本人吗"'], 1, 'AI可以伪造视频通话，所以在视频中问"是本人吗"是不可靠的。应通过其他独立渠道（如拨打常用号码）确认。', 2)
    ],
    studentCount: 8350, status: 'published',
    publishedAt: '2024-08-01 10:00', createdAt: '2024-07-28 15:00'
  },
  {
    id: 'CO-003', type: 'course', title: '老年人防骗必修课：守护养老钱',
    difficulty: 'easy', description: '专为老年人设计的防骗课程，语言通俗易懂，案例贴近生活。涵盖保健品、以房养老、冒充亲友等常见骗局。',
    cover: '', tags: ['养老诈骗', '电信诈骗'], chapters: [
      makeChapter('CH-007', '为什么老年人容易成为诈骗目标', '## 老年人被诈骗的五大原因\n\n1. **信息获取渠道有限**：不常用互联网，不了解最新诈骗手法\n2. **渴望健康**：对身体健康的关注容易被保健品诈骗利用\n3. **孤独感**：缺少陪伴，容易被诈骗分子的"情感攻势"打动\n4. **积蓄较多**：退休金和存款是诈骗分子的主要目标\n5. **不愿麻烦子女**：遇到问题往往自己处理，缺乏商量', 1),
      makeChapter('CH-008', '五大养老诈骗套路拆解', '## 套路一：保健品诈骗\n"免费体检"→查出"严重问题"→推销"特效保健品"\n\n## 套路二：以房养老\n"抵押房产每月领养老金"→实际是将房产据为己有\n\n## 套路三：冒充亲友\n"猜猜我是谁"→"出事了需要钱"\n\n## 套路四：中奖诈骗\n"恭喜您中奖了"→"先交手续费才能领奖"\n\n## 套路五：投资养老\n"养老公寓投资返利"→实际为庞氏骗局', 2)
    ], quizzes: [
      makeQuiz('QZ-006', '有人打电话说"猜猜我是谁"，你应该？', ['猜测对方是谁', '反问对方姓名和具体身份', '直接告知个人信息', '热情地和他聊天'], 1, '"猜猜我是谁"是经典的冒充熟人诈骗开场白。应让对方自报身份，不要猜测。', 1),
      makeQuiz('QZ-007', '参加"免费健康讲座"后，"专家"推荐的产品应该？', ['立刻购买，机会难得', '先买少量试试', '不购买，与子女商议后再决定', '借钱也要买'], 2, '"免费讲座"往往是高价推销的前奏。任何健康产品购买前都应咨询子女或正规医生。', 2)
    ],
    studentCount: 18520, status: 'published',
    publishedAt: '2024-07-25 08:00', createdAt: '2024-07-20 10:00'
  },
  {
    id: 'CO-004', type: 'course', title: '金融反诈实战：投资理财安全指南',
    difficulty: 'medium', description: '针对虚假投资理财、杀猪盘、虚拟货币等金融类诈骗的专项课程。学习如何辨别正规投资平台和诈骗陷阱。',
    cover: '', tags: ['金融诈骗', '网络诈骗'], chapters: [
      makeChapter('CH-009', '金融诈骗的主要类型', '## 1. 虚假投资平台\n仿冒正规券商/基金公司，后台操纵数据，前期可提现后期关站跑路\n\n## 2. 杀猪盘\n以恋爱交友为名建立信任，诱导在虚假平台"投资"\n\n## 3. 虚拟货币骗局\n以"挖矿""ICO""NFT"等新概念包装的庞氏骗局\n\n## 4. 非法荐股\n以"内部消息""涨停预测"诱骗缴纳会费或跟单\n\n## 5. 贷款诈骗\n以"秒批""无视征信"为诱饵，放款前以各种名义收费', 1),
      makeChapter('CH-010', '辨别正规投资平台的方法', '## 四步验证法\n\n1. **查牌照**：通过证监会、银保监会官网核实平台金融牌照\n2. **查APP**：正规投资APP在官方应用商店上架，核对下载量\n3. **查账户**：投资资金应进入第三方托管银行账户，而非个人账户\n4. **查收益**：年化收益超过6%的"保本"产品几乎不可能存在\n\n## 警惕信号\n- ✗ 承诺"稳赚不赔"\n- ✗ "内部消息""平台漏洞"\n- ✗ 群聊中"所有人都在赚钱"\n- ✗ 要求通过非官方渠道下载APP', 2)
    ], quizzes: [
      makeQuiz('QZ-008', '以下哪种投资宣传最可能是诈骗？', ['银行定期存款年利率2%', '"内部消息，月收益30%，稳赚不赔"', '基金产品年化收益5%-8%（风险提示明确）', '国债年利率3%'], 1, '任何承诺"稳赚不赔"且回报率远超正常水平的投资宣传都高度可疑。正规投资理财必须进行风险提示。', 1),
      makeQuiz('QZ-009', '网友推荐了一款"只赚不赔"的投资APP，你应该？', ['先投小额试水', '查看对方发来的收益截图后决定', '不下载不投资，通过官方渠道核实平台资质', '推荐给朋友一起投'], 2, '陌生人推荐的"稳赚"投资100%是诈骗。不要下载不明来源的APP，先通过证监会等官方渠道核实。', 2)
    ],
    studentCount: 6780, status: 'published',
    publishedAt: '2024-07-18 14:00', createdAt: '2024-07-15 09:00'
  },
  {
    id: 'CO-005', type: 'course', title: '青少年网络安全与防骗教育',
    difficulty: 'easy', description: '面向青少年和家长的网络安全课程。涵盖游戏诈骗、追星诈骗、校园贷陷阱等内容。',
    cover: '', tags: ['青少年防骗', '网络诈骗'], chapters: [
      makeChapter('CH-011', '青少年常见的网络诈骗', '## 1. 游戏诈骗\n- 低价充值/代练/账号交易\n- 虚假"游戏客服"索要密码\n- 诱导点击钓鱼链接\n\n## 2. 追星诈骗\n- 冒充明星私号要求转账\n- 虚假粉丝福利/见面会门票\n\n## 3. 校园贷陷阱\n- "零门槛"贷款\n- "裸条贷"等非法高利贷\n\n## 4. 刷单兼职\n- "日入300""适合学生"\n- 前几单正常返款后要求大额垫付', 1)
    ], quizzes: [
      makeQuiz('QZ-010', '有人在游戏中说可以"低价充值"，需要提供账号密码，你应该？', ['告诉他密码让他帮忙充', '先充小额试试', '拒绝并举报该用户', '把朋友的号也推荐给他'], 2, '任何索要账号密码的"客服"都是诈骗。正规充值通过游戏官方渠道完成，不存在"低价代充"。', 1)
    ],
    studentCount: 5230, status: 'published',
    publishedAt: '2024-07-10 09:00', createdAt: '2024-07-08 11:00'
  },
  {
    id: 'CO-006', type: 'course', title: '个人信息保护与隐私安全',
    difficulty: 'medium', description: '个人信息泄露是诈骗的基础。本课程教您如何保护个人隐私，防止信息被诈骗分子利用。',
    cover: '', tags: ['个人信息保护', '网络诈骗'], chapters: [
      makeChapter('CH-012', '个人信息泄露的十大渠道', '1. 快递包装上的姓名、电话、地址\n2. 社交媒体上的公开信息\n3. 非正规APP的权限索取\n4. 公共场所的免费WiFi\n5. 旧手机/旧电脑的不当处理\n6. 各类APP的"一键登录"\n7. 问卷调查/抽奖活动\n8. 招聘网站的简历信息\n9. 医疗机构的就诊记录\n10. 物业/社区的业主信息', 1),
      makeChapter('CH-013', '个人信息保护实用技巧', '## 日常防护措施\n\n1. 快递单涂抹或撕毁个人信息后再丢弃\n2. 社交媒体设置隐私权限\n3. 不随意授权APP读取通讯录/相册\n4. 不使用来源不明的免费WiFi\n5. 旧设备恢复出厂设置后再处理\n6. 不同平台使用不同密码\n7. 开启手机SIM卡PIN码\n8. 定期查询个人征信报告', 2)
    ], quizzes: [
      makeQuiz('QZ-011', '以下哪种做法有助于保护个人信息？', ['把快递单直接扔掉', '旧手机恢复出厂设置后再回收', '所有APP都授权读取通讯录', '在公共WiFi上登录网银'], 1, '旧手机应恢复出厂设置后再处理，防止个人信息被恢复。其他选项都会导致信息泄露风险。', 1)
    ],
    studentCount: 4120, status: 'published',
    publishedAt: '2024-07-05 11:00', createdAt: '2024-07-02 15:00'
  },
  {
    id: 'CO-007', type: 'quiz', title: '防骗知识综合测试（入门级）',
    difficulty: 'easy', description: '面向防骗初学者的综合测试，涵盖基础防骗知识和常见诈骗识别。共10道题目，建议在15分钟内完成。',
    cover: '', tags: ['电信诈骗', '网络诈骗'], chapters: [], quizzes: [
      makeQuiz('QZ-100', '全国反诈劝阻专线号码是多少？', ['110', '96110', '12315', '12306'], 1, '96110是全国反诈劝阻专线，接到这个电话说明你可能正在遭遇诈骗，请务必接听。', 1),
      makeQuiz('QZ-101', '以下哪个是诈骗短信的常见特征？', ['来自官方短号', '内容包含不明链接', '语言正式规范', '会称呼你的真实姓名'], 1, '诈骗短信最常见的特征就是包含不明链接，诱导点击进入钓鱼网站。', 2),
      makeQuiz('QZ-102', '公检法机关办案时以下哪项是正确的？', ['会通过电话要求转账', '会让你把钱转到"安全账户"', '会当面出示证件和正规法律文书', '会要求你在宾馆开房配合调查'], 2, '公检法机关不会通过电话办案、不会要求转账、不存在"安全账户"。正规调查会当面出示证件和文书。', 3),
      makeQuiz('QZ-103', '"刷单"行为的性质是什么？', ['合法的兼职方式', '是一种违法行为', '是正规的电商营销手段', '只要不垫付资金就合法'], 1, '刷单本身就是违法行为。《反不正当竞争法》明确规定经营者不得对其商品作虚假或者引人误解的商业宣传。', 4),
      makeQuiz('QZ-104', '接到陌生来电称"你的社保卡出现异常"，应该怎么做？', ['按提示操作解除异常', '告诉对方个人信息以核实', '挂断电话，通过官方渠道查询', '转接对方提供的"工作人员"'], 2, '社保、医保等业务应通过官方渠道（12333热线或社保中心窗口）办理，不应相信陌生来电。', 5),
      makeQuiz('QZ-105', '收到"子女"发来的微信说换了新号码，应该？', ['直接存为新联系人', '删除旧号码', '拨打子女原有号码确认', '在微信里问一些问题确认身份'], 2, '应该通过原有号码进行确认。微信上的"新号码"可能是被盗号后骗子发来的。', 6),
      makeQuiz('QZ-106', '以下哪种二维码可以放心扫描？', ['街头张贴的"扫码领红包"', '陌生人发来的"退款"二维码', '快递上粘贴的"扫码抽奖"', '官方APP内的功能二维码'], 3, '只有来源可靠的官方APP内的二维码可以放心扫描。来路不明的二维码可能含病毒或钓鱼链接。', 7),
      makeQuiz('QZ-107', '如果不幸被骗转账，第一时间应该做什么？', ['联系骗子要求退款', '删除转账记录', '立即拨打110报警并联系银行止付', '在网上发帖求助'], 2, '被骗后黄金止付时间为30分钟。应立即报警并联系银行冻结对方账户，争取止付时间。', 8),
      makeQuiz('QZ-108', '"国家反诈中心"APP的主要功能不包括？', ['诈骗预警', 'APP自查', '风险查询', '投资理财'], 3, '国家反诈中心APP提供诈骗预警、APP自查、风险查询、身份核实等功能，但不提供投资理财服务。', 9),
      makeQuiz('QZ-109', '以下哪项是保护自己免遭诈骗的最有效方式？', ['相信自己的判断力', '不接任何陌生电话', '提高防范意识+安装防护工具+多方核实', '把手机设置成飞行模式'], 2, '防骗需要多管齐下：提高意识+使用防护工具（如反诈APP）+遇到可疑情况多方核实。', 10)
    ],
    studentCount: 22300, status: 'published',
    publishedAt: '2024-08-06 10:00', createdAt: '2024-08-03 15:00'
  },
  {
    id: 'CO-008', type: 'quiz', title: 'AI诈骗识别能力测试',
    difficulty: 'medium', description: '随着AI诈骗日益增多，本测试帮助您检验识别AI换脸、AI语音、AI生成内容的能力。',
    cover: '', tags: ['AI防骗', '电信诈骗'], chapters: [], quizzes: [
      makeQuiz('QZ-200', 'AI换脸视频通常会在哪些细节上露出破绽？', ['视频画质特别清晰', '面部边缘模糊、眨眼不自然', '声音特别大', '视频时间特别长'], 1, '当前的AI换脸技术难以完美处理面部边缘过渡、自然眨眼频率等细节。', 1),
      makeQuiz('QZ-201', '识别AI合成语音最有效的方法是什么？', ['听声音好不好听', '用其他独立渠道确认对方身份', '让对方说得慢一点', '记录通话时间'], 1, 'AI语音可能极其逼真，最可靠的方法是通过其他独立渠道（如拨打常用号码）验证对方身份。', 2),
      makeQuiz('QZ-202', '与大语言模型（如ChatGPT）相关的诈骗风险包括？', ['AI被用来生成更逼真的诈骗话术', 'AI可以完全替代人类', 'AI会主动攻击用户', 'AI会自行转账'], 0, '诈骗分子利用大语言模型批量生成语法正确、个性化强的诈骗文案，消除了传统诈骗"语言粗糙"的识别特征。', 3),
      makeQuiz('QZ-203', '在视频通话中，要求对方做什么可以增加验证安全性？', ['要求对方说"我爱你"', '要求对方做特定随机动作（如摸鼻子+挥左手）', '要求对方靠近摄像头', '要求对方大声说话'], 1, '要求做出不常见的随机组合动作，AI模型难以即时生成对应的视频内容。预先约定的暗号+动作组合最有效。', 4),
      makeQuiz('QZ-204', '防止AI诈骗最好的家庭策略是什么？', ['不使用任何视频通话软件', '全家约定转账暗号并多渠道验证', '不接任何电话', '关闭所有社交账号'], 1, '约定家庭暗号并在涉及转账时通过多种渠道确认，是目前最有效的防范策略。', 5)
    ],
    studentCount: 9860, status: 'published',
    publishedAt: '2024-08-02 14:00', createdAt: '2024-07-30 10:00'
  },
  {
    id: 'CO-009', type: 'course', title: '企业反诈培训：财务人员防骗指南',
    difficulty: 'medium', description: '面向企业财务和管理人员的专业防骗培训。重点防范冒充领导、虚假合同、钓鱼邮件等企业诈骗手法。',
    cover: '', tags: ['企业防骗', '电信诈骗'], chapters: [
      makeChapter('CH-014', '企业高发诈骗类型', '## 1. 冒充领导诈骗\n诈骗分子冒充老板/高管，通过微信、QQ指令财务人员转账。\n\n## 2. 商务邮件诈骗\n入侵或仿冒供应商邮箱，发送虚假付款指令。\n\n## 3. 虚假合同诈骗\n利用伪造公章和假合同骗取预付款或保证金。\n\n## 4. 钓鱼邮件\n仿冒公司IT/HR部门发送含木马的邮件。', 1),
      makeChapter('CH-015', '企业财务安全制度建议', '## 核心制度\n\n1. **大额双签制度**\n   超过一定金额的转账需两人以上审批\n\n2. **多渠道验证**\n   收到转账指令需通过电话+当面双重确认\n\n3. **定期轮岗**\n   关键岗位定期轮换，防止信息过度集中\n\n4. **反诈培训**\n   每季度一次全员反诈培训\n\n5. **技术防护**\n   企业邮箱开启DMARC/SPF防伪造', 2)
    ], quizzes: [
      makeQuiz('QZ-300', '财务人员收到"老板"微信要求紧急转账，应该？', ['立即转账以免耽误业务', '通过电话或当面与老板确认', '先转账再汇报', '回复微信确认金额'], 1, '任何转账指令都必须通过另一个独立渠道（电话或当面）确认。微信/QQ指令可能是账号被盗。', 1),
      makeQuiz('QZ-301', '以下哪种邮件最可能是钓鱼邮件？', ['来自同事的日常工作邮件', '来自"IT部门"要求立即点击链接修改密码', '供应商发来的报价单', '客户发来的需求文档'], 1, '"紧急""立即"点击链接是钓鱼邮件的典型特征。应通过公司内部系统确认。', 2)
    ],
    studentCount: 3450, status: 'published',
    publishedAt: '2024-06-20 09:00', createdAt: '2024-06-18 14:00'
  },
  {
    id: 'CO-010', type: 'quiz', title: '养老防骗知识专项测试',
    difficulty: 'easy', description: '专为老年人设计的防骗知识测试。题目涵盖保健品、冒充亲友、中奖诈骗等老年人最常遇到的骗局类型。',
    cover: '', tags: ['养老诈骗', '电信诈骗'], chapters: [], quizzes: [
      makeQuiz('QZ-400', '接到电话说"妈，我出事了快转钱"，最应该做什么？', ['立刻转账', '问清楚出了什么事', '先联系子女或其身边人确认', '按对方说的账号转钱'], 2, '遇到这种情况不要慌张，应先通过子女本人的电话号码或其他家人确认情况是否属实。', 1),
      makeQuiz('QZ-401', '免费体检后被告知"有严重健康问题"需要购买昂贵产品，应该？', ['立即购买', '去正规医院复查后再决定', '借钱也要买', '相信"专家"的诊断'], 1, '"免费体检"后的诊断往往是为了推销产品。健康问题应去正规医院检查。', 2),
      makeQuiz('QZ-402', '以下哪项是正确的养老理财观念？', ['高收益零风险的产品可以放心投', '购买理财产品前与子女商议', '熟人推荐的产品一定可靠', '把全部积蓄投入一个高收益项目'], 1, '大额投资和消费前与子女商议是保护养老钱的重要习惯。高收益必然伴随高风险。', 3),
      makeQuiz('QZ-403', '收到"恭喜您中了100万大奖"的短信，要求先汇"手续费"，应该？', ['立即汇款手续费', '不理会，删除短信', '先小额汇款试试', '告诉邻居一起参与'], 1, '正规中奖活动不会要求中奖者先缴纳任何费用。"先交钱再领奖"100%是诈骗。', 4),
      makeQuiz('QZ-404', '陌生人对你特别好，经常送东西、陪你聊天，后来推荐投资产品，应该？', ['出于信任购买', '和对方一起投资', '保持警惕，不与陌生人谈钱', '把朋友也介绍给他'], 2, '过度热情+涉及金钱=高度危险。诈骗分子常常先用情感攻势取得信任，再实施诈骗。', 5)
    ],
    studentCount: 15680, status: 'published',
    publishedAt: '2024-06-15 08:00', createdAt: '2024-06-12 10:00'
  },
  {
    id: 'CO-011', type: 'course', title: '电商购物诈骗防范全攻略',
    difficulty: 'easy', description: '从下单到收货，详解电商购物各环节的诈骗陷阱。涵盖虚假客服、退款诈骗、刷单陷阱等。',
    cover: '', tags: ['网络诈骗', '个人信息保护'], chapters: [
      makeChapter('CH-016', '购物前：识别虚假店铺和商品', '## 虚假店铺特征\n- 店铺名称与知名品牌高度相似但有小差异\n- 开店时间短但销量巨大\n- 商品价格远低于市场价\n- 好评内容高度相似\n- 无营业执照公示\n\n## 虚假商品特征\n- 图片为官方图但价格极低\n- 商品描述含糊不清\n- 无法提供实物照片\n- 不支持7天无理由退货', 1),
      makeChapter('CH-017', '购物后：警惕退款理赔诈骗', '## 退款诈骗流程\n\n1. 你接到"客服"电话/短信\n2. "客服"准确说出你的订单信息\n3. 声称商品有质量问题要给你退款\n4. 引导你点击链接/扫码/下载APP\n5. 诱导你输入银行卡号和验证码\n6. 卡内资金被盗刷\n\n## 正确做法\n- 退款在购物APP内操作\n- 官方客服不会电话要求转账\n- 绝对不透露验证码', 2)
    ], quizzes: [
      makeQuiz('QZ-500', '网购后接到"客服"电话说商品有问题要退款，正确做法是？', ['按对方指引操作', '提供银行卡号接收退款', '挂断后通过购物APP联系官方客服', '添加对方微信方便联系'], 2, '退款应通过购物APP官方渠道操作。任何电话/短信引导的外部操作都是诈骗。', 1)
    ],
    studentCount: 7890, status: 'published',
    publishedAt: '2024-06-10 10:00', createdAt: '2024-06-08 14:00'
  },
  {
    id: 'CO-012', type: 'course', title: '冒充公检法诈骗深度剖析（进阶）',
    difficulty: 'hard', description: '深入分析冒充公检法诈骗的心理操控手法、技术手段和话术演变，适合有一定防骗基础的学习者。',
    cover: '', tags: ['电信诈骗', '冒充公检法'], chapters: [
      makeChapter('CH-018', '冒充公检法诈骗的心理学分析', '## 为什么冒充公检法诈骗成功率极高？\n\n### 1. 权威服从心理\n人们对"穿制服""有权力"的机构存在天然服从倾向，诈骗分子正是利用这种心理。\n\n### 2. 恐惧操控\n通过"涉嫌犯罪""通缉令""逮捕证"制造强烈的恐惧情绪，使人失去理性判断。\n\n### 3. 信息隔离\n要求受害人"不得告诉任何人"，切断了其获取外部帮助的渠道。\n\n### 4. 沉没成本陷阱\n一旦开始配合，受害人倾向于继续配合以证明自己"清白"。', 1),
      makeChapter('CH-019', '诈骗话术的演变与升级', '## 传统版本\n- "你涉嫌洗钱，请配合调查"\n- "把资金转入安全账户"\n\n## 升级版本\n- 出示虚假的"最高检拘捕令"（PS精良）\n- 视频中穿着假警服（场景布置逼真）\n- 准确的个人信息（身份证号、住址、家庭成员）\n- 利用FaceTime等视频通话增加"可信度"\n\n## 最新变种\n- AI换脸冒充警官进行视频讯问\n- 搭建虚假"公安局"网站供"核实"', 2)
    ], quizzes: [
      makeQuiz('QZ-600', '诈骗分子冒充公检法时最常用的心理操控手段是？', ['耐心解释法律条款', '制造恐惧感和紧迫感', '给受害人时间考虑', '建议受害人咨询律师'], 1, '制造"你已涉嫌犯罪""即将被逮捕"的恐惧感，让受害人在恐慌中丧失判断力，是公检法诈骗的核心操控手法。', 1),
      makeQuiz('QZ-601', '收到带有自己真实信息的"通缉令"照片，以下做法正确的是？', ['相信并配合调查', '立即转账证明清白', '识别为PS伪造，挂断并报警', '按指示保密不告诉家人'], 2, '公检法机关不存在通过网络发送"通缉令"的做法。包含真实个人信息的"通缉令"是利用信息泄露制作的伪造文件。', 2)
    ],
    studentCount: 2860, status: 'published',
    publishedAt: '2024-05-28 15:00', createdAt: '2024-05-25 10:00'
  },
  {
    id: 'CO-013', type: 'course', title: '社交媒体防骗指南（草稿）',
    difficulty: 'easy', description: '微信、抖音、小红书等社交平台上的新型诈骗手法分析和防范。',
    cover: '', tags: ['网络诈骗', '个人信息保护'], chapters: [
      makeChapter('CH-020', '社交平台常见诈骗（编辑中）', '本章内容正在编辑中...', 1)
    ], quizzes: [],
    studentCount: 0, status: 'draft',
    publishedAt: '', createdAt: '2024-08-09 15:00'
  },
  {
    id: 'CO-014', type: 'quiz', title: '企业反诈知识考核（草稿）',
    difficulty: 'hard', description: '面向企业管理层的反诈知识考核，内容涵盖制度建设、应急响应等。',
    cover: '', tags: ['企业防骗'], chapters: [], quizzes: [
      makeQuiz('QZ-700', '（草稿）企业遭遇诈骗后第一时间的正确处理流程是？', ['内部调查', '报警+冻结账户+通知法务', '删除相关记录', '私下联系诈骗方'], 1, '企业遭遇诈骗后应第一时间报警并联系银行冻结相关账户，同时通知法务部门。', 1)
    ],
    studentCount: 0, status: 'draft',
    publishedAt: '', createdAt: '2024-08-09 11:00'
  }
]

/* 课程查询 */
export function queryCourses(params: {
  page?: number
  pageSize?: number
  type?: string
  difficulty?: string
  status?: string
  keyword?: string
}): { list: Course[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, difficulty, status, keyword } = params

  let filtered = [...coursePool]

  if (type && type !== 'all') {
    filtered = filtered.filter((c) => c.type === type)
  }
  if (difficulty && difficulty !== 'all') {
    filtered = filtered.filter((c) => c.difficulty === difficulty)
  }
  if (status && status !== 'all') {
    filtered = filtered.filter((c) => c.status === status)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (c) =>
        c.title.toLowerCase().includes(kw) ||
        c.description.toLowerCase().includes(kw) ||
        c.tags.some((t) => t.toLowerCase().includes(kw))
    )
  }

  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* 课程统计 */
export function getCourseStats(): { total: number; published: number; learning: number; quiz: number } {
  const published = coursePool.filter((c) => c.status === 'published')
  return {
    total: coursePool.length,
    published: published.length,
    learning: published.reduce((sum, c) => sum + c.studentCount, 0),
    quiz: published.filter((c) => c.type === 'quiz').length
  }
}

/* 单条课程查询 */
export function getCourseById(id: string): Course | undefined {
  return coursePool.find((c) => c.id === id)
}

export { coursePool }

/* ===================================================================
   AI 管理 — 风险规则配置 Mock 数据
   =================================================================== */

export const RULE_FRAUD_TYPES = ['冒充客服', '刷单诈骗', '虚假投资', 'AI换脸诈骗', '冒充公检法', '交友诈骗', '虚假贷款', '养老诈骗', '冒充熟人', '其他']

const rulePool: AiRuleConfig[] = [
  /* ---- 文本规则 (5) ---- */
  {
    id: 'R-001', type: 'text', name: '冒充客服关键词检测',
    fraudType: '冒充客服', keywords: ['退款', '理赔', '误开会员', '取消会员', '安全账户', '验证码', '屏幕共享'],
    riskLevel: 'high', description: '检测短信/微信/QQ等文本消息中是否包含冒充客服诈骗的高频关键词。命中3个及以上关键词即触发高风险告警。',
    enabled: true, updatedAt: '2024-08-09 10:00', createdAt: '2024-06-15 09:00'
  },
  {
    id: 'R-002', type: 'text', name: '冒充公检法话术检测',
    fraudType: '冒充公检法', keywords: ['涉嫌洗钱', '通缉令', '逮捕证', '安全账户', '保密', '不得告诉', '公安局', '检察院', '法院传票'],
    riskLevel: 'high', description: '识别冒充公检法机关的诈骗话术。重点检测"涉嫌犯罪""安全账户""保密"等典型公检法诈骗关键词组合。',
    enabled: true, updatedAt: '2024-08-08 14:00', createdAt: '2024-06-10 10:00'
  },
  {
    id: 'R-003', type: 'text', name: '刷单兼职诈骗检测',
    fraudType: '刷单诈骗', keywords: ['日入', '日赚', '兼职', '垫付', '刷单', '点赞赚钱', '在家赚钱', '宝妈', '学生兼职', '冲单'],
    riskLevel: 'high', description: '检测刷单返利类诈骗文案。重点识别"高薪兼职""垫付资金""日入几百"等诱导性话术。',
    enabled: true, updatedAt: '2024-08-05 09:00', createdAt: '2024-05-20 14:00'
  },
  {
    id: 'R-004', type: 'text', name: '虚假贷款话术检测',
    fraudType: '虚假贷款', keywords: ['秒批', '无视征信', '黑户可贷', '保证金', '解冻费', '无抵押', '当天下卡', '大额信用卡'],
    riskLevel: 'medium', description: '识别虚假贷款/代办信用卡类诈骗。检测"无视征信""秒批""保证金"等典型虚假贷款宣传语。',
    enabled: true, updatedAt: '2024-08-01 16:00', createdAt: '2024-06-01 11:00'
  },
  {
    id: 'R-005', type: 'text', name: '赌博/博彩引流检测',
    fraudType: '其他', keywords: ['稳赚', '必赢', '内幕消息', '包中', '百家乐', '时时彩', '六合彩', '真人视讯'],
    riskLevel: 'medium', description: '检测网络赌博/非法彩票引流信息。此类信息常与诈骗关联，需及时拦截。',
    enabled: false, updatedAt: '2024-07-15 08:00', createdAt: '2024-05-10 16:00'
  },
  /* ---- 图片规则 (4) ---- */
  {
    id: 'R-006', type: 'image', name: '钓鱼网站截图识别',
    fraudType: '冒充客服', keywords: ['钓鱼页面', '仿冒登录', '虚假客服', '二维码诈骗', '假官网'],
    riskLevel: 'high', description: '通过OCR文字识别+图像特征匹配，检测包含仿冒银行/电商/社交平台登录页面的截图。比对域名、LOGO、页面布局等特征。',
    enabled: true, updatedAt: '2024-08-09 08:00', createdAt: '2024-06-20 09:00'
  },
  {
    id: 'R-007', type: 'image', name: '虚假证件/公文检测',
    fraudType: '冒充公检法', keywords: ['通缉令', '逮捕令', '警官证', '红头文件', '冻结令', '法院传票'],
    riskLevel: 'high', description: '识别图片中的伪造法律文书和证件。检测PS痕迹、公章伪造、格式异常等特征。命中即触发高风险告警。',
    enabled: true, updatedAt: '2024-08-07 11:00', createdAt: '2024-06-18 15:00'
  },
  {
    id: 'R-008', type: 'image', name: '涉诈APP界面识别',
    fraudType: '虚假投资', keywords: ['虚假APP', '仿冒界面', '投资平台', '理财APP', '贷款APP'],
    riskLevel: 'high', description: '通过图像相似度匹配，识别仿冒正规金融/投资/贷款APP的界面截图。比对UI布局、LOGO、色彩方案等。',
    enabled: true, updatedAt: '2024-08-03 15:00', createdAt: '2024-07-01 10:00'
  },
  {
    id: 'R-009', type: 'image', name: '二维码安全性检测',
    fraudType: '其他', keywords: ['恶意二维码', '钓鱼二维码', '扫码诈骗', '诱导扫码'],
    riskLevel: 'medium', description: '检测图片中的二维码，解析其指向的URL并与黑名单库比对。标记指向已知钓鱼/恶意域名的二维码。',
    enabled: true, updatedAt: '2024-07-25 10:00', createdAt: '2024-07-01 14:00'
  },
  /* ---- 音频规则 (4) ---- */
  {
    id: 'R-010', type: 'audio', name: '诈骗关键词语音检测',
    fraudType: '冒充客服', keywords: ['退款', '验证码', '转账', '安全账户', '保证金', '会员费', '扣费'],
    riskLevel: 'high', description: '通过ASR语音识别转文字后，匹配冒充客服/公检法等诈骗关键词。支持普通话及主要方言。',
    enabled: true, updatedAt: '2024-08-08 09:00', createdAt: '2024-06-25 11:00'
  },
  {
    id: 'R-011', type: 'audio', name: '紧急求助语音分析',
    fraudType: '冒充熟人', keywords: ['出事了', '快转钱', '医院', '手术费', '被拘留', '救命', '别告诉'],
    riskLevel: 'high', description: '识别"冒充子女/亲友紧急求助"类诈骗语音。分析语音中的情绪关键词+紧迫性话术+转账要求组合。',
    enabled: true, updatedAt: '2024-08-05 14:00', createdAt: '2024-06-22 09:00'
  },
  {
    id: 'R-012', type: 'audio', name: 'AI合成语音检测',
    fraudType: 'AI换脸诈骗', keywords: ['AI语音', '语音合成', '声纹伪造', 'TTS诈骗'],
    riskLevel: 'high', description: '通过声纹分析技术检测AI合成/克隆语音。分析音频的频谱特征、不自然停顿、机械韵律等合成痕迹。Beta版本，误报率较高。',
    enabled: true, updatedAt: '2024-08-01 10:00', createdAt: '2024-07-10 15:00'
  },
  {
    id: 'R-013', type: 'audio', name: '恐吓威胁语音检测',
    fraudType: '冒充公检法', keywords: ['逮捕', '通缉', '坐牢', '配合调查', '保密', '不许告诉', '监控'],
    riskLevel: 'high', description: '检测包含恐吓、威胁内容的语音通话。识别"涉嫌犯罪""即将逮捕""不得告知他人"等公检法诈骗典型话术。',
    enabled: true, updatedAt: '2024-07-28 16:00', createdAt: '2024-07-05 10:00'
  },
  /* ---- 视频规则 (4) ---- */
  {
    id: 'R-014', type: 'video', name: 'AI换脸视频检测',
    fraudType: 'AI换脸诈骗', keywords: ['Deepfake', '换脸', '人脸合成', '深度伪造', 'AI视频'],
    riskLevel: 'high', description: '通过深度学习模型检测视频中的AI换脸痕迹。分析面部边缘融合、眨眼频率、光影一致性、头部运动轨迹等特征。',
    enabled: true, updatedAt: '2024-08-09 16:00', createdAt: '2024-07-15 09:00'
  },
  {
    id: 'R-015', type: 'video', name: '虚假投资广告视频检测',
    fraudType: '虚假投资', keywords: ['月收益', '稳赚不赔', '保本保息', '内部消息', '平台漏洞', '跟投', '晒收益'],
    riskLevel: 'high', description: '通过视频OCR+语音识别，检测短视频/直播中的虚假投资理财宣传内容。识别"高收益承诺""稳赚不赔"等违规话术。',
    enabled: true, updatedAt: '2024-08-06 11:00', createdAt: '2024-07-12 14:00'
  },
  {
    id: 'R-016', type: 'video', name: '涉黄涉赌内容视频检测',
    fraudType: '交友诈骗', keywords: ['色情', '赌博', '裸聊', '约炮', '成人', '博彩', '赌场'],
    riskLevel: 'medium', description: '检测视频中的涉黄涉赌内容。此类内容常与"杀猪盘"交友诈骗关联，作为引流手段。',
    enabled: false, updatedAt: '2024-07-20 09:00', createdAt: '2024-07-01 16:00'
  },
  {
    id: 'R-017', type: 'video', name: '直播带货虚假宣传检测',
    fraudType: '其他', keywords: ['假货', '仿冒', '1折', '清仓', '内部渠道', '品牌直供', '限量秒杀'],
    riskLevel: 'low', description: '检测直播带货中的虚假宣传/售假内容。识别"内部渠道""品牌直供""1折清仓"等疑似售假话术。',
    enabled: true, updatedAt: '2024-08-02 13:00', createdAt: '2024-07-18 10:00'
  }
]

/* 规则查询 */
export function queryRules(params: {
  page?: number
  pageSize?: number
  type?: string
  fraudType?: string
  riskLevel?: string
  status?: string      // 'enabled' | 'disabled' | 'all'
  keyword?: string
}): { list: AiRuleConfig[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, type, fraudType, riskLevel, status, keyword } = params

  let filtered = [...rulePool]

  if (type && type !== 'all') {
    filtered = filtered.filter((r) => r.type === type)
  }
  if (fraudType && fraudType !== 'all') {
    filtered = filtered.filter((r) => r.fraudType === fraudType)
  }
  if (riskLevel && riskLevel !== 'all') {
    filtered = filtered.filter((r) => r.riskLevel === riskLevel)
  }
  if (status === 'enabled') {
    filtered = filtered.filter((r) => r.enabled)
  } else if (status === 'disabled') {
    filtered = filtered.filter((r) => !r.enabled)
  }
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter(
      (r) =>
        r.name.toLowerCase().includes(kw) ||
        r.fraudType.toLowerCase().includes(kw) ||
        r.keywords.some((k) => k.toLowerCase().includes(kw)) ||
        r.description.toLowerCase().includes(kw)
    )
  }

  filtered.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))

  const total = filtered.length
  const start = (page - 1) * pageSize
  const list = filtered.slice(start, start + pageSize)

  return { list, total, page, pageSize }
}

/* 规则统计 */
export function getRuleStats(): { total: number; enabled: number; disabled: number; types: number } {
  return {
    total: rulePool.length,
    enabled: rulePool.filter((r) => r.enabled).length,
    disabled: rulePool.filter((r) => !r.enabled).length,
    types: new Set(rulePool.map((r) => r.type)).size
  }
}

/* 单条规则查询 */
export function getRuleById(id: string): AiRuleConfig | undefined {
  return rulePool.find((r) => r.id === id)
}

export { rulePool }

/* ===================================================================
   风险中心 — 检测增强数据（AI 分析步骤 + 管理员处理记录）
   =================================================================== */

const detectionEnhancements: Record<string, {
  modelName: string
  fraudTypeConfidence: number
  aiAnalysisSteps: AiAnalysisStep[]
  adminProcessRecords: AdminProcessRecord[]
}> = {
  'DET-20240809-001': {
    modelName: 'VisionFraud-XL',
    fraudTypeConfidence: 94,
    aiAnalysisSteps: [
      { step: 1, name: '内容提取', description: '对上传图片进行OCR文字识别和图像特征提取', result: '提取到文字："京东退款""银行卡信息""点击验证"。检测到1个链接和1张银行图标', confidence: 99, status: 'success' },
      { step: 2, name: '关键词匹配', description: '将提取文本与诈骗关键词库进行匹配', result: '命中关键词：退款(0.95)、银行卡(0.88)、验证身份(0.91)、点击链接(0.93)', confidence: 92, status: 'success' },
      { step: 3, name: '域名分析', description: '对图片中链接的目标域名进行安全检测', result: '域名注册仅3天，注册商位于境外，与京东官方域名 jd.com 不符。域名已被标记为钓鱼网站。', confidence: 97, status: 'warning' },
      { step: 4, name: '图像特征比对', description: '将截图与已知钓鱼页面模板库进行相似度比对', result: '与"冒充京东客服退款"钓鱼模板相似度 91.2%，页面布局、配色高度一致', confidence: 91, status: 'success' },
      { step: 5, name: '综合风险判定', description: '融合多维度分析结果，输出最终风险等级', result: '综合风险评分 92/100，判定为高风险。诈骗类型：冒充客服。建议立即拦截并通知用户。', confidence: 95, status: 'success' }
    ],
    adminProcessRecords: []
  },
  'DET-20240809-002': {
    modelName: 'TextGuard-7B',
    fraudTypeConfidence: 91,
    aiAnalysisSteps: [
      { step: 1, name: '文本预处理', description: '对短信文本进行分词、实体识别和语义解析', result: '识别实体：社保卡(机构)、链接(URL)。发现紧迫性关键词："紧急""停止使用"', confidence: 99, status: 'success' },
      { step: 2, name: '意图识别', description: '使用NLU模型分析文本的真实意图', result: '意图分类：钓鱼诱导(0.93)。检测到典型的"威胁+诱导点击"模式', confidence: 93, status: 'success' },
      { step: 3, name: '诈骗模式匹配', description: '与已知诈骗话术模式库进行匹配', result: '匹配到"冒充社保局钓鱼短信"模式(相似度0.89)，该模式近期在全国多地高发', confidence: 89, status: 'success' },
      { step: 4, name: '综合风险判定', description: '融合语义分析+模式匹配+外部情报，输出风险判定', result: '综合风险评分 88/100，判定为高风险。诈骗类型：冒充公检法（社保局变种）。', confidence: 92, status: 'success' }
    ],
    adminProcessRecords: []
  },
  'DET-20240809-004': {
    modelName: 'TextGuard-7B',
    fraudTypeConfidence: 90,
    aiAnalysisSteps: [
      { step: 1, name: '文本预处理', description: '对兼职招聘信息进行分词和实体识别', result: '识别实体：日入300-500(金额)、QQ号(联系方式)。检测到"高薪""无需经验""宝妈学生"等关键词', confidence: 99, status: 'success' },
      { step: 2, name: '意图识别', description: '分析文本的真实意图和诱导模式', result: '意图分类：兼职诱导/刷单引流(0.88)。典型的"低门槛高回报"诱饵模式', confidence: 88, status: 'success' },
      { step: 3, name: '综合风险判定', description: '综合判断风险等级和诈骗类型', result: '综合风险评分 85/100，判定为高风险。诈骗类型：刷单诈骗。已加入关键词监测库。', confidence: 90, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-001', detectionId: 'DET-20240809-004', action: 'reviewed', operator: '系统管理员', note: '已标记为高风险刷单，已加入关键词监测库。同步通知用户注意防范。', createdAt: '2024-08-09 14:20' },
      { id: 'APR-002', detectionId: 'DET-20240809-004', action: 'escalated', operator: '系统管理员', note: '升级至反诈中心重点关注列表，该QQ号已被标记。', createdAt: '2024-08-09 15:00' }
    ]
  },
  'DET-20240809-005': {
    modelName: 'VideoGuard-Deepfake',
    fraudTypeConfidence: 78,
    aiAnalysisSteps: [
      { step: 1, name: '视频帧采样', description: '从视频中抽取关键帧进行分析', result: '抽取32个关键帧，覆盖视频主要场景。检测到大量投资理财相关图表和文字', confidence: 99, status: 'success' },
      { step: 2, name: 'OCR文字提取', description: '对关键帧进行文字识别', result: '提取到文字："月收益30%""稳赚不赔""限量份额"等，命中虚假投资关键词', confidence: 85, status: 'success' },
      { step: 3, name: 'AI生成检测', description: '检测视频是否存在AI深度伪造痕迹', result: '发现多处AI生成痕迹：人物面部存在不自然的光影过渡，嘴部运动与语音不完全同步', confidence: 72, status: 'warning' },
      { step: 4, name: '综合风险判定', description: '融合视频分析结果，进行最终判定', result: '综合风险评分 72/100，判定为中风险。诈骗类型：虚假投资。存在AI生成痕迹但未达到高风险阈值。', confidence: 78, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-003', detectionId: 'DET-20240809-005', action: 'dismissed', operator: '系统管理员', note: '经核实为正常理财广告（夸张宣传但无诈骗实质），已加入白名单。', createdAt: '2024-08-09 15:10' }
    ]
  },
  'DET-20240808-009': {
    modelName: 'OCR-Security-Pro',
    fraudTypeConfidence: 35,
    aiAnalysisSteps: [
      { step: 1, name: '内容提取', description: '对二维码图片进行解析和内容提取', result: '二维码解析为商业推广页面链接，页面内容为正规商家活动', confidence: 99, status: 'success' },
      { step: 2, name: '域名安全检查', description: '检测目标域名的注册信息和安全评分', result: '域名注册2年，属于正规企业，无恶意标记记录', confidence: 95, status: 'success' },
      { step: 3, name: '综合风险判定', description: '综合各维度分析给出最终判定', result: '综合风险评分 22/100，判定为低风险。正常商业推广，已放行。', confidence: 96, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-004', detectionId: 'DET-20240808-009', action: 'reviewed', operator: '系统管理员', note: '正常推广，已放行。该二维码所属商家已加入白名单。', createdAt: '2024-08-08 16:00' }
    ]
  },
  'DET-20240808-010': {
    modelName: 'VoiceShield-ASR',
    fraudTypeConfidence: 93,
    aiAnalysisSteps: [
      { step: 1, name: '语音转写', description: '使用ASR引擎将音频转为文字', result: '转写完成，识别为普通话。内容：冒充淘宝客服，声称"误开会员"需取消...', confidence: 97, status: 'success' },
      { step: 2, name: '声纹分析', description: '分析说话人声纹特征', result: '来电号码为虚拟运营商号码，声纹与已知诈骗分子声纹库匹配度 0.67', confidence: 67, status: 'warning' },
      { step: 3, name: '语义分析', description: '分析对话内容的诈骗特征', result: '包含"误开会员""自动扣费""屏幕共享"等冒充客服诈骗典型话术', confidence: 93, status: 'success' },
      { step: 4, name: '综合风险判定', description: '结合转写+声纹+语义进行综合判定', result: '综合风险评分 90/100，判定为高风险。诈骗类型：冒充客服（淘宝退款变种）。', confidence: 93, status: 'success' }
    ],
    adminProcessRecords: []
  },
  'DET-20240807-013': {
    modelName: 'VideoGuard-Deepfake',
    fraudTypeConfidence: 74,
    aiAnalysisSteps: [
      { step: 1, name: '视频内容分析', description: '对直播录屏进行内容分析', result: '检测到多人"晒收益"画面，主播反复提及"跟投""稳赚"等关键词', confidence: 90, status: 'success' },
      { step: 2, name: '模式识别', description: '比对庞氏骗局典型行为模式', result: '匹配到庞氏骗局特征：老用户晒收益吸引新用户→诱导跟投→资金池模式', confidence: 74, status: 'warning' },
      { step: 3, name: '综合风险判定', description: '综合判断给出最终风险等级', result: '综合风险评分 68/100，判定为中风险。疑似庞氏骗局包装，建议监测。', confidence: 74, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-005', detectionId: 'DET-20240807-013', action: 'reviewed', operator: '系统管理员', note: '已标记，加入监测列表。通知用户关注。后续将对该直播间持续监控。', createdAt: '2024-08-07 15:30' },
      { id: 'APR-006', detectionId: 'DET-20240807-013', action: 'noted', operator: '反诈专员', note: '该直播间IP地址已记录，关联的APP正在做进一步分析。', createdAt: '2024-08-08 10:00' }
    ]
  },
  'DET-20240806-015': {
    modelName: 'VisionFraud-XL',
    fraudTypeConfidence: 92,
    aiAnalysisSteps: [
      { step: 1, name: '界面识别', description: '对APP截图进行UI元素分析', result: '识别为仿冒正规贷款APP界面，UI相似度87%，但存在多处差异', confidence: 87, status: 'success' },
      { step: 2, name: '文字提取与分析', description: '提取截图中的文字并进行语义分析', result: '提取到："保证金""解冻费""银行卡信息"。属于典型贷款诈骗前置收费话术', confidence: 94, status: 'success' },
      { step: 3, name: '综合风险判定', description: '综合界面+文字+域名信息进行判定', result: '综合风险评分 87/100，判定为高风险。诈骗类型：虚假贷款。', confidence: 92, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-007', detectionId: 'DET-20240806-015', action: 'dismissed', operator: '系统管理员', note: '用户已自行识破，提交后未进行任何操作。该APP已加入黑名单库。', createdAt: '2024-08-07 09:00' }
    ]
  },
  'DET-20240806-017': {
    modelName: 'VoiceShield-ASR',
    fraudTypeConfidence: 20,
    aiAnalysisSteps: [
      { step: 1, name: '语音转写', description: '将通话录音转为文字', result: '转写为正常家庭通话内容，涉及日常家务和周末计划讨论', confidence: 98, status: 'success' },
      { step: 2, name: '关键词扫描', description: '扫描诈骗相关关键词', result: '未命中任何诈骗关键词。来电号码为已存联系人。', confidence: 99, status: 'success' },
      { step: 3, name: '综合风险判定', description: '综合判定风险等级', result: '综合风险评分 28/100，判定为低风险。误触发检测，正常通话。已优化规则。', confidence: 97, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-008', detectionId: 'DET-20240806-017', action: 'reviewed', operator: '系统管理员', note: '误触发检测，正常通话。已优化触发规则，降低了该号码组合的敏感度。', createdAt: '2024-08-06 17:30' }
    ]
  },
  'DET-20240804-022': {
    modelName: 'VoiceShield-ASR',
    fraudTypeConfidence: 15,
    aiAnalysisSteps: [
      { step: 1, name: '语音转写与识别', description: '对通话内容进行转写和说话人识别', result: '转写为亲友日常交流内容，说话人声纹与已存联系人匹配', confidence: 99, status: 'success' },
      { step: 2, name: '综合风险判定', description: '综合判断风险等级', result: '综合风险评分 18/100，判定为低风险。正常亲友通话，安全。', confidence: 98, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-009', detectionId: 'DET-20240804-022', action: 'reviewed', operator: '系统管理员', note: '正常通话。提醒：即使亲友来电，涉及转账也需多方核实。', createdAt: '2024-08-04 15:00' }
    ]
  },
  'DET-20240803-025': {
    modelName: 'VisionFraud-XL',
    fraudTypeConfidence: 97,
    aiAnalysisSteps: [
      { step: 1, name: '页面结构分析', description: '对截图进行DOM结构推断和UI元素识别', result: '页面结构99%仿冒某银行网银登录页，包括LOGO、表单布局、颜色方案', confidence: 99, status: 'success' },
      { step: 2, name: '域名比对', description: '提取页面URL并与官方域名比对', result: '域名 icbc-verify.com 与工商银行官方域名 icbc.com.cn 不符。该域名注册仅7天。', confidence: 98, status: 'warning' },
      { step: 3, name: 'SSL证书检查', description: '检测网站的安全证书信息', result: '使用免费的Let\'s Encrypt证书，而非银行常用的EV SSL证书。证书颁发给可疑实体。', confidence: 85, status: 'warning' },
      { step: 4, name: '威胁情报查询', description: '在威胁情报平台查询域名/IP信誉', result: '该IP地址已被多家安全厂商标记为钓鱼网站，位于境外数据中心。', confidence: 96, status: 'success' },
      { step: 5, name: '综合风险判定', description: '融合所有维度分析结果', result: '综合风险评分 95/100，判定为高风险。已确认为钓鱼网站。建议立即上报并加入黑名单。', confidence: 97, status: 'success' }
    ],
    adminProcessRecords: [
      { id: 'APR-010', detectionId: 'DET-20240803-025', action: 'reviewed', operator: '系统管理员', note: '高危钓鱼网站，已上报国家反诈中心并加入全局黑名单。通知相关银行安全团队。', createdAt: '2024-08-03 18:45' },
      { id: 'APR-011', detectionId: 'DET-20240803-025', action: 'escalated', operator: '反诈专员', note: '升级为紧急事件。该钓鱼网站24小时内已有超过500次访问，已协调域名注册商进行关停。', createdAt: '2024-08-03 20:00' },
      { id: 'APR-012', detectionId: 'DET-20240803-025', action: 'noted', operator: '系统管理员', note: '域名已被注册商关停。相关IP已加入防火墙黑名单。事件处理完成。', createdAt: '2024-08-04 09:00' }
    ]
  },
  /* 以下为简化版增强数据（无adminProcessRecords的pending记录） */
  'DET-20240809-003': {
    modelName: 'VoiceShield-ASR', fraudTypeConfidence: 72,
    aiAnalysisSteps: [
      { step: 1, name: '语音转写', description: 'ASR引擎转写音频内容', result: '转写完成。内容包含"妈，我出事了，快转钱"等紧急求助话术', confidence: 96, status: 'success' },
      { step: 2, name: '声纹比对', description: '与用户子女声纹样本进行比对', result: '声纹匹配度仅32%，远低于正常阈值(>85%)。疑似陌生人冒充。', confidence: 88, status: 'warning' },
      { step: 3, name: '综合风险判定', description: '综合转写+声纹进行判定', result: '综合风险评分 65/100，判定为中风险。疑似冒充熟人诈骗。', confidence: 72, status: 'success' }
    ], adminProcessRecords: []
  },
  'DET-20240809-006': {
    modelName: 'OCR-Security-Pro', fraudTypeConfidence: 96,
    aiAnalysisSteps: [
      { step: 1, name: '文字识别', description: 'OCR提取短信截图中的文字', result: '提取文字："恭喜中奖""手续费""领奖"等关键词', confidence: 98, status: 'success' },
      { step: 2, name: '模式匹配', description: '与中奖诈骗模式库比对', result: '完全匹配"虚假中奖"诈骗模式。"先缴费再领奖"是典型特征', confidence: 96, status: 'success' },
      { step: 3, name: '综合风险判定', description: '最终判定', result: '综合风险评分 94/100，判定为高风险。确认中奖类诈骗。', confidence: 96, status: 'success' }
    ], adminProcessRecords: []
  },
  'DET-20240808-007': {
    modelName: 'TextGuard-7B', fraudTypeConfidence: 97,
    aiAnalysisSteps: [
      { step: 1, name: '文本分析', description: '对短信文本进行语义分析', result: '识别到"派出所民警""涉嫌洗钱""安全账户"等公检法诈骗核心关键词', confidence: 97, status: 'success' },
      { step: 2, name: '综合风险判定', description: '最终风险判定', result: '综合风险评分 96/100，判定为高风险。确认冒充公检法诈骗。', confidence: 97, status: 'success' }
    ], adminProcessRecords: []
  },
  'DET-20240808-011': {
    modelName: 'TextGuard-7B', fraudTypeConfidence: 93,
    aiAnalysisSteps: [
      { step: 1, name: '文本分析', description: '识别"儿子朋友""出车祸""手术费"等关键词', result: '匹配到冒充熟人诈骗模式，"紧急事件+转账要求"组合', confidence: 93, status: 'success' },
      { step: 2, name: '综合风险判定', description: '最终判定', result: '综合风险评分 91/100，判定为高风险。确认冒充熟人诈骗。', confidence: 93, status: 'success' }
    ], adminProcessRecords: []
  }
}

/* ===================================================================
   风险中心 — 风险案例库 Mock 数据
   =================================================================== */

const riskCasePool: RiskCaseEntry[] = [
  {
    id: 'RC-001', title: 'AI换脸冒充领导：某公司财务被骗286万元',
    fraudType: 'AI换脸诈骗', riskLevel: 'high',
    summary: '诈骗分子利用Deepfake技术合成公司总经理视频通话，指令财务人员转账286万元。',
    process: '2024年6月，某科技公司财务总监张女士收到"总经理"的微信视频通话。视频中"总经理"面容、声音与本人完全一致，指令张女士向指定账户转账286万元"项目保证金"。\n\n张女士考虑到视频通话中确认了对方身份，未加怀疑便完成转账。次日向总经理当面汇报时发现被骗，立即报警。\n\n警方调查发现，诈骗分子从公司官网获取了总经理的照片和公开演讲视频，利用AI深度合成技术制作了换脸视频。',
    tactics: '1. **信息收集**：从企业官网、社交平台搜集高管照片和视频素材\n2. **深度伪造**：使用Deepfake技术合成高仿真视频\n3. **社交工程**：通过企业通讯录获取财务人员联系方式\n4. **紧急施压**：以"商业机密""紧急付款"为由催促转账\n5. **时间差**：选择临近下班时间作案，减少核实机会',
    riskPoints: '1. 视频通话可以被AI伪造，不能作为唯一的身份验证方式\n2. 通讯录、组织架构等企业信息公开可被利用\n3. 大额转账缺少多人复核机制\n4. "紧急""保密"等话术是诈骗分子的常用手段',
    suggestions: '1. 企业内部建立大额转账双重验证机制（视频+电话+当面）\n2. 收到转账指令时通过公司内部通讯系统或当面二次确认\n3. 与高管约定转账暗号或安全词\n4. 定期对财务人员进行反诈培训',
    relatedDetections: 48, viewCount: 35620, createdAt: '2024-08-08 14:00'
  },
  {
    id: 'RC-002', title: '冒充京东客服取消会员：退休教师被骗52万元',
    fraudType: '冒充客服', riskLevel: 'high',
    summary: '诈骗分子准确说出受害人购物信息，以"误开会员"为由诱导开启屏幕共享，盗刷52万元。',
    process: '2024年7月，退休教师王先生接到自称"京东客服"的电话，称其账户被误开为"铂金会员"，每月需扣费500元。对方准确说出了王先生的姓名、地址和近期购物记录，取得了信任。\n\n"客服"引导王先生下载了"云会议"APP并开启了屏幕共享。在屏幕共享过程中，王先生按照指引操作了手机银行，输入了密码和验证码。\n\n事后发现，银行卡内52万元被悉数转走。',
    tactics: '1. **信息刺探**：通过快递单号、网购数据泄露获取用户真实购物信息\n2. **身份伪造**：冒充知名电商平台客服，利用真实购物信息建立信任\n3. **恐慌制造**：声称"误开会员将自动扣费"，制造紧迫感\n4. **技术操控**：诱导下载远程控制/屏幕共享APP\n5. **资金盗取**：通过屏幕共享获取密码和验证码，盗刷银行卡',
    riskPoints: '1. 电商平台"误开会员"不会主动致电要求取消\n2. 任何要求下载APP、开启屏幕共享的"客服"都是诈骗\n3. 验证码是资金的最后一道防线，绝对不能透露\n4. 个人信息泄露使诈骗更具迷惑性',
    suggestions: '1. 接到"客服"电话先挂断，通过官方APP或官网联系核实\n2. 绝对不要与陌生人开启屏幕共享功能\n3. 银行验证码、支付密码绝对不能告知任何人\n4. 为老年人手机安装国家反诈中心APP并开启预警',
    relatedDetections: 127, viewCount: 28900, createdAt: '2024-08-05 09:00'
  },
  {
    id: 'RC-003', title: '刷单返利连环套：大学生陷入网贷深渊',
    fraudType: '刷单诈骗', riskLevel: 'high',
    summary: '大学生被"点赞赚钱"广告吸引，前几单正常返款后陷入连环骗局，累计被骗8万余元。',
    process: '大学生小李在QQ群看到"短视频点赞日赚300"的兼职广告。添加"客服"后，按照指引完成了几个点赞任务，获得了30元"佣金"。\n\n此后"客服"称要赚更多需下载专属APP做"垫付任务"。小李试探性投入200元，很快收回260元。接着投入1000元，收回了1300元。\n\n第三次小李投入5000元后，"系统提示"任务超时需要补做一笔3万元的"冲单任务"。小李掏空了积蓄还不够，"客服"又诱导其通过网贷平台借款。等小李反应过来时，已累计被骗8万余元。',
    tactics: '1. **小额诱惑**：前几单正常返款，建立信任\n2. **平台转移**：从正规平台引流至虚假APP\n3. **沉没成本**：利用"已投入的资金"逼迫追加\n4. **连环套路**：以"系统故障""任务超时""账户冻结"为由要求补单\n5. **债务陷阱**：诱导受害人通过网贷平台借款继续投入',
    riskPoints: '1. 所有要求"垫付资金"的兼职都是诈骗\n2. 正规兼职不会承诺"轻松日赚数百元"\n3. "系统故障""需要补单"是刷单诈骗的经典话术\n4. 引导学生网贷是诈骗的升级手段',
    suggestions: '1. 远离任何形式的网络刷单\n2. 通过学校就业中心或正规招聘平台寻找兼职\n3. 一旦发现被要求垫付资金，立即停止并报警\n4. 家长和学校应加强对学生的反诈教育',
    relatedDetections: 89, viewCount: 22300, createdAt: '2024-08-03 10:00'
  },
  {
    id: 'RC-004', title: '"杀猪盘"网络交友：离异女士被"男友"骗走120万',
    fraudType: '交友诈骗', riskLevel: 'high',
    summary: '婚恋平台认识的"金融分析师"通过情感操控诱导受害人投资虚假平台，骗走120万元。',
    process: '刘女士在某婚恋平台认识了自称"金融分析师"的林某。两人迅速确立恋爱关系，每天微信聊天数小时，但林某始终以"工作涉密"为由拒绝视频通话。\n\n交往两周后，林某"无意中"提到他发现了"投资平台漏洞"可以稳赚。在林的带领下，刘女士尝试投入5万元，几天后账户显示盈利了2万元并成功提现。\n\n此后刘女士陆续投入了120万元。当她想要全额提现时，平台以"涉嫌洗钱""需要缴税"等理由拒绝，林某也随之失联。',
    tactics: '1. **人设打造**：包装"高富帅""金融精英"等完美人设\n2. **情感操控**：快速建立亲密关系，早晚问候、嘘寒问暖\n3. **拒绝视频**：以各种理由回避真实身份验证\n4. **利益诱惑**：以"内部消息""平台漏洞"诱骗投资\n5. **小额验证**：前期允许提现，制造"投资可靠"假象',
    riskPoints: '1. 网络上认识不久就"谈情说爱"要高度警惕\n2. 拒绝视频通话是重要危险信号\n3. 陌生人推荐的"稳赚"投资100%是诈骗\n4. "平台漏洞""内部消息"都是诈骗话术',
    suggestions: '1. 网络交友要验证对方身份，坚持视频通话\n2. 认识不久就谈"投资""赚钱"的要立即拉黑\n3. 投资理财通过正规金融机构，不下载不明APP\n4. 发现被骗后保存聊天记录，立即报警',
    relatedDetections: 63, viewCount: 31200, createdAt: '2024-07-30 11:00'
  },
  {
    id: 'RC-005', title: '冒充公检法：八旬老人险些转出毕生积蓄',
    fraudType: '冒充公检法', riskLevel: 'high',
    summary: '诈骗分子通过微信发送伪造的"通缉令"，威胁老人将80万元转入"安全账户"，被银行柜员及时阻止。',
    process: '85岁的赵奶奶接到自称"市公安局"的电话，称其名下银行卡涉嫌洗钱，需要配合调查。对方通过微信发送了"通缉令"和"逮捕证"（均为伪造），并威胁"不得告诉家人，否则一同逮捕"。\n\n赵奶奶被吓住，按照"警官"指示前往银行准备将毕生积蓄80万元转入"安全账户"。银行柜员发现异常，询问转账用途时赵奶奶吞吞吐吐，柜员立即报警。\n\n派出所民警赶到后，耐心解释了公检法机关的办案流程，赵奶奶才意识到被骗。',
    tactics: '1. **身份冒充**：冒充公检法机关，利用权威性制造恐惧\n2. **信息伪造**：发送PS的"通缉令""逮捕证"增加可信度\n3. **信息隔离**：要求不得告知家人，切断受害人求助渠道\n4. **紧迫施压**：以"立即逮捕""冻结资产"制造恐慌',
    riskPoints: '1. 公检法机关不存在"安全账户"\n2. 公检法不会通过电话、微信发送法律文书\n3. 真正的警察不会要求你"保密""不要告诉家人"\n4. 老年人独自去银行大额转账应引起关注',
    suggestions: '1. 公检法机关不会电话办案，不会要求转账\n2. 凡提到"安全账户"的都是诈骗\n3. 接到类似电话立即挂断并拨打110核实\n4. 银行对老年人异常大额转账应启动劝阻机制',
    relatedDetections: 156, viewCount: 19800, createdAt: '2024-07-25 08:00'
  },
  {
    id: 'RC-006', title: '虚假投资平台：退休干部被骗养老钱180万元',
    fraudType: '虚假投资', riskLevel: 'high',
    summary: '以"国家扶持新能源项目"为名，通过虚假社群和伪造收益截图诱导退休干部投入180万元。',
    process: '退休干部陈先生在微信群看到"新能源投资项目"，宣传"国家扶持""稳赚不赔""年化收益18%"。陈先生被拉入"投资交流群"，群里每天有人晒收益截图。\n\n陈先生下载了推荐的"中能投资"APP，先投入10万元试水。APP显示每天收益稳定增长，一个月后账户显示本金加收益共12万。\n\n陈先生信心大增，先后投入了180万元。当他想要提现时，系统提示"需缴纳20%个人所得税"，随后APP无法登录，微信群也被解散。',
    tactics: '1. **权威包装**：打着"国家扶持""新能源"等政策旗号\n2. **虚假社群**：群内"投资者"均为托，晒出伪造的收益截图\n3. **虚假APP**：仿冒正规投资平台界面，后台可操控数据\n4. **高息诱惑**：承诺远高于市场的年化收益率',
    riskPoints: '1. 年化收益超过6%就要高度警惕\n2. "稳赚不赔""保本保息"是非法集资的典型话术\n3. 投资类APP应通过官方应用商店下载\n4. "国家扶持"被频繁用于虚假宣传',
    suggestions: '1. 投资理财请通过银行、证券公司等正规金融机构\n2. 不加入来源不明的"投资交流群"\n3. 大额投资前通过证监会官网核实平台资质\n4. 老年人投资前应与子女商议',
    relatedDetections: 72, viewCount: 24500, createdAt: '2024-07-20 15:00'
  },
  {
    id: 'RC-007', title: '养老公寓预售诈骗：200多位老人被骗购房款',
    fraudType: '养老诈骗', riskLevel: 'high',
    summary: '以"养老公寓"为名举办推介会，通过情感攻势和高额返利诱骗200余位老人缴纳预付款后卷款跑路。',
    process: '某"养老服务公司"在多地举办"养老公寓推介会"，宣称在风景区建设高端养老社区，预售"会员资格"可享受"交10万抵20万""终身居住权""每年10%返利"等优惠。\n\n推介会上，业务员一对一"亲情服务"，开车接送、送米送油，甚至认老人做"干爹干娘"。\n\n200余位老人缴纳了3万至50万不等的预付款，涉案金额超过3000万元。然而该项目从未开工建设，公司负责人卷款跑路。',
    tactics: '1. **高大上包装**：豪华推介会、精美宣传册、名人站台\n2. **情感攻势**：一对一服务、送礼品、认亲等建立感情\n3. **利益诱惑**：高额返利、超值优惠、稀缺名额制造抢购氛围\n4. **虚假工程**：展示假的施工照片和批文\n5. **专攻老人**：瞄准有积蓄、渴望关怀的老年人群体',
    riskPoints: '1. 养老项目预售需要核实政府部门审批文件\n2. "返利+养老服务"模式往往是庞氏骗局\n3. 销售人员过分热情、频繁送礼是危险信号\n4. 风景区养老公寓"交10万抵20万"过于美好',
    suggestions: '1. 大额养老消费前务必与子女充分商议\n2. 核实项目是否取得民政部门养老机构设立许可\n3. 警惕"高返利""终身制"等夸大宣传\n4. 养老消费选择已运营的成熟项目',
    relatedDetections: 38, viewCount: 18500, createdAt: '2024-07-12 09:00'
  },
  {
    id: 'RC-008', title: '保健品诈骗全链条：从免费讲座到高价推销',
    fraudType: '养老诈骗', riskLevel: 'medium',
    summary: '以"免费健康讲座"为名吸引老人参加，假专家夸大体检结果后推销高价"特效保健品"。',
    process: '某"健康管理公司"在社区发放传单，邀请老年人参加"免费健康讲座"。讲座现场，"专家"为老人免费体检，结果无一例外显示"严重健康隐患"。\n\n"专家"随即推荐"特效保健品"，声称可治糖尿病、高血压、关节炎等慢性病。部分产品标价数千至上万元。事后经药监部门检测，这些"保健品"实为普通食品，每瓶成本不足30元。',
    tactics: '1. **免费引流**：免费讲座、免费体检、送鸡蛋/大米吸引老人\n2. **权威伪装**：假专家、假教授、白大褂营造专业感\n3. **恐吓营销**：夸大体检结果，制造健康恐慌\n4. **伪科学包装**：用"纳米技术""细胞修复"等虚假概念\n5. **情感绑架**：业务员陪聊陪玩，建立亲密关系',
    riskPoints: '1. 保健品不能替代药品治疗疾病\n2. 免费讲座后必有高价推销\n3. "包治百病"的产品100%是骗局\n4. 白大褂不等于医生，要核实其资质',
    suggestions: '1. 保健品不能治病，有病请去正规医院\n2. 不参加非正规机构组织的"免费体检""健康讲座"\n3. 购买保健品前咨询子女或社区医生\n4. 发现虚假宣传拨打12315举报',
    relatedDetections: 95, viewCount: 16800, createdAt: '2024-06-28 08:00'
  },
  {
    id: 'RC-009', title: '虚假贷款APP：个体户"贷款"不成反被骗8万元',
    fraudType: '虚假贷款', riskLevel: 'high',
    summary: '个体经营者收到"秒批贷款"短信，下载虚假APP后以各种名目被收取"保证金""解冻费"共8万元。',
    process: '个体经营户马先生资金周转困难，收到一条"大额贷款"短信："最高50万，秒批秒到账"。马先生点击链接下载了"XX金融"APP，填写了个人信息和银行卡号。\n\n"客服"联系马先生称贷款已审批通过，但需要先缴纳"保证金""解冻费""保险费"等。马先生急于用钱，先后转账8万余元。然而贷款始终未到账，"客服"又称"银行流水不足"需要再转5万。马先生这才发现被骗。',
    tactics: '1. **虚假广告**：以"秒批""秒到账""无视征信"为诱饵\n2. **仿冒APP**：仿冒正规贷款平台界面\n3. **前置收费**：以"保证金""解冻费""保险费"等名目收费\n4. **永无止境**：贷款永远"差一步"，不断要求追加费用',
    riskPoints: '1. 正规贷款机构不会在放款前收取任何费用\n2. "无视征信""秒批"是不法分子的常用诱饵\n3. 贷款APP应通过银行官方渠道下载\n4. 银行卡号、身份证照片等信息的泄露风险巨大',
    suggestions: '1. 贷款请通过银行或持牌金融机构办理\n2. 凡是放款前要求缴费的都是诈骗\n3. 不点击短信中的贷款链接\n4. 发现被骗后立即挂失银行卡并报警',
    relatedDetections: 114, viewCount: 15300, createdAt: '2024-07-18 10:00'
  },
  {
    id: 'RC-010', title: '机票退改签诈骗：出差白领被骗2万元',
    fraudType: '冒充客服', riskLevel: 'medium',
    summary: '诈骗分子通过泄露的航班信息发送"航班取消"短信，诱导受害人拨打虚假客服电话进行"理赔"操作。',
    process: '白领赵先生出差前一天收到短信："【XX航空】尊敬的赵XX旅客，您预订的8月5日CA1234航班已取消，请致电400-xxx-xxxx办理退改签，每位补偿300元。"\n\n短信准确说出了赵先生姓名和航班号。赵先生拨打短信中的电话后，"客服"引导他打开"支付宝理赔通道"，实际上是诱导他转账19980元到指定账户。',
    tactics: '1. **信息精准**：通过航班信息泄露获取旅客真实订票信息\n2. **仿冒短信号码**：使用改号软件伪装为航空公司客服号\n3. **小额补偿诱饵**：以"延误补偿金"吸引受害人主动联系\n4. **技术话术**：利用受害人不熟悉APP操作进行诱导转账',
    riskPoints: '1. 航班变动应通过官方APP或官网核实\n2. 航空公司不会通过短信链接/电话引导理赔操作\n3. 机票信息泄露是此类诈骗的源头\n4. "补偿金""理赔通道"是航空诈骗常见话术',
    suggestions: '1. 收到航班变动通知先通过航司官方APP确认\n2. 不拨打短信中的"客服电话"\n3. 退改签在购票平台APP内完成\n4. 任何要求"先转账再退款"的均为诈骗',
    relatedDetections: 56, viewCount: 10800, createdAt: '2024-06-20 16:00'
  },
  {
    id: 'RC-011', title: 'NFT数字藏品诈骗：年轻人跟风投资血本无归',
    fraudType: '虚假投资', riskLevel: 'medium',
    summary: '利用NFT/元宇宙等新概念吸引年轻人投资虚假"数字藏品"平台，平台方拉高出货后跑路。',
    process: '25岁的小林在社交平台看到"数字藏品"投资，宣传"限量发行""买到就是赚到""转手赚10倍"。小林加入了"数字藏品交流群"，群内每天有人分享"低价抢到、高价卖出"的截图。\n\n小林在群友推荐下在某平台购买了多个"限量NFT"，共投入5万余元。但当他想要卖出时发现根本无人接盘，平台随后也停止运营。事后调查发现，平台上的"数字藏品"实际为随意生成的图片。',
    tactics: '1. **概念炒作**：利用NFT/元宇宙等新概念吸引年轻人\n2. **稀缺性造假**：虚假"限量""绝版"制造抢购氛围\n3. **社媒造势**：在社交平台发布软文和假成交记录\n4. **拉高出货**：项目方拉高价格后抛售跑路',
    riskPoints: '1. 新兴投资领域鱼龙混杂，需格外谨慎\n2. "群友都在赚钱"的群聊往往是托窝\n3. 无实际应用价值的数字藏品风险极高\n4. 非正规交易平台的藏品可能一文不值',
    suggestions: '1. 投资虚拟资产前充分了解项目背景和团队\n2. 不在非正规平台交易虚拟资产\n3. 切勿借贷投资高风险资产\n4. 警惕社交平台上夸大宣传的"投资机会"',
    relatedDetections: 42, viewCount: 13600, createdAt: '2024-06-15 10:00'
  },
  {
    id: 'RC-012', title: 'ETC失效短信诈骗：车主点击链接被盗刷',
    fraudType: '冒充客服', riskLevel: 'low',
    summary: '冒充ETC/交管部门发送"ETC已失效"的钓鱼短信，诱导车主在仿冒网站输入银行卡信息。',
    process: '车主周先生收到短信："【ETC通知】您的ETC已失效，请24小时内登录xxx.com补录信息，以免影响通行。"周先生点击链接后进入一个与ETC官网极为相似的页面，输入了车牌号、身份证号、银行卡号和手机验证码。\n\n几分钟后，银行卡被盗刷了5000元。实际上，ETC设备并未失效，短信和网页均为诈骗分子伪造。',
    tactics: '1. **仿冒身份**：冒充ETC/交管/银行等官方机构\n2. **钓鱼网站**：制作高仿官方页面收集个人信息\n3. **紧迫话术**：以"失效""停用""影响出行"制造紧迫感\n4. **短信群发**：批量发送钓鱼短信，广撒网\n5. **即时盗刷**：实时获取验证码后进行盗刷',
    riskPoints: '1. ETC官方不会通过短信链接要求补录信息\n2. 高仿页面与官方网站外观难以区分\n3. 短信中的链接切勿直接点击\n4. 输入银行卡信息前务必核实网站真实性',
    suggestions: '1. ETC业务通过"ETC助手"官方小程序或银行APP办理\n2. 不点击短信中的链接，通过官方APP查看通知\n3. 任何要求输入银行卡信息和验证码的页面要警惕\n4. 开启银行短信提醒，发现异常交易立即挂失',
    relatedDetections: 210, viewCount: 20100, createdAt: '2024-06-05 09:00'
  }
]

export function queryRiskCases(params: {
  page?: number; pageSize?: number; fraudType?: string; riskLevel?: string; keyword?: string
}): { list: RiskCaseEntry[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, fraudType, riskLevel, keyword } = params
  let filtered = [...riskCasePool]
  if (fraudType && fraudType !== 'all') filtered = filtered.filter((c) => c.fraudType === fraudType)
  if (riskLevel && riskLevel !== 'all') filtered = filtered.filter((c) => c.riskLevel === riskLevel)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((c) => c.title.toLowerCase().includes(kw) || c.fraudType.toLowerCase().includes(kw) || c.process.toLowerCase().includes(kw))
  }
  filtered.sort((a, b) => b.createdAt.localeCompare(a.createdAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getRiskCaseStats() {
  return {
    total: riskCasePool.length,
    highRisk: riskCasePool.filter((c) => c.riskLevel === 'high').length,
    fraudTypes: new Set(riskCasePool.map((c) => c.fraudType)).size,
    totalRelated: riskCasePool.reduce((s, c) => s + c.relatedDetections, 0)
  }
}

export function getRiskCaseById(id: string): RiskCaseEntry | undefined {
  return riskCasePool.find((c) => c.id === id)
}

export const RISK_CASE_FRAUD_TYPES = [...new Set(riskCasePool.map((c) => c.fraudType))]

/* ===================================================================
   风险中心 — 风险规则配置 Mock 数据（诈骗分类 / 关键词规则 / 风险等级配置）
   =================================================================== */

const riskRulePool: RiskRuleConfig[] = [
  /* ---- 诈骗分类 ---- */
  { id: 'RRC-001', category: 'fraud_classification', name: '冒充客服类', description: '冒充电商、快递、航空、通讯等客服人员，以退款、理赔、取消会员等为由实施诈骗', fraudType: '冒充客服', keywords: ['退款', '理赔', '误开会员', '验证码', '屏幕共享'], riskLevel: 'high', weight: 95, enabled: true, updatedAt: '2024-08-09 10:00', createdAt: '2024-06-01 09:00' },
  { id: 'RRC-002', category: 'fraud_classification', name: '刷单返利类', description: '以"兼职刷单""点赞赚钱"为名，先返小额佣金建立信任，后诱导大额投入', fraudType: '刷单诈骗', keywords: ['日赚', '垫付', '刷单', '宝妈', '学生兼职', '冲单'], riskLevel: 'high', weight: 90, enabled: true, updatedAt: '2024-08-08 14:00', createdAt: '2024-06-01 09:00' },
  { id: 'RRC-003', category: 'fraud_classification', name: '虚假投资理财类', description: '以"高收益""内部消息""平台漏洞"为诱饵，诱导下载虚假投资APP', fraudType: '虚假投资', keywords: ['月收益', '稳赚不赔', '内部消息', '跟投', '晒收益'], riskLevel: 'high', weight: 90, enabled: true, updatedAt: '2024-08-05 11:00', createdAt: '2024-06-01 09:00' },
  { id: 'RRC-004', category: 'fraud_classification', name: '冒充公检法类', description: '冒充公安、检察院、法院等机关，以"涉嫌犯罪"为由威胁受害人转账至"安全账户"', fraudType: '冒充公检法', keywords: ['涉嫌洗钱', '通缉令', '安全账户', '保密', '不得告诉'], riskLevel: 'high', weight: 98, enabled: true, updatedAt: '2024-08-09 09:00', createdAt: '2024-06-01 09:00' },
  { id: 'RRC-005', category: 'fraud_classification', name: '交友诱导投资类（杀猪盘）', description: '通过网络交友建立感情后，诱导受害人参与虚假投资或赌博平台', fraudType: '交友诈骗', keywords: ['恋爱', '内部漏洞', '一起赚钱', '投资平台', '视频拒绝'], riskLevel: 'high', weight: 88, enabled: true, updatedAt: '2024-08-03 16:00', createdAt: '2024-06-01 09:00' },
  { id: 'RRC-006', category: 'fraud_classification', name: 'AI换脸/深度伪造类', description: '利用AI技术伪造视频、语音或图片，冒充他人身份实施诈骗', fraudType: 'AI换脸诈骗', keywords: ['换脸', 'Deepfake', '语音合成', 'AI视频', '深度伪造'], riskLevel: 'high', weight: 92, enabled: true, updatedAt: '2024-08-07 10:00', createdAt: '2024-07-01 09:00' },
  { id: 'RRC-007', category: 'fraud_classification', name: '虚假贷款类', description: '以"秒批""无视征信"为诱饵，放款前以各种名目要求缴费', fraudType: '虚假贷款', keywords: ['秒批', '无视征信', '保证金', '解冻费', '当天下卡'], riskLevel: 'high', weight: 85, enabled: true, updatedAt: '2024-08-01 14:00', createdAt: '2024-06-15 09:00' },
  { id: 'RRC-008', category: 'fraud_classification', name: '养老诈骗类', description: '以"养老服务""保健品""以房养老"等名义，针对老年人群体的诈骗行为', fraudType: '养老诈骗', keywords: ['保健品', '以房养老', '免费体检', '专家义诊', '养老公寓'], riskLevel: 'high', weight: 88, enabled: true, updatedAt: '2024-07-28 09:00', createdAt: '2024-06-10 09:00' },
  /* ---- 关键词规则 ---- */
  { id: 'RRC-009', category: 'keyword', name: '紧急威胁类关键词', description: '制造紧迫感和恐惧心理的关键词，通常用于公检法诈骗和冒充客服诈骗', fraudType: '通用', keywords: ['紧急', '立即', '否则', '停止使用', '冻结', '涉案', '被起诉', '最后通牒'], riskLevel: 'high', weight: 80, enabled: true, updatedAt: '2024-08-09 08:00', createdAt: '2024-06-01 10:00' },
  { id: 'RRC-010', category: 'keyword', name: '利益诱惑类关键词', description: '以利益为诱饵吸引受害人上钩的关键词，常见于刷单、投资诈骗', fraudType: '通用', keywords: ['高薪', '日入', '稳赚', '包赚', '零风险', '高回报', '躺赚', '暴利'], riskLevel: 'high', weight: 78, enabled: true, updatedAt: '2024-08-05 15:00', createdAt: '2024-06-01 10:00' },
  { id: 'RRC-011', category: 'keyword', name: '信息索取类关键词', description: '诱导受害人提供个人敏感信息的关键词', fraudType: '通用', keywords: ['验证码', '密码', '身份证号', '银行卡号', 'CVV', '有效期', '安全码'], riskLevel: 'high', weight: 90, enabled: true, updatedAt: '2024-08-08 11:00', createdAt: '2024-06-01 10:00' },
  { id: 'RRC-012', category: 'keyword', name: '转账汇款类关键词', description: '直接或间接要求转账汇款的关键词', fraudType: '通用', keywords: ['转账', '汇款', '安全账户', '保证金', '手续费', '押金', '解冻费', '认证费'], riskLevel: 'high', weight: 92, enabled: true, updatedAt: '2024-08-09 10:00', createdAt: '2024-06-01 10:00' },
  { id: 'RRC-013', category: 'keyword', name: '链接/下载诱导类关键词', description: '诱导点击链接或下载APP的关键词', fraudType: '通用', keywords: ['点击链接', '下载APP', '扫码', '屏幕共享', '远程协助', '投屏', '共享屏幕'], riskLevel: 'high', weight: 85, enabled: true, updatedAt: '2024-08-06 09:00', createdAt: '2024-07-01 10:00' },
  /* ---- 风险等级配置 ---- */
  { id: 'RRC-014', category: 'risk_level', name: '高风险判定标准', description: '综合风险评分≥80分，或命中高危诈骗类型核心关键词，需立即告警并建议拦截', fraudType: '通用', keywords: [], riskLevel: 'high', weight: 95, enabled: true, updatedAt: '2024-08-09 10:00', createdAt: '2024-06-01 11:00' },
  { id: 'RRC-015', category: 'risk_level', name: '中风险判定标准', description: '综合风险评分50-79分，存在可疑行为但证据不足，需关注并建议人工审核', fraudType: '通用', keywords: [], riskLevel: 'medium', weight: 70, enabled: true, updatedAt: '2024-08-01 14:00', createdAt: '2024-06-01 11:00' },
  { id: 'RRC-016', category: 'risk_level', name: '低风险判定标准', description: '综合风险评分20-49分，存在部分可疑特征但概率较低，建议用户自行判断', fraudType: '通用', keywords: [], riskLevel: 'low', weight: 40, enabled: true, updatedAt: '2024-07-15 09:00', createdAt: '2024-06-01 11:00' },
  { id: 'RRC-017', category: 'risk_level', name: '安全白名单规则', description: '已知安全的号码、域名、APP包名加入白名单，直接放行不做检测', fraudType: '通用', keywords: [], riskLevel: 'none', weight: 0, enabled: true, updatedAt: '2024-08-08 16:00', createdAt: '2024-06-01 11:00' }
]

export function queryRiskRules(params: {
  page?: number; pageSize?: number; category?: string; fraudType?: string; riskLevel?: string; status?: string; keyword?: string
}): { list: RiskRuleConfig[]; total: number; page: number; pageSize: number } {
  const { page = 1, pageSize = 10, category, fraudType, riskLevel, status, keyword } = params
  let filtered = [...riskRulePool]
  if (category && category !== 'all') filtered = filtered.filter((r) => r.category === category)
  if (fraudType && fraudType !== 'all') filtered = filtered.filter((r) => r.fraudType === fraudType)
  if (riskLevel && riskLevel !== 'all') filtered = filtered.filter((r) => r.riskLevel === riskLevel)
  if (status === 'enabled') filtered = filtered.filter((r) => r.enabled)
  else if (status === 'disabled') filtered = filtered.filter((r) => !r.enabled)
  if (keyword) {
    const kw = keyword.toLowerCase()
    filtered = filtered.filter((r) => r.name.toLowerCase().includes(kw) || r.description.toLowerCase().includes(kw) || r.keywords.some((k) => k.toLowerCase().includes(kw)))
  }
  filtered.sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
  const total = filtered.length
  return { list: filtered.slice((page - 1) * pageSize, page * pageSize), total, page, pageSize }
}

export function getRiskRuleStats() {
  return {
    total: riskRulePool.length,
    enabled: riskRulePool.filter((r) => r.enabled).length,
    classification: riskRulePool.filter((r) => r.category === 'fraud_classification').length,
    keyword: riskRulePool.filter((r) => r.category === 'keyword').length,
    levelConfig: riskRulePool.filter((r) => r.category === 'risk_level').length
  }
}

export const RISK_RULE_FRAUD_TYPES = [...new Set(riskRulePool.map((r) => r.fraudType))]

export { riskCasePool, riskRulePool, detectionEnhancements }
