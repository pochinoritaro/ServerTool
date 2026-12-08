# Copyright (c) 2026 pochimoritaro

"""UUIDを生成するIdGenerator実装を提供するモジュール。"""

from uuid import UUID, uuid4


class UuidGenerator:
    """UUID version 4を生成するIdGenerator実装。"""

    def generate(self) -> UUID:
        """新しいUUID version 4を生成する。

        Returns:
            新しいUUID version 4。
        """
        return uuid4()
