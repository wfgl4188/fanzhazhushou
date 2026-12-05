<template>
  <view class="guardian-page safe-area-bottom" :class="{ elder: isElder }">
    <view class="guardian-glow glow-blue"></view>
    <view class="guardian-glow glow-green"></view>

    <view class="page-head">
      <view class="head-copy">
        <text class="page-title">{{ pageTitle }}</text>
        <text class="page-desc">{{ pageDesc }}</text>
      </view>
      <view class="head-badge">
        <image class="head-badge-icon" src="/static/images/logo-shield.svg" mode="aspectFit" />
        <text class="head-badge-text">实时守护</text>
      </view>
    </view>

    <view class="status-card">
      <view class="status-main">
        <view class="status-icon-wrap safe">
          <image class="status-icon" src="/static/images/check.svg" mode="aspectFit" />
        </view>
        <view class="status-copy">
          <text class="status-kicker">{{ statusKicker }}</text>
          <text class="status-title">{{ statusTitle }}</text>
          <text class="status-desc">{{ statusDesc }}</text>
        </view>
      </view>
      <view class="score-pill" :class="{ muted: !hasScore }">
        <text class="score-value">{{ hasScore ? score : '--' }}</text>
        <text class="score-label">{{ hasScore ? '安全评分' : '待建立' }}</text>
      </view>
    </view>

    <!-- 待我确认的守护请求（他人申请守护我） -->
    <view v-if="pendingRequests.length" class="request-card">
      <view class="request-head">
        <text class="request-title">守护请求</text>
        <text class="request-badge">{{ pendingRequests.length }} 条待确认</text>
      </view>
      <view v-for="request in pendingRequests" :key="request.relationId" class="request-item">
        <view class="request-item-head">
          <view class="request-avatar">
            <text class="request-avatar-text">{{ request.avatar }}</text>
          </view>
          <view class="request-copy">
            <text class="request-name">{{ request.name }}</text>
            <text class="request-desc">申请成为你的守护人{{ request.relationLabel ? ' · ' + request.relationLabel : '' }}</text>
          </view>
        </view>
        <view class="request-actions">
          <button
            class="request-button primary"
            :disabled="respondingId === request.relationId"
            @tap="respondRequest(request, 'accept')"
          >接受</button>
          <button
            class="request-button ghost"
            :disabled="respondingId === request.relationId"
            @tap="respondRequest(request, 'reject')"
          >拒绝</button>
        </view>
      </view>
    </view>

    <!-- 我作为被守护人：守护我的人（可解除绑定） -->
    <view v-if="activeGuardians.length" class="guardian-list-card">
      <view class="guardian-list-head">
        <text class="guardian-list-title">我的守护人</text>
        <text class="guardian-list-count">{{ activeGuardians.length }} 位</text>
      </view>
      <view v-for="guardian in activeGuardians" :key="guardian.relationId" class="guardian-item">
        <view class="guardian-item-copy">
          <text class="guardian-item-name">{{ guardian.name }}</text>
          <text class="guardian-item-desc">{{ guardian.relationLabel || '守护进行中' }}</text>
        </view>
        <text class="guardian-item-remove" @tap="unbindRelation(guardian)">解除</text>
      </view>
    </view>

    <block v-if="isGuardian">
      <FamilyMemberStatus
        :members="members"
        :selected-id="selectedMember && selectedMember.id"
        @select="selectMember"
        @add="addMember"
      />
      <FamilyRiskAlert v-if="familyAlert" :alert="familyAlert" @open="showFamilyAlert" />
    </block>

    <!-- 已生效关系：解除绑定入口 -->
    <view v-if="isGuardian && selectedMember && selectedMember.bindStatus === 'active'" class="member-actions">
      <button class="member-action-button" @tap="unbindSelected">解除与「{{ selectedMember.name }}」的守护关系</button>
    </view>

    <view v-if="isGuardian && activeWardCount > 0" class="guardian-workflow-card">
      <view class="workflow-head">
        <text class="workflow-title">监护处理闭环</text>
        <text class="workflow-badge">已获家人授权</text>
      </view>
      <view class="workflow-list">
        <view v-for="step in guardianSteps" :key="step.title" class="workflow-item">
          <text class="workflow-num">{{ step.num }}</text>
          <view class="workflow-copy">
            <text class="workflow-item-title">{{ step.title }}</text>
            <text class="workflow-item-desc">{{ step.desc }}</text>
          </view>
        </view>
      </view>
      <view class="workflow-actions">
        <button class="workflow-button primary" @tap="contactFamily">提醒家人</button>
        <button class="workflow-button ghost" @tap="openGuardianGuide">处理建议</button>
      </view>
      <text class="privacy-note">仅展示授权家人的风险摘要，不展示完整聊天隐私。</text>
    </view>

    <!-- 订阅消息预警额度池 -->
    <view v-if="quotaVisible" class="quota-card">
      <view class="quota-copy">
        <text class="quota-title">预警推送额度</text>
        <text class="quota-desc">{{ quotaDesc }}</text>
      </view>
      <view class="quota-right">
        <text class="quota-value" :class="quotaLevel">{{ quotaRemaining }}</text>
        <button class="quota-button" @tap="authorizeQuota">批量授权</button>
      </view>
    </view>

    <view v-if="!isGuardian" class="role-helper-card">
      <view class="role-helper-copy">
        <text class="role-helper-title">{{ helperTitle }}</text>
        <text class="role-helper-desc">{{ helperDesc }}</text>
      </view>
      <button class="role-helper-button" @tap="goRole">切换身份</button>
    </view>

    <!-- 预警入口：监护人 scope=guardian（guardian_alerts），被守护人 scope=ward（alert_records） -->
    <block v-if="alertEntryVisible">
      <view class="section-head compact-head">
        <view>
          <text class="section-title-text">预警记录</text>
          <text class="section-subtitle">{{ isGuardian ? '家人命中风险的处置提醒' : '家人为你开启的守护提醒' }}</text>
        </view>
        <text class="section-link" @tap="goAlerts">查看全部</text>
      </view>

      <view class="alert-entry-card" @tap="goAlerts">
        <view class="alert-entry-left">
          <image class="alert-entry-icon" src="/static/images/alert.svg" mode="aspectFit" />
          <view class="alert-entry-copy">
            <text class="alert-entry-title">{{ alertEntryTitle }}</text>
            <text class="alert-entry-desc">{{ alertEntryDesc }}</text>
          </view>
        </view>
        <view class="alert-entry-right">
          <text v-if="alertUnread > 0" class="alert-entry-badge">{{ alertUnread }}</text>
          <text class="alert-entry-link">查看</text>
        </view>
      </view>
    </block>

    <view class="section-head">
      <view>
        <text class="section-title-text">风险提醒</text>
        <text class="section-subtitle">{{ isGuardian ? '家人的最新风险动态' : '最近发现的可疑内容' }}</text>
      </view>
      <text class="section-link" @tap="goRiskList">全部记录</text>
    </view>

    <view v-if="latestRisk" class="recent-alert-card" @tap="goRiskDetail">
      <view class="recent-alert-left">
        <image class="recent-alert-icon" :src="latestRisk.icon" mode="aspectFit" />
        <view class="recent-alert-copy">
          <text class="recent-alert-title">{{ latestRisk.title }}</text>
          <text class="recent-alert-time">{{ latestRisk.time }}</text>
        </view>
      </view>
      <text class="risk-status pending">{{ latestRisk.badge }}</text>
    </view>

    <view v-else class="empty-card">
      <text class="empty-text">暂无风险提醒，检测到可疑内容后会在这里展示。</text>
    </view>

    <view class="section-head compact-head">
      <view>
        <text class="section-title-text">风险记录</text>
        <text class="section-subtitle">短信、电话、链接与二维码历史风险</text>
      </view>
    </view>

    <view class="record-list">
      <view v-for="item in riskRecords" :key="item.id" class="record-item" @tap="goRecord">
        <image class="record-icon" :src="item.icon" mode="aspectFit" />
        <view class="record-main">
          <view class="record-top">
            <text class="record-title">{{ item.title }}</text>
            <text class="record-level" :class="item.theme">{{ item.risk }}</text>
          </view>
          <text class="record-desc">{{ item.desc }}</text>
        </view>
      </view>
      <view v-if="!riskRecords.length" class="empty-card">
        <text class="empty-text">暂无风险记录，可在「分析」页检测可疑短信、链接或二维码。</text>
      </view>
    </view>

    <view v-if="latestAdvice" class="ai-advice-card">
      <view class="ai-advice-head">
        <image class="ai-icon" src="/static/images/robot-ai.svg" mode="aspectFit" />
        <view class="ai-title-wrap">
          <text class="ai-title">AI分析建议</text>
          <text class="ai-subtitle">根据最近一次风险检测生成</text>
        </view>
      </view>
      <text class="ai-advice-text">{{ latestAdvice }}</text>
      <view class="advice-action-row">
        <button class="advice-button primary" @tap="goRiskDetail">查看风险详情</button>
        <button v-if="isElder" class="advice-button ghost" @tap="contactFamily">联系家人</button>
      </view>
    </view>

    <FamilySafetyRecords v-if="isGuardian && selectedMember" :member="selectedMember" />
  </view>
</template>

<script>
import FamilyMemberStatus from '../../components/FamilyMemberStatus.vue'
import FamilyRiskAlert from '../../components/FamilyRiskAlert.vue'
import FamilySafetyRecords from '../../components/FamilySafetyRecords.vue'
import { guardianApi, userApi, detectionApi } from '../../common/api.js'
import { adaptWardMember, adaptDetectionList, buildFamilyAlert } from '../../common/adapter.js'
import { getStoredRole } from '../../utils/auth.js'

export default {
  name: 'GuardianPage',
  components: {
    FamilyMemberStatus,
    FamilyRiskAlert,
    FamilySafetyRecords
  },
  data() {
    return {
      role: 'normal',
      loading: false,
      // 我守护的家人（后端 wards）
      members: [],
      selectedMember: null,
      familyAlert: null,
      // 守护我的人（后端 guardians）与待我确认的守护请求（后端 pendingRequests）
      guardians: [],
      pendingRequests: [],
      wardCount: 0,
      guardianCount: 0,
      respondingId: '',
      // 安全评分：来自 /user/profile，未建立评分时保持 null（不再展示硬编码分数）
      score: null,
      // 家人预警（guardian_alerts）与未读数
      alerts: [],
      alertUnread: 0,
      // 订阅消息预警额度池（/user/subscribe-quota），null 表示接口暂不可用
      quota: null,
      // 订阅消息模板 ID：需在微信公众平台申请后填入，为空时"批量授权"提示未配置
      quotaTemplateIds: [],
      // 检测记录（/detection/records）：驱动风险记录与 AI 分析建议
      riskRecords: [],
      latestDetection: null,
      guardianSteps: [
        { num: '1', title: 'AI 发现风险', desc: '识别转账、验证码、陌生链接等高危信号' },
        { num: '2', title: '提醒家人暂停', desc: '先阻断操作，再查看风险原因' },
        { num: '3', title: '官方渠道核实', desc: '必要时拨打 96110 或平台官方电话' }
      ]
    }
  },
  computed: {
    /** 已生效的家人数量（我守护的人） */
    activeWardCount() {
      return this.members.filter((m) => m.bindStatus === 'active').length
    },
    /** 已生效的守护人（守护我的人） */
    activeGuardians() {
      return this.guardians.filter((g) => g.bindStatus === 'active')
    },
    /**
     * 守护页四态：
     *  pendingRequest（有待我确认的守护请求）/ bound（我已守护家人）/
     *  pendingBind（我已发起绑定，等待对方同意）/ none（暂无守护关系）
     */
    guardianState() {
      if (this.pendingRequests.length) return 'request_in'
      if (this.activeWardCount > 0) return 'bound'
      if (this.members.some((m) => m.bindStatus === 'pending')) return 'request_out'
      return 'none'
    },
    hasScore() {
      return this.score !== null && this.score !== undefined
    },
    statusKicker() {
      if (this.isGuardian) {
        if (this.guardianState === 'request_in') return '待确认请求'
        if (this.guardianState === 'request_out') return '等待家人确认'
        if (this.guardianState === 'none') return '守护状态'
        return '当前安全等级'
      }
      if (this.activeGuardians.length) return '家人守护中'
      return '当前安全等级'
    },
    /** 预警推送额度条：仅"已守护家人"且额度接口可用时展示（接口异常时整体隐藏，不阻断主流程） */
    quotaVisible() {
      return this.isGuardian && this.activeWardCount > 0 && this.quota !== null && this.quota !== undefined
    },
    quotaRemaining() {
      return this.quota === null || this.quota === undefined ? '--' : this.quota
    },
    quotaDesc() {
      if (this.quota === 0) return '额度已用尽，点击「批量授权」重新获取推送额度'
      if (this.quota === 1) return '仅剩 1 条推送额度，建议批量授权'
      return `剩余 ${this.quota} 条推送额度，可随时提醒家人`
    },
    quotaLevel() {
      if (this.quota === 0) return 'empty'
      if (this.quota === 1) return 'warn'
      return 'normal'
    },
    /** 预警入口：无任何预警数据时不展示空入口 */
    alertEntryVisible() {
      if (this.alerts.length > 0 || this.alertUnread > 0) return true
      if (this.isGuardian) return false
      return this.activeGuardians.length > 0
    },
    alertEntryTitle() {
      if (this.isGuardian) {
        return this.alertUnread > 0 ? `${this.alertUnread} 条家人预警待处理` : '家人预警'
      }
      return '我的预警'
    },
    alertEntryDesc() {
      if (this.isGuardian) {
        const latest = this.alerts[0]
        if (!latest) return '家人命中风险后会在这里提醒你'
        return `${latest.wardName || '家人'} · ${latest.fraudType || latest.riskLabel || '风险提醒'}`
      }
      return '查看家人为你开启的守护提醒'
    },
    /** 风险提醒卡：监护人取最新家人预警，其他角色取最近一次中高风险检测 */
    latestRisk() {
      if (this.isGuardian) {
        const alert = this.alerts[0]
        if (alert) {
          return {
            icon: '/static/images/risk-sms.svg',
            title: `${alert.wardName || '家人'}：${alert.fraudType || alert.riskLabel || '风险预警'}`,
            time: alert.createdAt || '',
            badge: alert.statusLabel || '待处理',
            action: 'alert'
          }
        }
      }
      const record = this.latestDetection
      if (!record) return null
      return {
        icon: this.recordIcon(record.type),
        title: record.title,
        time: record.time,
        badge: record.risk,
        action: 'record'
      }
    },
    /** AI 分析建议：取最近一次中高风险检测的结论 */
    latestAdvice() {
      const record = this.latestDetection
      if (!record) return ''
      const result = record.result || {}
      return result.summary || (result.advices && result.advices[0]) || ''
    },
    isGuardian() {
      return this.role === 'guardian'
    },
    isElder() {
      return this.role === 'elder'
    },
    pageTitle() {
      if (this.isGuardian) return '家庭守护'
      if (this.isElder) return '安全提醒'
      return '个人守护'
    },
    pageDesc() {
      if (this.isGuardian) return '查看家人风险、提醒暂停操作，并完成核实闭环。'
      if (this.isElder) return '只看重要提醒，不确定就联系家人。'
      return '你的安全状态中心，及时查看风险与 AI 建议。'
    },
    statusTitle() {
      if (this.isGuardian) {
        if (this.guardianState === 'request_in') return '有待确认的守护请求'
        if (this.guardianState === 'request_out') return '等待家人同意'
        if (this.guardianState === 'none') return '尚未绑定家人'
        return '家人整体安全'
      }
      if (this.activeGuardians.length) return '家人正在守护你'
      return '今日安全'
    },
    statusDesc() {
      if (this.isGuardian) {
        if (this.guardianState === 'request_in') {
          return `${this.pendingRequests.length} 位家人申请成为你的被守护人，确认后即可接收风险预警`
        }
        if (this.guardianState === 'request_out') return '绑定请求已发送，等待对方在守护页确认'
        const activeCount = this.activeWardCount
        const warningCount = this.members.filter((m) => m.bindStatus === 'active' && m.statusLevel === 'warning').length
        if (activeCount === 0) return '暂无绑定家人，点击下方"添加"发起守护'
        if (warningCount > 0) return `已守护 ${activeCount} 位家人，${warningCount} 条风险待确认`
        return `已守护 ${activeCount} 位家人，当前全部安全`
      }
      if (this.activeGuardians.length) return `已由 ${this.activeGuardians.length} 位家人守护，命中风险会推送预警`
      if (this.pendingRequests.length) return '有家人申请守护你，确认后即可生效'
      if (this.isElder) return 'AI 正在帮你留意可疑消息，不确定就联系家人'
      return 'AI 已就绪，检测到可疑内容会及时提醒你'
    },
    helperTitle() {
      return this.isElder ? '想让家人一起守护你？' : '需要守护家人吗？'
    },
    helperDesc() {
      return this.isElder ? '切换到监护人模式后，家人可接收风险提醒。' : '监护人模式可查看授权家人的风险提醒和处理建议。'
    }
  },
  onShow() {
    this.role = getStoredRole() || 'normal'
    this.loadGuardianData()
    this.loadScore()
    this.loadAlerts()
    this.loadQuota()
    this.loadRecords()
  },
  methods: {

    /* ---------- 数据加载 ---------- */

    async loadGuardianData() {
      this.loading = true
      try {
        const data = await guardianApi.relations()
        if (data) {
          // 我守护的家人：适配 wards → members（含 bindStatus：active / pending / rejected）
          this.members = (data.wards || []).map(adaptWardMember).filter(Boolean)
          // 守护我的人 + 待我确认的守护请求（此前页面未消费，导致"他人申请守护我"不可见）
          this.guardians = (data.guardians || []).map((item) => this.mapRelation(item, 'active')).filter(Boolean)
          this.pendingRequests = (data.pendingRequests || []).map((item) => this.mapRelation(item, 'pending')).filter(Boolean)
          this.wardCount = Number(data.wardCount) || 0
          this.guardianCount = Number(data.guardianCount) || 0
          // 默认选中第一个已生效成员（未生效关系不参与风险详情展示）
          if (!this.selectedMember || !this.members.find((m) => m.id === this.selectedMember.id)) {
            this.selectedMember = this.members.find((m) => m.bindStatus === 'active') || null
          }
          // 从已生效的 ward 数据构建家庭风险提醒
          this.familyAlert = buildFamilyAlert(this.members.filter((m) => m.bindStatus === 'active'))
        }
      } catch (_e) {
        // 错误已在 request.js 统一处理；未登录或网络异常时保持空状态
        this.members = []
        this.guardians = []
        this.pendingRequests = []
        this.familyAlert = null
      } finally {
        this.loading = false
      }
    },

    /** 规范化 guardians / pendingRequests 条目（后端可能直接返回关系对象或嵌套用户对象） */
    mapRelation(raw, defaultStatus = 'active') {
      if (!raw) return null
      const source = raw.guardian || raw.ward || raw.user || raw
      return {
        relationId: source.relationId !== undefined ? source.relationId : raw.relationId,
        id: source.id !== undefined ? source.id : raw.id,
        name: source.name || source.nickname || raw.name || '家人',
        avatar: source.avatar || raw.avatar || '家',
        relationLabel: source.relationLabel || raw.relationLabel || '',
        bindStatus: source.bindStatus || raw.bindStatus || defaultStatus
      }
    },

    /** 安全评分（/user/profile）：未建立评分时保持 null，不展示硬编码分数 */
    async loadScore() {
      try {
        const data = await userApi.profile({ silent: true })
        const total = data && data.scores ? Number(data.scores.total) : 0
        this.score = total > 0 ? Math.round(total) : null
      } catch (_e) {
        this.score = null
      }
    },

    /** 预警数据：监护人视角 /guardian/alerts（guardian_alerts），被守护人视角 /user/alerts（alert_records），两侧不混用 */
    async loadAlerts() {
      try {
        const data = this.isGuardian
          ? await guardianApi.alerts({ page: 1, pageSize: 5 })
          : await userApi.myAlerts({ page: 1, pageSize: 5 })
        this.alerts = (data && data.list) || []
        this.alertUnread = (data && data.unread) || 0
      } catch (_e) {
        this.alerts = []
        this.alertUnread = 0
      }
    },

    /** 订阅消息额度池（/user/subscribe-quota），接口不可用时降级为空展示 */
    async loadQuota() {
      try {
        const data = await userApi.subscribeQuota()
        const source = (data && (data.subscribeQuota || data.sub_msg_quota)) || null
        const raw = source && (source.risk_alert !== undefined ? source.risk_alert : source.riskAlert)
        this.quota = raw === undefined || raw === null ? null : Number(raw) || 0
      } catch (_e) {
        this.quota = null
      }
    },

    /** 检测记录（/detection/records）：驱动"风险记录"列表与"AI 分析建议" */
    async loadRecords() {
      try {
        const data = await detectionApi.records({ page: 1, pageSize: 5 })
        const items = adaptDetectionList((data && data.list) || [])
        this.riskRecords = items.slice(0, 4).map((item) => ({
          id: item.id,
          icon: this.recordIcon(item.type),
          title: item.title,
          risk: item.risk,
          theme: item.theme,
          desc: item.result.summary || (item.result.advices && item.result.advices[0]) || '点击查看检测详情'
        }))
        this.latestDetection = items.find((item) => item.theme === 'danger' || item.theme === 'warning') || null
      } catch (_e) {
        this.riskRecords = []
        this.latestDetection = null
      }
    },

    /** 检测类型 → 图标（复用既有静态资源） */
    recordIcon(typeLabel) {
      const map = {
        '文本': '/static/images/risk-sms.svg',
        '图片': '/static/images/risk-qr.svg',
        '音频': '/static/images/risk-phone.svg',
        '视频': '/static/images/risk-link.svg'
      }
      return map[typeLabel] || '/static/images/risk-link.svg'
    },

    /* ---------- 成员操作 ---------- */

    selectMember(member) {
      if (!member || (member.bindStatus && member.bindStatus !== 'active')) {
        uni.showToast({ title: '该守护关系尚未生效', icon: 'none' })
        return
      }
      this.selectedMember = member
    },

    addMember() {
      // 弹窗输入被守护人用户ID
      uni.showModal({
        title: '添加家人',
        content: '请输入家人的用户ID（对方需在小程序中注册）',
        editable: true,
        placeholderText: '输入用户ID',
        success: async (res) => {
          if (!res.confirm || !res.content) return
          const wardId = res.content.trim()
          if (!wardId) return
          try {
            await guardianApi.bind({ wardId: parseInt(wardId), relation: 'other' })
            uni.showToast({ title: '绑定请求已发送', icon: 'success' })
            this.loadGuardianData()
          } catch (_e) {
            uni.showToast({ title: '绑定失败，请检查用户ID', icon: 'none' })
          }
        }
      })
    },

    showFamilyAlert() {
      if (!this.familyAlert) return
      uni.showModal({
        title: this.familyAlert.title,
        content: `${this.familyAlert.advice}\n\n风险原因：${(this.familyAlert.reasons || []).join('、')}`,
        showCancel: false,
        confirmText: '知道了'
      })
    },

    /* ---------- 守护请求 / 解绑 / 额度 ---------- */

    /** 响应他人的守护请求（接受 / 拒绝） */
    async respondRequest(request, action) {
      if (this.respondingId) return
      const relationId = Number(request && request.relationId)
      if (!relationId) {
        uni.showToast({ title: '请求信息异常，请刷新后重试', icon: 'none' })
        return
      }
      this.respondingId = relationId
      try {
        await guardianApi.respond(relationId, { action })
        uni.showToast({ title: action === 'accept' ? '已接受守护' : '已拒绝请求', icon: 'success' })
        await this.loadGuardianData()
        this.loadAlerts()
      } catch (_e) {
        uni.showToast({ title: '操作失败，请稍后重试', icon: 'none' })
      } finally {
        this.respondingId = ''
      }
    },

    /** 解除守护关系（后端删除关系行，页面随之回到未绑定态） */
    unbindRelation(relation) {
      const relationId = Number(relation && relation.relationId)
      if (!relationId) {
        uni.showToast({ title: '关系信息异常，请刷新后重试', icon: 'none' })
        return
      }
      const name = (relation && relation.name) || '该家人'
      uni.showModal({
        title: '解除守护关系',
        content: `解除后与「${name}」的守护关系将失效，相关风险提醒不再推送，确定解除吗？`,
        confirmText: '解除',
        confirmColor: '#D94E4E',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await guardianApi.remove(relationId)
            if (this.selectedMember && this.selectedMember.relationId === relationId) {
              this.selectedMember = null
            }
            uni.showToast({ title: '已解除守护关系', icon: 'success' })
            await this.loadGuardianData()
            this.loadAlerts()
          } catch (_e) {
            uni.showToast({ title: '解除失败，请稍后重试', icon: 'none' })
          }
        }
      })
    },

    unbindSelected() {
      this.unbindRelation(this.selectedMember)
    },

    /**
     * 批量授权订阅消息：一次拉起多个模板授权，成功后上报后端累加"风险预警"额度
     * quotaTemplateIds 需先在微信公众平台申请订阅消息模板后填入
     */
    authorizeQuota() {
      if (!this.quotaTemplateIds.length) {
        uni.showToast({ title: '订阅消息模板未配置', icon: 'none' })
        return
      }
      // #ifdef MP-WEIXIN
      uni.requestSubscribeMessage({
        tmplIds: this.quotaTemplateIds,
        success: async (res) => {
          const accepted = this.quotaTemplateIds.filter((id) => res[id] === 'accept')
          if (!accepted.length) {
            uni.showToast({ title: '未授权，额度未增加', icon: 'none' })
            return
          }
          try {
            await userApi.reportQuota(accepted)
          } catch (_e) {
            /* 上报失败不阻断授权结果 */
          }
          uni.showToast({ title: `已授权 ${accepted.length} 个模板`, icon: 'none' })
          this.loadQuota()
        },
        fail: () => {
          uni.showToast({ title: '授权失败，请重试', icon: 'none' })
        }
      })
      // #endif
      // #ifndef MP-WEIXIN
      uni.showToast({ title: '请在微信小程序内完成订阅授权', icon: 'none' })
      // #endif
    },

    /* ---------- 导航 ---------- */

    goRecord() {
      uni.navigateTo({ url: '/pages/record/record' })
    },

    /** 风险提醒"全部记录"：监护人已守护家人时进预警页，否则进分析记录 */
    goRiskList() {
      if (this.isGuardian && this.activeWardCount > 0) {
        this.goAlerts()
        return
      }
      this.goRecord()
    },

    /** 风险提醒卡片点击分流：预警类 → 预警页，检测类 → 分析记录 */
    goRiskDetail() {
      if (this.latestRisk && this.latestRisk.action === 'alert') {
        this.goAlerts()
        return
      }
      this.goRecord()
    },

    /** 预警页分流：监护人 scope=guardian（guardian_alerts），被守护人 scope=ward（alert_records） */
    goAlerts() {
      const scope = this.isGuardian ? 'guardian' : 'ward'
      uni.navigateTo({ url: `/pages/alert/alert?scope=${scope}` })
    },

    contactFamily() {
      uni.showToast({ title: this.isGuardian ? '已发送暂停操作提醒' : '已提醒家人关注', icon: 'none' })
    },

    openGuardianGuide() {
      uni.showModal({
        title: '处理建议',
        content: '先提醒家人暂停转账和点击链接，再通过官方 App、官方电话或 96110 核实。不要让家人独自继续沟通。',
        showCancel: false,
        confirmText: '知道了'
      })
    },

    goRole() {
      uni.navigateTo({ url: '/pages/role/role' })
    }
  }
}
</script>

<style scoped>
.guardian-page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  padding: 28rpx 28rpx 56rpx;
  box-sizing: border-box;
  background: linear-gradient(180deg, #f4f8ff 0%, #faf7f1 44%, #ffffff 100%);
}

.guardian-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.glow-blue {
  top: -220rpx;
  right: -170rpx;
  width: 520rpx;
  height: 520rpx;
  background: radial-gradient(circle, rgba(40, 104, 216, 0.14) 0%, rgba(40, 104, 216, 0.05) 48%, rgba(40, 104, 216, 0) 72%);
}

.glow-green {
  left: -220rpx;
  top: 420rpx;
  width: 430rpx;
  height: 430rpx;
  background: radial-gradient(circle, rgba(34, 165, 111, 0.1) 0%, rgba(34, 165, 111, 0.04) 48%, rgba(34, 165, 111, 0) 72%);
}

.page-head,
.status-card,
.section-head,
.member-scroll,
.family-alert-card,
.recent-alert-card,
.record-list,
.ai-advice-card,
.family-record-card {
  position: relative;
  z-index: 1;
}

.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
  padding: 6rpx 0 24rpx;
}

.head-copy {
  flex: 1;
  min-width: 0;
}

.page-title,
.page-desc,
.head-badge-text,
.status-kicker,
.status-title,
.status-desc,
.score-value,
.score-label,
.section-title-text,
.section-subtitle,
.member-name,
.member-status,
.member-score,
.family-alert-label,
.family-alert-title,
.risk-info-label,
.risk-info-value,
.family-advice,
.recent-alert-title,
.recent-alert-time,
.record-title,
.record-desc,
.ai-title,
.ai-subtitle,
.ai-advice-text,
.family-record-type,
.family-record-risk,
.family-record-time,
.family-record-advice {
  display: block;
}

.page-title {
  color: #162436;
  font-size: 40rpx;
  line-height: 1.18;
  font-weight: 950;
  letter-spacing: -0.8rpx;
}

.page-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 24rpx;
  line-height: 1.36;
}

.head-badge {
  display: flex;
  align-items: center;
  gap: 8rpx;
  flex: 0 0 auto;
  padding: 12rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
  box-shadow: 0 12rpx 28rpx rgba(34, 61, 91, 0.06);
}

.head-badge-icon {
  width: 32rpx;
  height: 32rpx;
}

.head-badge-text {
  color: #2868d8;
  font-size: 22rpx;
  font-weight: 860;
}

.status-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  min-height: 178rpx;
  padding: 28rpx;
  border-radius: 50rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f5fbf8 100%);
  border: 2rpx solid rgba(34, 165, 111, 0.12);
  box-shadow: 0 24rpx 64rpx rgba(34, 61, 91, 0.08);
}

.status-main {
  display: flex;
  align-items: center;
  gap: 20rpx;
  flex: 1;
  min-width: 0;
}

.status-icon-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 88rpx;
  height: 88rpx;
  flex: 0 0 88rpx;
  border-radius: 30rpx;
}

.status-icon-wrap.safe {
  background: #edf9f3;
}

.status-icon {
  width: 62rpx;
  height: 62rpx;
}

.status-copy {
  flex: 1;
  min-width: 0;
}

.status-kicker {
  color: #16734b;
  font-size: 22rpx;
  font-weight: 860;
}

.status-title {
  margin-top: 8rpx;
  color: #162436;
  font-size: 36rpx;
  line-height: 1.16;
  font-weight: 950;
}

.status-desc {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.34;
}

.score-pill {
  width: 112rpx;
  min-height: 112rpx;
  flex: 0 0 112rpx;
  padding: 18rpx 8rpx;
  border-radius: 34rpx;
  background: #ffffff;
  text-align: center;
  box-shadow: 0 14rpx 32rpx rgba(34, 61, 91, 0.06);
}

.score-value {
  color: #22a56f;
  font-size: 42rpx;
  line-height: 1;
  font-weight: 950;
}

.score-label {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 20rpx;
  font-weight: 760;
}

.guardian-workflow-card,
.role-helper-card {
  margin-top: 24rpx;
  padding: 28rpx;
  border-radius: 44rpx;
  background: rgba(255, 255, 255, 0.84);
  border: 2rpx solid rgba(40, 104, 216, 0.08);
  box-shadow: 0 18rpx 48rpx rgba(34, 61, 91, 0.06);
}

.workflow-head,
.role-helper-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
}

.workflow-title,
.role-helper-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.24;
  font-weight: 940;
}

.workflow-badge {
  flex: 0 0 auto;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  color: #16734b;
  background: #edf9f3;
  font-size: 22rpx;
  font-weight: 880;
}

.workflow-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
  margin-top: 24rpx;
}

.workflow-item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 18rpx;
  border-radius: 30rpx;
  background: #f7faff;
}

.workflow-num {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 52rpx;
  height: 52rpx;
  flex: 0 0 52rpx;
  border-radius: 18rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 24rpx;
  font-weight: 940;
}

.workflow-copy,
.role-helper-copy {
  flex: 1;
  min-width: 0;
}

.workflow-item-title,
.workflow-item-desc,
.role-helper-title,
.role-helper-desc,
.privacy-note {
  display: block;
}

.workflow-item-title {
  color: #162436;
  font-size: 26rpx;
  font-weight: 920;
}

.workflow-item-desc,
.role-helper-desc,
.privacy-note {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 23rpx;
  line-height: 1.42;
}

.workflow-actions {
  display: flex;
  gap: 16rpx;
  margin-top: 24rpx;
}

.workflow-button,
.role-helper-button {
  min-height: 78rpx;
  margin: 0;
  border-radius: 28rpx;
  font-size: 26rpx;
  font-weight: 920;
  line-height: 78rpx;
}

.workflow-button::after,
.role-helper-button::after {
  border: 0;
}

.workflow-button {
  flex: 1;
}

.workflow-button.primary,
.role-helper-button {
  color: #ffffff;
  background: #2868d8;
}

.workflow-button.ghost {
  color: #2868d8;
  background: #edf4ff;
}

.role-helper-button {
  width: 164rpx;
  flex: 0 0 164rpx;
}
.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  margin: 34rpx 2rpx 18rpx;
}

.family-section-head {
  margin-top: 30rpx;
}

.compact-head {
  margin-top: 30rpx;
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
  flex: 0 0 auto;
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 860;
}

.member-scroll {
  margin: 0 -28rpx;
  white-space: nowrap;
}

.member-row {
  display: inline-flex;
  gap: 16rpx;
  padding: 0 28rpx 6rpx;
}

.member-card {
  width: 178rpx;
  padding: 20rpx 16rpx;
  border-radius: 38rpx;
  background: #ffffff;
  border: 2rpx solid rgba(42, 69, 96, 0.08);
  box-shadow: 0 14rpx 36rpx rgba(34, 61, 91, 0.06);
  text-align: center;
}

.member-card.active {
  border-color: rgba(40, 104, 216, 0.22);
  background: #f7faff;
}

.member-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 62rpx;
  height: 62rpx;
  margin: 0 auto;
  border-radius: 24rpx;
  background: #edf4ff;
}

.member-avatar-text {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 920;
}

.member-name {
  margin-top: 12rpx;
  color: #162436;
  font-size: 26rpx;
  font-weight: 920;
}

.member-status {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 20rpx;
  line-height: 1.28;
}

.member-card.warning .member-status {
  color: #93620f;
}

.member-score {
  margin-top: 10rpx;
  color: #22a56f;
  font-size: 22rpx;
  font-weight: 900;
}

.member-card.warning .member-score {
  color: #d99022;
}

.family-alert-card,
.recent-alert-card,
.ai-advice-card,
.family-record-card {
  border-radius: 42rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 18rpx 46rpx rgba(34, 61, 91, 0.07);
}

.family-alert-card {
  margin-top: 20rpx;
  padding: 26rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
  border-color: rgba(217, 144, 34, 0.14);
}

.family-alert-head,
.recent-alert-card,
.record-item,
.ai-advice-head,
.family-record-top {
  display: flex;
  align-items: center;
}

.family-alert-head {
  gap: 18rpx;
}

.family-alert-icon {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.family-alert-copy {
  flex: 1;
  min-width: 0;
}

.family-alert-label {
  color: #93620f;
  font-size: 22rpx;
  font-weight: 860;
}

.family-alert-title {
  margin-top: 6rpx;
  color: #162436;
  font-size: 29rpx;
  line-height: 1.28;
  font-weight: 940;
}

.risk-status {
  flex: 0 0 auto;
  padding: 9rpx 16rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
  font-weight: 880;
}

.risk-status.pending {
  color: #93620f;
  background: #fff3df;
}

.family-risk-body {
  margin-top: 22rpx;
  padding: 22rpx;
  border-radius: 30rpx;
  background: rgba(255, 255, 255, 0.72);
}

.risk-info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  margin-bottom: 14rpx;
}

.risk-info-label {
  color: #7b8b9f;
  font-size: 23rpx;
  font-weight: 760;
}

.risk-info-value {
  color: #162436;
  font-size: 24rpx;
  font-weight: 900;
}

.risk-info-value.danger {
  color: #d94e4e;
}

.family-advice {
  color: #304257;
  font-size: 24rpx;
  line-height: 1.5;
}

.recent-alert-card {
  justify-content: space-between;
  gap: 20rpx;
  min-height: 134rpx;
  padding: 24rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fffaf1 100%);
  border-color: rgba(217, 144, 34, 0.14);
}

.recent-alert-left {
  display: flex;
  align-items: center;
  gap: 18rpx;
  flex: 1;
  min-width: 0;
}

.recent-alert-icon {
  width: 76rpx;
  height: 76rpx;
  flex: 0 0 76rpx;
}

.recent-alert-copy {
  flex: 1;
  min-width: 0;
}

.recent-alert-title {
  color: #162436;
  font-size: 30rpx;
  line-height: 1.25;
  font-weight: 940;
}

.recent-alert-time {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  font-weight: 720;
}

.record-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.record-item {
  gap: 18rpx;
  min-height: 118rpx;
  padding: 22rpx;
  border-radius: 38rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 14rpx 36rpx rgba(34, 61, 91, 0.06);
}

.record-icon {
  width: 70rpx;
  height: 70rpx;
  flex: 0 0 70rpx;
}

.record-main {
  flex: 1;
  min-width: 0;
}

.record-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.record-title {
  color: #162436;
  font-size: 28rpx;
  font-weight: 920;
}

.record-level {
  flex: 0 0 auto;
  font-size: 23rpx;
  font-weight: 900;
}

.record-level.danger,
.family-record-risk.danger {
  color: #d94e4e;
}

.record-level.warning,
.family-record-risk.warning {
  color: #d99022;
}

.record-level.safe,
.family-record-risk.safe {
  color: #22a56f;
}

.record-desc {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
  line-height: 1.34;
}

.ai-advice-card {
  margin-top: 24rpx;
  padding: 28rpx;
  background: linear-gradient(135deg, #ffffff 0%, #f7faff 100%);
}

.ai-advice-head {
  gap: 18rpx;
}

.ai-icon {
  width: 78rpx;
  height: 78rpx;
  flex: 0 0 78rpx;
}

.ai-title-wrap {
  flex: 1;
  min-width: 0;
}

.ai-title {
  color: #162436;
  font-size: 31rpx;
  line-height: 1.2;
  font-weight: 940;
}

.ai-subtitle {
  margin-top: 8rpx;
  color: #6e7f91;
  font-size: 23rpx;
}

.ai-advice-text {
  margin-top: 20rpx;
  color: #304257;
  font-size: 26rpx;
  line-height: 1.56;
}

.advice-action-row {
  display: flex;
  gap: 16rpx;
  margin-top: 24rpx;
}

.advice-button {
  flex: 1;
  min-height: 78rpx;
  margin: 0;
  padding: 0;
  border-radius: 28rpx;
  font-size: 26rpx;
  font-weight: 920;
  line-height: 78rpx;
}

.advice-button::after {
  border: 0;
}

.advice-button.primary {
  color: #ffffff;
  background: #2868d8;
  box-shadow: 0 18rpx 36rpx rgba(40, 104, 216, 0.18);
}

.advice-button.ghost {
  color: #2868d8;
  background: #edf4ff;
}

.family-record-card {
  padding: 8rpx 24rpx;
}

.family-record-item {
  padding: 22rpx 0;
  border-bottom: 2rpx solid rgba(42, 69, 96, 0.06);
}

.family-record-item:last-child {
  border-bottom: 0;
}

.family-record-top {
  justify-content: space-between;
  gap: 18rpx;
}

.family-record-type {
  color: #162436;
  font-size: 28rpx;
  font-weight: 920;
}

.family-record-risk {
  font-size: 23rpx;
  font-weight: 900;
}

.family-record-time {
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 22rpx;
}

.family-record-advice {
  margin-top: 10rpx;
  color: #304257;
  font-size: 24rpx;
  line-height: 1.44;
}

.elder .page-title {
  font-size: 44rpx;
}

.elder .page-desc,
.elder .status-desc,
.elder .section-subtitle,
.elder .ai-advice-text {
  font-size: 28rpx;
}

.elder .status-title {
  font-size: 40rpx;
}

.elder .section-title-text {
  font-size: 38rpx;
}

.elder .recent-alert-title,
.elder .ai-title {
  font-size: 34rpx;
}

/* ---------- 守护请求 / 我的守护人 / 额度池 / 预警入口 / 空状态 ---------- */

.score-pill.muted {
  opacity: 0.66;
}

.request-card,
.guardian-list-card,
.quota-card,
.alert-entry-card,
.member-actions,
.empty-card {
  position: relative;
  z-index: 1;
}

.request-card {
  margin-bottom: 20rpx;
  padding: 26rpx;
  border-radius: 42rpx;
  background: #fff7ea;
  border: 2rpx solid rgba(217, 144, 34, 0.22);
  box-shadow: 0 16rpx 40rpx rgba(217, 144, 34, 0.1);
}

.request-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.request-title {
  color: #162436;
  font-size: 30rpx;
  font-weight: 940;
}

.request-badge {
  color: #93620f;
  font-size: 23rpx;
  font-weight: 900;
}

.request-item {
  margin-top: 20rpx;
  padding-top: 20rpx;
  border-top: 2rpx solid rgba(217, 144, 34, 0.16);
}

.request-item:first-of-type {
  margin-top: 18rpx;
  padding-top: 0;
  border-top: 0;
}

.request-item-head {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.request-avatar {
  width: 76rpx;
  height: 76rpx;
  flex: 0 0 76rpx;
  border-radius: 50%;
  background: #ffe6bb;
  display: flex;
  align-items: center;
  justify-content: center;
}

.request-avatar-text {
  color: #93620f;
  font-size: 30rpx;
  font-weight: 940;
}

.request-copy {
  flex: 1;
  min-width: 0;
}

.request-name {
  color: #162436;
  font-size: 29rpx;
  font-weight: 940;
}

.request-desc {
  display: block;
  margin-top: 6rpx;
  color: #7b6a4d;
  font-size: 23rpx;
}

.request-actions {
  display: flex;
  gap: 16rpx;
  margin-top: 20rpx;
}

.request-button {
  flex: 1;
  height: 74rpx;
  margin: 0;
  padding: 0;
  border-radius: 26rpx;
  font-size: 26rpx;
  font-weight: 920;
  line-height: 74rpx;
}

.request-button::after {
  border: 0;
}

.request-button.primary {
  color: #ffffff;
  background: #d99022;
}

.request-button.ghost {
  color: #93620f;
  background: #fff1d8;
}

.guardian-list-card {
  margin-bottom: 20rpx;
  padding: 26rpx;
  border-radius: 42rpx;
  background: rgba(255, 255, 255, 0.92);
  border: 2rpx solid rgba(42, 69, 96, 0.07);
  box-shadow: 0 16rpx 40rpx rgba(34, 61, 91, 0.06);
}

.guardian-list-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.guardian-list-title {
  color: #162436;
  font-size: 30rpx;
  font-weight: 940;
}

.guardian-list-count {
  color: #2868d8;
  font-size: 23rpx;
  font-weight: 900;
}

.guardian-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  margin-top: 18rpx;
  padding-top: 18rpx;
  border-top: 2rpx solid rgba(42, 69, 96, 0.06);
}

.guardian-item:first-of-type {
  border-top: 0;
}

.guardian-item-copy {
  flex: 1;
  min-width: 0;
}

.guardian-item-name {
  color: #162436;
  font-size: 28rpx;
  font-weight: 920;
}

.guardian-item-desc {
  display: block;
  margin-top: 6rpx;
  color: #7b8b9f;
  font-size: 23rpx;
}

.guardian-item-remove {
  flex: 0 0 auto;
  padding: 12rpx 24rpx;
  border-radius: 22rpx;
  color: #d94e4e;
  background: #fdeeee;
  font-size: 24rpx;
  font-weight: 900;
}

.member-actions {
  margin-bottom: 18rpx;
}

.member-action-button {
  height: 78rpx;
  margin: 0;
  border-radius: 28rpx;
  color: #d94e4e;
  background: #fdeeee;
  font-size: 25rpx;
  font-weight: 920;
  line-height: 78rpx;
}

.member-action-button::after {
  border: 0;
}

.quota-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  margin-bottom: 20rpx;
  padding: 24rpx 26rpx;
  border-radius: 40rpx;
  background: #eef4ff;
  border: 2rpx solid rgba(40, 104, 216, 0.14);
}

.quota-copy {
  flex: 1;
  min-width: 0;
}

.quota-title {
  color: #162436;
  font-size: 28rpx;
  font-weight: 940;
}

.quota-desc {
  display: block;
  margin-top: 8rpx;
  color: #5b6f88;
  font-size: 23rpx;
  line-height: 1.42;
}

.quota-right {
  flex: 0 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10rpx;
}

.quota-value {
  color: #2868d8;
  font-size: 40rpx;
  font-weight: 950;
  line-height: 1;
}

.quota-value.empty {
  color: #d94e4e;
}

.quota-value.warn {
  color: #e08a1e;
}

.quota-button {
  margin: 0;
  padding: 0 22rpx;
  height: 60rpx;
  border-radius: 22rpx;
  color: #ffffff;
  background: #2868d8;
  font-size: 23rpx;
  font-weight: 920;
  line-height: 60rpx;
}

.quota-button::after {
  border: 0;
}

.section-head.compact-head {
  margin-top: 34rpx;
}

.alert-entry-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  padding: 24rpx 26rpx;
  border-radius: 40rpx;
  background: #ffffff;
  border: 2rpx solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 14rpx 36rpx rgba(34, 61, 91, 0.06);
}

.alert-entry-left {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.alert-entry-icon {
  width: 72rpx;
  height: 72rpx;
  flex: 0 0 72rpx;
}

.alert-entry-copy {
  flex: 1;
  min-width: 0;
}

.alert-entry-title {
  color: #162436;
  font-size: 28rpx;
  font-weight: 940;
}

.alert-entry-desc {
  display: block;
  margin-top: 8rpx;
  color: #7b8b9f;
  font-size: 23rpx;
}

.alert-entry-right {
  flex: 0 0 auto;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8rpx;
}

.alert-entry-badge {
  min-width: 40rpx;
  padding: 4rpx 14rpx;
  border-radius: 999rpx;
  color: #ffffff;
  background: #d94e4e;
  font-size: 22rpx;
  font-weight: 920;
  text-align: center;
}

.alert-entry-link {
  color: #2868d8;
  font-size: 24rpx;
  font-weight: 900;
}

.empty-card {
  padding: 46rpx 26rpx;
  border-radius: 38rpx;
  background: rgba(255, 255, 255, 0.9);
  border: 2rpx dashed rgba(42, 69, 96, 0.12);
  text-align: center;
}

.empty-text {
  color: #7b8b9f;
  font-size: 24rpx;
  line-height: 1.5;
}
</style>
