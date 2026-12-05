<template>
  <view class="chat-page safe-area-bottom" :class="uiModeClass">
    <view class="soft-glow glow-one"></view>
    <view class="soft-glow glow-two"></view>

    <view class="chat-header">
      <button class="icon-button" @tap="goBack">
        <image class="header-icon" src="/static/images/back.svg" mode="aspectFit" />
      </button>
      <view class="assistant-identity">
        <image class="assistant-avatar" src="/static/images/robot-ai.svg" mode="aspectFit" />
        <view class="identity-copy">
          <text class="header-title">AI反诈助手</text>
          <view class="status-row">
            <view class="online-dot"></view>
            <text class="header-subtitle">一直在线，陪你判断风险</text>
          </view>
        </view>
      </view>
      <button class="share-button" @tap="shareHint">分享</button>
    </view>

    <view class="companion-card">
      <view class="companion-copy">
        <text class="companion-kicker">遇到可疑情况，先问我</text>
        <text class="companion-title">把短信、电话描述或截图发来，我帮你一起看。</text>
      </view>
      <view class="trust-badge">
        <image class="trust-icon" src="/static/images/logo-shield.svg" mode="aspectFit" />
        <text class="trust-text">安全陪伴</text>
      </view>
    </view>

    <!-- AI 陪聊同样需要标注「辅助预警」定位 -->
    <AiDisclaimer class="chat-disclaimer" variant="plain" mode="brief" />

    <scroll-view
      class="message-scroll"
      scroll-y
      :scroll-into-view="scrollIntoView"
      scroll-with-animation
    >
      <AIChat :messages="messages" />
      <view v-if="replying" class="typing-row">
        <image class="typing-avatar" src="/static/images/robot-ai.svg" mode="aspectFit" />
        <view class="typing-bubble">
          <text class="typing-text">AI 正在分析风险点</text>
          <view class="typing-dots">
            <view class="typing-dot"></view>
            <view class="typing-dot delay-one"></view>
            <view class="typing-dot delay-two"></view>
          </view>
        </view>
      </view>
      <view id="chat-bottom" class="chat-bottom"></view>
    </scroll-view>

    <view class="bottom-panel">
      <button v-if="isUiElder" class="elder-voice-primary" @tap="mockVoice">
        <image class="elder-voice-primary-icon" src="/static/images/voice.svg" mode="aspectFit" />
        <view class="elder-voice-primary-copy">
          <text class="elder-voice-primary-title">按住说话</text>
          <text class="elder-voice-primary-desc">告诉我发生了什么</text>
        </view>
      </button>
      <text v-if="isUiElder" class="elder-voice-primary-help">不用打字，说完我帮你判断。</text>
      <scroll-view scroll-x class="suggestion-scroll" show-scrollbar="false">
        <view class="suggestion-row">
          <button
            v-for="question in quickQuestions"
            :key="question"
            class="suggestion-chip"
            @tap="sendQuick(question)"
          >{{ question }}</button>
        </view>
      </scroll-view>

      <view class="input-shell">
        <button class="tool-button voice-button" @tap="mockVoice">
          <image class="tool-icon" src="/static/images/voice.svg" mode="aspectFit" />
        </button>
        <view class="input-wrap">
          <input
            class="chat-input"
            v-model="draft"
            confirm-type="send"
            :placeholder="uiCopy.chatPlaceholder"
            placeholder-class="input-placeholder"
            @confirm="sendMessage"
          />
        </view>
        <button class="tool-button" @tap="mockImage">
          <image class="tool-icon" src="/static/images/image-upload.svg" mode="aspectFit" />
        </button>
        <button class="send-button" @tap="sendMessage">
          <image class="send-icon" src="/static/images/send.svg" mode="aspectFit" />
        </button>
      </view>

      <text class="voice-hint">{{ isUiElder ? "也可以继续打字补充细节" : "也可以按语音，说出你遇到的情况" }}</text>
    </view>
  </view>
</template>

<script>
import AIChat from '../../components/AIChat.vue'
import AiDisclaimer from '../../components/AiDisclaimer.vue'
import { chatApi } from '../../common/api.js'

export default {
  name: 'ChatPage',
  components: {
    AIChat,
    AiDisclaimer
  },
  data() {
    return {
      draft: '',
      replying: false,
      scrollIntoView: '',
      quickQuestions: ['这是假客服吗？', '要不要转账？', '这个链接安全吗？', '如何核实身份？'],
      messages: [
        {
          id: 1,
          role: 'ai',
          content: '你好，我是你的 AI 反诈助手。遇到可疑短信、电话、链接或聊天截图，都可以发给我，我会陪你一起判断。'
        }
      ]
    }
  },
  onLoad(options) {
    this.loadSuggestions()
    if (options && options.question) {
      const question = decodeURIComponent(options.question)
      setTimeout(() => {
        this.createUserMessage(question)
        this.sendToAI(question)
      }, 250)
    }
  },
  onShareAppMessage() {
    return {
      title: 'AI智能反诈助手',
      path: '/pages/chat/chat'
    }
  },
  methods: {

    /* ---------- 数据加载 ---------- */

    async loadSuggestions() {
      try {
        const data = await chatApi.suggestions()
        if (data && data.suggestions && data.suggestions.length) {
          this.quickQuestions = data.suggestions
        }
      } catch (_e) {
        // 使用默认建议
      }
    },

    /* ---------- 消息发送 ---------- */

    sendQuick(question) {
      this.draft = question
      this.sendMessage()
    },

    sendMessage() {
      const content = this.draft.trim()
      if (!content || this.replying) return
      this.draft = ''
      this.createUserMessage(content)
      this.sendToAI(content)
    },

    createUserMessage(content) {
      this.messages.push({
        id: Date.now(),
        role: 'user',
        content
      })
      this.scrollToBottom()
    },

    async sendToAI(userContent) {
      this.replying = true
      this.scrollToBottom()
      try {
        // 构建消息历史（role + content），只发送最近 20 条
        const history = this.messages
          .filter((m) => m.role === 'user' || m.role === 'ai')
          .slice(-20)
          .map((m) => ({ role: m.role, content: m.content }))

        const data = await chatApi.send({ messages: history })
        const aiMsg = {
          id: Date.now() + 1,
          role: 'ai',
          content: data.reply || '抱歉，我暂时无法回复，请稍后再试。'
        }
        // 附带风险分析结果（如果后端返回）
        if (data.risk) {
          aiMsg.result = {
            level: data.risk.level,
            theme: data.risk.theme,
            reasons: data.risk.reasons || [],
            advices: data.risk.advices || []
          }
        }
        this.messages.push(aiMsg)
        // 更新快捷提问建议
        if (data.suggestions && data.suggestions.length) {
          this.quickQuestions = data.suggestions
        }
      } catch (_e) {
        this.messages.push({
          id: Date.now() + 1,
          role: 'ai',
          content: '网络异常，请稍后再试。'
        })
      } finally {
        this.replying = false
        this.scrollToBottom()
      }
    },

    /* ---------- 模拟媒体输入（保留接口，后续接入真实上传） ---------- */

    mockVoice() {
      if (this.replying) return
      const content = '语音模拟：对方说我是平台客服，你的账户异常，需要马上处理。'
      this.createUserMessage(content)
      this.sendToAI(content)
    },

    mockImage() {
      if (this.replying) return
      const content = '图片模拟：我上传了一张聊天截图，里面有二维码和退款客服。'
      this.createUserMessage(content)
      this.sendToAI(content)
    },

    /* ---------- 工具 ---------- */

    scrollToBottom() {
      this.$nextTick(() => {
        this.scrollIntoView = ''
        setTimeout(() => {
          this.scrollIntoView = 'chat-bottom'
        }, 20)
      })
    },

    shareHint() {
      uni.showToast({ title: '点击右上角菜单分享', icon: 'none' })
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
.chat-page {
  position: relative;
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 42%, #ffffff 100%);
}

.soft-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.glow-one {
  top: -180rpx;
  right: -170rpx;
  width: 520rpx;
  height: 520rpx;
  background: radial-gradient(circle, rgba(40, 104, 216, 0.15) 0%, rgba(40, 104, 216, 0.05) 50%, rgba(40, 104, 216, 0) 72%);
}

.glow-two {
  left: -210rpx;
  bottom: 120rpx;
  width: 430rpx;
  height: 430rpx;
  background: radial-gradient(circle, rgba(34, 165, 111, 0.12) 0%, rgba(34, 165, 111, 0.04) 48%, rgba(34, 165, 111, 0) 72%);
}

.chat-header {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 26rpx 28rpx 16rpx;
}

.icon-button,
.share-button,
.tool-button,
.send-button,
.suggestion-chip {
  margin: 0;
  padding: 0;
  line-height: 1;
}

.icon-button::after,
.share-button::after,
.tool-button::after,
.send-button::after,
.suggestion-chip::after {
  border: 0;
}

.icon-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 12rpx 28rpx rgba(34, 61, 91, 0.06);
}

.header-icon {
  width: 38rpx;
  height: 38rpx;
}

.assistant-identity {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex: 1;
  min-width: 0;
}

.assistant-avatar {
  width: 78rpx;
  height: 78rpx;
  flex: 0 0 78rpx;
  border-radius: 28rpx;
  box-shadow: 0 16rpx 32rpx rgba(40, 104, 216, 0.15);
}

.identity-copy {
  flex: 1;
  min-width: 0;
}

.header-title,
.header-subtitle,
.companion-kicker,
.companion-title,
.trust-text,
.typing-text,
.voice-hint {
  display: block;
}

.header-title {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.18;
  font-weight: 940;
}

.status-row {
  display: flex;
  align-items: center;
  gap: 8rpx;
  margin-top: 8rpx;
}

.online-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #22a56f;
  box-shadow: 0 0 0 8rpx rgba(34, 165, 111, 0.12);
}

.header-subtitle {
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.25;
  font-weight: 650;
}

.share-button {
  width: 72rpx;
  height: 56rpx;
  border-radius: 22rpx;
  color: #2868d8;
  background: rgba(237, 244, 255, 0.92);
  font-size: 24rpx;
  font-weight: 850;
  line-height: 56rpx;
}

.companion-card {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
  margin: 4rpx 28rpx 18rpx;
  padding: 26rpx;
  border-radius: 42rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f6f9ff 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.companion-copy {
  flex: 1;
  min-width: 0;
}

.companion-kicker {
  color: #16734b;
  font-size: 23rpx;
  line-height: 1.2;
  font-weight: 880;
}

.companion-title {
  margin-top: 10rpx;
  color: #162436;
  font-size: 31rpx;
  line-height: 1.35;
  font-weight: 920;
}

.trust-badge {
  display: flex;
  align-items: center;
  gap: 8rpx;
  flex: 0 0 auto;
  padding: 10rpx 14rpx;
  border-radius: 999rpx;
  background: #edf9f3;
}

.trust-icon {
  width: 30rpx;
  height: 30rpx;
}

.trust-text {
  color: #16734b;
  font-size: 21rpx;
  font-weight: 860;
}

.chat-disclaimer {
  position: relative;
  z-index: 1;
  margin: -6rpx 0 16rpx;
}

.message-scroll {
  position: relative;
  z-index: 1;
  flex: 1;
  min-height: 0;
  padding: 10rpx 28rpx 24rpx;
  box-sizing: border-box;
}

.typing-row {
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
  margin-top: 30rpx;
}

.typing-avatar {
  width: 68rpx;
  height: 68rpx;
  flex: 0 0 68rpx;
  border-radius: 24rpx;
}

.typing-bubble {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 22rpx 26rpx;
  border-radius: 12rpx 30rpx 30rpx 30rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.08);
}

.typing-text {
  color: #6e7f91;
  font-size: 24rpx;
  font-weight: 760;
}

.typing-dots {
  display: flex;
  align-items: center;
  gap: 7rpx;
}

.typing-dot {
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
  background: #2868d8;
}

.delay-one {
  opacity: 0.62;
}

.delay-two {
  opacity: 0.34;
}

.chat-bottom {
  height: 20rpx;
}

.bottom-panel {
  position: relative;
  z-index: 2;
  padding: 14rpx 24rpx calc(18rpx + env(safe-area-inset-bottom));
  background: rgba(255, 255, 255, 0.96);
  border-radius: 38rpx 38rpx 0 0;
  box-shadow: 0 -18rpx 48rpx rgba(34, 61, 91, 0.08);
}

.suggestion-scroll {
  margin: 0 -24rpx;
  white-space: nowrap;
}

.suggestion-row {
  display: inline-flex;
  gap: 14rpx;
  padding: 2rpx 24rpx 16rpx;
}

.suggestion-chip {
  min-height: 60rpx;
  padding: 0 22rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  border: 2rpx solid rgba(40, 104, 216, 0.08);
  font-size: 24rpx;
  font-weight: 820;
  line-height: 60rpx;
}

.input-shell {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.tool-button,
.send-button {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 76rpx;
  height: 76rpx;
  flex: 0 0 76rpx;
  border-radius: 26rpx;
}

.tool-button {
  background: #f5f8fc;
  border: 2rpx solid rgba(42, 69, 96, 0.07);
}

.voice-button {
  background: #edf4ff;
}

.tool-icon {
  width: 48rpx;
  height: 48rpx;
}

.input-wrap {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
  height: 76rpx;
  padding: 0 24rpx;
  border-radius: 28rpx;
  background: #f7faff;
  border: 2rpx solid rgba(40, 104, 216, 0.1);
}

.chat-input {
  width: 100%;
  height: 72rpx;
  color: #162436;
  font-size: 27rpx;
}

.input-placeholder {
  color: #9ba9b7;
}

.send-button {
  background: #2868d8;
  box-shadow: 0 18rpx 34rpx rgba(40, 104, 216, 0.22);
}

.send-icon {
  width: 48rpx;
  height: 48rpx;
}

.voice-hint {
  margin-top: 12rpx;
  color: #7b8b9f;
  font-size: 22rpx;
  line-height: 1.3;
  text-align: center;
}

.elder-voice-primary {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24rpx;
  width: 100%;
  min-height: 128rpx;
  margin: 0 0 14rpx;
  padding: 0 30rpx;
  border-radius: 38rpx;
  color: #ffffff;
  background: #2868d8;
  box-shadow: 0 24rpx 48rpx rgba(40, 104, 216, 0.24);
  text-align: left;
}

.elder-voice-primary::after {
  border: 0;
}

.elder-voice-primary-icon {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.16);
}

.elder-voice-primary-copy {
  flex: 1;
  min-width: 0;
}

.elder-voice-primary-title,
.elder-voice-primary-desc,
.elder-voice-primary-help {
  display: block;
}

.elder-voice-primary-title {
  color: #ffffff;
  font-size: 40rpx;
  line-height: 1.1;
  font-weight: 950;
}

.elder-voice-primary-desc {
  margin-top: 8rpx;
  color: rgba(255, 255, 255, 0.84);
  font-size: 28rpx;
  line-height: 1.25;
  font-weight: 780;
}

.elder-voice-primary-help {
  margin-bottom: 14rpx;
  color: #6e7f91;
  font-size: 26rpx;
  line-height: 1.35;
  text-align: center;
}

.elder-mode .input-shell {
  margin-top: 10rpx;
}
</style>
