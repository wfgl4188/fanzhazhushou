from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import inspect, text
from sqlalchemy.orm import configure_mappers

import app.models  # noqa: F401
from app.db.base import Base
from app.db.session import engine

CORE_TABLES = [
    "sys_users",
    "sys_user_profiles",
    "sys_user_security_scores",
    "sys_user_login_logs",
    "det_records",
    "det_analysis_steps",
    "det_media",
    "ai_models",
    "ai_detection_tasks",
    "ai_call_logs",
    "cms_contents",
    "cms_categories",
    "cms_courses",
    "cms_course_chapters",
    "cms_quizzes",
    "learn_user_progress",
    "learn_user_quiz_records",
    "sys_admin_users",
    "sys_operation_logs",
]


def assert_same(label: str, table_name: str, model_values: set[str], db_values: set[str]) -> None:
    if model_values != db_values:
        missing = sorted(db_values - model_values)
        extra = sorted(model_values - db_values)
        raise AssertionError(f"{table_name} {label} mismatch; missing={missing}, extra={extra}")


def main() -> int:
    configure_mappers()
    inspector = inspect(engine)

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    for table_name in CORE_TABLES:
        if table_name not in Base.metadata.tables:
            raise AssertionError(f"ORM model missing table: {table_name}")
        if not inspector.has_table(table_name):
            raise AssertionError(f"Database table missing: {table_name}")

        model_table = Base.metadata.tables[table_name]
        db_columns = {column["name"] for column in inspector.get_columns(table_name)}
        model_columns = set(model_table.columns.keys())
        assert_same("columns", table_name, model_columns, db_columns)

        db_indexes = {index["name"] for index in inspector.get_indexes(table_name)}
        model_indexes = {index.name for index in model_table.indexes}
        assert_same("indexes", table_name, model_indexes, db_indexes)

        db_foreign_keys = {foreign_key["name"] for foreign_key in inspector.get_foreign_keys(table_name)}
        model_foreign_keys = {
            constraint.name for constraint in model_table.foreign_key_constraints if constraint.name is not None
        }
        assert_same("foreign keys", table_name, model_foreign_keys, db_foreign_keys)

        print(
            f"OK {table_name}: "
            f"columns={len(model_columns)}, indexes={len(model_indexes)}, foreignKeys={len(model_foreign_keys)}"
        )

    print("ORM模型连接与结构校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
