/* ============================================================
   Router — 路由配置 v3
   七大类：仪表盘 / 用户中心 / 风险中心 / 内容运营 /
           AI能力中心 / 数据分析 / 系统管理
   ============================================================ */

import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { title: '登录', noAuth: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue'),
    meta: { title: '注册', noAuth: true }
  },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('../views/ForgotPasswordView.vue'),
    meta: { title: '忘记密码', noAuth: true }
  },
  {
    path: '/',
    component: () => import('../layouts/DefaultLayout.vue'),
    redirect: '/dashboard',
    children: [
      /* ======== 一、Dashboard 仪表盘 ======== */
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/DashboardView.vue'),
        meta: { title: '运营驾驶舱' }
      },

      /* ======== 二、用户中心 ======== */
      {
        path: 'users/list',
        name: 'Users',
        component: () => import('../views/UsersView.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'users/profiles',
        name: 'UserProfiles',
        component: () => import('../views/UserProfilesView.vue'),
        meta: { title: '用户画像' }
      },
      {
        path: 'users/tags',
        name: 'UserTags',
        component: () => import('../views/UserTagsView.vue'),
        meta: { title: '用户标签' }
      },
      {
        path: 'users/guardian',
        name: 'GuardianManage',
        component: () => import('../views/GuardianManageView.vue'),
        meta: { title: '家庭守护' }
      },

      /* ======== 三、风险中心 ======== */
      {
        path: 'risk/events',
        name: 'RiskEvents',
        component: () => import('../views/RiskDetectionsView.vue'),
        meta: { title: '风险事件' }
      },
      {
        path: 'risk/detail/:id',
        name: 'RiskDetail',
        component: () => import('../views/RiskDetailView.vue'),
        meta: { title: '风险详情' }
      },
      {
        path: 'risk/detections',
        name: 'RiskAiDetections',
        component: () => import('../views/AiDetectionsView.vue'),
        meta: { title: 'AI检测记录' }
      },
      {
        path: 'risk/types',
        name: 'RiskTypes',
        component: () => import('../views/RiskRulesView.vue'),
        meta: { title: '风险类型管理' }
      },
      {
        path: 'risk/reports',
        name: 'RiskReports',
        component: () => import('../views/RiskReportsView.vue'),
        meta: { title: '举报管理' }
      },

      /* ======== 四、内容运营 ======== */
      {
        path: 'content/news',
        name: 'ContentNews',
        component: () => import('../views/ContentNewsView.vue'),
        meta: { title: '资讯管理' }
      },
      {
        path: 'content/cases',
        name: 'ContentCases',
        component: () => import('../views/ContentCasesView.vue'),
        meta: { title: '案例管理' }
      },
      {
        path: 'content/courses',
        name: 'ContentCourses',
        component: () => import('../views/ContentCoursesView.vue'),
        meta: { title: '学习中心' }
      },
      {
        path: 'content/quiz',
        name: 'ContentQuiz',
        component: () => import('../views/ContentQuizView.vue'),
        meta: { title: '答题题库' }
      },

      /* ======== 五、AI 能力中心 ======== */
      {
        path: 'ai/models',
        name: 'AiModels',
        component: () => import('../views/AiModelsView.vue'),
        meta: { title: '模型管理' }
      },
      {
        path: 'ai/rag',
        name: 'AiRag',
        component: () => import('../views/AiRagView.vue'),
        meta: { title: 'AI知识库' }
      },
      {
        path: 'ai/prompts',
        name: 'AiPrompts',
        component: () => import('../views/AiPromptsView.vue'),
        meta: { title: 'Prompt管理' }
      },
      {
        path: 'ai/chats',
        name: 'AiChats',
        component: () => import('../views/AiChatsView.vue'),
        meta: { title: 'AI聊天管理' }
      },
      {
        path: 'ai/detections',
        name: 'AiDetections',
        component: () => import('../views/AiDetectionsView.vue'),
        meta: { title: 'AI检测管理' }
      },
      {
        path: 'ai/evaluation',
        name: 'AiEvaluation',
        component: () => import('../views/AiEvaluationView.vue'),
        meta: { title: 'AI效果评估' }
      },

      /* ======== 六、数据分析 ======== */
      {
        path: 'stats/users',
        name: 'StatsUsers',
        component: () => import('../views/StatsUsersView.vue'),
        meta: { title: '用户分析' }
      },
      {
        path: 'stats/risks',
        name: 'StatsRisks',
        component: () => import('../views/StatsRisksView.vue'),
        meta: { title: '风险分析' }
      },
      {
        path: 'stats/ai',
        name: 'StatsAi',
        component: () => import('../views/StatsAiView.vue'),
        meta: { title: 'AI分析' }
      },
      {
        path: 'stats/learning',
        name: 'StatsLearning',
        component: () => import('../views/StatsLearningView.vue'),
        meta: { title: '学习分析' }
      },

      /* ======== 七、系统管理 ======== */
      {
        path: 'settings/admins',
        name: 'SettingsAdmins',
        component: () => import('../views/SettingsAdminsView.vue'),
        meta: { title: '管理员管理' }
      },
      {
        path: 'settings/permissions',
        name: 'SettingsPermissions',
        component: () => import('../views/SettingsPermissionsView.vue'),
        meta: { title: '权限管理' }
      },
      {
        path: 'settings/config',
        name: 'SettingsConfig',
        component: () => import('../views/SettingsView.vue'),
        meta: { title: '系统配置' }
      },
      {
        path: 'settings/notifications',
        name: 'SettingsNotifications',
        component: () => import('../views/SettingsNotificationsView.vue'),
        meta: { title: '消息通知' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('../views/NotFoundView.vue'),
    meta: { title: '404', noAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

/* ---- 路由守卫 — 登录校验 ---- */
router.beforeEach((to, _from, next) => {
  document.title = (to.meta.title as string) || 'AI反诈助手 · 管理后台'

  const token = localStorage.getItem('admin_token')
  if (!to.meta.noAuth && !token) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  if (['Login', 'Register', 'ForgotPassword'].includes(to.name as string) && token) {
    next({ name: 'Dashboard' })
    return
  }
  next()
})

export default router
