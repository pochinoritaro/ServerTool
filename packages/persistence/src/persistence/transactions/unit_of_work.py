# Copyright (c) 2026 pochimoritaro

"""SQLAlchemyによるトランザクション境界を提供する。"""

lazy from types import TracebackType
lazy from typing import Self

from shared_kernel.application.unit_of_work import UnitOfWork
lazy from sqlalchemy.ext.asyncio import async_sessionmaker
lazy from sqlmodel.ext.asyncio.session import AsyncSession

from persistence.exception import TransactionStateError


class SqlAlchemyUnitOfWork(UnitOfWork):
    """セッションを管理し、明示的なコミットで変更を確定する。"""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        """使用するセッションファクトリを保持する。

        Args:
            session_factory: 処理開始時にセッションを生成するファクトリ。
        """
        self._session_factory = session_factory
        self._session: AsyncSession | None = None
        self._finished = False

    @property
    def session(self) -> AsyncSession:
        """進行中のトランザクションのセッションを取得する。

        Returns:
            Repositoryが共有するセッション。

        Raises:
            TransactionStateError: トランザクションが進行中でない場合。
        """
        if self._session is None or self._finished:
            msg = "トランザクションが進行中ではありません。"
            raise TransactionStateError(msg)
        return self._session

    async def __aenter__(self) -> Self:
        """新しいセッションとトランザクションを開始する。

        Returns:
            開始済みのUnit of Work。

        Raises:
            TransactionStateError: 同じインスタンスが使用中の場合。
        """
        if self._session is not None:
            msg = "Unit of Workはすでに使用中です。"
            raise TransactionStateError(msg)
        session = self._session_factory()
        self._session = session
        self._finished = True
        try:
            await session.begin()
        except BaseException:
            await self._close(session)
            raise
        self._finished = False
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """未確定の変更をロールバックし、セッションを閉じる。

        Args:
            exc_type: 処理中に発生した例外の型。
            exc_value: 処理中に発生した例外。
            traceback: 処理中に発生した例外のトレースバック。
        """
        session = self._session
        if session is None:
            return
        try:
            if not self._finished:
                await self.rollback()
        finally:
            await self._close(session)

    async def _close(self, session: AsyncSession) -> None:
        try:
            await session.close()
        finally:
            self._session = None

    async def commit(self) -> None:
        """進行中のトランザクションを確定する。"""
        await self.session.commit()
        self._finished = True

    async def rollback(self) -> None:
        """進行中のトランザクションの変更を破棄する。"""
        await self.session.rollback()
        self._finished = True
