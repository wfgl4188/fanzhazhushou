<template>
  <view class="analysis-page analysis-shell safe-area-bottom" :class="[uiModeClass, { elder: isElder }]">
    <view class="analysis-hero-bg"></view>

    <view class="analysis-header">
      <button class="header-icon-btn" @tap="goBack">
        <image class="header-icon" src="/static/images/back.svg" mode="aspectFit" />
      </button>
      <view class="header-brand">
        <image class="brand-logo" src="/static/images/logo-shield.svg" mode="aspectFit" />
        <view class="brand-copy">
          <text class="page-title">{{ currentMode.title }}</text>
          <text class="page-subtitle">上传内容，交给 AI 反诈助手判断</text>
        </view>
      </view>
      <button class="header-icon-btn" @tap="goRecord">
        <image class="header-icon" src="/static/images/record.svg" mode="aspectFit" />
      </button>
    </view>

    <view class="ai-guide-card">
      <view class="robot-wrap">
        <image class="robot-icon" src="/static/images/robot-ai.svg" mode="aspectFit" />
      </view>
      <view class="guide-copy">
        <text class="guide-title">AI 正在帮你做风险判断</text>
        <text class="guide-desc">支持图片、音频、视频和文本，先检测再决定下一步。</text>
      </view>
      <text class="guide-badge">安全检测</text>
    </view>

    <view class="flow-card">
      <view class="flow-item active">
        <text class="flow-dot">1</text>
        <text class="flow-label">上传内容</text>
      </view>
      <view class="flow-line" :class="{ active: uploadedName || inputText }"></view>
      <view class="flow-item" :class="{ active: uploadedName || inputText }">
        <text class="flow-dot">2</text>
        <text class="flow-label">开始分析</text>
      </view>
      <view class="flow-line" :class="{ active: resultVisible }"></view>
      <view class="flow-item" :class="{ active: resultVisible }">
        <text class="flow-dot">3</text>
        <text class="flow-label">查看结果</text>
      </view>
    </view>

    <view class="ai-signal-card">
      <view class="signal-head">
        <text class="signal-title">AI 会重点识别</text>
        <text class="signal-desc">结果是风险提示，关键操作仍需官方渠道核实。</text>
      </view>
      <view class="signal-chip-row">
        <text v-for="signal in aiSignals" :key="signal" class="signal-chip">{{ signal }}</text>
      </view>
    </view>

    <!-- AI 仅作辅助预警的标注：进入检测前先声明定位 -->
    <AiDisclaimer class="analysis-disclaimer" variant="plain" mode="brief" />

    <AnalysisModeTabs :modes="modes" :active-type="activeType" @switch="switchMode" />

    <AnalysisUploadCard
      :current-mode="currentMode"
      :active-type="activeType"
      :input-text="inputText"
      :uploaded-name="uploadedName"
      :uploaded-path="uploadedPath"
      :preview-url="uploadedMediaUrl"
      @update:inputText="inputText = $event"
      @upload="mockUpload"
      @sample="useSample"
      @fill-sample="fillSample"
      @analyze="runAnalyze"
    />

    <AnalysisResultPanel
      v-if="resultVisible"
      :result="result"
      :is-elder="isElder"
      @save="saveRecord"
      @contact="contactFamily"
    />

    <!-- 结果位必须带免责声明：AI 结论不替代人工/官方核实 -->
    <AiDisclaimer
      v-if="resultVisible"
      class="analysis-disclaimer"
      variant="card"
      mode="full"
      action
    />
  </view>
</template>

<script>
import AnalysisModeTabs from '../../components/AnalysisModeTabs.vue'
import AnalysisResultPanel from '../../components/AnalysisResultPanel.vue'
import AnalysisUploadCard from '../../components/AnalysisUploadCard.vue'
import AiDisclaimer from '../../components/AiDisclaimer.vue'
import { getStoredRole } from '../../utils/auth.js'
import { detectionApi } from '../../common/api.js'

export default {
  name: 'AnalysisPage',
  components: {
    AnalysisModeTabs,
    AnalysisUploadCard,
    AnalysisResultPanel,
    AiDisclaimer
  },
  data() {
    return {
      activeType: 'image',
      role: 'normal',
      inputText: '',
      uploadedName: '',
      uploadedPath: '',       // 文件临时路径（媒体类型使用，选中即预览）
      uploadedMediaUrl: '',   // 上传成功后后端返回的真实 URL（可选回填预览）
      resultVisible: false,
      result: {},
      submitting: false,
      aiSignals: ['验证码', '转账诱导', '陌生链接', '屏幕共享'],
      modes: [
        {
          type: 'image',
          short: '图片',
          icon: '图',
          title: '图片分析',
          uploadTitle: '上传图片或截图',
          uploadDesc: '识别聊天截图、二维码、活动海报中的诈骗风险。',
          placeholder: '点击上传图片',
          support: '支持 JPG、PNG，单张不超过 10MB',
          samples: ['聊天截图', '二维码', '活动海报']
        },
        {
          type: 'audio',
          short: '音频',
          icon: '音',
          title: '音频分析',
          uploadTitle: '上传语音或录音',
          uploadDesc: '分析来电录音中的恐吓、催促、索要验证码话术。',
          placeholder: '点击上传音频',
          support: '支持 MP3、M4A、WAV',
          samples: ['电话录音', '语音消息', '客服来电']
        },
        {
          type: 'video',
          short: '视频',
          icon: '视',
          title: '视频分析',
          uploadTitle: '上传可疑视频',
          uploadDesc: '检测视频里的诱导转账、投资收益承诺等信息。',
          placeholder: '点击上传视频',
          support: '支持 MP4、MOV',
          samples: ['投资短视频', '直播录屏', '宣传视频']
        },
        {
          type: 'text',
          short: '文本',
          icon: '文',
          title: '文本分析',
          uploadTitle: '输入可疑文本',
          uploadDesc: '分析短信、链接文案、聊天记录中的诈骗话术。',
          placeholder: '粘贴文本内容',
          support: '最多输入 500 字',
          samples: []
        }
      ]
    }
  },
  computed: {
    currentMode() {
      return this.modes.find((mode) => mode.type === this.activeType) || this.modes[0]
    },
    isElder() {
      return this.role === 'elder'
    }
  },
  onLoad(options) {
    this.role = getStoredRole() || 'normal'
    if (options && options.type && this.modes.some((mode) => mode.type === options.type)) {
      this.activeType = options.type
    }
    this.updateTitle()
  },
  onShareAppMessage() {
    return {
      title: this.resultVisible ? `${this.currentMode.title}结果：${this.result.level}` : 'AI智能反诈助手',
      path: `/pages/analysis/analysis?type=${this.activeType}`
    }
  },
  onShow() {
    this.role = getStoredRole() || 'normal'
  },
  methods: {
    switchMode(type) {
      this.activeType = type
      this.inputText = ''
      this.uploadedName = ''
      this.uploadedPath = ''
      this.uploadedMediaUrl = ''
      this.resultVisible = false
      this.updateTitle()
    },
    updateTitle() {
      uni.setNavigationBarTitle({ title: this.currentMode.title })
    },

    /* ---------- 素材选取 ---------- */

    mockUpload() {
      this.resultVisible = false

      if (this.activeType === 'image') {
        uni.chooseImage({
          count: 1,
          sizeType: ['compressed'],
          sourceType: ['album', 'camera'],
          success: (res) => {
            this.uploadedPath = res.tempFilePaths[0]
            this.uploadedMediaUrl = ''
            // 注意：微信小程序 chooseImage 的 tempFiles 项没有 name 字段，必须做兜底
            this.uploadedName = (res.tempFiles && res.tempFiles[0] && res.tempFiles[0].name) || '图片素材'
            uni.showToast({ title: '已选择图片', icon: 'none' })
          },
          fail: () => {
            // 模拟回退：开发工具或取消时使用模拟素材
            this.uploadedName = `${this.currentMode.short}素材_模拟文件`
            this.uploadedPath = ''
            this.uploadedMediaUrl = ''
            uni.showToast({ title: '已添加模拟素材', icon: 'none' })
          }
        })
        return
      }

      if (this.activeType === 'video') {
        uni.chooseVideo({
          maxDuration: 120,
          sourceType: ['album', 'camera'],
          success: (res) => {
            this.uploadedPath = res.tempFilePath
            this.uploadedMediaUrl = ''
            this.uploadedName = '视频素材'
            uni.showToast({ title: '已选择视频', icon: 'none' })
          },
          fail: () => {
            this.uploadedName = `${this.currentMode.short}素材_模拟文件`
            this.uploadedPath = ''
            this.uploadedMediaUrl = ''
            uni.showToast({ title: '已添加模拟素材', icon: 'none' })
          }
        })
        return
      }

      if (this.activeType === 'audio') {
        // 音频：使用录音或选择文件
        uni.chooseMessageFile({
          count: 1,
          type: 'all',
          success: (res) => {
            this.uploadedPath = res.tempFiles[0].path
            this.uploadedMediaUrl = ''
            this.uploadedName = res.tempFiles[0].name || '音频素材'
            uni.showToast({ title: '已选择音频', icon: 'none' })
          },
          fail: () => {
            this.uploadedName = `${this.currentMode.short}素材_模拟文件`
            this.uploadedPath = ''
            this.uploadedMediaUrl = ''
            uni.showToast({ title: '已添加模拟素材', icon: 'none' })
          }
        })
        return
      }

      // fallback
      this.uploadedName = `${this.currentMode.short}素材_模拟文件`
      uni.showToast({ title: '已添加模拟素材', icon: 'none' })
    },

    useSample(sample) {
      this.uploadedName = `${sample}_示例素材`
      this.uploadedPath = ''
      this.uploadedMediaUrl = ''
      this.resultVisible = false
    },

    fillSample() {
      this.inputText = '【客服中心】您的账户存在异常退款，请立即点击链接完成认证，逾期将冻结账户。请勿告知他人，并填写验证码。'
      this.resultVisible = false
    },

    /* ---------- 提交检测 ---------- */

    async runAnalyze() {
      if (this.submitting) return

      if (this.activeType === 'text' && !this.inputText.trim()) {
        uni.showToast({ title: '请先输入文本', icon: 'none' })
        return
      }

      if (this.activeType !== 'text' && !this.uploadedName) {
        uni.showToast({ title: '请先添加素材', icon: 'none' })
        return
      }

      this.submitting = true
      uni.showLoading({ title: '提交中', mask: true })

      try {
        const payload = { type: this.activeType }

        if (this.activeType === 'text') {
          payload.content = this.inputText.trim()
        } else if (this.uploadedPath) {
          // 媒体类型且有真实文件：先上传拿 URL，再提交检测
          uni.showLoading({ title: '上传中', mask: true })
          const up = await detectionApi.upload({
            filePath: this.uploadedPath,
            type: this.activeType,
            name: this.uploadedName
          })
          this.uploadedMediaUrl = (up && up.url) || (up && up.path) || ''
          payload.mediaUrl = this.uploadedMediaUrl
          payload.content = this.uploadedName
          uni.showLoading({ title: '提交中', mask: true })
        } else {
          // 模拟素材降级：mediaUrl 为后端必填字段（type ≠ text 时）
          payload.content = this.uploadedName
          payload.mediaUrl = this.uploadedName
        }

        const data = await detectionApi.submit(payload)
        uni.hideLoading()

        // 使用后端 submit 回填的真实检测结果渲染，不再写死占位文案
        const record = (data && data.record) || {}
        const riskLevel = record.riskLevel || 'none'
        const levelMap = { high: '高风险', medium: '中风险', low: '低风险', none: '待分析' }
        const themeMap = { high: 'danger', medium: 'warning', low: 'safe', none: 'warning' }
        const score = Number(record.riskScore)
        const validScore = Number.isFinite(score) && score > 0
        // 置信度展示：刚好整数时不失真；非整数保留 1 位小数，避免 99.88% 四舍五入成 100%
        const confidenceText = validScore
          ? (Math.round(score) === score
              ? `${score}%`
              : `${score.toFixed(1).replace(/\.0$/, '')}%`)
          : ''
        const fraudTypeMap = {
          ai_generated_image: 'AI生成图片',
          deepfake_audio: 'AI合成语音',
          ai_generated_video: 'AI生成视频',
          ai_generated_text: 'AI生成文本',
          image_manipulated: '图片篡改',
          unclassified: '未分类',
          none: '待定'
        }
        const reasonText = record.reason || '检测已完成，未返回具体分析内容，可前往分析记录查看。'
        const adviceText = record.suggestion || '谨慎对待陌生内容，重要操作请通过官方渠道核实。'

        this.result = {
          level: levelMap[riskLevel] || '待分析',
          theme: themeMap[riskLevel] || 'warning',
          fraudType: fraudTypeMap[record.fraudType] || record.fraudType || '待定',
          confidence: confidenceText,
          summary: reasonText,
          reasons: [reasonText],
          advices: [adviceText]
        }
        this.resultVisible = true
        uni.showToast({ title: '分析完成', icon: 'success' })
      } catch (err) {
        uni.hideLoading()
        // 错误提示已在 request.js 统一处理
      } finally {
        this.submitting = false
      }
    },

    /* ---------- 跳转 ---------- */

    saveRecord() {
      uni.navigateTo({ url: '/pages/record/record' })
    },

    contactFamily() {
      uni.showToast({ title: '已提醒家人', icon: 'none' })
    },

    goRecord() {
      uni.navigateTo({ url: '/pages/record/record' })
    },

    goBack() {
      const pages = getCurrentPages()
      if (pages.length > 1) {
        uni.navigateBack()
        return
      }
      uni.switchTab({ url: '/pages/index/index' })
    }
  }
}
</script>

<style scoped>
.analysis-shell {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 26rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 46%, #ffffff 100%);
}

.analysis-hero-bg {
  position: absolute;
  top: -210rpx;
  right: -170rpx;
  width: 520rpx;
  height: 520rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(40, 104, 216, 0.16) 0%, rgba(40, 104, 216, 0.06) 48%, rgba(40, 104, 216, 0) 70%);
  pointer-events: none;
}

.analysis-header,
.ai-guide-card,
.flow-card {
  position: relative;
  z-index: 1;
}

.analysis-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding: 10rpx 0 24rpx;
}

.header-icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
  padding: 0;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 12rpx 28rpx rgba(34, 61, 91, 0.06);
}

.header-icon-btn::after {
  border: 0;
}

.header-icon {
  width: 38rpx;
  height: 38rpx;
}

.header-brand {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
  gap: 16rpx;
}

.brand-logo {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
}

.brand-copy {
  flex: 1;
  min-width: 0;
}

.page-title,
.page-subtitle,
.guide-title,
.guide-desc,
.guide-badge,
.flow-label {
  display: block;
}

.page-title {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.2;
  font-weight: 940;
  letter-spacing: -0.6rpx;
}

.page-subtitle {
  margin-top: 6rpx;
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.3;
  font-weight: 650;
}

.ai-guide-card {
  display: flex;
  align-items: center;
  gap: 22rpx;
  min-height: 150rpx;
  margin-top: 4rpx;
  padding: 24rpx;
  border-radius: 42rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f4f8ff 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.robot-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96rpx;
  height: 96rpx;
  flex: 0 0 96rpx;
  border-radius: 32rpx;
  background: #edf4ff;
}

.robot-icon {
  width: 74rpx;
  height: 74rpx;
}

.guide-copy {
  flex: 1;
  min-width: 0;
}

.guide-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.22;
  font-weight: 930;
}

.guide-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.42;
}

.guide-badge {
  align-self: flex-start;
  flex: 0 0 auto;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  color: #16734b;
  background: #edf9f3;
  font-size: 21rpx;
  font-weight: 880;
}

.flow-card {
  display: flex;
  align-items: center;
  gap: 10rpx;
  margin: 22rpx 0 20rpx;
  padding: 20rpx 18rpx;
  border-radius: 34rpx;
  background: rgba(255, 255, 255, 0.76);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
}

.flow-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
  flex: 0 0 auto;
  opacity: 0.58;
}

.flow-item.active {
  opacity: 1;
}

.flow-dot {
  width: 34rpx;
  height: 34rpx;
  border-radius: 50%;
  color: #8a9aab;
  background: #edf1f5;
  text-align: center;
  line-height: 34rpx;
  font-size: 20rpx;
  font-weight: 900;
}

.flow-item.active .flow-dot {
  color: #ffffff;
  background: #2868d8;
}

.flow-label {
  color: #304257;
  font-size: 22rpx;
  font-weight: 820;
  white-space: nowrap;
}

.flow-line {
  height: 2rpx;
  flex: 1;
  min-width: 18rpx;
  background: #dce5ee;
}

.flow-line.active {
  background: #2868d8;
}

.analysis-disclaimer {
  position: relative;
  z-index: 1;
  margin: 0 0 22rpx;
}

.ai-signal-card {
  margin: 0 0 22rpx;
  padding: 24rpx;
  border-radius: 34rpx;
  background: rgba(255, 255, 255, 0.78);
  border: 2rpx solid rgba(40, 104, 216, 0.08);
}

.signal-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
}

.signal-title,
.signal-desc,
.signal-chip {
  display: block;
}

.signal-title {
  color: #162436;
  font-size: 27rpx;
  font-weight: 930;
}

.signal-desc {
  flex: 1;
  color: #6e7f91;
  font-size: 22rpx;
  line-height: 1.38;
  text-align: right;
}

.signal-chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
  margin-top: 18rpx;
}

.signal-chip {
  padding: 12rpx 16rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 22rpx;
  font-weight: 820;
}
.elder.analysis-shell {
  padding: 28rpx 30rpx 62rpx;
}

.elder .page-title {
  font-size: 40rpx;
}

.elder .page-subtitle,
.elder .guide-desc {
  font-size: 28rpx;
}

.elder .guide-title {
  font-size: 34rpx;
}

.elder .ai-guide-card {
  min-height: 174rpx;
  border-radius: 46rpx;
}

.elder .flow-label {
  font-size: 25rpx;
}

.elder .flow-dot {
  width: 42rpx;
  height: 42rpx;
  line-height: 42rpx;
  font-size: 24rpx;
}
</style>
