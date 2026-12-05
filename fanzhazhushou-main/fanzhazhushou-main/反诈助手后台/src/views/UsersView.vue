<script setup lang="ts">
/* ============================================================
   UsersView — 用户管理
   统计卡 · 筛选 · 表格 · 分页 · 详情抽屉
   ============================================================ */

import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { fetchUsers, fetchUserDetail, updateUser } from '../api/users'
import { fetchUserOverview } from '../api/analysis'
import type { AppUser, AppUserRole, RiskLevel, AppUserStatus, UserDetailData } from '../types'

/* ---- 统计 ---- */
const stats = ref({ totalUsers: 0, newUsersToday: 0, highRiskUsers: 0, elderUsers: 0 })

/* ---- 筛选 ---- */
const filters = reactive({
  role: 'all' as string,
  riskLevel: 'all' as string,
  status: 'all' as string,
  keyword: ''
})

/* ---- 分页 ---- */
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

/* ---- 数据 ---- */
const list = ref<AppUser[]>([])
const loading = ref(false)

/* ---- 抽屉 ---- */
const drawerVisible = ref(false)
const drawerLoading = ref(false)
const currentUser = ref<UserDetailData | null>(null)
const timelineChartRef = ref<HTMLDivElement>()
let timelineChart: echarts.ECharts | null = null

/* ---- 方法 ---- */
async function fetchData() {
  loading.value = true
  try {
    const res = await fetchUsers({
      page: pagination.page,
      pageSize: pagination.pageSize,
      role: filters.role,
      riskLevel: filters.riskLevel,
      status: filters.status,
      keyword: filters.keyword
    })
    if (res.data) {
      list.value = res.data.list
      pagination.total = res.data.total
    }
  } catch {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  pagination.page = 1
  fetchData()
}

function handleReset() {
  filters.role = 'all'
  filters.riskLevel = 'all'
  filters.status = 'all'
  filters.keyword = ''
  pagination.page = 1
  fetchData()
}

function handlePageChange(page: number) { pagination.page = page; fetchData() }
function handleSizeChange(size: number) { pagination.pageSize = size; pagination.page = 1; fetchData() }

/* ---- 抽屉 ---- */
async function openDrawer(user: AppUser) {
  drawerVisible.value = true
  drawerLoading.value = true
  try {
    const res = await fetchUserDetail(user.id)
    if (res.data) {
      const detail = res.data as Record<string, unknown>
      const detailUser = (detail.user || user) as AppUser
      currentUser.value = {
        user: detailUser,
        securityScore: (detail.securityScore as UserDetailData['securityScore']) || null,
        recentDetections: (detail.recentDetections || []) as UserDetailData['recentDetections'],
        riskTimeline: (detail.riskTimeline as UserDetailData['riskTimeline']) || [],
        guardians: (detail.guardians as UserDetailData['guardians']) || [],
        profile: detail.profile as Record<string, unknown> | null,
        loginLogs: (detail.loginLogs || []) as Record<string, unknown>[],
      }
    }
  } catch {
    ElMessage.error('获取用户详情失败')
  } finally {
    drawerLoading.value = false
    nextTick(() => initTimelineChart())
  }
}

function closeDrawer() {
  drawerVisible.value = false
  timelineChart?.dispose()
  timelineChart = null
  currentUser.value = null
}

function initTimelineChart() {
  if (!timelineChartRef.value || !currentUser.value) return
  timelineChart?.dispose()
  timelineChart = echarts.init(timelineChartRef.value)

  const data = currentUser.value.riskTimeline
  if (!data.length) return
  const levelColor: Record<string, string> = { high: '#e54545', medium: '#f0a040', low: '#22a56f', none: '#a0aec0' }

  timelineChart.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#fff',
      borderColor: '#e8ecf2',
      textStyle: { color: '#172033', fontSize: 12 }
    },
    grid: { left: 4, right: 12, top: 10, bottom: 20 },
    xAxis: {
      type: 'category',
      data: data.map((d) => d.month),
      axisLine: { lineStyle: { color: '#e8ecf2' } },
      axisTick: { show: false },
      axisLabel: { color: '#a0aec0', fontSize: 11 }
    },
    yAxis: {
      type: 'value',
      splitLine: { lineStyle: { color: '#f4f7fc' } },
      axisLabel: { color: '#a0aec0', fontSize: 11 }
    },
    series: [{
      type: 'bar',
      data: data.map((d) => ({
        value: d.count,
        itemStyle: { color: levelColor[d.level], borderRadius: [4, 4, 0, 0] }
      })),
      barWidth: 20
    }]
  })
}

/* ---- 操作 ---- */
async function handleToggleStatus(user: AppUser) {
  const newStatus: AppUserStatus = user.status === 'active' ? 'restricted' : 'active'
  const label = newStatus === 'restricted' ? '限制' : '解封'
  try {
    await updateUser(user.id, { status: newStatus })
    user.status = newStatus
    ElMessage.success(`已${label}用户「${user.nickName}」`)
  } catch {
    ElMessage.error(`操作失败`)
  }
}

/* ---- 工具 ---- */
function roleLabel(r: AppUserRole): string {
  return { normal: '普通用户', elder: '老年用户', guardian: '监护人' }[r]
}

function roleTagType(r: AppUserRole): string {
  return { normal: 'info', elder: 'warning', guardian: '' }[r]
}

function riskLabel(l: RiskLevel): string {
  return { high: '高风险', medium: '中风险', low: '低风险', none: '安全' }[l]
}

function riskTagType(l: RiskLevel): string {
  return { high: 'danger', medium: 'warning', low: 'success', none: 'info' }[l]
}

function statusLabel(s: AppUserStatus): string {
  return { active: '正常', restricted: '已限制' }[s]
}

function formatNum(n: number): string {
  if (n >= 10000) return (n / 10000).toFixed(1) + 'w'
  return n.toLocaleString()
}

function scoreColor(s: number): string {
  if (s >= 80) return '#22a56f'
  if (s >= 50) return '#f0a040'
  return '#e54545'
}

function scoreLabel(s: number): string {
  if (s >= 80) return '安全'
  if (s >= 50) return '关注'
  return '危险'
}

function dimColor(s: number): string {
  if (s >= 80) return '#22a56f'
  if (s >= 50) return '#f0a040'
  if (s >= 30) return '#e54545'
  return '#cbd3e0'
}

function typeLabel(t: string): string {
  return { image: '图片', audio: '音频', video: '视频', text: '文本' }[t] || t
}

/* ---- 初始化 ---- */
onMounted(async () => {
  try {
    const overview = await fetchUserOverview()
    if (overview.data) {
      const d = overview.data as Record<string, unknown>
      const riskDist = (d.riskLevelDistribution || {}) as Record<string, number>
      const roleDist = (d.roleDistribution || {}) as Record<string, number>
      stats.value = {
        totalUsers: (d.totalUsers as number) || 0,
        newUsersToday: (d.newUsersToday as number) || 0,
        highRiskUsers: riskDist.high || 0,
        elderUsers: roleDist.elder || 0
      }
    }
  } catch { /* stats 获取失败不影响列表 */ }
  fetchData()
})
</script>

<template>
  <div class="users-page">
    <!-- ====== 一、统计卡片 ====== -->
    <div class="stat-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background:#eef4ff;color:#2868d8;">👥</div>
        <div class="stat-body">
          <div class="stat-label">总用户</div>
          <div class="stat-value">{{ formatNum(stats.totalUsers) }}</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#edf9f3;color:#22a56f;">➕</div>
        <div class="stat-body">
          <div class="stat-label">今日新增</div>
          <div class="stat-value">{{ stats.newUsersToday }}<span class="stat-unit">人</span></div>
        </div>
      </div>
      <div class="stat-card stat-card--danger">
        <div class="stat-icon" style="background:#fff0f0;color:#e54545;">⚠️</div>
        <div class="stat-body">
          <div class="stat-label">高风险用户</div>
          <div class="stat-value stat-value--danger">{{ stats.highRiskUsers }}<span class="stat-unit">人</span></div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background:#fff8ed;color:#f0a040;">🧓</div>
        <div class="stat-body">
          <div class="stat-label">老年用户</div>
          <div class="stat-value">{{ stats.elderUsers }}<span class="stat-unit">人</span></div>
        </div>
      </div>
    </div>

    <!-- ====== 二、筛选栏 ====== -->
    <div class="filter-bar">
      <div class="filter-row">
        <el-select v-model="filters.role" placeholder="用户角色" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部角色" value="all" />
          <el-option label="普通用户" value="normal" />
          <el-option label="老年用户" value="elder" />
          <el-option label="监护人" value="guardian" />
        </el-select>

        <el-select v-model="filters.riskLevel" placeholder="风险等级" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部等级" value="all" />
          <el-option label="高风险" value="high" />
          <el-option label="中风险" value="medium" />
          <el-option label="低风险" value="low" />
        </el-select>

        <el-select v-model="filters.status" placeholder="账号状态" clearable class="filter-item" @change="handleSearch">
          <el-option label="全部状态" value="all" />
          <el-option label="正常" value="active" />
          <el-option label="已限制" value="restricted" />
        </el-select>

        <el-input
          v-model="filters.keyword"
          placeholder="搜索昵称 / ID / 手机号"
          clearable class="filter-search"
          :prefix-icon="Search"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        />

        <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
        <el-button :icon="Refresh" @click="handleReset">重置</el-button>
      </div>
    </div>

    <!-- ====== 三、用户表格 ====== -->
    <div class="table-card" v-loading="loading">
      <el-table :data="list" stripe style="width:100%" row-class-name="clickable-row">
        <el-table-column label="用户" min-width="160">
          <template #default="{ row }">
            <div class="user-cell">
              <div class="user-avatar-sm">{{ row.nickName.charAt(0) }}</div>
              <div class="user-info">
                <span class="user-name">{{ row.nickName }}</span>
                <span class="user-id">ID: {{ row.id }}</span>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="角色" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="roleTagType(row.role)">{{ roleLabel(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="registeredAt" label="注册时间" width="110" />
        <el-table-column prop="totalDetections" label="检测次数" width="90" align="center" sortable />
        <el-table-column label="风险等级" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="riskTagType(row.riskLevel)">{{ riskLabel(row.riskLevel) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <span :class="['status-dot', row.status]"></span>
            <span :class="row.status === 'restricted' ? 'text-danger' : 'text-success'">{{ statusLabel(row.status) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="lastActiveAt" label="最后活跃" width="110" sortable />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="openDrawer(row)">详情</el-button>
            <el-button
              size="small"
              :type="row.status === 'active' ? 'warning' : 'success'"
              link
              @click="handleToggleStatus(row)"
            >
              {{ row.status === 'active' ? '限制' : '解封' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 15, 20]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next"
          background
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </div>

    <!-- ====== 四、用户详情抽屉 ====== -->
    <el-drawer
      v-model="drawerVisible"
      title="用户详情"
      direction="rtl"
      size="480px"
      @close="closeDrawer"
    >
      <div class="drawer-body" v-loading="drawerLoading">
        <template v-if="currentUser">
          <!-- 用户信息头部 -->
          <div class="drawer-section">
            <div class="drawer-user-head">
              <div class="user-avatar-lg">{{ currentUser.user.nickName.charAt(0) }}</div>
              <div class="user-meta">
                <div class="user-meta-name">
                  {{ currentUser.user.nickName }}
                  <el-tag size="small" :type="roleTagType(currentUser.user.role)" style="margin-left:8px;">
                    {{ roleLabel(currentUser.user.role) }}
                  </el-tag>
                </div>
                <div class="user-meta-sub">
                  <span>ID: {{ currentUser.user.id }}</span>
                  <span v-if="currentUser.user.phone">{{ currentUser.user.phone }}</span>
                </div>
                <div class="user-meta-sub" style="margin-top:4px;">
                  <span>注册: {{ currentUser.user.registeredAt }}</span>
                  <span>检测 {{ currentUser.user.totalDetections }} 次</span>
                </div>
                <div class="user-meta-sub" style="margin-top:4px;" v-if="currentUser.profile">
                  <span v-if="currentUser.profile.realName">实名: {{ currentUser.profile.realName }}</span>
                  <span v-if="currentUser.profile.gender && currentUser.profile.gender !== 'unknown'">{{ currentUser.profile.gender === 'male' ? '男' : currentUser.profile.gender === 'female' ? '女' : '' }}</span>
                  <span v-if="currentUser.profile.region">{{ currentUser.profile.region }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 安全评分 -->
          <div class="drawer-section">
            <div class="drawer-section-title">🔒 安全评分</div>
            <template v-if="currentUser.securityScore">
              <div class="score-hero">
                <div class="score-ring-wrap">
                  <svg width="80" height="80" viewBox="0 0 80 80">
                    <circle cx="40" cy="40" r="34" fill="none" stroke="#e8ecf2" stroke-width="6"/>
                    <circle cx="40" cy="40" r="34" fill="none"
                      :stroke="scoreColor(currentUser.securityScore.total)"
                      stroke-width="6" stroke-linecap="round"
                      :stroke-dasharray="2 * Math.PI * 34"
                      :stroke-dashoffset="2 * Math.PI * 34 * (1 - currentUser.securityScore.total / 100)"
                      transform="rotate(-90 40 40)"
                    />
                  </svg>
                  <div class="score-ring-num" :style="{ color: scoreColor(currentUser.securityScore.total) }">
                    {{ currentUser.securityScore.total }}
                  </div>
                </div>
                <div class="score-hero-label">
                  <span class="score-hero-badge" :style="{ background: scoreColor(currentUser.securityScore.total) + '18', color: scoreColor(currentUser.securityScore.total) }">
                    {{ scoreLabel(currentUser.securityScore.total) }}
                  </span>
                </div>
              </div>
              <div class="score-dims">
                <div class="dim-item" v-for="dim in [
                  { key:'awareness', label:'防骗意识' },
                  { key:'behavior', label:'行为安全' },
                  { key:'device', label:'设备安全' },
                  { key:'social', label:'社交安全' }
                ]" :key="dim.key">
                  <div class="dim-header">
                    <span class="dim-label">{{ dim.label }}</span>
                    <span class="dim-val" :style="{ color: dimColor((currentUser.securityScore as Record<string,number>)[dim.key]) }">
                      {{ (currentUser.securityScore as Record<string,number>)[dim.key] }}
                    </span>
                  </div>
                  <div class="dim-bar">
                    <div class="dim-fill" :style="{
                      width: (currentUser.securityScore as Record<string,number>)[dim.key] + '%',
                      background: dimColor((currentUser.securityScore as Record<string,number>)[dim.key])
                    }"></div>
                  </div>
                </div>
              </div>
            </template>
            <div v-else class="drawer-empty-sm">暂无安全评分数据</div>
          </div>

          <!-- 近期检测记录 -->
          <div class="drawer-section">
            <div class="drawer-section-title">🔍 近期检测记录</div>
            <div class="mini-table">
              <div class="mini-row mini-header">
                <span class="mini-col col-type">类型</span>
                <span class="mini-col col-fraud">诈骗类别</span>
                <span class="mini-col col-score">评分</span>
                <span class="mini-col col-status">状态</span>
              </div>
              <div class="mini-row" v-for="det in currentUser.recentDetections" :key="det.id">
                <span class="mini-col col-type">{{ typeLabel(det.type) }}</span>
                <span class="mini-col col-fraud">{{ det.fraudType }}</span>
                <span class="mini-col col-score" :class="det.riskLevel === 'high' ? 'text-danger' : det.riskLevel === 'medium' ? 'text-warning' : 'text-success'" style="font-weight:700;">
                  {{ det.riskScore }}
                </span>
                <span class="mini-col col-status">
                  <span :class="['status-dot', det.status]"></span>
                </span>
              </div>
            </div>
          </div>

          <!-- 风险时间线 -->
          <div class="drawer-section">
            <div class="drawer-section-title">📈 风险趋势</div>
            <div ref="timelineChartRef" class="timeline-chart"></div>
          </div>

          <!-- 家庭守护 -->
          <div class="drawer-section" v-if="currentUser.guardians.length > 0">
            <div class="drawer-section-title">👨‍👩‍👧 家庭守护</div>
            <div class="guardian-list">
              <div class="guardian-item" v-for="g in currentUser.guardians" :key="g.id">
                <div class="guardian-avatar">{{ g.guardianName.charAt(0) }}</div>
                <div class="guardian-meta">
                  <div class="guardian-name">{{ g.guardianName }}</div>
                  <div class="guardian-sub">
                    {{ g.relation }}
                    <span v-if="g.phone">· {{ g.phone }}</span>
                  </div>
                </div>
                <span :class="['guardian-badge', g.status]">
                  {{ g.status === 'bound' ? '已绑定' : '待确认' }}
                </span>
              </div>
            </div>
          </div>

          <!-- 登录记录（用户行为数据） -->
          <div class="drawer-section" v-if="currentUser.loginLogs && currentUser.loginLogs.length > 0">
            <div class="drawer-section-title">📱 近期登录记录</div>
            <div class="mini-table">
              <div class="mini-row mini-header">
                <span class="mini-col col-log-time">时间</span>
                <span class="mini-col col-log-type">方式</span>
                <span class="mini-col col-log-ip">IP</span>
                <span class="mini-col col-log-device">设备</span>
                <span class="mini-col col-log-status">结果</span>
              </div>
              <div class="mini-row" v-for="log in currentUser.loginLogs.slice(0, 10)" :key="log.id">
                <span class="mini-col col-log-time">{{ (log.createdAt as string).slice(0, 16) }}</span>
                <span class="mini-col col-log-type">{{ { wechat: '微信', phone: '手机', password: '密码' }[log.loginType as string] || log.loginType }}</span>
                <span class="mini-col col-log-ip">{{ log.ipAddress || '-' }}</span>
                <span class="mini-col col-log-device" :title="log.deviceInfo as string">{{ (log.deviceInfo as string || '-').slice(0, 20) }}</span>
                <span class="mini-col col-log-status">
                  <span :class="['status-dot', log.success ? 'active' : 'restricted']"></span>
                  {{ log.success ? '成功' : '失败' }}
                </span>
              </div>
            </div>
          </div>
        </template>

        <div class="drawer-empty" v-if="!drawerLoading && !currentUser">
          <p>未找到用户数据</p>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<style scoped>
.users-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ====== 统计卡片 ====== */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  transition: box-shadow 0.2s ease;
}

.stat-card:hover { box-shadow: var(--shadow-md); }

.stat-card--danger { border-left: 3px solid var(--color-danger); }

.stat-icon {
  width: 42px; height: 42px;
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; flex-shrink: 0;
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 2px;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.5px;
  line-height: 1.2;
}

.stat-value--danger { color: var(--color-danger); }

.stat-unit {
  font-size: 14px; font-weight: 500;
  color: var(--text-secondary); margin-left: 2px;
}

/* ====== 筛选 ====== */
.filter-bar {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
}

.filter-row {
  display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
}

.filter-item { width: 130px; }
.filter-search { width: 220px; }

/* ====== 表格 ====== */
.table-card {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.user-cell {
  display: flex; align-items: center; gap: 10px;
}

.user-avatar-sm {
  width: 34px; height: 34px; border-radius: 50%;
  background: var(--color-primary); color: #fff;
  font-size: 14px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.user-name { font-size: 14px; color: var(--text-primary); font-weight: 500; }
.user-id { font-size: 12px; color: var(--text-placeholder); font-family: monospace; }
.user-info { display: flex; flex-direction: column; gap: 1px; }

.pagination-wrap {
  display: flex; justify-content: flex-end;
  padding: 14px 20px;
  border-top: 1px solid var(--border-light);
}

.status-dot {
  display: inline-block; width: 6px; height: 6px; border-radius: 50%;
  margin-right: 5px; vertical-align: middle;
}
.status-dot.active { background: var(--color-success); }
.status-dot.restricted { background: var(--color-danger); }

:deep(.clickable-row) { cursor: pointer; }

/* ====== 抽屉 ====== */
.drawer-body {
  display: flex; flex-direction: column; gap: 20px;
}

.drawer-section {
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  padding: 18px;
}

.drawer-section-title {
  font-size: 15px; font-weight: 600; color: var(--text-primary);
  margin-bottom: 14px; padding-bottom: 12px;
  border-bottom: 1px solid var(--border-light);
}

/* -- 用户头部 -- */
.drawer-user-head {
  display: flex; align-items: center; gap: 14px;
}

.user-avatar-lg {
  width: 56px; height: 56px; border-radius: 50%;
  background: var(--color-primary); color: #fff;
  font-size: 24px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.user-meta-name {
  font-size: 17px; font-weight: 600; color: var(--text-primary);
  display: flex; align-items: center;
}

.user-meta-sub {
  font-size: 13px; color: var(--text-secondary);
  display: flex; gap: 12px; margin-top: 2px;
}

/* -- 安全评分 -- */
.score-hero {
  display: flex; align-items: center; gap: 20px;
  padding-bottom: 16px; margin-bottom: 4px;
  border-bottom: 1px solid var(--border-light);
}

.score-ring-wrap {
  position: relative; display: flex; align-items: center; justify-content: center;
}

.score-ring-num {
  position: absolute; font-size: 22px; font-weight: 800;
}

.score-hero-badge {
  padding: 4px 14px; border-radius: 999px; font-size: 14px; font-weight: 700;
}

.score-dims {
  display: flex; flex-direction: column; gap: 12px;
}

.dim-item { display: flex; flex-direction: column; gap: 4px; }

.dim-header {
  display: flex; justify-content: space-between;
  font-size: 13px;
}

.dim-label { color: var(--text-secondary); }
.dim-val { font-weight: 700; }

.dim-bar {
  height: 6px; border-radius: 3px; background: #e8ecf2; overflow: hidden;
}

.dim-fill {
  height: 100%; border-radius: 3px; transition: width 0.4s ease;
}

/* -- 检测记录 mini 表 -- */
.mini-table {
  font-size: 13px;
}

.mini-row {
  display: flex; align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-light);
}

.mini-row:last-child { border-bottom: none; }

.mini-header {
  color: var(--text-placeholder); font-size: 11px;
  font-weight: 600; text-transform: uppercase;
  padding: 0 0 8px;
}

.col-type { width: 48px; flex-shrink: 0; }
.col-fraud { flex: 1; min-width: 0; }
.col-score { width: 36px; text-align: center; flex-shrink: 0; }
.col-status { width: 36px; text-align: center; flex-shrink: 0; }

/* -- 登录记录列 -- */
.col-log-time { width: 100px; flex-shrink: 0; }
.col-log-type { width: 48px; flex-shrink: 0; }
.col-log-ip { width: 100px; flex-shrink: 0; }
.col-log-device { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.col-log-status { width: 52px; flex-shrink: 0; text-align: center; }

/* -- 风险趋势 -- */
.timeline-chart {
  width: 100%; height: 180px;
}

/* -- 家庭守护 -- */
.guardian-list {
  display: flex; flex-direction: column; gap: 10px;
}

.guardian-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 12px;
  background: var(--bg-hover); border-radius: var(--radius-sm);
}

.guardian-avatar {
  width: 36px; height: 36px; border-radius: 50%;
  background: var(--color-info-light); color: var(--color-info);
  font-size: 14px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}

.guardian-meta { flex: 1; min-width: 0; }

.guardian-name { font-size: 14px; color: var(--text-primary); font-weight: 500; }

.guardian-sub { font-size: 12px; color: var(--text-placeholder); margin-top: 1px; }

.guardian-badge {
  font-size: 11px; padding: 2px 10px; border-radius: 999px; font-weight: 600;
}

.guardian-badge.bound { background: #edf9f3; color: #22a56f; }
.guardian-badge.pending { background: #fff8ed; color: #f0a040; }

.drawer-empty {
  text-align: center; padding: 60px 0; color: var(--text-placeholder);
}

.drawer-empty-sm {
  text-align: center; padding: 24px 0; color: var(--text-placeholder); font-size: 13px;
}

.text-danger { color: var(--color-danger); }
.text-warning { color: var(--color-warning); }
.text-success { color: var(--color-success); }

/* ====== 响应式 ====== */
@media (max-width: 1200px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 768px) {
  .stat-grid { grid-template-columns: 1fr; }
}
</style>
