# Copyright (c) 2026 pochimoritaro

"""識別子を生成する抽象インターフェースを提供するモジュール。"""

from typing import Protocol
lazy from uuid import UUID


class IdGenerator(Protocol):
    """UUIDの生成方法を抽象化するインターフェース。"""

    def generate(self) -> UUID:
        """新しい識別子を生成する。

        Returns:
            新しいUUID。
        """
        ...
