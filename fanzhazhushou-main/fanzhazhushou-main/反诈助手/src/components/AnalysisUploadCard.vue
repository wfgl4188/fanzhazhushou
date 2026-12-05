<template>
  <view class="analysis-upload-card">
    <view class="upload-head">
      <image class="mode-large-icon" :src="iconMap[activeType]" mode="aspectFit" />
      <view class="upload-copy">
        <text class="upload-kicker">AI风险检测</text>
        <text class="upload-title">{{ currentMode.uploadTitle }}</text>
        <text class="upload-desc">{{ currentMode.uploadDesc }}</text>
      </view>
    </view>

    <view v-if="activeType === 'text'" class="text-panel">
      <textarea
        class="text-input"
        :value="inputText"
        maxlength="500"
        placeholder="粘贴可疑短信、链接或聊天记录..."
        placeholder-class="input-placeholder"
        @input="handleInput"
      />
      <view class="text-tools">
        <text class="text-count">{{ inputText.length }}/500</text>
        <button class="sample-link" @tap="handleFillSample">填入示例</button>
      </view>
    </view>

    <view v-else class="file-panel">
      <!-- 选中素材即预览：一律用本地临时路径，不经后端、不依赖上传是否成功，真机立即可见 -->
      <view v-if="previewVisible" class="preview-area">
        <view class="preview-head">
          <text class="preview-title">已选素材预览</text>
        </view>
        <!-- 图片：本地缩略图，点击调 uni.previewImage 放大 -->
        <image
          v-if="activeType === 'image'"
          class="preview-image"
          :src="previewSrc"
          mode="aspectFill"
          @tap="previewImage"
        />
        <!-- 视频：内嵌播放（controls 保留原始控件） -->
        <video
          v-else-if="activeType === 'video'"
          class="preview-video"
          :src="previewSrc"
          controls
          object-fit="contain"
        />
        <!-- 音频：文件名 + 试听 / 停止 -->
        <view v-else class="preview-audio">
          <text class="audio-name">{{ uploadedName || '已选音频' }}</text>
          <button class="audio-btn" :class="{ playing: audioPlaying }" @tap="toggleAudio">
            {{ audioPlaying ? '停止试听' : '试听' }}
          </button>
        </view>
        <!-- 重新选择 / 更换素材入口 -->
        <button class="rechoose-btn" @tap="handleUpload">重新选择</button>
      </view>

      <view class="file-box" @tap="handleUpload">
        <image class="upload-icon" src="/static/images/upload.svg" mode="aspectFit" />
        <view class="file-copy">
          <text class="file-title">{{ uploadedName || currentMode.placeholder }}</text>
          <text class="file-desc">{{ currentMode.support }}</text>
        </view>
      </view>
      <view class="sample-row">
        <button v-for="sample in currentMode.samples" :key="sample" class="sample-item" @tap="handleSample(sample)">
          <image class="sample-icon" :src="iconMap[activeType]" mode="aspectFit" />
          <text class="sample-name">{{ sample }}</text>
        </button>
      </view>
    </view>

    <button class="analyze-btn" @tap="handleAnalyze">
      <image class="analyze-icon" src="/static/images/play-analysis.svg" mode="aspectFit" />
      <text>开始分析</text>
    </button>
    <text class="usage-note">仅展示前端 mock 结果，不上传真实内容。</text>
  </view>
</template>

<script>
export default {
  name: 'AnalysisUploadCard',
  props: {
    currentMode: { type: Object, required: true },
    activeType: { type: String, default: 'image' },
    inputText: { type: String, default: '' },
    uploadedName: { type: String, default: '' },
    uploadedPath: { type: String, default: '' },
    previewUrl: { type: String, default: '' }
  },
  emits: ['update:inputText', 'upload', 'sample', 'fill-sample', 'analyze'],
  data() {
    return {
      iconMap: {
        image: '/static/images/image-detect.svg',
        text: '/static/images/text-detect.svg',
        audio: '/static/images/audio-detect.svg',
        video: '/static/images/video-detect.svg'
      },
      audioCtx: null,        // 音频试听上下文（uni.createInnerAudioContext）
      audioPlaying: false    // 是否正在试听
    }
  },
  computed: {
    // 有素材（本地临时路径或上传回填的真实 URL）即显示预览区
    previewVisible() {
      return !!(this.uploadedPath || this.previewUrl)
    },
    // 预览地址：优先上传成功后的真实 URL；未上传时用本地临时路径（不经后端、真机立即可见）
    previewSrc() {
      return this.previewUrl || this.uploadedPath
    }
  },
  beforeDestroy() {
    // 页面离开时销毁音频上下文，避免后台持续播放
    if (this.audioCtx) {
      this.audioCtx.destroy()
      this.audioCtx = null
      this.audioPlaying = false
    }
  },
  methods: {
    handleInput(event) {
      this.$emit('update:inputText', event.detail.value)
    },
    handleUpload() {
      this.$emit('upload')
    },
    handleSample(sample) {
      this.$emit('sample', sample)
    },
    handleFillSample() {
      this.$emit('fill-sample')
    },
    handleAnalyze() {
      this.$emit('analyze')
    },
    /* ---------- 素材预览 ---------- */
    previewImage() {
      if (!this.previewSrc) return
      uni.previewImage({ urls: [this.previewSrc], current: this.previewSrc })
    },
    toggleAudio() {
      if (!this.previewSrc) return
      if (this.audioPlaying) {
        // 正在播放 → 停止
        if (this.audioCtx) this.audioCtx.pause()
        this.audioPlaying = false
        return
      }
      // 首次点击创建音频上下文（uni.createInnerAudioContext）
      if (!this.audioCtx) {
        this.audioCtx = uni.createInnerAudioContext()
        this.audioCtx.onEnded(() => {
          this.audioPlaying = false
        })
        this.audioCtx.onStop(() => {
          this.audioPlaying = false
        })
        this.audioCtx.onError(() => {
          this.audioPlaying = false
          uni.showToast({ title: '音频试听失败', icon: 'none' })
        })
      }
      this.audioCtx.src = this.previewSrc
      this.audioCtx.play()
      this.audioPlaying = true
    }
  }
}
</script>

<style scoped>
.analysis-upload-card {
  margin-top: 22rpx;
  padding: 32rpx;
  border-radius: 60rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.upload-head {
  display: flex;
  gap: 24rpx;
  align-items: center;
  padding: 8rpx 4rpx 30rpx;
}

.mode-large-icon {
  width: 104rpx;
  height: 104rpx;
  flex: 0 0 104rpx;
}

.upload-copy {
  flex: 1;
  min-width: 0;
}

.upload-kicker,
.upload-title,
.upload-desc {
  display: block;
}

.upload-kicker {
  align-self: flex-start;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  color: #16734b;
  background: #edf9f3;
  font-size: 22rpx;
  font-weight: 850;
}

.upload-title {
  margin-top: 16rpx;
  color: #162436;
  font-size: 38rpx;
  line-height: 1.2;
  font-weight: 940;
  letter-spacing: -1rpx;
}

.upload-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.45;
}

.text-panel,
.file-panel {
  margin-top: 2rpx;
}

.text-input {
  width: 100%;
  min-height: 260rpx;
  padding: 28rpx;
  border-radius: 36rpx;
  color: #162436;
  background: #f7faff;
  border: 2rpx solid rgba(40, 104, 216, 0.1);
  font-size: 28rpx;
  line-height: 1.55;
}

.text-tools {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16rpx;
}

.text-count {
  color: #9ba9b7;
  font-size: 23rpx;
  font-weight: 650;
}

.sample-link {
  min-height: 52rpx;
  margin: 0;
  padding: 0 20rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 24rpx;
  font-weight: 850;
  line-height: 52rpx;
}

.sample-link::after {
  border: 0;
}

/* ---------- 选中素材预览区 ---------- */
.preview-area {
  margin-bottom: 18rpx;
  padding: 24rpx;
  border-radius: 36rpx;
  background: #f7faff;
  border: 2rpx solid rgba(40, 104, 216, 0.12);
}

.preview-head {
  margin-bottom: 16rpx;
}

.preview-title {
  display: block;
  color: #16734b;
  font-size: 24rpx;
  font-weight: 920;
}

.preview-image {
  display: block;
  width: 100%;
  height: 340rpx;
  border-radius: 28rpx;
  background: #ffffff;
}

.preview-video {
  display: block;
  width: 100%;
  height: 320rpx;
  border-radius: 28rpx;
  background: #000000;
}

.preview-audio {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  min-height: 120rpx;
  padding: 22rpx 24rpx;
  border-radius: 28rpx;
  background: #ffffff;
}

.audio-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #304257;
  font-size: 28rpx;
  font-weight: 800;
}

.audio-btn {
  flex: 0 0 auto;
  min-height: 64rpx;
  margin: 0;
  padding: 0 30rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 26rpx;
  font-weight: 850;
  line-height: 64rpx;
}

.audio-btn.playing {
  color: #ffffff;
  background: #d8482e;
}

.audio-btn::after {
  border: 0;
}

.rechoose-btn {
  min-height: 64rpx;
  margin-top: 16rpx;
  margin-left: 0;
  margin-right: 0;
  border-radius: 999rpx;
  color: #6e7f91;
  background: #eef2f7;
  font-size: 25rpx;
  font-weight: 800;
  line-height: 64rpx;
}

.rechoose-btn::after {
  border: 0;
}

.file-box {
  display: flex;
  align-items: center;
  gap: 24rpx;
  min-height: 190rpx;
  padding: 28rpx;
  border-radius: 40rpx;
  background: #f7faff;
  border: 3rpx dashed rgba(40, 104, 216, 0.22);
}

.upload-icon {
  width: 96rpx;
  height: 96rpx;
  flex: 0 0 96rpx;
}

.file-copy {
  flex: 1;
  min-width: 0;
}

.file-title,
.file-desc {
  display: block;
}

.file-title {
  color: #162436;
  font-size: 31rpx;
  line-height: 1.3;
  font-weight: 920;
}

.file-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.4;
}

.sample-row {
  display: flex;
  gap: 14rpx;
  margin-top: 18rpx;
}

.sample-item {
  flex: 1;
  min-width: 0;
  min-height: 128rpx;
  margin: 0;
  padding: 18rpx 8rpx;
  border-radius: 30rpx;
  background: #fbfcfe;
  border: 2rpx solid rgba(42, 69, 96, 0.1);
  line-height: 1;
}

.sample-item::after {
  border: 0;
}

.sample-icon {
  width: 54rpx;
  height: 54rpx;
  margin: 0 auto;
}

.sample-name {
  display: block;
  margin-top: 10rpx;
  color: #304257;
  font-size: 22rpx;
  line-height: 1.2;
  font-weight: 800;
}

.analyze-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14rpx;
  min-height: 96rpx;
  margin-top: 28rpx;
  margin-left: 0;
  margin-right: 0;
  border-radius: 34rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 30rpx;
  font-weight: 920;
  box-shadow: 0 24rpx 48rpx rgba(40, 104, 216, 0.2);
  line-height: 96rpx;
}

.analyze-btn::after {
  border: 0;
}

.analyze-icon {
  width: 42rpx;
  height: 42rpx;
}

.usage-note {
  display: block;
  margin-top: 16rpx;
  color: #9ba9b7;
  font-size: 23rpx;
  line-height: 1.4;
  text-align: center;
}
</style>

