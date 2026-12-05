from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import SysAdminUser


def main() -> int:
    username = input("管理员用户名 [admin]: ").strip() or "admin"
    password = input("管理员密码 [Admin@123456]: ").strip() or "Admin@123456"
    nickname = input("管理员昵称 [系统管理员]: ").strip() or "系统管理员"
    role = input("角色 [super_admin/admin/operator/viewer] [super_admin]: ").strip() or "super_admin"
    if role not in {"super_admin", "admin", "operator", "viewer"}:
        print("角色不合法")
        return 1

    with SessionLocal() as session:
        existing = session.query(SysAdminUser).filter(SysAdminUser.username == username).first()
        if existing:
            existing.password_hash = hash_password(password)
            existing.nickname = nickname
            existing.role = role
            existing.status = "active"
            action = "更新"
        else:
            session.add(
                SysAdminUser(
                    username=username,
                    nickname=nickname,
                    password_hash=hash_password(password),
                    role=role,
                    status="active",
                )
            )
            action = "创建"
        session.commit()

    print(f"管理员 {username} {action}成功")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
