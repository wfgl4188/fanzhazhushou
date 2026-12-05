# AI智能反诈助手 Design System

> 适用范围：普通用户模式、老年用户模式、监护人模式。  
> 设计目标：在统一品牌视觉下，提供可信、温暖、专业的 AI 反诈体验。  
> 核心原则：AI 是能力，不是视觉噱头；安全感优先于科技感；三种模式是同一产品的不同使用方式。

---

## 1. 色彩规范

### 1.1 色彩策略

产品视觉不采用普通政务蓝，也不使用大面积炫酷科技渐变。整体采用：

- `70%` 白色 / 暖灰 / 浅色背景
- `20%` 品牌蓝，用于品牌识别、核心入口、导航选中态、主按钮
- `10%` 状态色，用于安全、提醒、风险

AI 能力通过少量图标、标签、提示文案体现，不作为大面积视觉主题。

### 1.2 Brand Color / 品牌主色

| Token | Hex | 用途 |
|---|---:|---|
| `--color-brand` | `#2868D8` | 主按钮、首页 AI 入口、底部导航选中态、核心图标 |
| `--color-brand-dark` | `#174A9E` | 按下态、深色文字强调、深色按钮 hover/active |
| `--color-brand-soft` | `#EDF4FF` | 品牌浅底、选中背景、图标浅底 |
| `--color-brand-border` | `rgba(40, 104, 216, 0.14)` | 品牌相关卡片/图标边框 |

使用原则：

- 品牌蓝只用于关键路径，不铺满整屏。
- 首页 AI 主入口可使用品牌蓝按钮，但卡片仍以白色为主。
- 监护人模式、老年模式不更换品牌色。

### 1.3 AI Auxiliary Color / AI辅助色

| Token | Hex | 用途 |
|---|---:|---|
| `--color-ai` | `#7A5AF8` | AI 能力标签、智能分析标记、少量 AI 图标点缀 |
| `--color-ai-soft` | `#F0EDFF` | AI 标签浅底、AI 分析模块局部背景 |

使用原则：

- AI 紫色只能作为辅助色，不能成为页面主色。
- 不使用大面积紫色渐变。
- 监护人页面不得出现独立“家庭 AI 助手”主入口；AI 只作为分析能力展示。

### 1.4 Semantic Status Colors / 状态色

| 状态 | Token | Hex | 用途 |
|---|---|---:|---|
| 安全 | `--color-safe` | `#22A56F` | 安全状态、已处理、已核实 |
| 安全浅底 | `--color-safe-soft` | `#EDF9F3` | 安全标签背景、通过状态背景 |
| 提醒 | `--color-warn` | `#D99022` | 需要关注、中风险、提醒 |
| 提醒浅底 | `--color-warn-soft` | `#FFF6E8` | 提醒卡片、提醒标签背景 |
| 风险 | `--color-risk` | `#D94E4E` | 高风险、危险操作、停止提示 |
| 风险浅底 | `--color-risk-soft` | `#FFF0F0` | 风险标签背景、风险提示背景 |

使用原则：

- 安全、提醒、风险必须同时使用颜色 + 文案，不依赖颜色单独传达含义。
- 高风险红色克制使用，仅用于明确危险信息。
- 黄色用于“需要核实”，避免制造过度焦虑。

### 1.5 Neutral Colors / 中性色

| Token | Hex | 用途 |
|---|---:|---|
| `--color-bg` | `#F6F8FB` | 页面主背景 |
| `--color-bg-warm` | `#FBF8F2` | 温暖辅助背景、知识类模块背景 |
| `--color-card` | `#FFFFFF` | 卡片背景 |
| `--color-card-soft` | `#FBFCFE` | 卡片内部浅底、次级区域 |
| `--color-ink` | `#162436` | 一级标题、核心文字 |
| `--color-text` | `#304257` | 正文、重要说明 |
| `--color-muted` | `#6E7F91` | 辅助说明、时间、描述 |
| `--color-quiet` | `#9BA9B7` | 占位文案、弱提示 |
| `--color-line` | `rgba(42, 69, 96, 0.11)` | 分割线、轻边框 |

### 1.6 背景规则

页面背景建议：

```css
background:
  radial-gradient(circle at 12% -8%, rgba(40, 104, 216, 0.13), transparent 34%),
  radial-gradient(circle at 90% 8%, rgba(34, 165, 111, 0.10), transparent 30%),
  linear-gradient(180deg, #FBFCFE 0%, #F6F8FB 54%, #FBF8F2 100%);
```

限制：

- 禁止整块深蓝渐变作为默认页面背景。
- 禁止不同用户模式切换为完全不同主题色。
- 禁止使用廉价荧光蓝/荧光绿制造科技感。

---

## 2. 字体规范

### 2.1 字体族

```css
font-family: Inter, -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
```

### 2.2 字号层级

| 层级 | 普通模式 | 老年模式 | 用途 |
|---|---:|---:|---|
| Display | `30-32px` | `32-34px` | 首页主标题、核心求助语 |
| H1 | `24-28px` | `28-32px` | 页面标题、大模块标题 |
| H2 | `19-22px` | `22-24px` | Section 标题 |
| Body | `14-16px` | `17-18px` | 正文说明 |
| Caption | `12-13px` | `14-15px` | 标签、时间、辅助说明 |
| Tab | `11-12px` | `13px` | 底部导航文字 |

### 2.3 字重

| Token | Weight | 用途 |
|---|---:|---|
| `--font-regular` | `400-500` | 普通正文 |
| `--font-medium` | `600-680` | 描述、说明、次级强调 |
| `--font-bold` | `800-880` | 按钮、标签、导航 |
| `--font-heavy` | `920-950` | 标题、核心状态 |

### 2.4 行高

| 内容 | 行高 |
|---|---:|
| 大标题 | `1.08-1.16` |
| 标题 | `1.2-1.32` |
| 正文 | `1.45-1.6` |
| 标签 | `1.1-1.2` |

### 2.5 文案风格

普通模式：

- 可稍微完整说明能力。
- 允许出现“AI判断”“风险等级”“官方渠道”等专业词。

老年模式：

- 句子更短。
- 避免复杂术语。
- 强调“不知道怎么办，先问我”。
- 典型文案：`不知道怎么办？告诉我，我帮你判断。`

监护模式：

- 不强调管理。
- 强调协作、提醒、帮助处理。
- 典型文案：`你当前安全，爸爸有一条消息需要关注。`

---

## 3. 间距规范

### 3.1 基础间距

采用 `4px` 基础网格，主要使用 `8px` 倍数。

| Token | 值 | 用途 |
|---|---:|---|
| `--space-2` | `2px` | 细微修正 |
| `--space-4` | `4px` | 图标文字微间距 |
| `--space-8` | `8px` | 标签、列表内部 |
| `--space-10` | `10px` | 小卡片 gap |
| `--space-12` | `12px` | 图标与文字间距 |
| `--space-14` | `14px` | 卡片内部紧凑间距 |
| `--space-16` | `16px` | 标准卡片 padding |
| `--space-18` | `18px` | Section 间距 |
| `--space-22` | `22px` | Hero padding |
| `--space-24` | `24px` | 老年模式大卡片 padding |

### 3.2 页面布局

| 区域 | 普通模式 | 老年模式 |
|---|---:|---:|
| 页面左右边距 | `18px` | `18px` |
| 顶部栏下间距 | `16px` | `16px` |
| Section 上间距 | `18px` | `18px` |
| 卡片内边距 | `15-22px` | `16-24px` |
| 底部导航预留 | `110px` | `112px` |

### 3.3 触控尺寸

| 组件 | 普通模式 | 老年模式 |
|---|---:|---:|
| 普通按钮高度 | `46-48px` | `58px+` |
| 主语音按钮 | `46-82px` | `82px+` |
| 图标按钮 | `44-46px` | `52px` |
| 导航项高度 | `56px` | `62px` |
| 检测卡片 | `82-100px` | `94-100px` |

---

## 4. Button 组件

### 4.1 Primary Button

用途：核心动作，如 `问问`、`提醒家人`、`开始检测`。

```css
.button-primary {
  min-height: 48px;
  padding: 0 18px;
  border: 0;
  border-radius: 18px;
  color: #fff;
  background: #2868D8;
  font-size: 14px;
  font-weight: 900;
  box-shadow: 0 12px 24px rgba(40, 104, 216, 0.18);
}
```

老年模式：

```css
.button-primary.elder {
  min-height: 58px;
  border-radius: 22px;
  font-size: 18px;
}
```

### 4.2 Secondary Button

用途：查看详情、次级确认。

```css
.button-secondary {
  min-height: 48px;
  padding: 0 18px;
  border: 0;
  border-radius: 18px;
  color: #2868D8;
  background: #EDF4FF;
  font-size: 14px;
  font-weight: 900;
}
```

### 4.3 Voice Button

用途：老年模式 AI 入口优先动作。

```css
.button-voice {
  width: 100%;
  min-height: 82px;
  border-radius: 25px;
  color: #fff;
  background: #2868D8;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
}
```

文案规范：

- 主文案：`按住说话`
- 辅助文案：`告诉我发生了什么`

注意：语音入口是适老化优先操作，不代表老年版是语音工具产品。

### 4.4 Danger Button

用途：停止风险动作、紧急提醒。谨慎使用。

```css
.button-danger {
  color: #fff;
  background: #D94E4E;
}
```

---

## 5. Card 组件

### 5.1 Base Card

```css
.card {
  background: #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.88);
  border-radius: 24px;
  box-shadow: 0 10px 26px rgba(34, 61, 91, 0.07);
}
```

### 5.2 Hero Card

用途：首页 AI 入口、守护页顶部概览。

```css
.card-hero {
  padding: 22px;
  border-radius: 34px;
  background:
    radial-gradient(circle at 92% 10%, rgba(40, 104, 216, 0.11), transparent 32%),
    linear-gradient(145deg, #FFFFFF 0%, #FBFDFF 58%, #F8FBF6 100%);
  box-shadow: 0 18px 42px rgba(34, 61, 91, 0.10);
}
```

规则：

- 左侧可使用 `5px` 品牌蓝竖条作为识别点。
- 不使用大面积深色背景。
- Hero 只承载当前页面最高优先级任务。

### 5.3 Notice Card

用途：安全提醒、家庭风险提醒。

```css
.card-notice {
  background: #FFFFFF;
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 10px 26px rgba(34, 61, 91, 0.07);
}
```

提醒图标使用黄色浅底：

```css
.notice-icon {
  color: #D99022;
  background: #FFF6E8;
}
```

### 5.4 List Card

用途：风险记录、家庭记录。

```css
.card-list {
  padding: 14px;
  border-radius: 30px;
  background: rgba(255, 255, 255, 0.88);
}
```

列表项之间使用轻分割线：

```css
.list-item + .list-item {
  border-top: 1px solid rgba(42, 69, 96, 0.11);
}
```

---

## 6. RiskCard 组件

### 6.1 用途

展示风险等级、风险原因、处理建议。适用于：

- 分析结果页
- 风险详情页
- 监护人家庭风险提醒
- 历史风险记录详情

### 6.2 信息结构

```text
RiskCard
├── RiskLevel：安全 / 中风险 / 高风险
├── RiskTitle：识别到的风险类型
├── RiskSummary：一句话说明
├── AIAnalysis：AI分析原因
├── Advice：建议操作
└── Actions：保存 / 分享 / 提醒家人 / 查看详情
```

### 6.3 状态样式

安全：

```css
.risk-card.safe {
  background: #FFFFFF;
  border-color: rgba(34, 165, 111, 0.16);
}
.risk-tag.safe {
  color: #16734B;
  background: #EDF9F3;
}
```

提醒：

```css
.risk-card.warning {
  background: #FFFFFF;
  border-color: rgba(217, 144, 34, 0.18);
}
.risk-tag.warning {
  color: #93620F;
  background: #FFF6E8;
}
```

高风险：

```css
.risk-card.danger {
  background: #FFFFFF;
  border-color: rgba(217, 78, 78, 0.18);
}
.risk-tag.danger {
  color: #B73535;
  background: #FFF0F0;
}
```

### 6.4 AI分析区

AI 分析作为能力展示，不做独立聊天入口。

```css
.ai-analysis {
  padding: 13px;
  border-radius: 20px;
  background: #F7FAFF;
  border: 1px solid rgba(40, 104, 216, 0.10);
}
```

推荐标题：`AI分析`

示例内容：

- 包含非官方短链接
- 使用“退款认证”制造紧迫感
- 可能诱导填写验证码或银行卡信息

---

## 7. AI聊天组件

### 7.1 使用原则

AI 聊天是产品能力入口之一，但不是所有页面的视觉主体。

普通首页：

- 展示 AI 咨询入口。
- 不展开完整聊天窗口。
- 引导用户“问问反诈 AI”。

老年首页：

- 保留 AI反诈助手身份。
- 主操作为 `按住说话`。
- 不把页面改造成语音工具。

监护人守护页：

- 不出现独立 AI家庭助手聊天入口。
- AI 只体现在风险分析、提醒建议、辅助判断。

### 7.2 AI Entry 组件

```text
AIEntry
├── Badge：反诈 AI 在线
├── Title：不知道是不是诈骗？让我先帮你判断
├── Description：可疑短信、陌生电话、二维码、转账要求，都可以先问我
├── Input / Voice Button
└── Quick Questions
```

### 7.3 普通模式样式

```css
.ai-entry {
  padding: 22px;
  border-radius: 34px;
  background: #FFFFFF;
  box-shadow: 0 18px 42px rgba(34, 61, 91, 0.10);
}
```

普通模式主按钮：`问问`

### 7.4 老年模式样式

老年模式保留相同卡片视觉，只放大并优先语音。

```css
.ai-entry.elder .title {
  font-size: 32px;
}
.ai-entry.elder .description {
  font-size: 18px;
}
.ai-entry.elder .voice-button {
  min-height: 82px;
}
```

老年模式主按钮：`按住说话`

### 7.5 Chat Bubble

AI气泡：

```css
.bubble.ai {
  background: #FFFFFF;
  color: #304257;
  border-radius: 20px 20px 20px 8px;
}
```

用户气泡：

```css
.bubble.user {
  background: #2868D8;
  color: #FFFFFF;
  border-radius: 20px 20px 8px 20px;
}
```

---

## 8. 上传组件

### 8.1 使用场景

- 图片检测
- 文本检测
- 音频检测
- 视频检测

### 8.2 Upload Entry 结构

```text
UploadEntry
├── Icon
├── Title
├── Description
└── Arrow / Action
```

### 8.3 快速检测卡片

首页中快速检测不是四宫格工具页，而是“AI检测入口”。

推荐结构：

```text
QuickDetectCard
├── Intro：识别链接、二维码、验证码和转账诱导
├── Primary：图片检测
├── Secondary：文本 / 音频 / 视频 / 综合判断
```

### 8.4 样式

```css
.detect-card {
  padding: 16px;
  border-radius: 30px;
  background: #FFFFFF;
  box-shadow: 0 10px 26px rgba(34, 61, 91, 0.07);
}

.detect-action {
  min-height: 82px;
  padding: 13px;
  border-radius: 22px;
  background: #FBFCFE;
  border: 1px solid rgba(42, 69, 96, 0.11);
}

.detect-action.primary {
  grid-column: span 2;
  min-height: 90px;
  background: linear-gradient(135deg, #F8FBFF, #FFFFFF);
  border-color: rgba(40, 104, 216, 0.16);
}
```

### 8.5 类型色

| 类型 | 图标色 | 背景 |
|---|---:|---:|
| 图片 | `#2868D8` | `#EDF4FF` |
| 文本 | `#22A56F` | `#EDF9F3` |
| 音频 | `#D99022` | `#FFF6E8` |
| 视频 | `#7A5AF8` | `#F0EDFF` |

---

## 9. 底部导航组件

### 9.1 导航结构

固定五项：

```text
首页
守护
学习
案例
我的
```

不得新增或替换主导航项。

### 9.2 页面职责

| 导航 | 职责 |
|---|---|
| 首页 | AI反诈助手入口、快速检测、简短提醒、知识入口 |
| 守护 | 个人安全状态、家庭风险扩展、风险记录、处理状态 |
| 学习 | 反诈知识、课程、答题、收藏 |
| 案例 | 诈骗案例、风险点、防骗建议 |
| 我的 | 用户身份、记录入口、设置、身份切换 |

### 9.3 样式

```css
.bottom-nav {
  position: absolute;
  left: 14px;
  right: 14px;
  bottom: calc(12px + env(safe-area-inset-bottom));
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 4px;
  padding: 9px;
  border-radius: 28px;
  background: rgba(255,255,255,0.92);
  border: 1px solid rgba(255,255,255,0.95);
  box-shadow: 0 18px 46px rgba(35,68,104,0.16);
  backdrop-filter: blur(20px);
}

.nav-item {
  min-height: 56px;
  border-radius: 20px;
  color: #7B899B;
  font-size: 11px;
  font-weight: 800;
}

.nav-item.active {
  color: #2868D8;
  background: #EDF4FF;
}
```

老年模式：

```css
.nav-item.elder {
  min-height: 62px;
  font-size: 13px;
}
```

### 9.4 激活规则

- 普通用户首页：`首页` 激活。
- 老年用户首页：`首页` 激活。
- 监护人守护页：`守护` 激活。

---

## 10. 普通用户模式规范

### 10.1 产品定位

普通用户模式是全年龄 AI 反诈助手的默认体验。

首页核心问题：

> 我遇到一个东西，不确定是不是诈骗，怎么办？

### 10.2 首页信息架构

```text
普通首页
├── 顶部品牌区
├── AI反诈助手入口
├── 快速检测入口
├── 简短安全提醒
└── 今日反诈知识入口
```

### 10.3 首页不应包含

- 完整安全驾驶舱
- 安全评分大盘
- 风险趋势
- 守护时长
- 完整风险列表

这些内容属于 `守护` 页面。

### 10.4 推荐主文案

标题：

```text
不确定是不是诈骗？让我先帮你判断
```

描述：

```text
可疑短信、陌生电话、二维码、转账要求，都可以先问我。
```

按钮：

```text
问问
```

### 10.5 视觉重点

- AI入口最高优先级。
- 快速检测次优先级。
- 安全提醒只展示最重要的一条。
- 学习入口轻量展示，不抢主任务。

---

## 11. 老年模式规范

### 11.1 产品定位

老年模式不是独立产品，而是普通用户首页的适老化版本。

保持：

- 相同页面结构
- 相同品牌视觉
- 相同 AI反诈助手身份
- 相同底部导航

只调整：

- 字体更大
- 按钮更明显
- 文案更简单
- 语音入口优先

### 11.2 首页信息架构

```text
老年首页
├── 顶部品牌区
├── AI反诈助手入口（语音优先）
├── 快速检测入口
├── 简短安全提醒
└── 今日反诈知识入口
```

### 11.3 AI入口规范

标题：

```text
不知道怎么办？告诉我，我帮你判断。
```

描述：

```text
可疑短信、陌生电话、二维码、转账要求，都可以先问我。
```

主按钮：

```text
按住说话
告诉我发生了什么
```

注意：

- 不要把老年模式设计成语音工具。
- 不要将品牌名简化成另一个产品。
- 不要改成完全不同的绿色主题。

### 11.4 字体和触控

| 项 | 规范 |
|---|---|
| Hero 标题 | `32px` 左右 |
| 正文 | `18px` 左右 |
| Section 标题 | `22px` 左右 |
| 主按钮高度 | `82px` 左右 |
| 小按钮高度 | 不低于 `58px` |
| 底部导航 | `62px` 高，文字 `13px` |

### 11.5 文案规则

推荐：

- `先别急`
- `我帮你看看`
- `不要点链接`
- `不要告诉验证码`

避免：

- `风险暴露`
- `智能识别链路`
- `多模态检测`
- `模型分析中`

---

## 12. 监护模式规范

### 12.1 产品定位

监护人 = 普通用户能力 + 家庭守护能力。

监护人不是独立产品用户，不是后台管理员。

正确定位：

> 帮助用户查看自己安全状态，并额外关注家人的诈骗风险。

### 12.2 守护页面信息架构

```text
监护人守护页
├── 顶部品牌区
├── 今日守护情况
│   ├── 我的安全
│   └── 家庭提醒
├── 家庭成员状态
├── 家庭风险提醒
│   ├── 风险摘要
│   ├── AI分析
│   └── 操作：提醒家人 / 查看详情
├── 家庭风险记录
└── AI能力说明
```

### 12.3 必须保留

- 个人安全能力
- AI反诈能力
- 家庭成员状态
- 家庭风险提醒
- 家庭风险记录
- 统一底部导航逻辑

### 12.4 必须删除 / 避免

- 独立 `AI家庭安全助手` 聊天入口
- 家庭管理后台式布局
- 紫色家庭 AI 主题
- 数据大盘化、后台化表达
- 将监护人模式做成另一个 App

### 12.5 AI在监护模式中的呈现

AI 应该作为分析能力存在：

```text
AI分析
- 包含非官方短链接
- 使用“退款认证”制造紧迫感
- 可能诱导填写验证码或银行卡信息
```

AI 不应该作为新的聊天主入口出现。

### 12.6 家庭成员状态组件

```text
FamilyMemberCard
├── Avatar：爸 / 妈 / 爷
├── Name
├── Status：安全 / 需关注
└── Note：今天暂无风险 / 刚收到退款短信
```

状态样式：

- 安全：绿色浅底
- 需关注：黄色浅底
- 高风险：红色浅底

### 12.7 家庭风险提醒组件

```text
FamilyAlertCard
├── Icon
├── Title：爸爸收到疑似退款诈骗短信
├── Summary：建议先电话提醒爸爸
├── RiskTag：中风险
├── AIAnalysis
└── Actions：提醒家人 / 查看详情
```

主操作：`提醒家人`  
次操作：`查看详情`

### 12.8 家庭风险记录组件

```text
FamilyRiskRecord
├── TypeIcon
├── Title
├── Meta：时间 + 家人
└── Status：待提醒 / 已处理 / 已提醒
```

### 12.9 视觉规则

- 使用与普通用户相同品牌蓝。
- 家庭只是内容维度，不改变主题色。
- 页面整体保持轻量、协作、可信，不做后台数据面板。

---

## 13. 统一可访问性规范

### 13.1 触控

- 普通模式点击区域不小于 `44px`。
- 老年模式点击区域不小于 `52px`，主操作建议 `58px+`。
- 底部导航避开安全区。

### 13.2 对比度

- 正文文字对比度不低于 `4.5:1`。
- 辅助文字不低于 `3:1`。
- 黄色提醒文字必须使用深黄棕，不直接用浅黄文字。

### 13.3 信息表达

- 风险状态必须同时使用颜色、文字、图标/标签。
- 老年模式避免长段落。
- 所有 icon-only 按钮必须有可读标签或语义说明。

---

## 14. 禁止项

- 禁止首页变成四宫格工具集合页。
- 禁止首页展示完整安全驾驶舱。
- 禁止把 AI 做成大面积炫酷科技背景。
- 禁止普通/老年/监护三种模式使用三套不同品牌视觉。
- 禁止监护人页面变成后台管理系统。
- 禁止用 emoji 作为正式图标体系。
- 禁止仅通过颜色表达风险状态。
- 禁止低对比灰字堆叠长文案。

---

## 15. 当前原型文件对应关系

| 模式 | 原型文件 | 说明 |
|---|---|---|
| 普通用户首页 | `prototypes/normal-user-home-entry.html` | 已确定的普通首页入口版 |
| 老年用户首页 | `prototypes/elder-user-home-entry.html` | 基于普通首页的适老化版本 |
| 监护人守护页 | `prototypes/guardian-family-safety.html` | 个人安全 + 家庭风险扩展 |