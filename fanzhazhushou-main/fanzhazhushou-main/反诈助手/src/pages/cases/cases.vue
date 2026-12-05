<template>
  <view class="news-page safe-area-bottom" :class="uiModeClass">
    <view class="news-glow glow-blue"></view>
    <view class="news-glow glow-warm"></view>

    <block v-if="!selectedArticle">
      <view class="page-head">
        <view class="head-copy">
          <text class="page-title">反诈资讯</text>
          <text class="page-desc">关注近期诈骗事件，学习如何避开新套路。</text>
        </view>
        <image class="head-icon" src="/static/images/logo-shield.svg" mode="aspectFit" />
      </view>

      <scroll-view scroll-x class="category-scroll" show-scrollbar="false">
        <view class="category-row">
          <button
            v-for="category in categories"
            :key="category"
            class="category-chip"
            :class="{ active: activeCategory === category }"
            @tap="activeCategory = category"
          >{{ category }}</button>
        </view>
      </scroll-view>

      <view v-if="featuredArticle" class="featured-card" @tap="openArticle(featuredArticle)">
        <image class="featured-image" :src="featuredArticle.image" mode="aspectFill" />
        <view class="featured-body">
          <view class="featured-meta">
            <text class="featured-tag">{{ featuredArticle.category }}</text>
            <text class="featured-time">{{ featuredArticle.time }}</text>
          </view>
          <text class="featured-title">{{ featuredArticle.title }}</text>
          <text class="featured-summary">{{ featuredArticle.summary }}</text>
        </view>
      </view>

      <view class="section-head">
        <view>
          <text class="section-title-text">资讯列表</text>
          <text class="section-subtitle">官方提醒、真实案例与防骗技巧</text>
        </view>
        <text class="section-count">{{ filteredArticles.length }}条</text>
      </view>

      <view class="article-list">
        <view v-for="article in listArticles" :key="article.id" class="article-item" @tap="openArticle(article)">
          <image class="article-thumb" :src="article.thumb" mode="aspectFill" />
          <view class="article-main">
            <text class="article-title">{{ article.title }}</text>
            <text class="article-summary">{{ article.summary }}</text>
            <view class="article-meta">
              <text class="article-source">{{ article.source }}</text>
              <text class="article-time">{{ article.time }}</text>
            </view>
          </view>
        </view>
      </view>
    </block>

    <block v-else>
      <view class="detail-nav">
        <button class="back-button" @tap="selectedArticle = null">
          <image class="back-icon" src="/static/images/back.svg" mode="aspectFit" />
        </button>
        <text class="detail-nav-title">资讯详情</text>
        <view class="nav-placeholder"></view>
      </view>

      <view class="article-detail">
        <text class="detail-category">{{ selectedArticle.category }}</text>
        <text class="detail-title">{{ selectedArticle.title }}</text>
        <view class="detail-meta">
          <text>{{ selectedArticle.source }}</text>
          <text>{{ selectedArticle.time }}</text>
        </view>
        <image class="detail-image" :src="selectedArticle.image" mode="aspectFill" />
        <text class="detail-lead">{{ selectedArticle.summary }}</text>

        <view class="detail-section">
          <text class="detail-section-title">正文</text>
          <rich-text :nodes="selectedArticle.body" class="detail-richtext"></rich-text>
        </view>

        <view class="detail-section" v-if="selectedArticle.process && selectedArticle.process !== selectedArticle.summary">
          <text class="detail-section-title">案例经过</text>
          <text class="detail-text">{{ selectedArticle.process }}</text>
        </view>

        <view class="detail-section analysis-section" v-if="selectedArticle.risks && selectedArticle.risks.length">
          <text class="detail-section-title">诈骗手法分析</text>
          <view v-for="risk in selectedArticle.risks" :key="risk" class="detail-line danger">
            <image class="line-icon" src="/static/images/risk-danger.svg" mode="aspectFit" />
            <text>{{ risk }}</text>
          </view>
        </view>

        <view class="detail-section advice-section" v-if="selectedArticle.advice && selectedArticle.advice.length">
          <text class="detail-section-title">防范建议</text>
          <view v-for="advice in selectedArticle.advice" :key="advice" class="detail-line safe">
            <image class="line-icon" src="/static/images/check.svg" mode="aspectFit" />
            <text>{{ advice }}</text>
          </view>
        </view>
      </view>
    </block>
  </view>
</template>

<script>
import { contentApi } from '../../common/api.js'
import { adaptArticle } from '../../common/adapter.js'

export default {
  name: 'CasesPage',
  data() {
    return {
      articles: [],
      categories: ['最新', '诈骗案例', '官方提醒', '防骗技巧'],
      activeCategory: '最新',
      selectedArticle: null,
      loading: false,
      page: 1,
      hasMore: true
    }
  },
  computed: {
    filteredArticles() {
      return this.articles
    },
    featuredArticle() {
      return this.articles[0] || null
    },
    listArticles() {
      return this.articles.slice(this.articles.length > 0 ? 1 : 0)
    }
  },
  watch: {
    activeCategory() {
      this.loadArticles(true)
    }
  },
  onLoad() {
    this.loadArticles(true)
  },
  onReachBottom() {
    this.loadArticles(false)
  },
  methods: {

    /* ---------- 数据加载 ---------- */

    async loadArticles(reset = false) {
      if (this.loading) return
      if (reset) {
        this.page = 1
        this.articles = []
        this.hasMore = true
      }
      if (!this.hasMore) return

      this.loading = true
      try {
        const params = { page: this.page, pageSize: 10 }
        // 分类映射到后端 type / category 参数
        if (this.activeCategory === '诈骗案例') {
          params.type = 'case'
        } else if (this.activeCategory !== '最新') {
          params.category = this.activeCategory
        }
        const data = await contentApi.articles(params)
        const adapted = (data.list || []).map((item) => adaptArticle(item))
        if (reset) {
          this.articles = adapted
        } else {
          this.articles = [...this.articles, ...adapted]
        }
        this.hasMore = this.articles.length < (data.total || 0)
        if (!reset) this.page++
      } catch (_e) {
        // 错误已在 request.js 统一处理
      } finally {
        this.loading = false
      }
    },

    async openArticle(article) {
      this.selectedArticle = article
      // 已有正文则无需重复加载
      if (article.body) return
      // 异步加载完整详情（含 HTML 正文）
      try {
        const data = await contentApi.articleDetail(article.id)
        if (data && data.article) {
          this.selectedArticle = adaptArticle(data.article, true)
        }
      } catch (_e) {
        // 列表数据已展示，忽略详情加载失败
      }
    }
  }
}
</script>

<style scoped>
.news-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 28rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 44%, #ffffff 100%);
}

.news-glow {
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

.glow-warm {
  left: -220rpx;
  top: 440rpx;
  width: 430rpx;
  height: 430rpx;
  background: radial-gradient(circle, rgba(217, 144, 34, 0.1) 0%, rgba(217, 144, 34, 0.04) 48%, rgba(217, 144, 34, 0) 72%);
}

.page-head,
.category-scroll,
.featured-card,
.section-head,
.article-list,
.detail-nav,
.article-detail {
  position: relative;
  z-index: 1;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 6rpx 0 22rpx;
}

.head-copy {
  flex: 1;
  min-width: 0;
}

.page-title,
.page-desc,
.featured-tag,
.featured-time,
.featured-title,
.featured-summary,
.section-title-text,
.section-subtitle,
.section-count,
.article-title,
.article-summary,
.article-source,
.article-time,
.detail-nav-title,
.detail-category,
.detail-title,
.detail-lead,
.detail-section-title,
.detail-text {
  display: block;
}

.page-title {
  color: #162436;
  font-size: 42rpx;
  line-height: 1.16;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.page-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.36;
}

.head-icon {
  width: 78rpx;
  height: 78rpx;
  flex: 0 0 78rpx;
}

.category-scroll {
  margin: 0 -28rpx 22rpx;
  white-space: nowrap;
}

.category-row {
  display: inline-flex;
  gap: 14rpx;
  padding: 0 28rpx 6rpx;
}

.category-chip {
  min-height: 66rpx;
  margin: 0;
  padding: 0 26rpx;
  border-radius: 999rpx;
  color: #6e7f91;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  font-size: 25rpx;
  font-weight: 860;
  line-height: 66rpx;
}

.category-chip::after,
.back-button::after {
  border: 0;
}

.category-chip.active {
  color: #ffffff;
  background: #2868d8;
  border-color: #2868d8;
  box-shadow: 0 16rpx 34rpx rgba(40, 104, 216, 0.18);
}

.featured-card {
  overflow: hidden;
  border-radius: 46rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.featured-image {
  width: 100%;
  height: 320rpx;
  background: #edf4ff;
}

.featured-body {
  padding: 26rpx;
}

.featured-meta,
.article-meta,
.detail-meta {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.featured-tag {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 21rpx;
  font-weight: 880;
}

.featured-time {
  color: #7b8b9f;
  font-size: 22rpx;
  font-weight: 720;
}

.featured-title {
  margin-top: 16rpx;
  color: #162436;
  font-size: 36rpx;
  line-height: 1.28;
  font-weight: 950;
}

.featured-summary {
  margin-top: 10rpx;
  color: #6e7f91;
  font-size: 25rpx;
  line-height: 1.46;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  margin: 34rpx 2rpx 18rpx;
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

.section-count {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
}

.article-list {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.article-item {
  display: flex;
  gap: 18rpx;
  padding: 22rpx;
  border-radius: 38rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 16rpx 40rpx rgba(34, 61, 91, 0.06);
}

.article-thumb {
  width: 178rpx;
  height: 126rpx;
  flex: 0 0 178rpx;
  border-radius: 28rpx;
  background: #edf4ff;
}

.article-main {
  flex: 1;
  min-width: 0;
}

.article-title {
  color: #162436;
  font-size: 29rpx;
  line-height: 1.3;
  font-weight: 930;
}

.article-summary {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.38;
}

.article-meta {
  justify-content: space-between;
  margin-top: 12rpx;
}

.article-source {
  color: #2868d8;
  font-size: 22rpx;
  font-weight: 820;
}

.article-time {
  color: #9ba9b7;
  font-size: 21rpx;
}

.detail-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding: 4rpx 0 24rpx;
}

.back-button,
.nav-placeholder {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.back-button {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0;
  padding: 0;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 12rpx 28rpx rgba(34, 61, 91, 0.06);
}

.back-icon {
  width: 38rpx;
  height: 38rpx;
}

.detail-nav-title {
  color: #162436;
  font-size: 32rpx;
  font-weight: 940;
}

.article-detail {
  padding: 30rpx;
  border-radius: 46rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.detail-category {
  display: inline-block;
  padding: 9rpx 16rpx;
  border-radius: 999rpx;
  color: #2868d8;
  background: #edf4ff;
  font-size: 22rpx;
  font-weight: 880;
}

.detail-title {
  margin-top: 18rpx;
  color: #162436;
  font-size: 40rpx;
  line-height: 1.28;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.detail-meta {
  margin-top: 14rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  font-weight: 720;
}

.detail-image {
  width: 100%;
  height: 300rpx;
  margin-top: 24rpx;
  border-radius: 34rpx;
  background: #edf4ff;
}

.detail-lead {
  margin-top: 22rpx;
  padding: 22rpx;
  border-radius: 28rpx;
  color: #304257;
  background: #f7faff;
  font-size: 26rpx;
  line-height: 1.54;
}

.detail-section {
  margin-top: 30rpx;
}

.detail-section-title {
  color: #162436;
  font-size: 31rpx;
  line-height: 1.2;
  font-weight: 950;
}

.detail-text {
  margin-top: 14rpx;
  color: #304257;
  font-size: 26rpx;
  line-height: 1.65;
}

.detail-richtext {
  margin-top: 14rpx;
  color: #304257;
  font-size: 26rpx;
  line-height: 1.65;
}

.analysis-section,
.advice-section {
  padding: 24rpx;
  border-radius: 32rpx;
}

.analysis-section {
  background: #fff8f8;
}

.advice-section {
  background: #f5fbf8;
}

.detail-line {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  margin-top: 16rpx;
  color: #304257;
  font-size: 25rpx;
  line-height: 1.48;
}

.line-icon {
  width: 32rpx;
  height: 32rpx;
  flex: 0 0 32rpx;
  margin-top: 2rpx;
}
</style>
