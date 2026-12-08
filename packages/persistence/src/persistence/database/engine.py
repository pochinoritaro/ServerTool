# Copyright (c) 2026 pochimoritaro

"""非同期データベースエンジンを生成する。"""

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
lazy from sqlalchemy.engine import URL


def create_engine(url: str | URL) -> AsyncEngine:
    """接続取得時に疎通を確認する非同期エンジンを生成する。

    Args:
        url: 非同期ドライバーを指定したデータベース接続URL。

    Returns:
        呼び出し元が終了時に破棄する非同期エンジン。
    """
    return create_async_engine(url, pool_pre_ping=True)
