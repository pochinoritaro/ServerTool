# Copyright (c) 2026 pochimoritaro

"""サービス所有のInboxテーブルに受信イベントを記録する。"""

lazy from uuid import UUID

from sqlalchemy.dialects.postgresql import insert
lazy from sqlmodel import Table
lazy from sqlmodel.ext.asyncio.session import AsyncSession


class InboxRepository:
    """イベントIDの一意制約を使い、受信イベントの重複を判定する。"""

    def __init__(self, session: AsyncSession, table: Table) -> None:
        """サービスのセッションとテーブルを保持する。

        Args:
            session: 業務処理と共有するセッション。
            table: UUID型で一意制約を持つevent_id列のあるテーブル。
                その他の必須列にはサーバー側の既定値を設定する。
        """
        self._session = session
        self._table = table

    async def try_record(self, event_id: UUID) -> bool:
        """イベントを記録し、新規の場合だけ業務処理を行えるようにする。

        呼び出し元はTrueの場合に業務データを更新し、
        同じUnit of Workで両方の変更をコミットする。

        Args:
            event_id: 受信イベントのID。

        Returns:
            新たに記録した場合はTrue。すでに記録済みならFalse。
        """
        column = self._table.c.event_id
        stmt = (
            insert(self._table)
            .values(event_id=event_id)
            .on_conflict_do_nothing(index_elements=[column])
            .returning(column)
        )
        result = await self._session.exec(stmt)
        return result.scalar_one_or_none() is not None
