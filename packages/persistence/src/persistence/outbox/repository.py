# Copyright (c) 2026 pochimoritaro

"""サービス所有のOutboxテーブルを操作する。"""

from dataclasses import dataclass
lazy from datetime import timedelta
lazy from uuid import UUID

from sqlmodel import case, func, insert, select, update
lazy from sqlmodel import Table
lazy from sqlmodel.ext.asyncio.session import AsyncSession


@dataclass(frozen=True, slots=True)
class OutboxEvent:
    """イベントIDとシリアライズ済みのイベントを保持する。"""

    event_id: UUID
    payload: str


class OutboxRepository:
    """呼び出し元のセッションで送信イベントを管理する。"""

    def __init__(self, session: AsyncSession, table: Table) -> None:
        """サービスのセッションとテーブルを保持する。

        Args:
            session: 業務処理または配送処理のセッション。
            table: UUID型のevent_id主キー、文字列型のpayload、
                タイムゾーン付きのcreated_atとdelivered_atを持つテーブル。
                delivered_atは未配送時にNULLとする。
        """
        self._session = session
        self._table = table

    async def add(self, event: OutboxEvent) -> None:
        """進行中のトランザクションにイベントの挿入を加える。

        Args:
            event: 保存する送信イベント。
        """
        await self._session.exec(
            insert(self._table).values(
                event_id=event.event_id,
                payload=event.payload,
                created_at=func.now(),
                delivered_at=None,
            ),
        )

    async def lock_next(
        self, *, retry_enabled: bool = False
    ) -> OutboxEvent | None:
        """未配送のイベントを取得し、行ロックを取る。

        Args:
            retry_enabled: 再試行日時に達し、隔離されていない行のみを取得する。

        Returns:
            ロックできたイベント。対象がなければNone。
        """
        columns = self._table.c
        stmt = (
            select(columns.event_id, columns.payload)
            .where(columns.delivered_at.is_(None))
            .order_by(columns.created_at, columns.event_id)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if retry_enabled:
            stmt = stmt.where(
                columns.quarantined_at.is_(None),
                columns.next_attempt_at <= func.statement_timestamp(),
            )
        row = (await self._session.exec(stmt)).one_or_none()
        return None if row is None else OutboxEvent(*row)

    async def record_failure(
        self, event_id: UUID, *, max_attempts: int, retry_delay: timedelta
    ) -> bool:
        """ロック済みのイベントに配送失敗を記録する。

        Args:
            event_id: 同じトランザクションでロックしたイベントのID。
            max_attempts: 隔離するまでに許容する配送失敗の回数。
            retry_delay: 次回配送までの待機時間。

        Returns:
            今回の失敗で隔離した場合はTrue。
        """
        columns = self._table.c
        attempts = columns.attempt_count + 1
        now = func.statement_timestamp()
        result = await self._session.exec(
            update(self._table)
            .where(
                columns.event_id == event_id, columns.delivered_at.is_(None)
            )
            .values(
                attempt_count=attempts,
                next_attempt_at=now + retry_delay,
                quarantined_at=case((attempts >= max_attempts, now)),
            )
            .returning(columns.quarantined_at)
        )
        return result.one()[0] is not None

    async def mark_delivered(self, event_id: UUID) -> None:
        """取得したイベントに配送日時を記録する。

        Args:
            event_id: 同じトランザクションでロックしたイベントのID。
        """
        columns = self._table.c
        await self._session.exec(
            update(self._table)
            .where(
                columns.event_id == event_id, columns.delivered_at.is_(None)
            )
            .values(delivered_at=func.statement_timestamp()),
        )
