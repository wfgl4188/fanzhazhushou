<template>
  <view class="learn-page safe-area-bottom" :class="uiModeClass">
    <view class="learn-glow glow-blue"></view>
    <view class="learn-glow glow-green"></view>

    <view class="learn-header">
      <view class="brand-row">
        <image class="brand-logo" src="/static/images/logo-shield.svg" mode="aspectFit" />
        <view class="brand-copy">
          <text class="page-title">学习中心</text>
          <text class="page-subtitle">每天学一点，遇到诈骗不慌张</text>
        </view>
      </view>
      <view class="streak-badge">
        <text class="streak-num">3</text>
        <text class="streak-text">天连续学习</text>
      </view>
    </view>

    <view class="hero-card">
      <view class="hero-copy">
        <text class="hero-kicker">今日反诈提醒</text>
        <text class="hero-title">骗子常用“客服退款 + 验证码”制造紧迫感</text>
        <text class="hero-desc">先停一下，通过官方 App 或 96110 核实，再决定下一步。</text>
        <button class="hero-button" @tap="startLearning">
          <image class="hero-button-icon" src="/static/images/play-lesson.svg" mode="aspectFit" />
          <text>开始学习</text>
        </button>
      </view>
      <image class="hero-robot" src="/static/images/robot-ai.svg" mode="aspectFit" />
    </view>

    <view class="learning-path">
      <view class="path-card knowledge" @tap="tapAction({ title: '诈骗知识' })">
        <image class="path-icon" src="/static/images/knowledge.svg" mode="aspectFit" />
        <view class="path-copy">
          <text class="path-title">诈骗知识</text>
          <text class="path-desc">认识常见套路，知道哪些信号要警惕。</text>
        </view>
        <text class="path-link">去了解</text>
      </view>

      <view class="path-card classroom" @tap="tapAction({ title: '安全课堂' })">
        <image class="path-icon" src="/static/images/classroom.svg" mode="aspectFit" />
        <view class="path-copy">
          <text class="path-title">安全课堂</text>
          <text class="path-desc">用短课程学习核实身份、保护验证码。</text>
        </view>
        <text class="path-link">去学习</text>
      </view>

      <view class="path-card quiz" @tap="tapAction({ title: '答题训练' })">
        <image class="path-icon" src="/static/images/quiz.svg" mode="aspectFit" />
        <view class="path-copy">
          <text class="path-title">答题训练</text>
          <text class="path-desc">通过情景题练习判断，巩固防骗习惯。</text>
        </view>
        <text class="path-link">去练习</text>
      </view>
    </view>

    <view class="section-head">
      <view>
        <text class="section-title-text">安全课堂</text>
        <text class="section-subtitle">适合今天学习的 3 分钟课程</text>
      </view>
      <text class="section-link">更多</text>
    </view>

    <view class="lesson-list">
      <view v-for="lesson in lessons" :key="lesson.id" class="lesson-card" @tap="openLesson(lesson)">
        <image class="lesson-icon" src="/static/images/play-lesson.svg" mode="aspectFit" />
        <view class="lesson-main">
          <view class="lesson-top">
            <text class="lesson-title">{{ lesson.title }}</text>
            <text class="lesson-duration">{{ lesson.duration }}</text>
          </view>
          <text class="lesson-desc">{{ lesson.desc }}</text>
          <view class="lesson-meta">
            <text class="lesson-tag">{{ lesson.tag }}</text>
            <text class="lesson-people">{{ lesson.learners }}</text>
          </view>
        </view>
      </view>
    </view>

    <view class="quiz-card" @tap="tapAction({ title: '答题训练' })">
      <view class="quiz-head">
        <image class="quiz-icon" src="/static/images/quiz.svg" mode="aspectFit" />
        <view class="quiz-copy">
          <text class="quiz-title">今日答题训练</text>
          <text class="quiz-desc">{{ quizDesc }}</text>
        </view>
      </view>
      <view class="quiz-progress">
        <view class="progress-track">
          <view class="progress-fill" :style="{ width: quizProgressPercent + '%' }"></view>
        </view>
        <text class="progress-text">{{ quizProgressText }}</text>
      </view>
      <button class="quiz-button">继续答题</button>
    </view>
  </view>
</template>

<script>
import { learnApi } from '../../common/api.js'
import { adaptCourse, formatCount } from '../../common/adapter.js'

export default {
  name: 'LearnPage',
  data() {
    return {
      courses: [],
      quizStats: null,
      loading: false
    }
  },
  computed: {
    lessons() {
      return this.courses.filter((c) => c.type !== 'quiz' || !c.type)
    },
    quizCourses() {
      return this.courses.filter((c) => c.type === 'quiz')
    },
    quizProgressText() {
      const s = this.quizStats
      if (s && s.answeredCount > 0) {
        return `已完成 ${s.completedCourses}/${s.totalCourses}`
      }
      return '开始你的第一次答题'
    },
    quizProgressPercent() {
      const s = this.quizStats
      if (s && s.totalCourses > 0) {
        return Math.round(s.completedCourses * 100 / s.totalCourses)
      }
      return 0
    },
    quizDesc() {
      const s = this.quizStats
      if (s && s.answeredCount > 0) {
        const acc = s.quizAccuracy || 0
        return `已答 ${s.answeredCount} 题，正确率 ${acc}%。继续练习识别可疑链接和冒充客服。`
      }
      return '通过情景题练习判断，巩固防骗习惯。'
    }
  },
  onLoad() {
    this.loadData()
  },
  methods: {

    /* ---------- 数据加载 ---------- */

    async loadData() {
      this.loading = true
      try {
        // 并行加载课程列表和学习进度
        const [courseData, progressData] = await Promise.all([
          learnApi.courses({ pageSize: 20 }),
          learnApi.progress()
        ])
        if (courseData && courseData.list) {
          this.courses = courseData.list.map((item) => adaptCourse(item))
        }
        if (progressData) {
          this.quizStats = progressData
        }
      } catch (_e) {
        // 错误已在 request.js 统一处理
        // 课程列表为空时展示初始状态
      } finally {
        this.loading = false
      }
    },

    /* ---------- 操作 ---------- */

    startLearning() {
      // 滚动到课程列表
      uni.showToast({ title: '向下滑动查看课程', icon: 'none' })
    },

    tapAction(action) {
      const map = {
        '诈骗知识': 'course',
        '安全课堂': 'course',
        '答题训练': 'quiz'
      }
      const type = map[action.title]
      if (type === 'quiz') {
        const quiz = this.quizCourses[0]
        if (quiz) {
          uni.showToast({ title: `推荐：${quiz.title}`, icon: 'none' })
          return
        }
      }
      uni.showToast({ title: action.title + '课程即将上线', icon: 'none' })
    },

    openLesson(lesson) {
      const chapterInfo = lesson.chapterCount ? `\n共 ${lesson.chapterCount} 个章节` : ''
      const quizInfo = lesson.quizCount ? `\n配套 ${lesson.quizCount} 道练习题` : ''
      uni.showModal({
        title: lesson.title,
        content: `${lesson.desc}${chapterInfo}${quizInfo}\n\n你将学到：识别风险信号、核实官方渠道、保护验证码。`,
        showCancel: false,
        confirmText: '知道了'
      })
    }
  }
}
</script>

<style scoped>
.learn-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 28rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 44%, #ffffff 100%);
}

.learn-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.glow-blue {
  top: -210rpx;
  right: -170rpx;
  width: 520rpx;
  height: 520rpx;
  background: radial-gradient(circle, rgba(40, 104, 216, 0.14) 0%, rgba(40, 104, 216, 0.05) 48%, rgba(40, 104, 216, 0) 72%);
}

.glow-green {
  left: -220rpx;
  top: 360rpx;
  width: 430rpx;
  height: 430rpx;
  background: radial-gradient(circle, rgba(34, 165, 111, 0.1) 0%, rgba(34, 165, 111, 0.04) 48%, rgba(34, 165, 111, 0) 72%);
}

.learn-header,
.hero-card,
.learning-path,
.section-head,
.lesson-list,
.quiz-card {
  position: relative;
  z-index: 1;
}

.learn-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 6rpx 0 24rpx;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex: 1;
  min-width: 0;
}

.brand-logo {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.brand-copy {
  flex: 1;
  min-width: 0;
}

.page-title,
.page-subtitle,
.streak-num,
.streak-text,
.hero-kicker,
.hero-title,
.hero-desc,
.path-title,
.path-desc,
.path-link,
.section-title-text,
.section-subtitle,
.lesson-title,
.lesson-desc,
.lesson-tag,
.lesson-people,
.quiz-title,
.quiz-desc,
.progress-text {
  display: block;
}

.page-title {
  color: #162436;
  font-size: 38rpx;
  line-height: 1.18;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.page-subtitle {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.3;
}

.streak-badge {
  min-width: 132rpx;
  padding: 14rpx 16rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.84);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
  text-align: center;
  box-shadow: 0 14rpx 32rpx rgba(34, 61, 91, 0.06);
}

.streak-num {
  color: #2868d8;
  font-size: 34rpx;
  line-height: 1;
  font-weight: 950;
}

.streak-text {
  margin-top: 6rpx;
  color: #6e7f91;
  font-size: 20rpx;
  font-weight: 760;
}

.hero-card {
  display: flex;
  align-items: center;
  gap: 20rpx;
  min-height: 260rpx;
  padding: 30rpx;
  border-radius: 54rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f6f9ff 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.hero-copy {
  flex: 1;
  min-width: 0;
}

.hero-kicker {
  color: #16734b;
  font-size: 23rpx;
  font-weight: 880;
}

.hero-title {
  margin-top: 12rpx;
  color: #162436;
  font-size: 36rpx;
  line-height: 1.28;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.hero-desc {
  margin-top: 12rpx;
  color: #6e7f91;
  font-size: 25rpx;
  line-height: 1.44;
}

.hero-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  width: 190rpx;
  min-height: 68rpx;
  margin: 24rpx 0 0;
  padding: 0;
  border-radius: 999rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 25rpx;
  font-weight: 900;
  line-height: 68rpx;
  box-shadow: 0 18rpx 36rpx rgba(40, 104, 216, 0.2);
}

.hero-button::after,
.quiz-button::after {
  border: 0;
}

.hero-button-icon {
  width: 34rpx;
  height: 34rpx;
}

.hero-robot {
  width: 146rpx;
  height: 146rpx;
  flex: 0 0 146rpx;
  border-radius: 46rpx;
  filter: drop-shadow(0 16rpx 30rpx rgba(40, 104, 216, 0.12));
}

.learning-path {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
  margin-top: 24rpx;
}

.path-card {
  display: flex;
  align-items: center;
  gap: 20rpx;
  min-height: 142rpx;
  padding: 24rpx;
  border-radius: 42rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.07);
}

.path-card.knowledge {
  background: linear-gradient(135deg, #ffffff 0%, #f7faff 100%);
}

.path-card.classroom {
  background: linear-gradient(135deg, #ffffff 0%, #f5fbf8 100%);
}

.path-card.quiz {
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
}

.path-icon {
  width: 86rpx;
  height: 86rpx;
  flex: 0 0 86rpx;
}

.path-copy {
  flex: 1;
  min-width: 0;
}

.path-title {
  color: #162436;
  font-size: 31rpx;
  line-height: 1.22;
  font-weight: 940;
}

.path-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.42;
}

.path-link {
  flex: 0 0 auto;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 22rpx;
  font-weight: 860;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  margin: 36rpx 2rpx 18rpx;
}

.section-title-text {
  color: #162436;
  font-size: 34rpx;
  line-height: 1.2;
  font-weight: 950;
}

.section-subtitle {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  line-height: 1.3;
}

.section-link {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
}

.lesson-list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.lesson-card {
  display: flex;
  align-items: flex-start;
  gap: 18rpx;
  padding: 24rpx;
  border-radius: 40rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 16rpx 40rpx rgba(34, 61, 91, 0.06);
}

.lesson-icon {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.lesson-main {
  flex: 1;
  min-width: 0;
}

.lesson-top {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
}

.lesson-title {
  flex: 1;
  min-width: 0;
  color: #162436;
  font-size: 29rpx;
  line-height: 1.34;
  font-weight: 920;
}

.lesson-duration {
  flex: 0 0 auto;
  padding: 7rpx 12rpx;
  border-radius: 999rpx;
  color: #6e7f91;
  background: #f5f8fc;
  font-size: 21rpx;
  font-weight: 760;
}

.lesson-desc {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.46;
}

.lesson-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  margin-top: 16rpx;
}

.lesson-tag {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #edf4ff;
  color: #2868d8;
  font-size: 21rpx;
  font-weight: 860;
}

.lesson-people {
  color: #9ba9b7;
  font-size: 22rpx;
}

.quiz-card {
  margin-top: 24rpx;
  padding: 28rpx;
  border-radius: 46rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
  border: 2rpx solid rgba(217, 144, 34, 0.12);
  box-shadow: 0 20rpx 50rpx rgba(34, 61, 91, 0.07);
}

.quiz-head {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.quiz-icon {
  width: 88rpx;
  height: 88rpx;
  flex: 0 0 88rpx;
}

.quiz-copy {
  flex: 1;
  min-width: 0;
}

.quiz-title {
  color: #162436;
  font-size: 31rpx;
  line-height: 1.2;
  font-weight: 940;
}

.quiz-desc {
  margin-top: 9rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.42;
}

.quiz-progress {
  display: flex;
  align-items: center;
  gap: 16rpx;
  margin-top: 24rpx;
}

.progress-track {
  flex: 1;
  height: 14rpx;
  overflow: hidden;
  border-radius: 999rpx;
  background: #f1e6cf;
}

.progress-fill {
  width: 40%;
  height: 100%;
  border-radius: 999rpx;
  background: #d99022;
}

.progress-text {
  color: #93620f;
  font-size: 22rpx;
  font-weight: 850;
}

.quiz-button {
  min-height: 76rpx;
  margin: 24rpx 0 0;
  border-radius: 28rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 27rpx;
  font-weight: 920;
  line-height: 76rpx;
  box-shadow: 0 18rpx 36rpx rgba(40, 104, 216, 0.18);
}
</style>
