from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Date, DateTime, text
from sqlalchemy.dialects.mysql import BIGINT, INTEGER, TINYINT
from sqlalchemy.orm import Mapped, mapped_column

BigIntPk = BIGINT(unsigned=True)
UnsignedBigInt = BIGINT(unsigned=True)
UnsignedInt = INTEGER(unsigned=True)
UnsignedTinyInt = TINYINT(unsigned=True)


def pk_column(comment: str | None = None) -> Mapped[int]:
    return mapped_column(BigIntPk, primary_key=True, autoincrement=True, comment=comment)


def created_at_column(comment: str = "创建时间") -> Mapped[datetime]:
    return mapped_column(DateTime, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment=comment)


def updated_at_column(comment: str = "更新时间") -> Mapped[datetime]:
    return mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=text("CURRENT_TIMESTAMP"),
        comment=comment,
    )


JsonDict = dict[str, Any]
DateOrNone = date | None
DateTimeOrNone = datetime | None
DecimalOrNone = Decimal | None
