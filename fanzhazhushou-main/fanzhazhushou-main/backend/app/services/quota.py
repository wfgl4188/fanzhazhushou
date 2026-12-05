"""订阅消息额度池（智能守护二期 §9.3）

落库位置：`sys_users.extension.sub_msg_quota.<模板键>`，形如
`{"sub_msg_quota": {"risk_alert": 3}}`。

写入一律走单条 `UPDATE ... JSON_MERGE_PATCH(...)` 原子累加，禁止「先查后改」，避免并发超发。
"""
import re

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import SysUser

# 扩展字段的一级键（与《真实业务接入计划.md》§9.3 完全一致，前端禁止另起平铺字段）
EXTENSION_KEY = "sub_msg_quota"
# 风险预警模板键（额度以「用户 × 模板」为粒度计数）
DEFAULT_TEMPLATE = "risk_alert"
# 单次上报的模板数上限（防止异常 payload 放大额度）
MAX_REPORT_COUNT = 20

_KEY_RE = re.compile(r"^[A-Za-z0-9_]{1,32}$")

_ACCEPT_VALUES = {"accept", "accepted", "ok", "success", "true", "1"}

_TEMPLATE_LIST_KEYS = ("templates", "tmplIds", "tmpl_ids", "templateIds", "template_ids", "accepted")


def safe_template_key(template: str | None) -> str:
    """模板键白名单校验：非法键回退默认模板，避免 JSON 路径注入 / 结构污染。"""
    key = (template or "").strip()
    return key if _KEY_RE.match(key) else DEFAULT_TEMPLATE


def normalize_templates(body: object) -> list[str]:
    """兼容多种上报载荷，统一解析出「授权成功的模板列表」。

    支持的形态：
    - `["tmpl-a", "tmpl-b"]`（前端 guardian.vue 直接透传 wx 返回的 accepted 数组）
    - `{"templates": [...]}`（api.js JSDoc 约定）
    - `{"tmpl1": "accept", "tmpl2": "reject"}`（按模板逐个上报授权结果）
    - `{"count": 2}`（仅上报数量）
    """
    if body is None:
        return []
    if isinstance(body, list):
        return [str(item) for item in body if str(item or "").strip()]
    if isinstance(body, dict):
        for key in _TEMPLATE_LIST_KEYS:
            value = body.get(key)
            if isinstance(value, list):
                return [str(item) for item in value if str(item or "").strip()]
        accepted = [
            str(key)
            for key, value in body.items()
            if isinstance(value, str) and value.strip().lower() in _ACCEPT_VALUES
        ]
        if accepted:
            return accepted
        count = body.get("count")
        if isinstance(count, int) and count > 0:
            return [DEFAULT_TEMPLATE] * min(count, MAX_REPORT_COUNT)
    return []


def read_pool(db: Session, user_id: int) -> dict[str, int]:
    """读取整池额度（键为模板键），非法值统一归零。"""
    extension = db.execute(select(SysUser.extension).where(SysUser.id == user_id)).scalar()
    if not isinstance(extension, dict):
        return {}
    pool = extension.get(EXTENSION_KEY)
    if not isinstance(pool, dict):
        return {}
    result: dict[str, int] = {}
    for key, value in pool.items():
        try:
            result[str(key)] = max(int(value), 0)
        except (TypeError, ValueError):
            result[str(key)] = 0
    return result


def get_quota(db: Session, user_id: int, template: str = DEFAULT_TEMPLATE) -> int:
    """读取指定模板的额度余量。"""
    return read_pool(db, user_id).get(safe_template_key(template), 0)


def add_quota(db: Session, user_id: int, template: str = DEFAULT_TEMPLATE, delta: int = 1) -> int:
    """原子累加额度并返回最新余量（单条 UPDATE，先查后改会并发超发）。

    使用 `JSON_MERGE_PATCH` 而非 `JSON_SET`：MySQL 的 `JSON_SET`/`JSON_INSERT`
    在「父级对象不存在」时会静默忽略该路径（如对 `{}` 执行
    `JSON_SET(doc, '$.sub_msg_quota.risk_alert', 2)` 仍返回 `{}`），
    而 `JSON_MERGE_PATCH` 会按 RFC 7396 递归合并并自动补建父级对象，
    同时保留同一父级下的其它模板键。
    """
    if delta <= 0:
        return get_quota(db, user_id, template)

    key = safe_template_key(template)
    path = f"$.{EXTENSION_KEY}.{key}"
    db.execute(
        text(
            """
            UPDATE sys_users
            SET extension = JSON_MERGE_PATCH(
                COALESCE(extension, JSON_OBJECT()),
                JSON_OBJECT(
                    :pool_key,
                    JSON_OBJECT(
                        :template_key,
                        COALESCE(CAST(JSON_EXTRACT(extension, :path) AS UNSIGNED), 0) + :delta
                    )
                )
            )
            WHERE id = :user_id
            """
        ),
        {
            "pool_key": EXTENSION_KEY,
            "template_key": key,
            "path": path,
            "delta": int(delta),
            "user_id": int(user_id),
        },
    )
    db.commit()
    return get_quota(db, user_id, key)
