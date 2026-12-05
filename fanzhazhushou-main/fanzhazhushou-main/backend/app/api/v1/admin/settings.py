"""管理后台 — 系统配置 & 通知模板 & 权限管理"""
from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import SysAdminUser, SysConfig, SysNotificationTemplate, SysRolePermission

router = APIRouter(prefix="/admin", tags=["管理后台-系统管理"])


# ============================================================
# 系统配置
# ============================================================

@router.get("/settings", summary="获取所有系统配置")
def list_settings(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    rows = db.scalars(select(SysConfig).order_by(SysConfig.id)).all()
    return success(
        [
            {
                "id": str(c.id),
                "configKey": c.config_key,
                "configValue": c.config_value,
                "configType": c.config_type,
                "description": c.description,
            }
            for c in rows
        ],
        request_id=request.state.request_id,
    )


@router.put("/settings/{config_key}", summary="更新系统配置")
def update_setting(
    request: Request,
    config_key: str,
    db: DbSession,
    admin: CurrentAdmin,
    configValue: str | None = Query(default=None),
) -> dict:
    config = db.scalar(select(SysConfig).where(SysConfig.config_key == config_key))
    if config is None:
        raise BusinessException("配置项不存在", code=40407, status_code=404)
    if configValue is not None:
        config.config_value = configValue
    db.commit()
    db.refresh(config)
    return success(
        {"id": str(config.id), "configKey": config.config_key, "configValue": config.config_value, "configType": config.config_type},
        request_id=request.state.request_id,
    )


# ============================================================
# 通知模板
# ============================================================

@router.get("/notifications", summary="通知模板列表")
def list_notifications(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    type: str | None = None,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    stmt = select(SysNotificationTemplate).order_by(SysNotificationTemplate.id.desc())
    if type and type != "all":
        stmt = stmt.where(SysNotificationTemplate.type == type)
    if status and status != "all":
        stmt = stmt.where(SysNotificationTemplate.status == status)
    rows, total = paginate(db, stmt, page, pageSize)
    return success(
        page_payload(
            [
                {
                    "id": str(t.id),
                    "name": t.name,
                    "type": t.type,
                    "titleTemplate": t.title_template,
                    "bodyTemplate": t.body_template,
                    "variables": t.variables,
                    "status": t.status,
                    "createdAt": t.created_at.isoformat() if t.created_at else None,
                }
                for t in rows
            ],
            total,
            page,
            pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.put("/notifications/{template_id}", summary="更新通知模板状态")
def update_notification(
    request: Request,
    template_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    status: str = Query(pattern="^(active|disabled)$"),
) -> dict:
    template = db.get(SysNotificationTemplate, template_id)
    if template is None:
        raise BusinessException("通知模板不存在", code=40408, status_code=404)
    template.status = status
    db.commit()
    return success({"id": str(template.id), "status": template.status}, request_id=request.state.request_id)


# ============================================================
# 权限管理
# ============================================================

# 权限定义 (模块 → 权限点)
PERM_MODULES = [
    {
        "key": "dashboard", "label": "仪表盘",
        "children": [{"key": "dashboard:view", "label": "查看仪表盘", "description": "访问运营驾驶舱"}],
    },
    {
        "key": "users", "label": "用户中心",
        "children": [
            {"key": "users:list:view", "label": "查看用户列表", "description": "浏览用户基本信息"},
            {"key": "users:list:manage", "label": "管理用户", "description": "编辑用户信息、调整状态"},
            {"key": "users:profiles", "label": "查看用户画像", "description": "访问用户画像分析页"},
            {"key": "users:guardian", "label": "查看家庭守护", "description": "查看守护绑定关系"},
        ],
    },
    {
        "key": "risk", "label": "风险中心",
        "children": [
            {"key": "risk:events:view", "label": "查看风险事件", "description": "浏览风险检测记录"},
            {"key": "risk:events:manage", "label": "处理风险事件", "description": "审核、处置风险事件"},
            {"key": "risk:rules:view", "label": "查看风险规则", "description": "浏览风险规则配置"},
            {"key": "risk:rules:manage", "label": "管理风险规则", "description": "编辑规则、关键词"},
            {"key": "risk:reports:view", "label": "查看举报", "description": "浏览用户举报"},
            {"key": "risk:reports:manage", "label": "处理举报", "description": "审核处理用户举报"},
        ],
    },
    {
        "key": "content", "label": "内容运营",
        "children": [
            {"key": "content:news:view", "label": "查看资讯", "description": "浏览资讯列表"},
            {"key": "content:news:manage", "label": "管理资讯", "description": "发布、编辑资讯"},
            {"key": "content:courses:view", "label": "查看课程", "description": "浏览课程列表"},
            {"key": "content:courses:manage", "label": "管理课程", "description": "编辑课程和章节"},
            {"key": "content:quiz:view", "label": "查看题库", "description": "浏览题目列表"},
            {"key": "content:quiz:manage", "label": "管理题库", "description": "编辑题库"},
        ],
    },
    {
        "key": "ai", "label": "AI能力中心",
        "children": [
            {"key": "ai:models:view", "label": "查看模型", "description": "浏览模型配置"},
            {"key": "ai:models:manage", "label": "管理模型", "description": "调整模型参数"},
            {"key": "ai:rag:view", "label": "查看知识库", "description": "浏览RAG知识库"},
        ],
    },
    {
        "key": "stats", "label": "数据分析",
        "children": [{"key": "stats:view", "label": "查看数据分析", "description": "访问所有分析页面"}],
    },
    {
        "key": "settings", "label": "系统管理",
        "children": [
            {"key": "settings:admins:view", "label": "查看管理员", "description": "浏览管理员列表"},
            {"key": "settings:admins:manage", "label": "管理管理员", "description": "创建、编辑管理员"},
            {"key": "settings:config:view", "label": "查看系统配置", "description": "浏览系统参数"},
            {"key": "settings:config:manage", "label": "管理系统配置", "description": "修改系统参数"},
        ],
    },
]

ALL_PERM_KEYS = [c["key"] for m in PERM_MODULES for c in m.get("children", [m])]

# 默认权限矩阵 (当 DB 无数据时使用)
DEFAULT_PERMISSIONS: dict[str, set[str]] = {
    "super_admin": set(ALL_PERM_KEYS),
    "admin": {
        "dashboard:view", "users:list:view", "users:list:manage", "users:profiles", "users:guardian",
        "risk:events:view", "risk:events:manage", "risk:rules:view", "risk:rules:manage",
        "risk:reports:view", "risk:reports:manage",
        "content:news:view", "content:news:manage", "content:courses:view", "content:courses:manage",
        "content:quiz:view", "content:quiz:manage",
        "ai:models:view", "ai:rag:view",
        "stats:view", "settings:admins:view", "settings:config:view",
    },
    "operator": {
        "dashboard:view", "users:list:view", "users:profiles",
        "risk:events:view", "risk:events:manage", "risk:rules:view", "risk:reports:view", "risk:reports:manage",
        "content:news:view", "content:news:manage", "content:courses:view", "content:quiz:view",
        "ai:models:view", "ai:rag:view", "stats:view",
    },
    "viewer": {
        "dashboard:view", "users:list:view", "users:profiles",
        "risk:events:view", "risk:rules:view",
        "content:news:view", "content:courses:view", "content:quiz:view",
        "ai:models:view", "ai:rag:view", "stats:view",
        "settings:admins:view", "settings:config:view",
    },
}

ROLE_META = {
    "super_admin": {"name": "超级管理员", "description": "系统最高权限，可管理所有功能和设置", "color": "#e54545"},
    "admin": {"name": "管理员", "description": "管理日常运营，可查看和操作大部分功能", "color": "#f0a040"},
    "operator": {"name": "运营人员", "description": "处理内容审核、风险事件等日常运营工作", "color": "#5b8cce"},
    "viewer": {"name": "观察员", "description": "只读权限，可查看数据报表和分析", "color": "#22a56f"},
}


def _get_permissions_from_db(db: DbSession) -> dict[str, set[str]]:
    """从数据库读取权限矩阵"""
    rows = db.scalars(select(SysRolePermission)).all()
    result: dict[str, set[str]] = {}
    for r in rows:
        result.setdefault(r.role, set()).add(r.perm_key)
    return result


@router.get("/permissions", summary="获取权限矩阵")
def get_permissions(request: Request, db: DbSession, admin: CurrentAdmin) -> dict:
    # 读取 DB 中的权限，若无则使用默认值
    db_perms = _get_permissions_from_db(db)
    if not db_perms:
        db_perms = {k: v.copy() for k, v in DEFAULT_PERMISSIONS.items()}

    # 统计各角色人数
    role_counts = dict(
        db.execute(
            select(SysAdminUser.role, func.count(SysAdminUser.id))
            .where(SysAdminUser.status == "active")
            .group_by(SysAdminUser.role)
        ).all()
    )

    roles = []
    for key in ["super_admin", "admin", "operator", "viewer"]:
        meta = ROLE_META.get(key, {})
        perms = db_perms.get(key, set())
        roles.append({
            "key": key,
            "name": meta.get("name", key),
            "description": meta.get("description", ""),
            "color": meta.get("color", "#a0aec0"),
            "userCount": int(role_counts.get(key, 0)),
            "permissions": sorted(perms),
        })

    return success(
        {"roles": roles, "permModules": PERM_MODULES, "totalPerms": len(ALL_PERM_KEYS)},
        request_id=request.state.request_id,
    )


@router.put("/permissions/{role}", summary="更新角色权限")
def update_permissions(
    request: Request,
    role: str,
    db: DbSession,
    admin: CurrentAdmin,
    permKeys: list[str] = Query(default=[]),
) -> dict:
    """替换指定角色的全部权限（super_admin 不可修改）"""
    if role not in DEFAULT_PERMISSIONS:
        raise BusinessException("未知角色", code=40409, status_code=404)
    if role == "super_admin":
        raise BusinessException("超级管理员权限不可修改", code=40310, status_code=403)

    # 删除旧权限
    for old in db.scalars(select(SysRolePermission).where(SysRolePermission.role == role)).all():
        db.delete(old)

    # 插入新权限
    for pk in perm_keys:
        db.add(SysRolePermission(role=role, perm_key=pk))
    db.commit()

    return success(
        {"role": role, "permissions": sorted(perm_keys)},
        request_id=request.state.request_id,
    )
