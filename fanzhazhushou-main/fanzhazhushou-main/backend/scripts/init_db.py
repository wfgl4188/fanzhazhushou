"""初始化数据库 — 建表 + 种子数据"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db.base import Base
from app.db.session import engine, ping_database
from app.models import *  # noqa: F401,F403 — 确保所有 ORM 模型已导入


def main() -> int:
    print("=" * 60)
    print("AI反诈助手 — 数据库初始化")
    print("=" * 60)

    try:
        result = ping_database()
        print(f"数据库连接成功: {result['database']} (MySQL {result['version']})")
        print(f"当前已有表: {result['tableCount']} 个")
    except Exception as exc:
        print(f"数据库连接失败: {exc}")
        print("请确认 .env 中 MySQL 配置正确，且数据库服务已启动。")
        return 1

    print("\n正在创建/更新数据表...")
    Base.metadata.create_all(bind=engine)
    print("数据表创建完成。")

    result2 = ping_database()
    print(f"当前表数量: {result2['tableCount']} 个")

    seed_path = ROOT / "migrations" / "seed.sql"
    if seed_path.exists():
        print(f"\n正在执行种子数据: {seed_path}")
        from sqlalchemy import text
        from app.db.session import SessionLocal
        with SessionLocal() as session:
            sql = seed_path.read_text(encoding="utf-8")
            for statement in sql.split(";"):
                stmt = statement.strip()
                if stmt and not stmt.startswith("--"):
                    try:
                        session.execute(text(stmt))
                    except Exception as exc:
                        print(f"  跳过: {str(exc)[:80]}")
            session.commit()
        print("种子数据执行完成。")
    else:
        print("种子数据文件不存在，跳过。")

    print("\n" + "=" * 60)
    print("数据库初始化完成！")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
