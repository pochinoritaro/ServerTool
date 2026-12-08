# shared-kernel

各サービスで共有する、最小限のドメインモデルと抽象型を提供するパッケージです。

## パッケージ情報

| 項目 | 値 |
| --- | --- |
| 配布名 | `server-tool-shared-kernel` |
| Import名 | `shared_kernel` |
| Python | 3.15以上 |
| 配置 | `packages/shared-kernel` |

## 責務

- Entity、Aggregate Root、Value Objectの基底型を提供する
- Domain Eventの基底型を提供する
- Clock、ID Generatorなど、ドメイン層で使用する抽象型を提供する
- サービス間で意味と振る舞いが同一である、安定した共通概念を提供する

## 責務の範囲外

- 特定サービスに属するドメインモデルやビジネスルール
- Integration Eventやサービス間通信のスキーマ
- データベース、メッセージブローカー、Discord APIなどの技術実装
- アプリケーションのユースケースや画面表示に関する処理

サービス間通信の契約は `contracts`、技術固有の処理は対応する技術パッケージに配置します。

## 依存関係の方針

このパッケージは、プロジェクト内のほかのパッケージ、サービス、アプリケーションに依存しません。
標準ライブラリを優先し、外部ライブラリの追加は共通ドメインモデルに不可欠な場合に限定します。
現在は、不変モデルと入力値の検証を一貫して実装するため、Pydanticに依存します。

```text
apps / services / packages
             |
             v
      shared-kernel
             |
             v
    Python標準ライブラリ / Pydantic
```

## ドメインモデルの設計方針

- モデルは不変とし、状態変更は新しいインスタンスを返す
- Entityの同一性は、具体型と識別子の組み合わせで判定する
- Value Objectの等価性は、具体型と保持する値で判定する
- Aggregate Rootが未処理のDomain Eventを保持し、取得後の状態も明示的に返す
- Domain Eventは発生済みの事実として不変にし、一意な識別子とタイムゾーン付きの発生日時を持つ
- 時刻や識別子の生成を交換可能にする場合は、ClockやID Generatorの抽象を呼び出し側から注入する

Domain Eventはサービス内のドメインモデルであり、そのままサービス間通信のスキーマとして使用しません。
Integration Eventへの変換と配信は、アプリケーション層または技術パッケージで行います。

## 利用方法

利用側の `pyproject.toml` にWorkspace依存を追加します。

```toml
[project]
dependencies = [
    "server-tool-shared-kernel",
]

[tool.uv.sources]
server-tool-shared-kernel = { workspace = true }
```

公開された型は `shared_kernel` からImportします。

```python
from shared_kernel import DomainEvent, SystemClock, UuidGenerator

event = DomainEvent(
    event_id=UuidGenerator().generate(),
    occurred_at=SystemClock().now(),
)
```

### Unit of Work

`UnitOfWork` は、アプリケーションサービスと永続化処理の間で、
トランザクション境界の振る舞いを統一するProtocolです。
変更を確定する場合は、境界内で明示的に `commit` を呼び出します。

```python
from shared_kernel import UnitOfWork


async def update_member(unit_of_work: UnitOfWork) -> None:
    async with unit_of_work:
        # Repositoryを通して変更する。
        await unit_of_work.commit()
```

契約上の状態遷移は次のとおりです。

```text
未開始 -- __aenter__ --> 操作中 -- commit ------> 確定済み -- __aexit__ --> 終了
                           |  |
                           |  +-- rollback ----> 破棄済み -- __aexit__ --> 終了
                           |
                           +-- 未commitで__aexit__ / 例外発生
                                      |
                                      +-- rollback -----------> 終了
```

- 正常終了だけでは変更を確定せず、確定には明示的な `commit` を必要とする
- 未commitのまま境界を終了した場合は、変更を自動的に `rollback` する
- 境界内で例外が発生した場合は、変更を `rollback` し、例外を抑制しない
- Fake実装とDB実装は、同じ契約テストを満たす
- 二重commitや終了後の操作に対する専用例外と状態管理は、具体実装で定義する

## 公開API

公開APIは `shared_kernel.__init__` から明示的に再公開します。
内部モジュールからの直接Importは避け、公開APIの互換性を維持します。

現在の公開APIは、ドメイン基底型、ClockとID GeneratorのPort、およびそれらの標準Adapterです。
`CompositeValueObject` は共通の振る舞いが確定していないため、公開APIに含めません。

## ディレクトリ構成

```text
packages/shared-kernel/
|-- src/
|   `-- shared_kernel/
|       |-- adapters/
|       |   |-- system_clock.py
|       |   `-- uuid_generator.py
|       |-- domain/
|       |   |-- aggregate_root.py
|       |   |-- domain_event.py
|       |   |-- entity.py
|       |   |-- exceptions.py
|       |   |-- value_object.py
|       |   `-- __init__.py
|       |-- ports/
|       |   |-- clock.py
|       |   `-- id_generator.py
|       `-- __init__.py
|-- pyproject.toml
`-- README.md
```

## 開発

リポジトリのルートで、対象パッケージの品質チェックを実行します。

```bash
uv run ruff check packages/shared-kernel
uv run ruff format --check packages/shared-kernel
uv run mypy packages/shared-kernel/src
uv run pytest packages/shared-kernel
```

テストが未作成の場合、`pytest` の対象ディレクトリは実装と同時に追加します。

## 変更時の確認事項

- 複数のサービスで本当に同じ意味と振る舞いを持つか
- 特定サービスの都合や技術実装が混入していないか
- 既存の公開APIとの互換性を保てるか
- 循環依存や下位層から上位層への依存を生まないか
- Unit Testと型チェックを追加または更新したか

共有する根拠が明確でない概念は、利用するサービス側に配置します。
