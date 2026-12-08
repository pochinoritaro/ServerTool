# Copyright (c) 2026 pochimoritaro

"""CommandとQueryのHandler抽象型を提供するモジュール。"""

from typing import Protocol

from shared_kernel.application.command import Command
from shared_kernel.application.query import Query


class Handler[RequestT, ResultT](Protocol):
    """要求を処理して結果を返す汎用インターフェース。"""

    async def handle(self, request: RequestT) -> ResultT:
        """要求を処理する。

        Args:
            request: 処理対象の要求。

        Returns:
            要求の処理結果。
        """
        ...


class CommandHandler[CommandT: Command](Handler[CommandT, None], Protocol):
    """Commandを処理するインターフェース。"""


class QueryHandler[QueryT: Query, ResultT](
    Handler[QueryT, ResultT],
    Protocol,
):
    """Queryを処理するインターフェース。"""
