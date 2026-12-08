# Copyright (c) 2026 pochimoritaro

"""Unit of Workの抽象インターフェースを提供するモジュール。"""

from typing import Protocol, Self
lazy from types import TracebackType


class UnitOfWork(Protocol):
    """トランザクション境界を抽象化するインターフェース。

    Unit of Workはasync withの開始時にトランザクションを開始する。
    変更の確定には明示的なcommitを必要とし、正常終了だけでは確定しない。
    commitされないまま境界を終了した場合と、境界内で例外が発生した場合は、
    変更をrollbackする。具体実装は、この状態遷移を同じ契約で提供する。

    二重commitや終了後の操作に対する状態管理と例外の型は、具体実装の責務とする。
    """

    async def __aenter__(self) -> Self:
        """トランザクション境界を開始する。

        新しいトランザクションを開始し、操作可能な状態に遷移する。

        Returns:
            開始されたUnit of Work自身。
        """
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """トランザクション境界を終了する。

        未確定の変更がある場合はrollbackする。境界内で発生した例外は抑制せず、
        呼び出し元へ伝播させる。

        Args:
            exc_type: 発生した例外の型。
            exc_value: 発生した例外。
            traceback: 発生した例外のトレースバック。
        """
        ...

    async def commit(self) -> None:
        """現在のトランザクションの変更を確定し、確定済み状態に遷移する。"""
        ...

    async def rollback(self) -> None:
        """現在のトランザクションの変更を破棄し、破棄済み状態に遷移する。"""
        ...
