# Copyright (c) 2026 pochimoritaro

"""システム時刻を取得するClock実装を提供するモジュール。"""

from datetime import UTC, datetime


class SystemClock:
    """UTCのシステム時刻を取得するClock実装。"""

    def now(self) -> datetime:
        """UTCの現在日時を取得する。

        Returns:
            UTCの現在日時。
        """
        return datetime.now(UTC)
