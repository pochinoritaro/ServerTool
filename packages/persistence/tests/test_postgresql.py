# Copyright (c) 2026 XXXXX

"""PostgreSQL上で永続化基盤のトランザクションを検証する。"""

import asyncio
import os
from datetime import timedelta
from uuid import UUID, uuid4
lazy from collections.abc import AsyncIterator

import pytest
from persistence.database.engine import create_engine
from persistence.database.session import create_session_factory
from persistence.inbox.repository import InboxRepository
from persistence.outbox.publisher import (
    PublishStatus,
    publish_next,
    publish_next_with_retry,
)
from persistence.outbox.repository import OutboxEvent, OutboxRepository
from persistence.schema.metadata import create_metadata
from persistence.transactions.unit_of_work import SqlAlchemyUnitOfWork
from sqlalchemy.schema import CreateSchema, DropSchema
from sqlmodel import (
    Column,
    DateTime,
    Integer,
    String,
    Table,
    Uuid,
    func,
    select,
    text,
)

pytestmark = pytest.mark.integration

type Database = tuple[
    SqlAlchemyUnitOfWork, SqlAlchemyUnitOfWork, Table, Table, Table
]


@pytest.fixture
async def database() -> AsyncIterator[Database]:
    """テスト専用スキーマと独立したトランザクション境界を用意する。"""
    url = os.getenv("PERSISTENCE_TEST_DATABASE_URL")
    if not url:
        pytest.skip("PERSISTENCE_TEST_DATABASE_URL を設定してください。")

    schema = f"persistence_test_{uuid4().hex}"
    metadata = create_metadata(schema=schema)
    business = Table(
        "business", metadata, Column("id", Uuid, primary_key=True)
    )
    outbox = Table(
        "outbox",
        metadata,
        Column("event_id", Uuid, primary_key=True),
        Column("payload", String, nullable=False),
        Column("created_at", DateTime(timezone=True), nullable=False),
        Column("delivered_at", DateTime(timezone=True)),
    )
    inbox = Table(
        "inbox", metadata, Column("event_id", Uuid, primary_key=True)
    )
    engine = create_engine(url)
    try:
        async with engine.begin() as connection:
            await connection.execute(CreateSchema(schema))
            await connection.run_sync(metadata.create_all)
        factory = create_session_factory(engine)
        try:
            yield (
                SqlAlchemyUnitOfWork(factory),
                SqlAlchemyUnitOfWork(factory),
                business,
                outbox,
                inbox,
            )
        finally:
            async with engine.begin() as connection:
                await connection.execute(DropSchema(schema, cascade=True))
    finally:
        await engine.dispose()


@pytest.mark.parametrize("commit", [True, False])
async def test_business_and_outbox_are_atomic(
    database: Database,
    *,
    commit: bool,
) -> None:
    """業務データと配送イベントが同じ境界で確定またはロールバックされる。"""
    writer, reader, business, outbox, _ = database
    event = OutboxEvent(uuid4(), "{}")
    async with writer:
        await writer.session.exec(business.insert().values(id=event.event_id))
        await OutboxRepository(writer.session, outbox).add(event)
        if commit:
            await writer.commit()

    async with reader:
        expected = event.event_id if commit else None
        business_ids = await reader.session.exec(select(business.c.id))
        event_ids = await reader.session.exec(select(outbox.c.event_id))
        assert business_ids.one_or_none() == expected
        assert event_ids.one_or_none() == expected


async def test_outbox_skips_locked_rows(
    database: Database,
) -> None:
    """別のワーカーが保持する行を飛ばして次のイベントを取得する。"""
    first, second, _, outbox, _ = database
    oldest = OutboxEvent(UUID(int=1), "oldest")
    newest = OutboxEvent(UUID(int=2), "newest")
    async with first:
        repository = OutboxRepository(first.session, outbox)
        await repository.add(oldest)
        await repository.add(newest)
        await first.commit()

    async with first, second, asyncio.timeout(5):
        assert (
            await OutboxRepository(first.session, outbox).lock_next() == oldest
        )
        assert (
            await OutboxRepository(second.session, outbox).lock_next()
            == newest
        )


async def test_concurrent_inbox_insert(
    database: Database,
) -> None:
    """同一イベントIDの並行記録では片方のトランザクションだけが成功する。"""
    first, second, _, _, inbox = database
    event_id = uuid4()
    first_inserted = asyncio.Event()
    second_started = asyncio.Event()

    async def record_first() -> bool:
        async with first:
            inserted = await InboxRepository(first.session, inbox).try_record(
                event_id
            )
            first_inserted.set()
            await second_started.wait()
            await first.commit()
        return inserted

    async def record_second() -> bool:
        await first_inserted.wait()
        async with second:
            await second.session.connection()
            second_started.set()
            inserted = await InboxRepository(second.session, inbox).try_record(
                event_id
            )
            await second.commit()
        return inserted

    async with asyncio.timeout(5), asyncio.TaskGroup() as tasks:
        first_task = tasks.create_task(record_first())
        second_task = tasks.create_task(record_second())
    assert first_task.result() is True
    assert second_task.result() is False


async def test_outbox_can_be_reclaimed_after_legacy_publish_fails(
    database: Database,
) -> None:
    """従来のAPIは配送例外を伝播し、別セッションが再取得できる。"""
    worker, reader, _, outbox, _ = database
    event = OutboxEvent(uuid4(), "{}")
    error = RuntimeError("配送失敗")

    async def fail(_: OutboxEvent) -> None:
        raise error

    async with worker:
        await OutboxRepository(worker.session, outbox).add(event)
        await worker.commit()

    with pytest.raises(RuntimeError, match="配送失敗"):
        await publish_next(worker, outbox, fail)
    async with reader, asyncio.timeout(5):
        assert (
            await OutboxRepository(reader.session, outbox).lock_next() == event
        )


async def test_outbox_retry_and_quarantine(
    database: Database,
) -> None:
    """失敗した行を延期して後続を配送し、上限で隔離する。"""
    worker, reader, _, outbox, _ = database
    outbox.append_column(
        Column(
            "attempt_count", Integer, nullable=False, server_default=text("0")
        )
    )
    outbox.append_column(
        Column(
            "next_attempt_at",
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
        )
    )
    outbox.append_column(Column("quarantined_at", DateTime(timezone=True)))
    oldest = OutboxEvent(UUID(int=1), "oldest")
    newest = OutboxEvent(UUID(int=2), "newest")
    max_attempts = 2
    delivered: list[OutboxEvent] = []
    error = RuntimeError("配送失敗")

    async def publish(event: OutboxEvent) -> None:
        if event == oldest:
            raise error
        delivered.append(event)

    async with worker:
        connection = await worker.session.connection()
        await connection.run_sync(outbox.drop)
        await connection.run_sync(outbox.create)
        repository = OutboxRepository(worker.session, outbox)
        await repository.add(oldest)
        await repository.add(newest)
        await worker.commit()

    async def run_publish() -> PublishStatus:
        result = await publish_next_with_retry(
            worker,
            outbox,
            publish,
            max_attempts=max_attempts,
            retry_delay=timedelta(hours=1),
        )
        if result.status in {
            PublishStatus.RETRY_SCHEDULED,
            PublishStatus.QUARANTINED,
        }:
            assert result.error is error
        return result.status

    assert await run_publish() is PublishStatus.RETRY_SCHEDULED
    assert await run_publish() is PublishStatus.DELIVERED
    assert await run_publish() is PublishStatus.EMPTY
    assert delivered == [newest]

    async with reader:
        await reader.session.exec(
            outbox.update()
            .where(outbox.c.event_id == oldest.event_id)
            .values(next_attempt_at=func.statement_timestamp())
        )
        await reader.commit()

    assert await run_publish() is PublishStatus.QUARANTINED
    assert await run_publish() is PublishStatus.EMPTY
    async with reader:
        result = await reader.session.exec(
            select(outbox.c.attempt_count, outbox.c.quarantined_at).where(
                outbox.c.event_id == oldest.event_id
            )
        )
        attempts, quarantined_at = result.one()
        assert attempts == max_attempts
        assert quarantined_at is not None
