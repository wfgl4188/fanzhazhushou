from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import get_settings
from app.db.session import ping_database


def main() -> int:
    settings = get_settings()
    try:
        result = ping_database()
    except Exception as exc:
        print("数据库连接失败")
        print(f"连接目标: {settings.mysql_user}@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_database}")
        print(f"错误信息: {exc}")
        return 1

    print("数据库连接成功")
    print(f"连接目标: {settings.mysql_user}@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_database}")
    print(f"当前数据库: {result['database']}")
    print(f"MySQL版本: {result['version']}")
    print(f"数据表数量: {result['tableCount']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
