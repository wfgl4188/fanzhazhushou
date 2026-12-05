<template>
  <view class="home-page page safe-area-bottom" :class="[uiModeClass, { elder: isElder }]">
    <view class="home-header">
      <view class="brand-block">
        <image class="brand-logo" src="/static/images/logo-shield.svg" mode="aspectFit" />
        <view>
          <text class="home-subtitle">{{ homeSubtitle }}</text>
          <text class="home-title">{{ homeTitle }}</text>
        </view>
      </view>
      <image class="notice-button" src="/static/images/bell.svg" mode="aspectFit" />
    </view>

    <block v-if="isElder">
      <view class="elder-ai-card">
        <view class="elder-ai-top">
          <view class="elder-ai-copy">
            <text class="elder-ai-kicker">反诈 AI 在线</text>
            <text class="elder-ai-title">不知道怎么办？告诉我，我帮你判断。</text>
            <text class="elder-ai-desc">可疑短信、陌生电话、二维码、转账要求，都可以直接说给我听。</text>
          </view>
          <image class="elder-ai-robot" src="/static/images/robot-ai.svg" mode="aspectFit" />
        </view>

        <button class="elder-voice-button" @tap="askElderVoice">
          <image class="elder-voice-icon" src="/static/images/voice.svg" mode="aspectFit" />
          <view class="elder-voice-copy">
            <text class="elder-voice-title">按住说话</text>
            <text class="elder-voice-desc">告诉我发生了什么</text>
          </view>
        </button>
        <text class="elder-voice-help">不用打字，说完松手，我来帮你判断。</text>

        <view class="elder-stop-card">
          <view v-for="step in safetySteps" :key="step.title" class="elder-stop-step">
            <text class="elder-stop-num">{{ step.num }}</text>
            <view class="elder-stop-copy">
              <text class="elder-stop-title">{{ step.title }}</text>
              <text class="elder-stop-desc">{{ step.desc }}</text>
            </view>
          </view>
        </view>

        <view class="elder-question-row">
          <button v-for="question in elderQuestions" :key="question" class="elder-question-chip" @tap="askQuestion(question)">{{ question }}</button>
        </view>
      </view>

      <view class="section-block elder-section-block">
        <view class="section-head elder-section-head">
          <view>
            <text class="section-title elder-section-title">快速检测</text>
            <text class="section-subtitle elder-section-subtitle">不会判断时，先让 AI 帮你看</text>
          </view>
        </view>
        <view class="elder-detect-card">
          <view class="elder-detect-intro">
            <image class="elder-scan-icon" src="/static/images/scan.svg" mode="aspectFit" />
            <view class="elder-detect-copy">
              <text class="elder-detect-title">不确定是不是诈骗？先检测</text>
              <text class="elder-detect-desc">截图、短信、电话录音、视频都可以。</text>
            </view>
          </view>
          <view class="elder-detect-list">
            <button v-for="feature in elderDetectFeatures" :key="feature.type" class="elder-detect-item" :class="{ primary: feature.type === 'image' }" @tap="goAnalysis(feature.type)">
              <image class="elder-detect-icon" :src="feature.iconSrc" mode="aspectFit" />
              <view class="elder-detect-item-copy">
                <text class="elder-detect-item-title">{{ feature.elderTitle }}</text>
                <text class="elder-detect-item-desc">{{ feature.elderDesc }}</text>
              </view>
              <image v-if="feature.type === 'image'" class="elder-arrow-icon" src="/static/images/send.svg" mode="aspectFit" />
            </button>
          </view>
        </view>
      </view>

      <view class="section-block elder-section-block">
        <view class="section-head elder-section-head">
          <view>
            <text class="section-title elder-section-title">安全提醒</text>
            <text class="section-subtitle elder-section-subtitle">只提醒最重要的事</text>
          </view>
        </view>
        <view class="elder-notice-card" @tap="goRecord">
          <image class="elder-notice-icon" src="/static/images/alert.svg" mode="aspectFit" />
          <view class="elder-notice-copy">
            <text class="elder-notice-title">{{ elderNoticeTitle || '今天有 1 条可疑消息' }}</text>
            <text class="elder-notice-desc">{{ elderNoticeDesc || '像是假的退款客服。不要点链接，先问家人或官方客服。' }}</text>
          </view>
          <button class="elder-notice-button" @tap="goRecord">查看</button>
        </view>
      </view>

      <view class="section-block elder-section-block">
        <view class="section-head elder-section-head">
          <view>
            <text class="section-title elder-section-title">今天记住一句话</text>
            <text class="section-subtitle elder-section-subtitle">简单好记，关键时刻能用</text>
          </view>
          <text class="section-link elder-section-link" @tap="goLearn">去学习</text>
        </view>
        <view class="elder-knowledge-card" @tap="goLearn">
          <view class="elder-knowledge-copy">
            <text class="elder-knowledge-kicker">{{ knowledgeKicker || '今日提醒' }}</text>
            <text class="elder-knowledge-title">{{ knowledgeTitle || '验证码，谁要都不给。' }}</text>
            <text class="elder-knowledge-desc">{{ knowledgeDesc || '客服、警察、熟人都不会向你要验证码。' }}</text>
          </view>
          <image class="elder-knowledge-icon" src="/static/images/book.svg" mode="aspectFit" />
        </view>
      </view>
    </block>

    <block v-else>
      <HomeAIEntry :questions="homeQuestions" @chat="goChat" @ask="askQuestion" />

      <view class="role-promise-card">
        <view class="promise-head">
          <text class="promise-kicker">{{ promiseKicker }}</text>
          <text class="promise-title">先判断，再行动</text>
        </view>
        <view class="promise-grid">
          <view v-for="step in safetySteps" :key="step.title" class="promise-item">
            <text class="promise-num">{{ step.num }}</text>
            <view class="promise-copy">
              <text class="promise-item-title">{{ step.title }}</text>
              <text class="promise-item-desc">{{ step.desc }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="section-block">
        <view class="section-head">
          <view>
            <text class="section-title">快速检测</text>
            <text class="section-subtitle">把可疑内容交给 AI 扫一遍</text>
          </view>
        </view>
        <QuickDetectCard :features="features" @detect="goAnalysis" />
        <!-- 检测入口标注：AI 只做辅助预警 -->
        <AiDisclaimer class="index-disclaimer" variant="plain" mode="brief" />
      </view>

      <view class="section-block">
        <view class="section-head">
          <view>
            <text class="section-title">安全提醒</text>
            <text class="section-subtitle">只展示需要立即关注的信息</text>
          </view>
          <text class="section-link" @tap="goRecord">查看详情</text>
        </view>
        <HomeNoticeCard :notice-title="noticeTitle" :notice-desc="noticeDesc" @open="goRecord" />
      </view>

      <view class="section-block">
        <view class="section-head">
          <view>
            <text class="section-title">今日反诈知识</text>
            <text class="section-subtitle">每天记住一个防骗动作</text>
          </view>
          <text class="section-link" @tap="goLearn">去学习</text>
        </view>
        <HomeKnowledgeEntry :kicker="knowledgeKicker" :title="knowledgeTitle" :desc="knowledgeDesc" @open="goLearn" />
      </view>
    </block>

    <!-- 主动监控实时预警弹窗（演示端/测试端报警 → 后端 → 小程序） -->
    <view v-if="activeAlert" class="monitor-alert-mask" @tap="closeMonitorAlert">
      <view class="monitor-alert" :class="'monitor-alert-' + activeAlert.risk_level" @tap.stop>
        <view class="monitor-alert-head">
          <text class="monitor-alert-icon">{{ activeAlert.risk_level === 'high' ? '🚨' : '⚠️' }}</text>
          <view class="monitor-alert-head-copy">
            <text class="monitor-alert-title">{{ activeAlert.risk_level === 'high' ? '高风险实时预警' : '风险实时提醒' }}</text>
            <text class="monitor-alert-sub">主动监控 · {{ activeAlert.source === 'sms' ? '通话/短信' : '聊天内容' }} · {{ activeAlert.sender || '未知来源' }}</text>
          </view>
        </view>
        <view class="monitor-alert-body">
          <view class="monitor-alert-row">
            <text class="monitor-alert-k">诈骗类型</text>
            <text class="monitor-alert-v monitor-alert-type">{{ activeAlert.fraud_type || '可疑内容' }}</text>
          </view>
          <view class="monitor-alert-row">
            <text class="monitor-alert-k">风险评分</text>
            <text class="monitor-alert-v">{{ activeAlert.risk_score }} / 100</text>
          </view>
          <view class="monitor-alert-content">{{ activeAlert.content }}</view>
          <view v-if="alertRules.length" class="monitor-alert-rules">
            <text v-for="rule in alertRules" :key="rule" class="monitor-alert-rule">{{ rule }}</text>
          </view>
          <!-- 上下文研判：同一对话内跨话术/跨文本的联合判定结论 -->
          <view v-if="alertContextTags.length" class="monitor-alert-context">
            <text class="monitor-alert-ctx-title">🕸 上下文研判（结合同一对话历史）</text>
            <text v-for="tag in alertContextTags" :key="tag" class="monitor-alert-ctx-item">{{ tag }}</text>
          </view>
          <view v-if="activeAlert.suggestion" class="monitor-alert-sug">建议：{{ activeAlert.suggestion }}</view>
          <view class="monitor-alert-disclaimer">⚠ AI 辅助预警，仅作参考，不能完全替代人工判断；请以公安机关、银行等官方核实为准。</view>
        </view>
        <view class="monitor-alert-foot">
          <button class="monitor-alert-btn" @tap="closeMonitorAlert">我已知晓风险</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import HomeAIEntry from '../../components/HomeAIEntry.vue'
import HomeKnowledgeEntry from '../../components/HomeKnowledgeEntry.vue'
import HomeNoticeCard from '../../components/HomeNoticeCard.vue'
import QuickDetectCard from '../../components/QuickDetectCard.vue'
import AiDisclaimer from '../../components/AiDisclaimer.vue'
import { chatApi, contentApi, monitorApi, userApi } from '../../common/api.js'
import { getStoredRole } from '../../utils/auth.js'
import { splitAlertRules } from '../../common/disclaimer.js'

export default {
  name: 'IndexPage',
  components: {
    HomeAIEntry,
    HomeKnowledgeEntry,
    HomeNoticeCard,
    QuickDetectCard,
    AiDisclaimer
  },
  data() {
    return {
      features: [
        { type: 'image', iconSrc: '/static/images/image-detect.svg', title: '图片检测', desc: '截图、二维码、海报' },
        { type: 'text', iconSrc: '/static/images/text-detect.svg', title: '文本检测', desc: '短信、链接、聊天', shortDesc: '短信/链接' },
        { type: 'audio', iconSrc: '/static/images/audio-detect.svg', title: '音频检测', desc: '语音、电话录音', shortDesc: '电话录音' },
        { type: 'video', iconSrc: '/static/images/video-detect.svg', title: '视频检测', desc: '短视频、录屏', shortDesc: '视频/录屏' }
      ],
      quickQuestions: ['要不要转账？', '这个链接安全吗？', '电话可信吗？'],
      guardianQuestions: ['家人收到链接怎么办？', '如何提醒老人别转账？', '风险记录怎么看？'],
      elderQuestions: ['能不能转账？', '这个链接安全吗？', '这个电话可信吗？'],
      safetySteps: [
        { num: '停', title: '先停下', desc: '不点链接，不接着聊' },
        { num: '查', title: '让 AI 查', desc: '截图、短信、电话都能看' },
        { num: '问', title: '再确认', desc: '问家人或官方客服' }
      ],
      role: 'normal',
      // 动态首页数据（后端加载，失败时回退组件默认值）
      noticeTitle: '',
      noticeDesc: '',
      knowledgeKicker: '',
      knowledgeTitle: '',
      knowledgeDesc: '',
      elderNoticeTitle: '',
      elderNoticeDesc: '',
      // 主动监控实时预警
      alertCursor: 0,
      alertTimer: null,
      alertQueue: [],
      activeAlert: null
    }
  },
  computed: {
    isElder() {
      return this.role === 'elder'
    },
    isGuardian() {
      return this.role === 'guardian'
    },
    homeTitle() {
      if (this.isGuardian) return '家庭反诈守护台'
      return 'AI智能反诈助手'
    },
    homeSubtitle() {
      if (this.isElder) return '遇到可疑内容，先问我'
      if (this.isGuardian) return '家人有风险，第一时间知道'
      return '遇到可疑内容，先别急'
    },
    homeQuestions() {
      return this.isGuardian ? this.guardianQuestions : this.quickQuestions
    },
    promiseKicker() {
      return this.isGuardian ? '监护人工作流' : '统一安全心智'
    },
    elderDetectFeatures() {
      const copyMap = {
        image: { elderTitle: '图片检测', elderDesc: '截图、二维码、海报' },
        text: { elderTitle: '短信文字', elderDesc: '复制粘贴' },
        audio: { elderTitle: '电话录音', elderDesc: '听不清也能查' },
        video: { elderTitle: '可疑视频', elderDesc: '视频或录屏' }
      }
      return this.features.map((feature) => ({ ...feature, ...(copyMap[feature.type] || {}) }))
    },
    /** 预警弹窗：普通命中规则与「上下文研判」标签分开展示 */
    alertRules() {
      return splitAlertRules(this.activeAlert && this.activeAlert.hit_rules).rules
    },
    alertContextTags() {
      return splitAlertRules(this.activeAlert && this.activeAlert.hit_rules).contextTags
    }
  },
  onShow() {
    this.role = getStoredRole() || 'normal'
    this.loadHomeData()
    this.startAlertMonitor()
  },
  onHide() {
    this.stopAlertMonitor()
  },
  onUnload() {
    this.stopAlertMonitor()
  },
  methods: {

    /* ---------- 主动监控实时预警（演示端/测试端报警 → 后端 → 小程序轮询弹窗） ---------- */

    startAlertMonitor() {
      this.stopAlertMonitor()
      // 首次仅初始化游标，避免把历史预警全部弹出
      monitorApi.latestAlerts({ afterId: 0, minRisk: 'medium' })
        .then((data) => { this.alertCursor = data.max_id || 0 })
        .catch(() => {})
      this.alertTimer = setInterval(() => this.pollAlerts(), 5000)
    },

    stopAlertMonitor() {
      if (this.alertTimer) {
        clearInterval(this.alertTimer)
        this.alertTimer = null
      }
    },

    async pollAlerts() {
      try {
        const data = await monitorApi.latestAlerts({ afterId: this.alertCursor, minRisk: 'medium' })
        if (data.max_id > this.alertCursor) this.alertCursor = data.max_id
        if (data.items && data.items.length) {
          this.alertQueue.push(...data.items)
          this.showNextAlert()
        }
      } catch (_e) {
        // 后端未启动 / 网络异常时静默，下轮重试
      }
    },

    showNextAlert() {
      if (this.activeAlert || !this.alertQueue.length) return
      // 多条新预警时优先展示最高风险的一条
      this.alertQueue.sort((a, b) => (b.risk_level === 'high') - (a.risk_level === 'high') || b.id - a.id)
      this.activeAlert = this.alertQueue.shift()
      if (this.activeAlert.risk_level === 'high') {
        try { uni.vibrateLong({}) } catch (_e) { /* H5 等不支持时忽略 */ }
      }
    },

    closeMonitorAlert() {
      this.activeAlert = null
      this.showNextAlert()
    },

    /* ---------- 首页数据加载（所有 API 已在前序 Phase 接入） ---------- */

    async loadHomeData() {
      try {
        // 并行加载：用户统计 + 最新文章 + 快捷提问建议
        const [profileData, articlesData, suggestionsData] = await Promise.all([
          userApi.profile({ silent: true }).catch(() => null),
          contentApi.articles({ page: 1, pageSize: 1 }, { silent: true }).catch(() => null),
          chatApi.suggestions({ silent: true }).catch(() => null)
        ])

        // 1. 安全提醒卡片 — 来自用户检测统计
        if (profileData && profileData.stats) {
          const highCount = profileData.stats.highRiskCount || 0
          if (highCount > 0) {
            this.noticeTitle = `今日发现 ${highCount} 条高风险内容`
            this.noticeDesc = '最近检测到可疑内容，建议查看详情并采取防护措施。'
            this.elderNoticeTitle = `最近有 ${highCount} 条风险提醒`
            this.elderNoticeDesc = '像是可疑的退款或客服消息。不要点链接，先问家人或拨打 96110。'
          } else {
            this.noticeTitle = '今日暂无高风险内容'
            this.noticeDesc = '继续保持警惕，遇到可疑情况随时使用 AI 检测。'
            this.elderNoticeTitle = '今天没有发现可疑内容'
            this.elderNoticeDesc = '很好！继续保持警惕，不确定的事先问 AI 或家人。'
          }
        }

        // 2. 今日反诈知识 — 来自最新文章
        if (articlesData && articlesData.list && articlesData.list.length) {
          const article = articlesData.list[0]
          this.knowledgeKicker = article.category || '3分钟小知识'
          this.knowledgeTitle = article.title || ''
          this.knowledgeDesc = article.summary || ''
        }

        // 3. 快捷提问建议 — 来自聊天建议 API
        if (suggestionsData && suggestionsData.suggestions && suggestionsData.suggestions.length) {
          if (this.isGuardian) {
            this.guardianQuestions = suggestionsData.suggestions
          } else if (this.isElder) {
            this.elderQuestions = suggestionsData.suggestions
          } else {
            this.quickQuestions = suggestionsData.suggestions
          }
        }
      } catch (_e) {
        // 加载失败 → 所有组件使用默认值，页面正常展示
      }
    },

    /* ---------- 导航 ---------- */

    goAnalysis(type) {
      uni.navigateTo({ url: `/pages/analysis/analysis?type=${type}` })
    },
    goChat() {
      uni.navigateTo({ url: '/pages/chat/chat' })
    },
    goRecord() {
      uni.navigateTo({ url: '/pages/record/record' })
    },
    goLearn() {
      uni.switchTab({ url: '/pages/learn/learn' })
    },
    askQuestion(question) {
      uni.navigateTo({ url: `/pages/chat/chat?question=${encodeURIComponent(question)}` })
    },
    askElderVoice() {
      const question = '语音：我遇到可疑情况，想请你帮我判断。'
      uni.navigateTo({ url: `/pages/chat/chat?question=${encodeURIComponent(question)}` })
    },
    contactFamily() {
      uni.showToast({ title: '已提醒家人', icon: 'none' })
    }
  }
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: radial-gradient(circle at 12% -8%, rgba(40, 104, 216, 0.13), transparent 34%), radial-gradient(circle at 90% 8%, rgba(34, 165, 111, 0.1), transparent 30%), linear-gradient(180deg, #fbfcfe 0%, #f6f8fb 54%, #fbf8f2 100%);
}

.home-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28rpx;
  padding: 8rpx 4rpx 32rpx;
}

.brand-block {
  display: flex;
  align-items: center;
  gap: 24rpx;
  min-width: 0;
}

.brand-logo {
  width: 88rpx;
  height: 88rpx;
  flex: 0 0 88rpx;
  filter: drop-shadow(0 20rpx 30rpx rgba(34, 61, 91, 0.08));
}


.home-title,
.home-subtitle {
  display: block;
}

.home-subtitle {
  color: #6e7f91;
  font-size: 26rpx;
  line-height: 1.2;
  font-weight: 650;
}

.home-title {
  margin-top: 8rpx;
  color: #162436;
  font-size: 38rpx;
  line-height: 1.1;
  font-weight: 930;
  letter-spacing: -1rpx;
}

.notice-button {
  width: 88rpx;
  height: 88rpx;
  flex: 0 0 88rpx;
  filter: drop-shadow(0 20rpx 30rpx rgba(34, 61, 91, 0.08));
}


.section-block {
  margin-top: 34rpx;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28rpx;
  margin: 0 4rpx 22rpx;
}

.section-title,
.section-subtitle {
  display: block;
}

.section-title {
  color: #162436;
  font-size: 38rpx;
  line-height: 1.2;
  font-weight: 940;
  letter-spacing: -1rpx;
}

.section-subtitle {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.35;
  font-weight: 650;
}

.section-link {
  flex: 0 0 auto;
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 850;
}

.elder .home-header {
  padding-bottom: 34rpx;
}

.elder .brand-logo,
.elder .notice-button {
  width: 100rpx;
  height: 100rpx;
  flex-basis: 100rpx;
}

.elder .home-subtitle {
  font-size: 30rpx;
  font-weight: 760;
}

.elder .home-title {
  font-size: 44rpx;
  font-weight: 950;
}

.elder-ai-card,
.elder-detect-card,
.elder-notice-card,
.elder-knowledge-card {
  border-radius: 60rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.role-promise-card {
  margin-top: 24rpx;
  padding: 26rpx;
  border-radius: 44rpx;
  background: rgba(255, 255, 255, 0.82);
  border: 2rpx solid rgba(40, 104, 216, 0.08);
  box-shadow: 0 18rpx 48rpx rgba(34, 61, 91, 0.06);
}

.promise-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  margin-bottom: 20rpx;
}

.promise-kicker {
  color: #16734b;
  font-size: 23rpx;
  font-weight: 880;
}

.promise-title {
  color: #162436;
  font-size: 28rpx;
  font-weight: 940;
}

.promise-grid {
  display: flex;
  gap: 14rpx;
}

.promise-item {
  flex: 1;
  min-width: 0;
  padding: 18rpx;
  border-radius: 30rpx;
  background: #f7faff;
  border: 2rpx solid rgba(42, 69, 96, 0.06);
}

.promise-num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48rpx;
  height: 48rpx;
  border-radius: 18rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 24rpx;
  font-weight: 940;
}

.promise-copy {
  margin-top: 14rpx;
}

.promise-item-title,
.promise-item-desc {
  display: block;
}

.promise-item-title {
  color: #162436;
  font-size: 25rpx;
  font-weight: 920;
}

.promise-item-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 22rpx;
  line-height: 1.34;
}
.elder-ai-card {
  position: relative;
  overflow: hidden;
  padding: 40rpx;
  background: radial-gradient(circle at 92% 10%, rgba(40, 104, 216, 0.11), transparent 32%), linear-gradient(145deg, #ffffff 0%, #fbfdff 58%, #f8fbf6 100%);
}

.elder-ai-card::before {
  content: '';
  position: absolute;
  right: -80rpx;
  bottom: -96rpx;
  width: 300rpx;
  height: 300rpx;
  border-radius: 50%;
  background: rgba(34, 165, 111, 0.08);
}

.elder-ai-card::after {
  content: '';
  position: absolute;
  left: 0;
  top: 56rpx;
  width: 12rpx;
  height: 180rpx;
  border-radius: 0 999rpx 999rpx 0;
  background: #2868d8;
}

.elder-ai-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-start;
  gap: 22rpx;
}

.elder-ai-copy {
  flex: 1;
  min-width: 0;
}

.elder-ai-kicker,
.elder-ai-title,
.elder-ai-desc,
.elder-voice-title,
.elder-voice-desc,
.elder-voice-help,
.elder-section-title,
.elder-section-subtitle,
.elder-detect-title,
.elder-detect-desc,
.elder-detect-item-title,
.elder-detect-item-desc,
.elder-notice-title,
.elder-notice-desc,
.elder-knowledge-kicker,
.elder-knowledge-title,
.elder-knowledge-desc {
  display: block;
}

.elder-ai-kicker {
  align-self: flex-start;
  min-height: 56rpx;
  padding: 0 24rpx;
  border-radius: 999rpx;
  color: #16734b;
  background: #edf9f3;
  font-size: 28rpx;
  line-height: 56rpx;
  font-weight: 900;
}

.elder-ai-title {
  margin-top: 28rpx;
  color: #162436;
  font-size: 54rpx;
  line-height: 1.14;
  font-weight: 950;
  letter-spacing: -1.6rpx;
}

.elder-ai-desc {
  margin-top: 20rpx;
  color: #304257;
  font-size: 34rpx;
  line-height: 1.5;
  font-weight: 720;
}

.elder-ai-robot {
  width: 124rpx;
  height: 124rpx;
  flex: 0 0 124rpx;
  margin-top: 18rpx;
  filter: drop-shadow(0 20rpx 30rpx rgba(40, 104, 216, 0.12));
}

.elder-voice-button {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 28rpx;
  width: 100%;
  min-height: 192rpx;
  margin: 36rpx 0 0;
  padding: 0 34rpx;
  border-radius: 60rpx;
  color: #ffffff;
  background: #2868d8;
  box-shadow: 0 40rpx 76rpx rgba(40, 104, 216, 0.26);
  text-align: left;
}

.elder-voice-button::after,
.elder-question-chip::after,
.elder-detect-item::after,
.elder-notice-button::after {
  border: 0;
}

.elder-voice-icon {
  width: 96rpx;
  height: 96rpx;
  flex: 0 0 96rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.15);
  box-shadow: 0 0 0 16rpx rgba(255, 255, 255, 0.08);
}

.elder-voice-copy {
  flex: 1;
  min-width: 0;
}

.elder-voice-title {
  color: #ffffff;
  font-size: 48rpx;
  line-height: 1.1;
  font-weight: 950;
}

.elder-voice-desc {
  margin-top: 12rpx;
  color: rgba(255, 255, 255, 0.84);
  font-size: 32rpx;
  line-height: 1.25;
  font-weight: 780;
}

.elder-voice-help {
  position: relative;
  z-index: 1;
  margin-top: 20rpx;
  color: #6e7f91;
  font-size: 30rpx;
  line-height: 1.4;
  font-weight: 760;
  text-align: center;
}

.elder-stop-card {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 26rpx;
  padding: 22rpx;
  border-radius: 38rpx;
  background: rgba(255, 255, 255, 0.76);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
}

.elder-stop-step {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.elder-stop-num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 66rpx;
  height: 66rpx;
  flex: 0 0 66rpx;
  border-radius: 24rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 32rpx;
  font-weight: 950;
}

.elder-stop-title,
.elder-stop-desc {
  display: block;
}

.elder-stop-title {
  color: #162436;
  font-size: 34rpx;
  font-weight: 940;
}

.elder-stop-desc {
  margin-top: 6rpx;
  color: #304257;
  font-size: 28rpx;
  line-height: 1.35;
}
.elder-question-row {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 16rpx;
  margin-top: 24rpx;
  overflow-x: auto;
  white-space: nowrap;
}

.elder-question-chip {
  flex: 0 0 auto;
  min-height: 96rpx;
  margin: 0;
  padding: 0 30rpx;
  border-radius: 999rpx;
  color: #304257;
  background: #ffffff;
  border: 2rpx solid rgba(42, 69, 96, 0.11);
  font-size: 32rpx;
  line-height: 96rpx;
  font-weight: 860;
}

.elder-section-block {
  margin-top: 36rpx;
}

.elder-section-head {
  margin-bottom: 22rpx;
}

.elder-section-title {
  color: #162436;
  font-size: 44rpx;
  line-height: 1.2;
  font-weight: 950;
}

.elder-section-subtitle {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 30rpx;
  line-height: 1.4;
  font-weight: 700;
}

.elder-section-link {
  font-size: 30rpx;
  font-weight: 900;
}

.elder-detect-card {
  padding: 34rpx;
}

.elder-detect-intro {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding-bottom: 30rpx;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.11);
}

.elder-scan-icon {
  width: 108rpx;
  height: 108rpx;
  flex: 0 0 108rpx;
}

.elder-detect-copy {
  flex: 1;
  min-width: 0;
}

.elder-detect-title {
  color: #162436;
  font-size: 40rpx;
  line-height: 1.24;
  font-weight: 940;
}

.elder-detect-desc {
  margin-top: 12rpx;
  color: #6e7f91;
  font-size: 30rpx;
  line-height: 1.42;
}

.elder-detect-list {
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx;
  margin-top: 28rpx;
}

.elder-detect-item {
  display: flex;
  align-items: center;
  gap: 20rpx;
  width: calc(50% - 9rpx);
  min-height: 176rpx;
  margin: 0;
  padding: 24rpx;
  border-radius: 44rpx;
  background: #fbfcfe;
  border: 2rpx solid rgba(42, 69, 96, 0.1);
  text-align: left;
}

.elder-detect-item.primary {
  width: 100%;
  min-height: 204rpx;
  background: linear-gradient(135deg, #f8fbff, #ffffff);
  border-color: rgba(40, 104, 216, 0.16);
}

.elder-detect-icon {
  width: 92rpx;
  height: 92rpx;
  flex: 0 0 92rpx;
}

.elder-detect-item-copy {
  flex: 1;
  min-width: 0;
}

.elder-detect-item-title {
  color: #162436;
  font-size: 36rpx;
  line-height: 1.2;
  font-weight: 940;
}

.elder-detect-item-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 28rpx;
  line-height: 1.3;
}

.elder-arrow-icon {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
  border-radius: 24rpx;
}

.elder-notice-card {
  display: flex;
  align-items: center;
  gap: 22rpx;
  padding: 28rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
  border-color: rgba(217, 144, 34, 0.14);
}

.elder-notice-icon {
  width: 84rpx;
  height: 84rpx;
  flex: 0 0 84rpx;
}

.elder-notice-copy {
  flex: 1;
  min-width: 0;
}

.elder-notice-title {
  color: #162436;
  font-size: 38rpx;
  line-height: 1.25;
  font-weight: 940;
}

.elder-notice-desc {
  margin-top: 12rpx;
  color: #304257;
  font-size: 30rpx;
  line-height: 1.48;
}

.elder-notice-button {
  width: 116rpx;
  min-height: 84rpx;
  flex: 0 0 116rpx;
  margin: 0;
  border-radius: 30rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 30rpx;
  line-height: 84rpx;
  font-weight: 900;
}

.elder-knowledge-card {
  display: flex;
  align-items: center;
  gap: 22rpx;
  padding: 32rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f5fbf8 100%);
}

.elder-knowledge-copy {
  flex: 1;
  min-width: 0;
}

.elder-knowledge-kicker {
  color: #16734b;
  font-size: 28rpx;
  font-weight: 900;
}

.elder-knowledge-title {
  margin-top: 14rpx;
  color: #162436;
  font-size: 42rpx;
  line-height: 1.18;
  font-weight: 950;
}

.elder-knowledge-desc {
  margin-top: 12rpx;
  color: #304257;
  font-size: 30rpx;
  line-height: 1.45;
}

.elder-knowledge-icon {
  width: 108rpx;
  height: 108rpx;
  flex: 0 0 108rpx;
}

/* ---------- 主动监控实时预警弹窗 ---------- */
.monitor-alert-mask {
  position: fixed;
  inset: 0;
  background: rgba(10, 6, 6, 0.62);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.monitor-alert {
  width: 620rpx;
  max-width: 88vw;
  background: #ffffff;
  border-radius: 24rpx;
  overflow: hidden;
  box-shadow: 0 24rpx 64rpx rgba(0, 0, 0, 0.35);
}

.monitor-alert-head {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 28rpx 32rpx;
  background: linear-gradient(135deg, #f59e0b, #d97706);
}

.monitor-alert-high .monitor-alert-head {
  background: linear-gradient(135deg, #dc2626, #991b1b);
}

.monitor-alert-icon {
  font-size: 44rpx;
}

.monitor-alert-head-copy {
  display: flex;
  flex-direction: column;
}

.monitor-alert-title {
  color: #ffffff;
  font-size: 32rpx;
  font-weight: 800;
}

.monitor-alert-sub {
  margin-top: 6rpx;
  color: rgba(255, 255, 255, 0.85);
  font-size: 22rpx;
}

.monitor-alert-body {
  padding: 24rpx 32rpx 8rpx;
}

.monitor-alert-row {
  display: flex;
  margin-bottom: 14rpx;
}

.monitor-alert-k {
  width: 140rpx;
  flex: 0 0 140rpx;
  color: #8a94a6;
  font-size: 26rpx;
}

.monitor-alert-v {
  flex: 1;
  color: #1f2a3d;
  font-size: 26rpx;
}

.monitor-alert-type {
  color: #c01f1f;
  font-weight: 700;
}

.monitor-alert-content {
  margin: 8rpx 0 14rpx;
  padding: 18rpx 20rpx;
  background: #f6f7f9;
  border-radius: 14rpx;
  color: #4a5568;
  font-size: 24rpx;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  overflow: hidden;
}

.monitor-alert-rules {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  margin-bottom: 14rpx;
}

.monitor-alert-rule {
  padding: 4rpx 16rpx;
  border-radius: 18rpx;
  background: #fdecec;
  color: #c01f1f;
  font-size: 20rpx;
}

/* 上下文研判证据块 */
.monitor-alert-context {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  margin-bottom: 14rpx;
  padding: 16rpx 20rpx;
  border-radius: 14rpx;
  background: #eef6ff;
  border: 1rpx solid #bcd9ff;
}

.monitor-alert-ctx-title {
  color: #1d4ed8;
  font-size: 22rpx;
  font-weight: 800;
  line-height: 1.5;
}

.monitor-alert-ctx-item {
  color: #1e40af;
  font-size: 22rpx;
  line-height: 1.6;
}

.monitor-alert-disclaimer {
  padding: 14rpx 18rpx;
  border-radius: 12rpx;
  background: #f4f5f7;
  color: #7b8794;
  font-size: 21rpx;
  line-height: 1.6;
}

.index-disclaimer {
  margin-top: 18rpx;
}

.monitor-alert-sug {
  margin-bottom: 16rpx;
  padding: 16rpx 20rpx;
  background: #fff7ec;
  border: 1rpx solid #f5c98a;
  border-radius: 14rpx;
  color: #8a5510;
  font-size: 24rpx;
  line-height: 1.6;
}

.monitor-alert-foot {
  padding: 8rpx 32rpx 28rpx;
  display: flex;
  justify-content: center;
}

.monitor-alert-btn {
  width: 100%;
  background: #dc2626;
  color: #ffffff;
  font-size: 28rpx;
  border-radius: 44rpx;
}

.monitor-alert-medium .monitor-alert-btn {
  background: #d97706;
}
</style>
