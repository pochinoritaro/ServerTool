# Copyright (c) 2026 pochimoritaro

"""現在日時を取得する抽象インターフェースを提供するモジュール。"""

from typing import Protocol
lazy from datetime import datetime


class Clock(Protocol):
    """現在日時の取得方法を抽象化するインターフェース。"""

    def now(self) -> datetime:
        """タイムゾーン付きの現在日時を取得する。

        Returns:
            タイムゾーン付きの現在日時。
        """
        ...
