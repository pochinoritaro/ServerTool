# Copyright (c) 2026 pochimoritaro

"""ドメイン層で使用する抽象インターフェースを公開するパッケージ。"""

from shared_kernel.ports.clock import Clock
from shared_kernel.ports.id_generator import IdGenerator

__all__ = [
    "Clock",
    "IdGenerator",
]
