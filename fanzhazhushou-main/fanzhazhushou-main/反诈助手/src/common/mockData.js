export const RECORD_STORAGE_KEY = 'ai_fraud_records'

export const learningActions = [
  { title: '知识课堂', desc: '常见骗术拆解', icon: '知', color: '#1677ff' },
  { title: '闯关答题', desc: '3 分钟测风险', icon: '答', color: '#7b61ff' },
  { title: '防骗测试', desc: '识别可疑话术', icon: '测', color: '#19b26b' },
  { title: '我的收藏', desc: '重点反复看', icon: '藏', color: '#f59e0b' }
]

export const lessons = [
  {
    id: 1,
    title: 'AI换脸诈骗如何识别？',
    desc: '学会核验视频通话和熟人求助，避免被深度伪造骗走钱款。',
    tag: 'AI骗局',
    learners: '1.2万人已学习',
    duration: '03:20'
  },
  {
    id: 2,
    title: '网购退款有哪些陷阱？',
    desc: '冒充客服、会议软件、屏幕共享，是退款诈骗的高频组合。',
    tag: '冒充客服',
    learners: '9650人已学习',
    duration: '02:45'
  },
  {
    id: 3,
    title: '验证码为什么不能给？',
    desc: '验证码等同账户钥匙，任何索要验证码的行为都要先暂停。',
    tag: '账户安全',
    learners: '1.8万人已学习',
    duration: '02:10'
  }
]

export const fraudCases = [
  {
    id: 1,
    title: '冒充客服退款诈骗',
    tag: '高风险',
    type: '冒充客服',
    people: '2.3万人已学习',
    process: '骗子冒充平台客服，称订单异常可退款，诱导用户下载会议软件并开启屏幕共享。',
    risks: ['要求脱离官方平台沟通', '索要验证码或银行卡信息', '诱导屏幕共享和转账'],
    advice: ['只通过官方 App 核实订单', '不要共享屏幕', '发现异常立即联系 96110']
  },
  {
    id: 2,
    title: '网络贷款诈骗',
    tag: '高风险',
    type: '虚假贷款',
    people: '1.3万人已学习',
    process: '对方以低息快速放款为诱饵，要求先缴纳保证金、刷流水或解冻费。',
    risks: ['放款前先收费', '要求转账到个人账户', '用账户冻结制造压力'],
    advice: ['正规贷款不会先收保证金', '核实金融机构资质', '不要下载陌生贷款 App']
  },
  {
    id: 3,
    title: '虚假投资理财诈骗',
    tag: '高风险',
    type: '投资理财',
    people: '2.1万人已学习',
    process: '骗子展示虚假收益截图，引导进入投资群，前期小额返利后诱导大额投入。',
    risks: ['承诺保本高收益', '群内多人烘托收益', '提现前要求继续充值'],
    advice: ['不要相信稳赚不赔', '核验平台资质', '大额转账前先问家人']
  },
  {
    id: 4,
    title: '刷单返利诈骗',
    tag: '中风险',
    type: '兼职刷单',
    people: '2.0万人已学习',
    process: '以轻松兼职为名，先返小利建立信任，再要求垫付大额任务资金。',
    risks: ['要求先垫付资金', '任务金额逐步变大', '提现设置复杂门槛'],
    advice: ['刷单本身违法违规', '不要垫付任务款', '保留聊天和转账证据']
  }
]

export const defaultRecords = [
  {
    id: 101,
    type: '图片',
    title: '冒充客服退款截图',
    time: '2026-08-07 10:15',
    risk: '高风险',
    fraudType: '冒充客服诈骗',
    theme: 'danger',
    result: {
      reasons: ['图片包含非官方二维码', '对方要求退款认证', '疑似索要验证码'],
      advices: ['不要扫码', '联系官方客服', '保留截图证据']
    }
  },
  {
    id: 102,
    type: '文本',
    title: '医保账户异常短信',
    time: '2026-08-06 19:40',
    risk: '中风险',
    fraudType: '钓鱼链接诈骗',
    theme: 'warning',
    result: {
      reasons: ['短信包含可疑链接', '使用账户异常措辞', '要求立即处理'],
      advices: ['不要点链接', '通过官方 App 查询', '删除短信']
    }
  },
  {
    id: 103,
    type: '音频',
    title: '陌生客服电话录音',
    time: '2026-08-05 09:25',
    risk: '安全',
    fraudType: '暂未发现明显诈骗',
    theme: 'safe',
    result: {
      reasons: ['未出现转账要求', '未索要敏感信息', '可通过官方渠道复核'],
      advices: ['仍需谨慎沟通', '不要透露验证码', '保存必要证据']
    }
  }
]

export const personalGuardianTips = [
  '近期冒充客服退款诈骗高发，遇到退款请只在官方 App 内处理。',
  '任何人索要验证码、银行卡号或要求屏幕共享，都要立即停止沟通。',
  '陌生链接不要点，转账前先问家人或拨打 96110 咨询。'
]

export const familyMembers = [
  {
    id: 1,
    name: '爸爸',
    avatar: '爸',
    status: '当前安全',
    statusLevel: 'safe',
    score: 94,
    records: [
      { time: '今天 09:20', type: '文本分析', risk: '高风险', advice: '不要点击短信链接，先电话核实。' },
      { time: '昨天 18:10', type: '图片分析', risk: '中风险', advice: '二维码来源不明，不要扫码付款。' }
    ]
  },
  {
    id: 2,
    name: '妈妈',
    avatar: '妈',
    status: '存在风险提醒',
    statusLevel: 'warning',
    score: 78,
    records: [
      { time: '今天 11:35', type: '音频分析', risk: '中风险', advice: '陌生客服来电需通过官方渠道复核。' },
      { time: '周二 14:22', type: '文本分析', risk: '安全', advice: '暂未发现明显诈骗，继续保持警惕。' }
    ]
  },
  {
    id: 3,
    name: '爷爷',
    avatar: '爷',
    status: '当前安全',
    statusLevel: 'safe',
    score: 91,
    records: [
      { time: '昨天 08:45', type: '视频分析', risk: '中风险', advice: '不要相信保本高收益宣传。' },
      { time: '周一 16:05', type: '文本分析', risk: '安全', advice: '建议继续和家人确认陌生消息。' }
    ]
  }
]

export const familyRiskAlert = {
  member: '爸爸',
  title: '爸爸收到疑似诈骗短信',
  level: '高',
  fraudType: '冒充客服诈骗',
  reasons: ['制造紧迫感', '引导转账', '索要验证码'],
  advice: '建议立即提醒爸爸停止操作，并通过官方客服核实。'
}

export const familyAssistantQuestions = ['老人被骗转账怎么办？', '这个消息是不是诈骗？']
