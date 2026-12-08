# Copyright (c) 2026 pochimoritaro

"""PostgreSQLへの非同期接続設定を提供する。"""

from dataclasses import dataclass, field

from sqlalchemy import URL


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    """接続先と認証情報を保持する。"""

    host: str
    database: str
    username: str
    password: str = field(repr=False)
    port: int = 5432

    def to_url(self) -> URL:
        """設定からasyncpg用の接続URLを組み立てる。

        Returns:
            非同期エンジンに渡す接続URL。
        """
        return URL.create(
            "postgresql+asyncpg",
            host=self.host,
            port=self.port,
            database=self.database,
            username=self.username,
            password=self.password,
        )
