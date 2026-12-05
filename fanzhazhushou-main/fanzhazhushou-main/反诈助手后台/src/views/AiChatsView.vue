<script setup lang="ts">
/* ============================================================
   AiChatsView — AI 聊天管理 (3 tab: 对话记录/热门问题/回复质量)
   数据来源: GET /admin/ai/call-logs?caller=chat → ai_call_logs
            GET /admin/ai/evaluation → ai_call_logs 聚合
   ============================================================ */

import { ref, reactive, onMounted, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Refresh, View } from '@element-plus/icons-vue'
import { fetchCallLogs, fetchAiEvaluation } from '../api/ai'
import * as echarts from 'echarts'

const activeTab = ref('records')

/* ---- 对话记录 (ai_call_logs WHERE caller='chat') ---- */
const chatFilters = reactive({ success: 'all' as string, keyword: '' })
const chatPagination = reactive({ page: 1, pageSize: 10, total: 0 })
const chatList = ref<Record<string, unknown>[]>([])
const chatLoading = ref(false)
const chatDetailVisible = ref(false)
const chatDetailItem = ref<Record<string, unknown> | null>(null)

function handleChatDetail(row: Record<string, unknown>) { chatDetailItem.value = row; chatDetailVisible.value = true }

async function fetchChats() {
  chatLoading.value = true
  try {
    const params: Record<string, unknown> = { caller: 'chat', page: chatPagination.page, pageSize: chatPagination.pageSize }
    if (chatFilters.success !== 'all') params.success = chatFilters.success === 'true' ? 1 : 0
    const res = await fetchCallLogs(params)
    if (res.data) {
      chatList.value = (res.data.list || []) as Record<string, unknown>[]
      chatPagination.total = res.data.total as number
    }
  } catch { ElMessage.error('获取对话记录失败') }
  finally { chatLoading.value = false }
}

/* ---- 热门问题 (聚合自 call-logs request_data) ---- */
const hotLoading = ref(false)
const hotList = ref<Record<string, unknown>[]>([])

async function fetchHotQuestions() {
  hotLoading.value = true
  try {
    // 尝试获取 chat 类型的调用日志并提取 request_data 中的问题
    const res = await fetchCallLogs({ caller: 'chat', page: 1, pageSize: 100 })
    if (res.data) {
      const logs = (res.data.list || []) as Record<string, unknown>[]
      // 按 modelName 聚合
      const agg: Record<string, { modelName: string; count: number; avgLatency: number }> = {}
      for (const log of logs) {
        const mn = (log.modelName as string) || '未知模型'
        if (!agg[mn]) agg[mn] = { modelName: mn, count: 0, avgLatency: 0 }
        agg[mn].count++
        agg[mn].avgLatency += (log.latency as number) || 0
      }
      for (const key of Object.keys(agg)) {
        agg[key].avgLatency = Math.round(agg[key].avgLatency / agg[key].count)
      }
      hotList.value = Object.values(agg).sort((a, b) => b.count - a.count)
    }
  } catch { /* 热门问题聚合失败不影响其他 tab */ }
  finally { hotLoading.value = false }
}

/* ---- 回复质量 (来自 AI evaluation) ---- */
const qualityLoading = ref(false)
const qualityChartRef = ref<HTMLDivElement | null>(null)
const qualityTableData = ref<Record<string, unknown>[]>([])
let chart: echarts.ECharts | null = null

const qualityStats = ref({ totalCalls: 0, successRate: 0, avgLatency: 0, failedCount: 0 })

async function fetchQuality() {
  qualityLoading.value = true
  try {
    const res = await fetchAiEvaluation()
    if (res.data) {
      const d = res.data as Record<string, unknown>
      qualityStats.value = {
        totalCalls: (d.totalCalls as number) || 0,
        successRate: (d.successRate as number) || 0,
        avgLatency: (d.avgLatency as number) || 0,
        failedCount: Math.round(((d.totalCalls as number) || 0) * (1 - ((d.successRate as number) || 0) / 100)),
      }
      const daily = (d.dailyTrend || []) as Record<string, unknown>[]
      qualityTableData.value = daily.map(item => ({
        date: item.date,
        count: item.count,
        avgLatency: item.avgLatency,
      }))
      nextTick(() => initQualityChart())
    }
  } catch { ElMessage.error('获取评估数据失败') }
  finally { qualityLoading.value = false }
}

function initQualityChart() {
  if (!qualityChartRef.value) return
  chart?.dispose()
  chart = echarts.init(qualityChartRef.value)
  const data = qualityTableData.value
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['调用量', '平均延迟'], bottom: 0 },
    grid: { left: 10, right: 30, top: 10, bottom: 30 },
    xAxis: { data: data.map(r => r.date), axisLabel: { fontSize: 11 } },
    yAxis: [
      { type: 'value', name: '次数', axisLabel: { fontSize: 10 } },
      { type: 'value', name: 'ms', axisLabel: { fontSize: 10 } }
    ],
    series: [
      { name: '调用量', type: 'bar', data: data.map(r => r.count), color: '#2868d8', barMaxWidth: 20 },
      { name: '平均延迟', type: 'line', yAxisIndex: 1, data: data.map(r => r.avgLatency), color: '#f0a040', symbol: 'circle', symbolSize: 6 }
    ]
  })
}

watch(activeTab, () => {
  if (activeTab.value === 'records') fetchChats()
  else if (activeTab.value === 'hot') fetchHotQuestions()
  else fetchQuality()
})

onMounted(() => fetchChats())
</script>

<template>
  <div class="page">
    <div class="tab-bar">
      <button class="tab-btn" :class="{ active: activeTab === 'records' }" @click="activeTab = 'records'"><span class="tab-icon">💬</span> 对话记录</button>
      <button class="tab-btn" :class="{ active: activeTab === 'hot' }" @click="activeTab = 'hot'"><span class="tab-icon">🔥</span> 热门模型</button>
      <button class="tab-btn" :class="{ active: activeTab === 'quality' }" @click="activeTab = 'quality'"><span class="tab-icon">📊</span> 回复质量</button>
    </div>

    <!-- ====== 对话记录 (ai_call_logs where caller=chat) ====== -->
    <template v-if="activeTab === 'records'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'总记录', icon:'💬', bg:'#eef4ff', fg:'#2868d8', val:chatPagination.total },
          { label:'成功', icon:'✅', bg:'#edf9f3', fg:'#22a56f', val:chatList.filter(c=>c.success).length },
          { label:'失败', icon:'❌', bg:'#fff0f0', fg:'#e54545', val:chatList.filter(c=>!c.success).length },
          { label:'平均延迟', icon:'⏱️', bg:'#fff8ed', fg:'#f0a040', val:(chatList.reduce((s,c)=>(s+(c.latency as number||0)),0)/(chatList.length||1)).toFixed(0)+'ms' }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="filter-bar">
        <el-select v-model="chatFilters.success" placeholder="结果" clearable class="filter-item" @change="()=>{chatPagination.page=1;fetchChats()}">
          <el-option label="全部" value="all" /><el-option label="成功" value="true" /><el-option label="失败" value="false" />
        </el-select>
        <el-input v-model="chatFilters.keyword" placeholder="搜索模型名称" clearable class="filter-search" :prefix-icon="Search" @clear="()=>{chatPagination.page=1;fetchChats()}" @keyup.enter="()=>{chatPagination.page=1;fetchChats()}" />
        <el-button type="primary" :icon="Search" @click="()=>{chatPagination.page=1;fetchChats()}">搜索</el-button>
        <el-button :icon="Refresh" @click="chatFilters.success='all';chatFilters.keyword='';chatPagination.page=1;fetchChats()">重置</el-button>
      </div>

      <div class="table-card" v-loading="chatLoading">
        <el-table :data="chatList" stripe>
          <el-table-column label="时间" width="140"><template #default="{ row }"><span class="mono">{{ (row.createdAt as string || '').slice(0, 19) }}</span></template></el-table-column>
          <el-table-column label="模型" width="140"><template #default="{ row }"><span class="link" @click="handleChatDetail(row)">{{ row.modelName }}</span></template></el-table-column>
          <el-table-column label="类型" width="70"><template #default="{ row }"><el-tag size="small" type="info">{{ row.type }}</el-tag></template></el-table-column>
          <el-table-column label="输入Token" width="90"><template #default="{ row }"><span>{{ row.inputTokens }}</span></template></el-table-column>
          <el-table-column label="输出Token" width="90"><template #default="{ row }"><span>{{ row.outputTokens }}</span></template></el-table-column>
          <el-table-column label="延迟" width="80"><template #default="{ row }"><span :class="(row.latency as number)>800?'text-danger':(row.latency as number)>400?'text-warning':'text-success'">{{ row.latency }}ms</span></template></el-table-column>
          <el-table-column label="结果" width="70"><template #default="{ row }"><el-tag size="small" :type="row.success?'success':'danger'">{{ row.success ? '成功' : '失败' }}</el-tag></template></el-table-column>
          <el-table-column label="错误信息" min-width="180" show-overflow-tooltip><template #default="{ row }"><span class="sub-text">{{ row.errorMessage || '—' }}</span></template></el-table-column>
          <el-table-column label="操作" width="80"><template #default="{ row }"><el-button size="small" type="primary" link :icon="View" @click="handleChatDetail(row)">详情</el-button></template></el-table-column>
        </el-table>
        <div class="pagination-wrap">
          <el-pagination v-model:current-page="chatPagination.page" v-model:page-size="chatPagination.pageSize" :page-sizes="[10,15,20]" :total="chatPagination.total" layout="total, sizes, prev, pager, next" background @current-change="fetchChats" @size-change="fetchChats" />
        </div>
      </div>

      <!-- 调用详情 -->
      <el-dialog v-model="chatDetailVisible" title="调用详情" width="660px">
        <template v-if="chatDetailItem">
          <div class="chat-detail">
            <div class="cd-meta"><span>🕐 {{ (chatDetailItem.createdAt as string || '').slice(0, 19) }}</span><span class="sep">|</span><span>模型: {{ chatDetailItem.modelName }}</span><span class="sep">|</span><el-tag size="small" :type="chatDetailItem.success?'success':'danger'">{{ chatDetailItem.success ? '成功' : '失败' }}</el-tag></div>
            <div class="kd-grid">
              <div class="kd-m"><span class="kdm-l">类型</span><span class="kdm-v">{{ chatDetailItem.type }}</span></div>
              <div class="kd-m"><span class="kdm-l">来源</span><span class="kdm-v">{{ chatDetailItem.caller }}</span></div>
              <div class="kd-m"><span class="kdm-l">输入Token</span><span class="kdm-v">{{ chatDetailItem.inputTokens }}</span></div>
              <div class="kd-m"><span class="kdm-l">输出Token</span><span class="kdm-v">{{ chatDetailItem.outputTokens }}</span></div>
              <div class="kd-m"><span class="kdm-l">延迟</span><span class="kdm-v">{{ chatDetailItem.latency }}ms</span></div>
              <div class="kd-m"><span class="kdm-l">ID</span><span class="kdm-v mono">{{ chatDetailItem.id }}</span></div>
            </div>
            <div v-if="chatDetailItem.errorMessage" class="cd-block r" style="margin-top:12px;"><div class="cd-label">❌ 错误信息</div><div class="cd-text">{{ chatDetailItem.errorMessage }}</div></div>
          </div>
        </template>
        <template #footer><el-button @click="chatDetailVisible = false">关闭</el-button></template>
      </el-dialog>
    </template>

    <!-- ====== 热门模型 (按调用量聚合) ====== -->
    <template v-if="activeTab === 'hot'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'活跃模型', icon:'🤖', bg:'#eef4ff', fg:'#2868d8', val:hotList.length },
          { label:'总调用量', icon:'📈', bg:'#edf9f3', fg:'#22a56f', val:hotList.reduce((s,h)=>(s+(h.count as number||0)),0).toLocaleString() },
          { label:'平均延迟', icon:'⏱️', bg:'#fff8ed', fg:'#f0a040', val:Math.round(hotList.reduce((s,h)=>(s+(h.avgLatency as number||0)),0)/(hotList.length||1))+'ms' },
          { label:'最高频次', icon:'🔥', bg:'#fff0f0', fg:'#e54545', val:hotList.length>0?Math.max(...hotList.map(h=>(h.count as number||0))):0 }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="table-card" v-loading="hotLoading">
        <el-table :data="hotList" stripe>
          <el-table-column type="index" label="#" width="60" />
          <el-table-column label="模型名称" min-width="200"><template #default="{ row }"><span class="fw-600">{{ row.modelName }}</span></template></el-table-column>
          <el-table-column label="调用次数" width="120" sortable><template #default="{ row }"><span class="fw-600">{{ (row.count as number).toLocaleString() }}</span></template></el-table-column>
          <el-table-column label="平均延迟" width="120"><template #default="{ row }"><span>{{ row.avgLatency }}ms</span></template></el-table-column>
        </el-table>
      </div>
    </template>

    <!-- ====== 回复质量 (AI 评估概览) ====== -->
    <template v-if="activeTab === 'quality'">
      <div class="stat-row">
        <div class="stat-item" v-for="s in [
          { label:'总调用次数', icon:'📜', bg:'#eef4ff', fg:'#2868d8', val:qualityStats.totalCalls.toLocaleString() },
          { label:'成功率', icon:'🎯', bg:'#edf9f3', fg:'#22a56f', val:qualityStats.successRate+'%' },
          { label:'平均延迟', icon:'⏱️', bg:'#fff8ed', fg:'#f0a040', val:qualityStats.avgLatency+'ms' },
          { label:'失败次数', icon:'⚠️', bg:'#fff0f0', fg:'#e54545', val:qualityStats.failedCount }
        ]" :key="s.label">
          <div class="stat-icon" :style="{ background:s.bg, color:s.fg }">{{ s.icon }}</div>
          <div class="stat-body"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.val }}</div></div>
        </div>
      </div>

      <div class="table-card" v-loading="qualityLoading">
        <div ref="qualityChartRef" style="height:320px;"></div>
      </div>

      <div class="table-card" v-loading="qualityLoading">
        <el-table :data="qualityTableData" stripe>
          <el-table-column label="日期" width="110"><template #default="{ row }">{{ row.date }}</template></el-table-column>
          <el-table-column label="调用量" width="100"><template #default="{ row }">{{ row.count }}</template></el-table-column>
          <el-table-column label="平均延迟" width="100"><template #default="{ row }"><span>{{ row.avgLatency }}ms</span></template></el-table-column>
        </el-table>
      </div>
    </template>
  </div>
</template>

<style scoped>
.page { display: flex; flex-direction: column; gap: 16px; }
.tab-bar { display: flex; gap: 4px; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 6px; }
.tab-btn { flex: 1; display: flex; align-items: center; justify-content: center; gap: 4px; padding: 10px 8px; border: none; border-radius: var(--radius-md); background: transparent; color: var(--text-secondary); font-size: 13px; cursor: pointer; transition: all 0.15s; }
.tab-btn:hover { background: var(--bg-hover); color: var(--text-primary); }
.tab-btn.active { background: var(--color-primary); color: #fff; font-weight: 600; }
.tab-icon { font-size: 15px; }
.stat-row { display: flex; gap: 16px; }
.stat-item { flex: 1; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 14px; transition: box-shadow 0.2s ease; }
.stat-item:hover { box-shadow: var(--shadow-md); }
.stat-icon { width: 42px; height: 42px; border-radius: var(--radius-md); display: flex; align-items: center; justify-content: center; font-size: 20px; flex-shrink: 0; }
.stat-label { font-size: 13px; color: var(--text-secondary); margin-bottom: 2px; }
.stat-value { font-size: 26px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.5px; line-height: 1.2; }
.filter-bar { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); padding: 16px 20px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 100px; }
.filter-search { width: 220px; }
.table-card { background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-lg); overflow: hidden; }
.link { color: var(--color-primary); cursor: pointer; font-weight: 500; }
.link:hover { text-decoration: underline; }
.sub-text { font-size: 13px; color: var(--text-secondary); }
.mono { font-family: 'SF Mono','Menlo',monospace; font-size: 12px; }
.fw-600 { font-weight: 600; }
.pagination-wrap { display: flex; justify-content: flex-end; padding: 14px 20px; border-top: 1px solid var(--border-light); }
.text-success { color: var(--color-success); font-weight: 600; }
.text-warning { color: var(--color-warning); font-weight: 600; }
.text-danger { color: var(--color-danger); font-weight: 600; }

/* 详情 */
.chat-detail { max-height: 55vh; overflow-y: auto; }
.cd-meta { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid var(--border-light); }
.sep { color: var(--border-hover); }
.cd-block { margin-bottom: 14px; padding: 14px 16px; border-radius: var(--radius-md); }
.cd-block.r { background: #fff0f0; }
.cd-label { font-size: 13px; font-weight: 600; color: var(--text-primary); margin-bottom: 8px; }
.cd-text { font-size: 14px; color: var(--text-regular); line-height: 1.8; white-space: pre-wrap; }
.kd-grid { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }
.kd-m { background: var(--bg-hover); border-radius: var(--radius-sm); padding: 12px 14px; display: flex; flex-direction: column; gap: 4px; }
.kdm-l { font-size: 12px; color: var(--text-secondary); }
.kdm-v { font-size: 15px; font-weight: 600; color: var(--text-primary); }
</style>
