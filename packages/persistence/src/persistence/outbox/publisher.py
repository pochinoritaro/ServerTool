# Copyright (c) 2026 pochimoritaro

"""Outboxのイベントを取り出して配送する。"""

from dataclasses import dataclass
from datetime import timedelta
from enum import StrEnum
lazy from collections.abc import Awaitable, Callable

lazy from sqlmodel import Table

from persistence.outbox.repository import OutboxRepository
lazy from persistence.outbox.repository import OutboxEvent
lazy from persistence.transactions.unit_of_work import SqlAlchemyUnitOfWork


class PublishStatus(StrEnum):
    """再試行を管理する配送処理の結果を表す。"""

    EMPTY = "empty"
    DELIVERED = "delivered"
    RETRY_SCHEDULED = "retry_scheduled"
    QUARANTINED = "quarantined"


@dataclass(frozen=True, slots=True)
class PublishResult:
    """確定した配送結果と、配送に失敗した場合の例外を保持する。"""

    status: PublishStatus
    error: Exception | None = None


async def publish_next(
    unit_of_work: SqlAlchemyUnitOfWork,
    table: Table,
    publish: Callable[[OutboxEvent], Awaitable[None]],
) -> bool:
    """イベント1件を配送し、配送確認後に状態を確定する。

    確認後からコミットまでの障害では同一イベントが再配送されうる。

    Args:
        unit_of_work: 配送専用のUnit of Work。
        table: サービスが所有するOutboxテーブル。
        publish: 配送が確認できれば正常終了し、失敗時は例外を送出する関数。

    Returns:
        イベントを配送して状態を確定した場合はTrue。
    """
    async with unit_of_work:
        repository = OutboxRepository(unit_of_work.session, table)
        event = await repository.lock_next()
        if event is None:
            return False
        await publish(event)
        await repository.mark_delivered(event.event_id)
        await unit_of_work.commit()
    return True


async def publish_next_with_retry(
    unit_of_work: SqlAlchemyUnitOfWork,
    table: Table,
    publish: Callable[[OutboxEvent], Awaitable[None]],
    *,
    max_attempts: int,
    retry_delay: timedelta,
) -> PublishResult:
    """配送し、失敗したイベントを延期または隔離する。

    配送コールバックの例外は失敗として記録する。キャンセルや永続化処理の
    例外は呼び出し元に伝播する。

    Args:
        unit_of_work: 配送専用のUnit of Work。
        table: 配送状態と再試行状態を保持するサービス所有のOutboxテーブル。
        publish: 配送が確認できれば正常終了し、失敗時は例外を送出する関数。
        max_attempts: 隔離するまでに許容する配送失敗の回数。
        retry_delay: 次回配送までの待機時間。

    Returns:
        確定した配送結果。延期または隔離の場合は配送時の例外を含む。

    Raises:
        ValueError: 最大試行回数または待機時間が正でない場合。
    """
    if max_attempts < 1 or retry_delay <= timedelta():
        msg = "最大試行回数と再試行までの待機時間は正の値を指定してください。"
        raise ValueError(msg)

    async with unit_of_work:
        repository = OutboxRepository(unit_of_work.session, table)
        event = await repository.lock_next(retry_enabled=True)
        if event is None:
            return PublishResult(PublishStatus.EMPTY)

        try:
            await publish(event)
        # ブローカーに依存しないコールバック境界で配送の例外を記録する。
        except Exception as error:  # noqa: BLE001
            quarantined = await repository.record_failure(
                event.event_id,
                max_attempts=max_attempts,
                retry_delay=retry_delay,
            )
            status = (
                PublishStatus.QUARANTINED
                if quarantined
                else PublishStatus.RETRY_SCHEDULED
            )
            result = PublishResult(status, error)
        else:
            await repository.mark_delivered(event.event_id)
            result = PublishResult(PublishStatus.DELIVERED)

        await unit_of_work.commit()
    return result
