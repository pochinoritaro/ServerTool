# persistence

`DatabaseSettings.to_url()` の戻り値を `create_engine()` に渡します。
`check_database(engine)` は接続を取得して `SELECT 1` を実行します。
エンジンを所有するアプリケーションは終了時に `await engine.dispose()` を呼びます。

Outbox と Inbox のテーブルおよびマイグレーションは各サービスが管理します。

- Outbox は UUID 主キーの `event_id`、文字列の `payload`、
  タイムゾーン付きの `created_at` と nullable な `delivered_at` を持ちます。
  業務データを更新する Unit of Work のセッションで `OutboxRepository.add()` を
  呼び出し、両方を同じコミットで確定します。
- 配送ワーカーは専用の Unit of Work を `publish_next()` に渡します。
  コールバックはブローカーの配送確認を待ち、失敗時に例外を送出します。
  複数ワーカーは行ロックで同時取得を避けます。確認後にコミットが失敗した場合は
  同じイベントが再配送されるため、コールバックは元のイベントIDを送信に含めます。
- Inbox は一意制約付きの UUID 列 `event_id` を持ちます。
  業務処理と同じセッションで `InboxRepository.try_record()` を呼び、
  `True` の場合に限って業務データを更新してコミットします。
  `False` の場合は重複として業務処理をスキップします。

## サービスからの利用

`business_table` と `outbox_table` はサービスが定義した SQLAlchemy の
`Table` です。接続設定の値はアプリケーションの設定から受け取ります。

```python
from uuid import uuid4

from persistence.database.engine import create_engine
from persistence.database.session import create_session_factory
from persistence.database.settings import DatabaseSettings
from persistence.outbox.repository import OutboxEvent, OutboxRepository
from persistence.transactions.unit_of_work import SqlAlchemyUnitOfWork

settings = DatabaseSettings(
    host=host, database=database, username=user, password=password
)
engine = create_engine(settings.to_url())
session_factory = create_session_factory(engine)

# 業務処理ごとに Unit of Work を作る。
async with SqlAlchemyUnitOfWork(session_factory) as uow:
    await uow.session.exec(business_table.insert().values(id=record_id))
    await OutboxRepository(uow.session, outbox_table).add(
        OutboxEvent(event_id=uuid4(), payload=payload)
    )
    await uow.commit()

# エンジンの破棄はアプリケーションの終了処理で行う。
await engine.dispose()
```

## Outbox の再試行と隔離

`publish_next_with_retry()` を使うサービスは、Outbox に以下の列を追加します。
既存行にも同じ初期値を適用します。新しい行にはデータベース側の既定値が使われます。

| 列 | PostgreSQL の型 | 初期値 |
| --- | --- | --- |
| `attempt_count` | `integer NOT NULL` | `DEFAULT 0` |
| `next_attempt_at` | `timestamptz NOT NULL` | `DEFAULT now()` |
| `quarantined_at` | `timestamptz NULL` | `NULL` |

```python
from datetime import timedelta

from persistence.outbox.publisher import PublishStatus, publish_next_with_retry

result = await publish_next_with_retry(
    SqlAlchemyUnitOfWork(session_factory),
    outbox_table,
    publish,
    max_attempts=5,
    retry_delay=timedelta(seconds=30),
)
if result.status is PublishStatus.QUARANTINED:
    report_delivery_failure(result.error)
```

`EMPTY` は現在取得できる行がない状態、`DELIVERED` は配送が確定した状態です。
`RETRY_SCHEDULED` と `QUARANTINED` には配送コールバックの例外が含まれます。
キャンセルとデータベース操作の例外はワーカーに伝播します。ワーカーは
`EMPTY` の場合も待機して再確認します。

配送に失敗した行は、次の試行時刻まで後続行に順番を譲ります。上限に達した行は
隔離されます。配送確認にはタイムアウトを設け、元のイベント ID を送信に含めてください。
同じテーブルを処理する全ワーカーを再試行対応 API に揃えてください。
従来の `publish_next()` は再試行列のないテーブルで引き続き利用できます。

## PostgreSQL 統合テスト

テスト専用データベースの asyncpg URL を `PERSISTENCE_TEST_DATABASE_URL` に
設定して実行します。接続ユーザーにはスキーマを作成できる権限が必要です。
テストごとに専用のスキーマを作成し、終了時に削除します。

```sh
uv run pytest -o addopts= packages/persistence/tests
```
