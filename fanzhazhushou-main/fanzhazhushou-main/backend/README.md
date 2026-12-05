# AI 反诈助手后端服务

当前目录是 FastAPI 后端基础工程，只包含基础设施，不新增具体业务模块，不修改既有 MySQL 数据库结构。

## 目录结构

```text
backend/
├── app/
│   ├── api/                 # HTTP API 路由入口，按版本拆分
│   │   └── v1/              # v1 接口；当前仅包含基础设施健康检查
│   ├── core/                # 配置、日志、异常、响应、JWT 等核心能力
│   ├── db/                  # SQLAlchemy、MySQL 会话、Redis 配置预留
│   ├── middleware/          # 请求追踪与访问日志中间件
│   ├── models/              # 既有数据库表 ORM 映射预留目录
│   ├── schemas/             # Pydantic 请求/响应模型预留目录
│   ├── services/            # 领域服务预留目录
│   │   └── ai/              # AI 检测/聊天供应商扩展接口预留
│   └── main.py              # FastAPI 应用工厂与 Swagger/OpenAPI 配置
├── logs/                    # 运行日志目录
├── scripts/                 # 运维/检查脚本
├── .env.example             # 环境变量模板
├── requirements.txt         # Python 依赖
└── README.md                # 后端说明文档
```

## ORM 模型结构

```text
app/models/
├── common.py                # MySQL unsigned 类型、主键、时间字段工具
├── user.py                  # sys_users / sys_user_profiles / sys_user_login_logs
├── detection.py             # det_records / det_analysis_steps / det_media
├── ai.py                    # ai_models / ai_detection_tasks / ai_call_logs
├── content.py               # cms_contents / cms_categories / cms_courses / cms_quizzes
├── system.py                # sys_admin_users / sys_operation_logs
└── __init__.py              # 模型统一导出
```

说明：`cms_courses` 是 `cms_quizzes.course_id` 的既有外键依赖表，因此作为支撑模型一并映射；所有模型仅映射现有表结构，不执行建表或迁移。

## 启动方式

```powershell
cd C:\防诈小程序\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Swagger 文档地址：`http://127.0.0.1:8001/docs`

## 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `APP_NAME` | `AI反诈助手后端服务` | Swagger 与日志中的服务名称 |
| `APP_ENV` | `dev` | 运行环境：`dev`/`test`/`prod` |
| `APP_DEBUG` | `true` | FastAPI debug 开关 |
| `APP_HOST` | `0.0.0.0` | 服务监听地址 |
| `APP_PORT` | `8001` | 服务监听端口 |
| `API_V1_PREFIX` | `/api/v1` | API 版本前缀 |
| `CORS_ORIGINS` | `*` | CORS 来源，多个用英文逗号分隔 |
| `MYSQL_HOST` | `127.0.0.1` | MySQL 地址 |
| `MYSQL_PORT` | `3306` | MySQL 端口 |
| `MYSQL_USER` | `root` | MySQL 用户 |
| `MYSQL_PASSWORD` | 空 | MySQL 密码 |
| `MYSQL_DATABASE` | `anti_fraud` | 已部署数据库名 |
| `MYSQL_CHARSET` | `utf8mb4` | 数据库字符集 |
| `MYSQL_ECHO` | `false` | 是否输出 SQL 日志 |
| `DB_POOL_SIZE` | `10` | SQLAlchemy 连接池大小 |
| `DB_MAX_OVERFLOW` | `20` | 连接池溢出连接数 |
| `DB_POOL_RECYCLE` | `3600` | 连接回收秒数 |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` | Redis 连接地址 |
| `REDIS_ENABLED` | `false` | 是否启用 Redis 客户端 |
| `JWT_SECRET_KEY` | `change-me-in-production` | JWT 签名密钥，生产必须替换 |
| `JWT_ALGORITHM` | `HS256` | JWT 签名算法 |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | 访问令牌有效期 |
| `LOG_LEVEL` | `INFO` | 日志级别 |
| `LOG_DIR` | `logs` | 日志目录 |

## 数据库连接测试

```powershell
cd C:\防诈小程序\backend
python scripts\check_db.py
```

也可启动服务后访问：`GET /api/v1/health/db`。

## ORM 校验与 CRUD 测试

```powershell
cd C:\防诈小程序\backend
python scripts\check_orm_models.py
python scripts\test_orm_crud.py
```

`check_orm_models.py` 会校验模型字段、索引、外键名称与当前数据库一致；`test_orm_crud.py` 会创建临时测试用户和登录日志，完成查询后删除测试数据。

## 管理后台 API

Swagger 文档启动后自动生成：`http://127.0.0.1:8001/docs`。

```text
POST   /api/v1/admin/auth/login                 # 管理员登录，返回 JWT
POST   /api/v1/admin/auth/logout                # 管理员退出
GET    /api/v1/admin/auth/me                    # Token 验证与当前管理员
GET    /api/v1/admin/dashboard/stats            # 用户/检测/风险/内容核心指标
GET    /api/v1/admin/dashboard/trends           # 趋势统计，range=7d/30d/90d
GET    /api/v1/admin/users                      # 用户列表
GET    /api/v1/admin/users/{id}                 # 用户详情
PUT    /api/v1/admin/users/{id}                 # 修改用户状态或角色
PUT    /api/v1/admin/users/{id}/status          # 修改用户状态
GET    /api/v1/admin/users/{id}/detections      # 用户历史检测记录
GET    /api/v1/admin/contents                   # 内容列表
GET    /api/v1/admin/contents/{id}              # 内容详情
POST   /api/v1/admin/contents                   # 发布文章/创建内容
PUT    /api/v1/admin/contents/{id}              # 修改文章/内容
DELETE /api/v1/admin/contents/{id}              # 软删除文章/内容
POST   /api/v1/admin/contents/{id}/publish      # 发布内容
POST   /api/v1/admin/contents/{id}/archive      # 下架内容
POST   /api/v1/admin/quizzes                    # 发布题库题目
POST   /api/v1/admin/courses/{id}/quizzes       # 按课程发布题库题目
GET    /api/v1/admin/detections                 # 检测记录列表
GET    /api/v1/admin/detections/stats           # 检测统计
GET    /api/v1/admin/detections/{id}            # 风险详情
GET    /api/v1/admin/detections/history/search  # 查询历史记录
```

初始化管理员账号：

```powershell
cd C:\防诈小程序\backend
python scripts\create_admin.py
```

管理后台接口端到端测试：

```powershell
cd C:\防诈小程序\backend
python scripts\test_admin_api.py
```

## 小程序端 API

小程序端接口同样会进入 Swagger：`http://127.0.0.1:8001/docs`。需要登录的接口使用 `Authorization: Bearer <token>`。

```text
POST /api/v1/auth/wechat-login                 # 微信登录，返回小程序用户 JWT
GET  /api/v1/auth/me                           # 当前小程序用户
GET  /api/v1/user/profile                      # 获取用户信息、评分、统计
GET  /api/v1/content/articles                  # 获取文章列表
GET  /api/v1/content/articles/{id}             # 获取文章详情
GET  /api/v1/content/quizzes                   # 获取题库列表
GET  /api/v1/learn/courses                     # 获取课程/题库列表
GET  /api/v1/learn/courses/{id}/quizzes        # 获取课程题目
POST /api/v1/learn/submit-quiz                 # 提交答题
POST /api/v1/learn/courses/{id}/progress       # 保存学习记录
GET  /api/v1/learn/progress                    # 查询学习进度
POST /api/v1/detection/submit                  # 提交检测内容
GET  /api/v1/detection/records                 # 查询检测历史
GET  /api/v1/detection/records/{id}            # 获取检测结果
```

检测接口仅写入 `det_records` 并按可用 `ai_models` 创建 `ai_detection_tasks` 待处理任务，不在接口层写死 AI 判断逻辑；后续 AI 服务可消费任务并回写检测结果、分析步骤和调用日志。

小程序端接口端到端测试：

```powershell
cd C:\防诈小程序\backend
python scripts\test_app_api.py
```

## AI 能力接入接口

后端提供稳定 AI 网关接口，具体算法服务可独立替换，不影响小程序和后台接口。

```text
POST /api/ai/detect
```

请求：

```json
{
  "user_id": 1,
  "input_type": "text",
  "content": "待检测内容"
}
```

返回：

```json
{
  "risk_level": "none",
  "score": 0,
  "category": "unclassified",
  "analysis": "分析说明",
  "suggestion": "处置建议",
  "task_id": "1",
  "record_id": "1",
  "model_id": "1"
}
```

保存表：`ai_detection_tasks`、`ai_call_logs`、`det_records`。

AI 服务替换方式：配置 `AI_SERVICE_BASE_URL` 后，后端会调用 `{AI_SERVICE_BASE_URL}/detect`；算法服务只需返回 `risk_level`、`score`、`category`、`analysis`、`suggestion` 字段。未配置时本地使用中性占位 Provider，便于联调接口和数据库链路。

AI 网关测试：

```powershell
cd C:\防诈小程序\backend
python scripts\test_ai_gateway.py
```
