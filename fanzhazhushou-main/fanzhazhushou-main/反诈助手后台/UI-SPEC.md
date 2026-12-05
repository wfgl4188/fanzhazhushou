# AI 反诈助手 · 管理后台 — 统一 UI 规范

> 版本 1.0 ｜ 2026-08-09  
> 适用范围：`反诈助手后台/` 全部页面与组件  
> 设计方向：安全 · 专业 · 科技 · 数据运营

---

## 1. 设计原则

| 原则 | 说明 |
|------|------|
| **安全可信** | 白色基调传递透明、可靠；风险色（红/橙/绿）作为唯一强调色 |
| **专业克制** | 避免大面积品牌色、花哨渐变、过度装饰；用留白和信息层级表达专业性 |
| **科技感** | 系统字体、精确间距、微妙阴影、SVG 图标、数据可视化 — 技术感来自精度而非装饰 |
| **数据优先** | 卡片/表格/图表承载运营数据，视觉不争夺内容注意力 |

### 禁止事项

- ❌ 大面积蓝色背景或蓝色渐变
- ❌ 彩色阴影 / 发光效果
- ❌ 多余装饰元素（装饰线、装饰圆、无意义图标）
- ❌ 普通 Admin 模板感（深色侧栏、蓝色顶栏、彩色菜单）
- ❌ 花哨动画（避免 bounce / elastic / 过度 transition）

---

## 2. 色彩系统

### 2.1 品牌色

品牌色仅用于**交互元素**（按钮、链接、选中态），不作为大面积背景。

```css
--color-primary:        #2868d8;   /* 主色 — 按钮、链接、选中态 */
--color-primary-light:  #eef4ff;   /* 浅色底 — 选中背景、徽标底 */
--color-primary-hover:  #1d5bc4;   /* hover 加深 */
```

### 2.2 功能色

```css
--color-success:        #22a56f;   /* 成功 / 通过 / 低风险 */
--color-success-light:  #edf9f3;   /* 成功浅底 */
--color-warning:        #f0a040;   /* 警告 / 待处理 / 中风险 */
--color-warning-light:  #fff8ed;   /* 警告浅底 */
--color-danger:         #e54545;   /* 危险 / 删除 / 高风险 */
--color-danger-light:   #fff0f0;   /* 危险浅底 */
--color-info:           #5b8cce;   /* 信息提示 */
--color-info-light:     #edf4fc;   /* 信息浅底 */
```

### 2.3 风险等级色（专属语义）

风险色是此项目的核心语义色，**必须严格一致使用**：

| 风险等级 | 前景色 | 背景色 | 使用场景 |
|---------|--------|--------|---------|
| 🔴 高风险 `high` | `#e54545` | `#fff0f0` | 标签、指标、评分条、列表高亮 |
| 🟠 中风险 `medium` | `#f0a040` | `#fff8ed` | 同上 |
| 🟢 低风险 `low` | `#22a56f` | `#edf9f3` | 同上 |
| ⚪ 安全 `none` | `#a0aec0` | `#f4f7fc` | 无风险标记 |

```css
--risk-high:       #e54545;
--risk-high-bg:    #fff0f0;
--risk-medium:     #f0a040;
--risk-medium-bg:  #fff8ed;
--risk-low:        #22a56f;
--risk-low-bg:     #edf9f3;
```

### 2.4 中性色（文字 + 背景 + 边框）

```css
/* 文字 — 黑灰色系，白色底上确保 WCAG AA 对比度 */
--text-primary:     #172033;   /* 主标题、正文 */
--text-regular:     #36455a;   /* 常规文字、表格内容 */
--text-secondary:   #647089;   /* 辅助说明、标签 */
--text-placeholder: #a0aec0;   /* 占位符、禁用文字 */
--text-disabled:    #cbd3e0;   /* 不可用文字 */

/* 背景 — 白色为主 */
--bg-page:          #f6f8fc;   /* 页面底色（最外层） */
--bg-white:         #ffffff;   /* 卡片、表格、弹窗、顶栏、侧栏 */
--bg-card:          #ffffff;   /* 卡片背景（与 bg-white 一致） */
--bg-hover:         #f4f7fc;   /* 行 hover、按钮 hover 背景 */
--bg-active:        #eef4ff;   /* 选中态背景（与 primary-light 一致） */

/* 边框 — 微妙灰调 */
--border-light:     #e8ecf2;   /* 卡片边框、表格分割线 */
--border-base:      #dce1e8;   /* 输入框边框 */
--border-hover:     #c0c8d4;   /* hover 加深 */
```

### 2.5 使用规则

```
✅ 正确的颜色搭配                      ❌ 禁止的用法
─────────────────────────────────    ─────────────────────────
白色卡片 + 浅灰边框 + 黑灰文字        大面积蓝色 hero 区
                                     
风险标签：浅色底 + 深色字             彩色卡片背景
(红底红字 / 橙底橙字 / 绿底绿字)
                                     
品牌色仅用于按钮 / 链接 / 选中态      品牌色用于整页背景或大片区域
                                     
数据图表使用风险色 + 品牌色作为       图表使用无关彩色调色板
语义色
```

---

## 3. 字体与排版

### 3.1 字体族

```css
--font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI',
               Roboto, 'Helvetica Neue', Arial, sans-serif;
```

- 全站单一字体族，不引入 Web Font
- 等宽字体：`'SF Mono', 'Consolas', monospace` — 仅用于编号、代码、ID

### 3.2 字号阶梯

| Token | 大小 | 用途 |
|-------|------|------|
| `--font-size-xs` | 12px | 辅助信息、表格表头小字 |
| `--font-size-sm` | 13px | 面包屑、标签、次要说明 |
| `--font-size-base` | 14px | 正文、表格内容、按钮文字 |
| `--font-size-lg` | 16px | 卡片标题、弹窗标题 |
| `--font-size-xl` | 20px | 区域大标题 |
| `--font-size-2xl` | 24px | 页面级标题 |
| `--font-size-3xl` | 30px | 数字指标（仪表盘） |

### 3.3 字重

| 场景 | 字重 |
|------|------|
| 大标题 / 指标数字 | 700 (`bold`) |
| 卡片标题 / 选中菜单 | 600 (`semibold`) |
| 正文 / 按钮 / 表格 | 400–500 |
| 辅助说明 | 400 |

### 3.4 行高

- 正文：1.6
- 标题：1.2–1.3
- 表格行：由 padding 控制

---

## 4. 间距系统

基于 4px 基准：

```css
--spacing-xs:   4px;
--spacing-sm:   8px;
--spacing-md:   16px;
--spacing-lg:   24px;
--spacing-xl:   32px;
--spacing-2xl:  48px;
```

### 使用约定

| 场景 | 间距 |
|------|------|
| 组件内部元素间距 | `xs` (4px) / `sm` (8px) |
| 卡片内部 padding | `md` (16px) → `lg` (24px) |
| 卡片之间 gap | `md` (16px) / `lg` (24px) |
| 页面内容区 padding | `lg` (24px) |
| 大区域之间 | `xl` (32px) / `2xl` (48px) |

---

## 5. 圆角

```css
--radius-sm:   6px;    /* 小按钮、标签、输入框 */
--radius-md:   10px;   /* 标准按钮、卡片内元素 */
--radius-lg:   16px;   /* 卡片、弹窗 */
--radius-xl:   24px;   /* 大容器（登录卡片） */
```

- 表格容器：`--radius-lg`，内部直角
- 标签 / Badge：`999px`（完全圆角）
- 圆形头像：`50%`

---

## 6. 阴影

```css
--shadow-sm:  0 1px 4px  rgba(23,32,51,0.04);  /* 轻微分层 */
--shadow-md:  0 4px 16px rgba(23,32,51,0.06);  /* 卡片 hover、下拉 */
--shadow-lg:  0 8px 32px rgba(23,32,51,0.08);  /* 弹窗、登录卡片 */
```

**规则**：
- 默认卡片：仅边框，无阴影（`border: 1px solid var(--border-light)`）
- hover 卡片：添加 `--shadow-md`
- 弹窗：`--shadow-lg`
- 不使用彩色阴影

---

## 7. 布局系统

### 7.1 全局布局尺寸

```css
--sidebar-width:            232px;   /* 侧边栏展开 */
--sidebar-collapsed-width:  64px;    /* 侧边栏折叠 */
--header-height:            56px;    /* 顶栏高度 */
```

### 7.2 侧边栏

| 元素 | 规格 |
|------|------|
| 背景 | `--bg-white` (#ffffff) |
| 文字 | `--text-secondary` (#647089) |
| 活跃态背景 | `--color-primary-light` (#eef4ff) |
| 活跃态文字 | `--color-primary` (#2868d8) |
| 边框 | `--border-light` 右边线 |
| 菜单项高度 | 42px |
| 子菜单项高度 | 34px |
| Logo 区高度 | 56px (同 header) |

### 7.3 顶栏

| 元素 | 规格 |
|------|------|
| 背景 | `--bg-white` |
| 底部边框 | `1px solid --border-light` |
| 高度 | 56px |
| 面包屑字号 | 13px |
| 用户头像 | 30px 圆形，品牌色底 + 白色首字母 |

### 7.4 内容区

| 元素 | 规格 |
|------|------|
| 背景 | `--bg-page` (#f6f8fc) |
| Padding | `--spacing-lg` (24px) |
| 内容区 overflow | `auto`（独立滚动） |

---

## 8. 组件规范

### 8.1 卡片

```
┌──────────────────────────────────────┐
│ 卡片标题（可选）                      │
│ 辅助说明文字（可选）                  │
├──────────────────────────────────────┤
│                                      │
│        卡片内容区                     │
│                                      │
└──────────────────────────────────────┘
```

| 属性 | 值 |
|------|-----|
| 背景 | `--bg-card` (#ffffff) |
| 边框 | `1px solid --border-light` |
| 圆角 | `--radius-lg` (16px) |
| padding | 20px–24px |
| 阴影（默认） | 无 |
| 阴影（hover 可选） | `--shadow-md` |

**卡片内部间距**：
- 卡片标题与内容：16px 间距 + 底部分割线
- 多卡片并排 gap：16px
- 页面级卡片间距：20px

### 8.2 表格

```
┌──────────────────────────────────────────────┐
│ [表头行]  灰色底  11px  大写  字重600         │
├──────────────────────────────────────────────┤
│ [数据行]  白色底 13px                         │
│ [hover]  浅灰底 #f4f7fc                       │
├──────────────────────────────────────────────┤
│ ...                                          │
├──────────────────────────────────────────────┤
│ [分页]  右对齐  border-top分割                │
└──────────────────────────────────────────────┘
```

| 属性 | 值 |
|------|-----|
| 容器 | 白色卡片 + `--radius-lg` + `overflow: hidden` |
| 表头背景 | `--bg-hover` (#f4f7fc) |
| 表头字号 | 11px, weight 600, uppercase |
| 表头 padding | 10px 20px |
| 数据行 padding | 13px 20px |
| 行 hover | `--bg-hover` |
| 分割线 | `border-bottom: 1px solid --border-light` |
| 最小宽度 | 800px (触发横向滚动) |
| 等宽列（编号/时间） | monospace 12px, `--text-placeholder` |
| 分页区 | `border-top: 1px solid --border-light`, padding 14px 20px, 右对齐 |

### 8.3 标签 / Badge

```css
/* 基础标签 — 所有标签统一为浅色底 + 深色字 */
.badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;       /* 完全圆角 */
  font-size: 12px;
  font-weight: 600;
}
```

| 类型 | 背景 | 文字 | 示例 |
|------|------|------|------|
| 高风险 | `--risk-high-bg` | `--risk-high` | 高风险 |
| 中风险 | `--risk-medium-bg` | `--risk-medium` | 中风险 |
| 低风险 | `--risk-low-bg` | `--risk-low` | 低风险 |
| 安全 | `--bg-hover` | `--text-placeholder` | 安全 |
| 待审核 | `--color-warning-light` | `--color-warning` | 待审核 |
| 已审核 | `--color-success-light` | `--color-success` | 已审核 |
| 已忽略 | `--bg-hover` | `--text-placeholder` | 已忽略 |
| 类型标签 | `--bg-hover` | `--text-secondary` | 图片/音频/视频/文本 |

### 8.4 按钮

| 变体 | 背景 | 文字 | 边框 | 用途 |
|------|------|------|------|------|
| Primary | `--color-primary` | white | none | 主操作（搜索、提交、确认） |
| Default | white | `--text-regular` | `--border-base` | 次要操作（取消、重置） |
| Success | `--color-success` | white | none | 审核通过 |
| Info | `--color-info` | white | none | 批量忽略 |
| Text | transparent | `--text-secondary` | none | 返回、链接式操作 |

| 尺寸 | 高度 | 用途 |
|------|------|------|
| default | 40px (Element Plus) | 标准按钮 |
| small | 32px (Element Plus) | 表格内操作、批量操作 |

**状态**：default / hover（加深） / disabled（opacity 0.65） / loading（spinner + opacity）

### 8.5 输入框 / 筛选下拉

| 属性 | 值 |
|------|-----|
| 高度 | 40px (default) |
| 边框 | `1px solid --border-base` |
| 圆角 | `--radius-sm` (6px) |
| focus | `border-color: --color-primary` + `box-shadow: 0 0 0 3px rgba(40,104,216,0.08)` |
| placeholder | `--text-placeholder` |

**筛选区域**：
- 白色卡片容器 + `--radius-lg`
- 内部 flex 横向排列 + gap 12px
- padding: 16px 20px

### 8.6 弹窗 / 对话框

| 属性 | 值 |
|------|-----|
| 背景 | `--bg-white` |
| 圆角 | `--radius-lg` (16px) |
| 阴影 | `--shadow-lg` |
| 标题 | 16px, weight 600 |
| 内容 | 14px, `--text-regular` |
| 遮罩 | rgba(0,0,0,0.3) |

使用 Element Plus `ElMessageBox` / `ElDialog`，保持默认样式即符合规范。

### 8.7 消息提示

使用 Element Plus `ElMessage`：
- Success → `--color-success`
- Warning → `--color-warning`
- Error → `--color-danger`
- Info → `--color-primary`

### 8.8 状态指示点

```css
.status-dot {
  display: inline-block;
  width: 6px; height: 6px;
  border-radius: 50%;
}

.status-dot.pending   { background: --color-warning; }   /* 待审核 */
.status-dot.reviewed  { background: --color-success; }   /* 已审核 */
.status-dot.dismissed { background: --text-placeholder; } /* 已忽略 */
```

### 8.9 风险评分条

```css
.score-bar {
  display: inline-block;
  width: 60px; height: 6px;
  border-radius: 3px;
  background: #e8ecf2;            /* 轨道 */
}

.score-fill {
  height: 100%;
  border-radius: 3px;
  /* 颜色由风险等级决定：≥80 红色 / ≥50 橙色 / <50 绿色 */
}
```

### 8.10 统计指标卡片

```
┌──────────────────────────────────────┐
│  [图标区]  指标名称                   │
│  40×40     数值（28px / bold）        │
│  浅色底     辅助说明（12px）           │
└──────────────────────────────────────┘
```

| 属性 | 值 |
|------|-----|
| 背景 | `--bg-card` |
| 边框 | `1px solid --border-light` |
| 圆角 | `--radius-lg` |
| padding | 18px 20px |
| 图标容器 | 40×40px, `--radius-md`, 功能色浅底 |
| 数值 | 28px, weight 700, `--text-primary` |
| 辅助说明 | 12px, `--text-placeholder` |
| hover | `--shadow-md` |
| 左侧强调色 | 可选，3px 左边框（如警告卡片用 `--color-warning`） |

### 8.11 空状态 / 占位页面

```
        [图标 48px]
        页面标题
    功能说明文字（灰色）
```

- 居中布局，min-height: 40vh
- 背景：白色卡片 + `--radius-lg`
- 图标：48px emoji / SVG
- 标题：`--font-size-xl` (20px), `--text-primary`
- 说明：`--font-size-sm` (13px), `--text-secondary`

---

## 9. 图表规范（ECharts）

### 9.1 颜色调色板

```js
// 诈骗类型分布（饼图）
['#e54545', '#f0a040', '#2868d8', '#22a56f', '#5b8cce', '#a78bfa', '#cbd3e0']

// 风险等级（环图）
['#e54545', '#f0a040', '#22a56f', '#cbd3e0']
//  ↓ 高风险    ↓ 中风险    ↓ 低风险    ↓ 安全
```

### 9.2 折线图

- 用户线：品牌蓝 `#2868d8`
- 检测线：功能绿 `#22a56f`
- 面积渐变：从对应颜色 12% opacity 到 0%
- 线条宽度：2.5px
- 圆点：4px circle

### 9.3 通用图表设置

| 属性 | 值 |
|------|-----|
| tooltip 背景 | white + `--border-light` 边框 + `--shadow-md` |
| tooltip 文字 | `--text-primary` 13px |
| 坐标轴标签 | `--text-placeholder` 11px |
| 网格线 | `--bg-hover` (#f4f7fc) |
| 饼图边框 | 2px white |
| 图例字号 | 12px, `--text-secondary` |

---

## 10. 过渡与动画

```css
--transition-fast:  0.15s ease;   /* 按钮 hover、颜色切换 */
--transition-base:  0.25s ease;   /* 侧边栏宽度、展开折叠 */
```

| 场景 | 时长 | 缓动 |
|------|------|------|
| 侧边栏折叠 | 0.2s | ease |
| 菜单项 hover | 0.15s | ease |
| 卡片 hover | 0.2s | ease |
| 评分条宽度 | 0.3s | ease |
| 二级菜单展开 | 0.2s | ease |
| 弹窗出现 | 使用 Element Plus 默认 |
| 页面切换 | 无动画 ← 管理后台不需要过渡动效 |

---

## 11. 响应式断点

| 断点 | 应用 |
|------|------|
| ≤ 1400px | 统计卡片 4→2 列，图表 3→2 列 |
| ≤ 1100px | 详情页 2 列→1 列 |
| ≤ 1024px | 图表 2→1 列 |
| ≤ 768px | 登录页左右排列→上下排列 |
| < 768px | 不开发，管理后台最低 768px |

---

## 12. 图标规范

| 用途 | 来源 | 规格 |
|------|------|------|
| 侧边栏菜单图标 | `@element-plus/icons-vue` | 18×18px |
| 操作按钮图标 | 同上 | 18×18px |
| 内联 SVG 图标 | 手写 SVG | 18×18 / 16×16 / 20×20 |
| 卡片功能图标 | 手写 SVG 或 emoji | 20×20 |

- 侧边栏图标跟随文字颜色
- 按钮内图标跟随按钮文字颜色
- 不使用彩色图标

---

## 13. 页面清单与一致性检查

| 页面 | 卡片 | 表格 | 标签/Badge | 按钮 | 风险色 | 图表 | 状态 |
|------|------|------|-----------|------|--------|------|------|
| LoginView | ✅ 登录卡片 | - | - | ✅ Primary | - | - | 已实现 |
| DashboardView | ✅ 统计卡+图表卡 | ✅ 检测列表 | ✅ 风险+类型 | - | ✅ | ✅ ECharts×3 | 已实现 |
| RiskDetectionsView | ✅ 筛选卡+表格卡 | ✅ 全功能表 | ✅ 类型+风险+状态 | ✅ 搜索/重置/批量 | ✅ | - | 已实现 |
| RiskDetailView | ✅ 多卡片 | - | ✅ 风险+状态 | ✅ 审核/忽略 | ✅ 评分环 | - | 已实现 |
| UsersView | 待开发 | 待开发 | 待开发 | 待开发 | ✅ | - | 占位 |
| ContentNewsView | 待开发 | 待开发 | 待开发 | 待开发 | - | - | 占位 |
| ContentCasesView | 待开发 | 待开发 | 待开发 | 待开发 | - | - | 占位 |
| ContentCoursesView | 待开发 | 待开发 | 待开发 | 待开发 | - | - | 占位 |
| AiRulesView | 待开发 | 待开发 | 待开发 | 待开发 | ✅ | - | 占位 |
| StatsOverviewView | 待开发 | 待开发 | 待开发 | 待开发 | ✅ | 待开发 | 占位 |
| SettingsView | 待开发 | 待开发 | 待开发 | 待开发 | - | - | 占位 |
| NotFoundView | - | - | - | ✅ Primary | - | - | 已实现 |

---

## 14. 开发检查清单

新页面 / 新组件开发前，确认以下项：

- [ ] 白色背景卡片 + `--border-light` 边框（不写死颜色 hex）
- [ ] 文字使用 `--text-*` 变量，不用自定义灰色
- [ ] 风险色使用 `--risk-*` 变量（红高/橙中/绿低）
- [ ] 品牌色仅用于按钮 / 链接 / 选中态
- [ ] 间距使用 `--spacing-*` 变量
- [ ] 圆角使用 `--radius-*` 变量
- [ ] 按钮使用 Element Plus 默认尺寸（保持全局一致）
- [ ] 表格表头 11px uppercase weight 600，行 hover `--bg-hover`
- [ ] 过滤区域使用白色卡片 + flex 横向排列
- [ ] 无大面积彩色背景
- [ ] 无自定义花哨动画
- [ ] 响应式 ≥768px

---

*本规范由 `design` + `design-system` 技能驱动生成，作为反诈助手后台唯一 UI 权威参考。后续所有页面开发必须遵循本文档。*
