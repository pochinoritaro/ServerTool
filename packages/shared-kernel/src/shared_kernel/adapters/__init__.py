# Copyright (c) 2026 pochimoritaro

"""共通抽象インターフェースの標準実装を公開するパッケージ。"""

from shared_kernel.adapters.system_clock import SystemClock
from shared_kernel.adapters.uuid_generator import UuidGenerator

__all__ = [
    "SystemClock",
    "UuidGenerator",
]
