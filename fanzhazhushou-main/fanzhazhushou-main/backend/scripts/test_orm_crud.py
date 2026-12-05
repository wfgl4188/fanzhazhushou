from pathlib import Path
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import SysUser, SysUserLoginLog, SysUserProfile


def main() -> int:
    openid = f"orm_test_{uuid4().hex}"
    login_log_id: int | None = None
    user_id: int | None = None

    with SessionLocal() as session:
        user = SysUser(openid=openid, nickname="ORM Test User", role="normal", risk_level="none", status="active")
        user.profile = SysUserProfile(real_name="ORM测试", gender="unknown")
        session.add(user)
        session.flush()
        user_id = user.id

        login_log = SysUserLoginLog(user_id=user.id, login_type="password", ip_address="127.0.0.1", success=1)
        session.add(login_log)
        session.commit()
        login_log_id = login_log.id
        print(f"新增成功: user_id={user_id}, login_log_id={login_log_id}")

    with SessionLocal() as session:
        found_user = session.scalar(select(SysUser).where(SysUser.openid == openid))
        if found_user is None or found_user.profile is None:
            raise AssertionError("查询失败: 未找到测试用户或用户扩展资料")
        found_log = session.scalar(select(SysUserLoginLog).where(SysUserLoginLog.id == login_log_id))
        if found_log is None or found_log.user is None or found_log.user.id != found_user.id:
            raise AssertionError("查询失败: 未找到测试登录日志或逻辑关联")
        print(f"查询成功: openid={found_user.openid}, profile_id={found_user.profile.id}")

        session.delete(found_log)
        session.delete(found_user)
        session.commit()
        print("删除成功: 测试用户与登录日志已清理")

    with SessionLocal() as session:
        remaining_user = session.scalar(select(SysUser).where(SysUser.id == user_id))
        remaining_log = session.scalar(select(SysUserLoginLog).where(SysUserLoginLog.id == login_log_id))
        if remaining_user is not None or remaining_log is not None:
            raise AssertionError("删除校验失败: 测试数据仍存在")

    print("ORM增删查测试通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
