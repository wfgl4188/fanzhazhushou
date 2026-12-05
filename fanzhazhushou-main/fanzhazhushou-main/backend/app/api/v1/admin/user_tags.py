"""管理后台 — 用户标签管理"""
from fastapi import APIRouter, Query, Request
from sqlalchemy import func, select

from app.api.deps import DbSession
from app.api.v1.admin.deps import CurrentAdmin
from app.api.v1.admin.utils import page_payload, paginate
from app.core.exceptions import BusinessException
from app.core.responses import success
from app.models import UserTag, UserTagRelation

router = APIRouter(prefix="/admin/users/tags", tags=["管理后台-用户标签"])


def tag_to_dict(tag: UserTag, user_count: int = 0) -> dict:
    return {
        "id": str(tag.id),
        "name": tag.name,
        "color": tag.color,
        "category": tag.category,
        "status": tag.status,
        "description": tag.description,
        "userCount": user_count,
        "createdAt": tag.created_at.isoformat() if tag.created_at else None,
        "updatedAt": tag.updated_at.isoformat() if tag.updated_at else None,
    }


@router.get("", summary="用户标签列表")
def list_tags(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=100),
    category: str | None = None,
    status: str | None = None,
) -> dict:
    stmt = select(UserTag).order_by(UserTag.id.desc())
    if category and category != "all":
        stmt = stmt.where(UserTag.category == category)
    if status and status != "all":
        stmt = stmt.where(UserTag.status == status)
    rows, total = paginate(db, stmt, page, pageSize)

    # 批量查询各标签的用户数
    tag_ids = [t.id for t in rows]
    user_counts: dict[int, int] = {}
    if tag_ids:
        count_rows = db.execute(
            select(UserTagRelation.tag_id, func.count(UserTagRelation.id))
            .where(UserTagRelation.tag_id.in_(tag_ids))
            .group_by(UserTagRelation.tag_id)
        ).all()
        user_counts = {row[0]: int(row[1]) for row in count_rows}

    return success(
        page_payload(
            [tag_to_dict(t, user_counts.get(t.id, 0)) for t in rows],
            total, page, pageSize,
        ),
        request_id=request.state.request_id,
    )


@router.post("", summary="创建用户标签")
def create_tag(
    request: Request,
    db: DbSession,
    admin: CurrentAdmin,
    name: str = Query(),
    color: str = Query(default="#2868d8"),
    category: str = Query(default="manual"),
    description: str | None = Query(default=None),
) -> dict:
    existing = db.scalar(select(UserTag).where(UserTag.name == name))
    if existing:
        raise BusinessException("标签名称已存在", code=40901, status_code=409)
    tag = UserTag(name=name, color=color, category=category, description=description or None)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return success(tag_to_dict(tag, 0), request_id=request.state.request_id)


@router.put("/{tag_id}", summary="更新用户标签")
def update_tag(
    request: Request,
    tag_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    name: str | None = None,
    color: str | None = None,
    description: str | None = None,
    status: str | None = None,
) -> dict:
    tag = db.get(UserTag, tag_id)
    if tag is None:
        raise BusinessException("标签不存在", code=40411, status_code=404)
    if name is not None:
        tag.name = name
    if color is not None:
        tag.color = color
    if description is not None:
        tag.description = description
    if status is not None:
        tag.status = status
    db.commit()
    db.refresh(tag)
    return success(tag_to_dict(tag, 0), request_id=request.state.request_id)


@router.delete("/{tag_id}", summary="删除用户标签")
def delete_tag(request: Request, tag_id: int, db: DbSession, admin: CurrentAdmin) -> dict:
    tag = db.get(UserTag, tag_id)
    if tag is None:
        raise BusinessException("标签不存在", code=40411, status_code=404)
    db.delete(tag)
    db.commit()
    return success(None, "已删除", request_id=request.state.request_id)


@router.post("/{tag_id}/users", summary="给用户打标签")
def assign_tag_to_users(
    request: Request,
    tag_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    userIds: list[int] = Query(default=[]),
) -> dict:
    tag = db.get(UserTag, tag_id)
    if tag is None:
        raise BusinessException("标签不存在", code=40411, status_code=404)
    count = 0
    for uid in userIds:
        exists = db.scalar(
            select(UserTagRelation).where(
                UserTagRelation.user_id == uid, UserTagRelation.tag_id == tag_id,
            )
        )
        if exists is None:
            db.add(UserTagRelation(user_id=uid, tag_id=tag_id, created_by=admin.id))
            count += 1
    db.commit()
    return success({"assigned": count}, request_id=request.state.request_id)


@router.delete("/{tag_id}/users", summary="移除用户的标签")
def remove_tag_from_users(
    request: Request,
    tag_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    userIds: list[int] = Query(default=[]),
) -> dict:
    tag = db.get(UserTag, tag_id)
    if tag is None:
        raise BusinessException("标签不存在", code=40411, status_code=404)
    count = 0
    for uid in userIds:
        rel = db.scalar(
            select(UserTagRelation).where(
                UserTagRelation.user_id == uid, UserTagRelation.tag_id == tag_id,
            )
        )
        if rel:
            db.delete(rel)
            count += 1
    db.commit()
    return success({"removed": count}, request_id=request.state.request_id)


@router.get("/{tag_id}/users", summary="查询某标签下的用户")
def get_tag_users(
    request: Request,
    tag_id: int,
    db: DbSession,
    admin: CurrentAdmin,
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=10, ge=1, le=100),
) -> dict:
    tag = db.get(UserTag, tag_id)
    if tag is None:
        raise BusinessException("标签不存在", code=40411, status_code=404)
    stmt = (
        select(UserTagRelation)
        .where(UserTagRelation.tag_id == tag_id)
        .order_by(UserTagRelation.created_at.desc())
    )
    rows, total = paginate(db, stmt, page, pageSize)
    items = [
        {
            "userId": str(r.user_id),
            "taggedAt": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
    return success(page_payload(items, total, page, pageSize), request_id=request.state.request_id)
