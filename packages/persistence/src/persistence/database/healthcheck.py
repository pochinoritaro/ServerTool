# Copyright (c) 2026 pochimoritaro

"""データベースに問い合わせて接続の健全性を確認する。"""

from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import text
lazy from sqlalchemy.ext.asyncio import AsyncEngine


async def check_database(engine: AsyncEngine) -> bool:
    """接続を取得してSELECT 1を実行する。

    Args:
        engine: 確認対象のエンジン。

    Returns:
        問い合わせが成功し、結果が1ならTrue。
    """
    try:
        async with engine.connect() as connection:
            result: object = await connection.scalar(text("SELECT 1"))
            return result == 1
    except SQLAlchemyError, OSError:
        return False
