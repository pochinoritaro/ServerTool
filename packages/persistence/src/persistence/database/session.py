# Copyright (c) 2026 pochimoritaro

"""SQLModelの非同期セッションファクトリを生成する。"""

from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
lazy from sqlalchemy.ext.asyncio import AsyncEngine


def create_session_factory(
    engine: AsyncEngine,
) -> async_sessionmaker[AsyncSession]:
    """指定されたエンジン用のセッションファクトリを生成する。

    Args:
        engine: セッションに接続を提供する非同期エンジン。

    Returns:
        呼び出すたびに独立したセッションを生成するファクトリ。
    """
    return async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
