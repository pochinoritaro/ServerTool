# ServerTool

Discordコミュニティの運営・管理を支援するDiscord BOT。

オンボーディング、ロール管理、チャネル・カテゴリのアクセス制御、
コミュニティ運営の自動化を提供する。

モジュラーモノリスDDDを採用し、サービス間の疎結合性を維持することで、
将来的なマイクロサービスアーキテクチャへの移行を可能にする。

## 1. プロジェクト概要

### 1.1. 開発目的

- Discordコミュニティ運営の効率化
- 新規メンバーのオンボーディング自動化
- メンバーのロール管理の自動化
- ロールに基づくチャネルアクセス制御
- ロールに基づくカテゴリアクセス制御
- コミュニティ運営ルールの一元管理
- コミュニティ運営における人的作業の削減
- 拡張性・保守性・テスト容易性の確保
- 将来的なマイクロサービス化への対応

### 1.2. 主要機能

#### オンボーディング

- オンボーディングフロー管理
- オンボーディングステップ管理
- オンボーディングセッション管理
- サーバールールへの同意
- アンケート・質問への回答
- オンボーディング進捗管理
- オンボーディング完了条件の評価
- オンボーディング資格の取り消し

#### アクセス制御

- ロール自動付与
- ロール自動剥奪
- セルフロール管理
- ロール排他制御
- ロール依存関係管理
- アクセス制御ポリシー管理
- チャネルアクセス制御
- カテゴリアクセス制御
- Permission Overwrite管理
- Discord上の状態と管理状態の同期

## 2. アーキテクチャ

### 2.1. 採用アーキテクチャ

| アーキテクチャ・パターン | 採用方針 |
| --- | --- |
| Domain-Driven Design | 採用 |
| Modular Monolith | 採用 |
| Microservices | 将来的に採用 |
| Clean Architecture | 採用 |
| Dependency Inversion | 採用 |
| Event-Driven Architecture | 採用 |
| CQRS | 論理的なCommand・Query分離 |
| Event Sourcing | 現段階では採用しない |
| Transactional Outbox | 採用 |
| Transactional Inbox | 採用 |
| Local Projection | 必要に応じて採用 |
| Saga | 必要に応じて採用 |
| Schema per Service | 採用 |
| Database per Service | 将来的に採用 |
| Message Broker | 採用 |
| Reconciliation | 採用 |
| Observability | 採用 |

### 2.2. システム全体構成

```text
Discord Gateway / REST API
            |
            v
+------------------------------------------------------+
| ServerTool                                           |
| Modular Monolith                                     |
|                                                      |
|  +------------------------------------------------+  |
|  | apps/discord-bot                               |  |
|  | Composition Root / Discord Gateway             |  |
|  +------------------------------------------------+  |
|                                                      |
|  +----------------------+ +-----------------------+  |
|  | Onboarding Service   | | Access Control        |  |
|  |                      | | Service               |  |
|  | Domain               | | Domain                |  |
|  | Application          | | Application           |  |
|  | Infrastructure       | | Infrastructure        |  |
|  | Presentation         | | Presentation          |  |
|  +----------------------+ +-----------------------+  |
|                                                      |
|  +------------------------------------------------+  |
|  | Shared Packages                                |  |
|  |                                                |  |
|  | shared-kernel / contracts / persistence        |  |
|  | messaging / discord-platform / observability   |  |
|  | security                                       |  |
|  +------------------------------------------------+  |
+------------------------------------------------------+
       |                 |                  |
       v                 v                  v
  PostgreSQL         RabbitMQ        OpenTelemetry
  Persistence        Event Bus          Collector
                                            |
                            +---------------+---------------+
                            |               |               |
                            v               v               v
                           Loki        Prometheus         Tempo
                           Logs          Metrics          Traces
                            |               |               |
                            +---------------+---------------+
                                            |
                                            v
                                         Grafana
```

testingパッケージは開発時のみ利用し、本番実行環境には含めない。

### 2.3. 設計原則

- 境界づけられたコンテキスト単位でサービスを分離する。
- サービス単位でドメインモデルを所有する。
- サービス単位でデータベーススキーマを所有する。
- サービス単位でMigrationを管理する。
- サービス間の直接的なPythonモジュール依存を禁止する。
- サービス間のデータベース直接参照を禁止する。
- サービス間の状態変更通知にはIntegration Eventを使用する。
- 即時性が必要なデータ参照には同期Queryを使用する。
- 頻繁に参照する他サービスのデータはLocal Projectionで管理する。
- ドメイン層を外部フレームワークから独立させる。
- 外部システムとの連携はPortとAdapterによって抽象化する。
- Composition Rootで依存関係を解決する。
- Discord Gateway接続をアプリケーション単位で管理する。
- 結果整合性を前提としたサービス間連携を行う。
- 将来的なサービス単位の独立デプロイを考慮する。

## 3. 技術スタック

### 3.1. 開発環境

| 技術領域 | 採用技術 |
| --- | --- |
| IDE | Visual Studio Code |
| 開発環境 | Dev Containers |
| コンテナ | Docker |
| コンテナ管理 | Docker Compose |
| プログラミング言語 | Python 3.15 |
| パッケージ管理 | uv |
| Workspace管理 | uv Workspace |
| ビルドバックエンド | Hatchling |
| バージョン管理 | Git |

### 3.2. アプリケーション

| 技術領域 | 採用技術 |
| --- | --- |
| Discord API | Discord.py |
| 非同期処理 | asyncio |
| 設定管理 | pydantic-settings |
| データバリデーション | Pydantic |
| ドメインモデル | dataclasses |
| 抽象インターフェース | typing.Protocol |
| 依存性注入 | Constructor Injection |
| Composition Root | apps/discord-bot |

### 3.3. 永続化

| 技術領域 | 採用技術 |
| --- | --- |
| RDBMS | PostgreSQL |
| ORM | SQLModel |
| SQL Toolkit | SQLAlchemy |
| Async DB Driver | asyncpg |
| Migration | Alembic |
| DB分離方式 | Schema per Service |
| トランザクション管理 | Unit of Work |
| DB管理GUI | pgAdmin（任意） |

### 3.4. メッセージング

| 技術領域 | 採用技術 |
| --- | --- |
| Message Broker | RabbitMQ |
| Async AMQP Client | aio-pika |
| Event Contract | Pydantic |
| Event Routing | Topic Exchange |
| Delivery Guarantee | At-least-once |
| Event Publishing | Transactional Outbox |
| Event Consuming | Transactional Inbox |
| Error Handling | Retry Queue / DLQ |
| Cache | Redis（任意） |

### 3.5. Observability

| 技術領域 | 採用技術 |
| --- | --- |
| Structured Logging | structlog |
| Telemetry API | OpenTelemetry API |
| Telemetry SDK | OpenTelemetry SDK |
| Telemetry Export | OTLP gRPC |
| Telemetry Collector | OpenTelemetry Collector |
| Logs Backend | Loki |
| Metrics Backend | Prometheus |
| Traces Backend | Tempo |
| Dashboard | Grafana |

### 3.6. セキュリティ

| 技術領域 | 採用技術 |
| --- | --- |
| 機密情報管理 | Pydantic SecretStr / SecretBytes |
| 機密情報マスキング | securityパッケージ |
| セキュア乱数 | secrets |
| 定数時間比較 | hmac.compare_digest |
| メッセージ署名 | hmac（必要に応じて） |
| ハッシュ生成 | hashlib |
| 暗号化 | cryptography（必要に応じて） |
| 環境変数管理 | pydantic-settings |
| 本番シークレット管理 | デプロイ環境に応じて選定 |

### 3.7. コード品質

| 技術領域 | 採用技術 |
| --- | --- |
| Linter | Ruff |
| Formatter | Ruff |
| 型チェック | MyPy |
| Architecture Check | Import Linter |
| Structural Analysis | pyscn |
| Git Hook | pre-commit |
| Test Framework | pytest |
| Async Test | pytest-asyncio |
| Test Environment | pytest-env |
| Coverage | coverage / pytest-cov |

## 4. uv Workspace

### 4.1. Workspace構成

本プロジェクトはuv Workspaceによるモノレポ構成を採用する。

```text
server-tool/
├── apps/
├── services/
├── packages/
├── pyproject.toml
└── uv.lock
```

### 4.2. Workspace設定

ルートのpyproject.tomlでWorkspace Memberを管理する。

```toml
[project]
name = "server-tool-workspace"
version = "1.0.0"
description = "コミュニティの運営を助けるDiscordBot"
readme = "README.md"
requires-python = ">=3.15"
dependencies = []

[tool.uv]
package = false

[tool.uv.workspace]
members = [
    "apps/*",
    "packages/*",
    "services/*",
]
```

### 4.3. Workspace管理方針

- Workspace全体でuv.lockを共有する。
- Workspace全体でPythonバージョンを統一する。
- 各Memberは独立したpyproject.tomlを所有する。
- 各Memberは独立したPythonパッケージとして構築可能とする。
- 各Memberはsrc layoutを採用する。
- 各Memberはpy.typedを配置する。
- 各Memberは必要な実行時依存関係のみ宣言する。
- 開発用依存関係はルートで一元管理する。
- Ruff・MyPy・pytest・Coverageの設定はルートで管理する。
- Workspace内依存関係はworkspace = trueで指定する。
- 本番環境では開発用依存関係を除外する。

### 4.4. Pythonバージョン

.python-version

```text
3.15
```

## 5. Workspace Member

### 5.1. パッケージ一覧

| 区分 | ディレクトリ | パッケージ名 | Pythonモジュール名 |
| --- | --- | --- | --- |
| apps | discord-bot | server-tool | server_tool |
| services | onboarding | server-tool-onboarding | onboarding |
| services | access-control | server-tool-access-control | access_control |
| packages | shared-kernel | server-tool-shared-kernel | shared_kernel |
| packages | contracts | server-tool-contracts | contracts |
| packages | persistence | server-tool-persistence | persistence |
| packages | messaging | server-tool-messaging | messaging |
| packages | discord-platform | server-tool-discord-platform | discord_platform |
| packages | observability | server-tool-observability | observability |
| packages | security | server-tool-security | security |
| packages | testing | server-tool-testing | testing |

### 5.2. Member数

| 区分 | Member数 |
| --- | --- |
| apps | 1 |
| services | 2 |
| packages | 8 |
| 合計 | 11 |

## 6. apps

アプリケーションのエントリーポイントおよびComposition Rootを管理する。

### 6.1. discord-bot

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | apps/discord-bot |
| パッケージ名 | server-tool |
| モジュール名 | server_tool |
| エントリーポイント | server_tool.__main__:main |
| 実行コマンド | uv run --package server-tool start |

#### 責務

- アプリケーションの起動・終了管理
- Discord Clientの初期化
- Discord Gateway接続管理
- 環境変数の読み込み
- アプリケーション設定の管理
- DIコンテナの構築
- 各サービスの初期化
- Cog・Listenerの登録
- Persistent Viewの登録
- データベース接続の初期化
- RabbitMQ接続の初期化
- Event Consumerのライフサイクル管理
- Outbox Publisherのライフサイクル管理
- バックグラウンドタスクの管理
- Reconciliationタスクの管理
- サービス間同期Query用Adapterの組み立て
- Observability基盤の初期化
- Graceful Shutdown

#### 責務外

- ドメインロジック
- ビジネスルール
- サービス固有の永続化処理
- サービス固有のMigration
- サービス固有のイベント処理

## 7. services

境界づけられたコンテキスト単位でビジネスロジックを管理する。

各サービスは独立したドメインモデル、永続化モデル、
データベーススキーマ、Migrationを所有する。

### 7.1. onboarding

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | services/onboarding |
| パッケージ名 | server-tool-onboarding |
| モジュール名 | onboarding |
| DBスキーマ | onboarding |

#### 責務

- オンボーディングフロー管理
- オンボーディングステップ管理
- オンボーディングセッション管理
- 新規メンバーのオンボーディング開始
- サーバールールへの同意管理
- アンケート・質問への回答管理
- オンボーディング進捗管理
- オンボーディング完了条件の評価
- オンボーディング資格の取り消し
- オンボーディング状態の永続化
- オンボーディング用UIの提供
- Integration Eventの発行
- サービス固有のOutbox/Inbox管理
- サービス固有のMigration管理

#### 主要Aggregate

- OnboardingFlow
- OnboardingSession

#### 主要Entity

- OnboardingStep

#### 主要Value Object

- FlowId
- SessionId
- SessionStatus

#### 主要Integration Event

- OnboardingStarted
- OnboardingStepCompleted
- OnboardingCompleted
- OnboardingRevoked

#### 責務外

- Discordロールの付与・剥奪
- チャネルアクセス権限の制御
- カテゴリアクセス権限の制御
- 他サービスのデータベース操作

### 7.2. access-control

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | services/access-control |
| パッケージ名 | server-tool-access-control |
| モジュール名 | access_control |
| DBスキーマ | access_control |

#### 責務

- アクセス制御ポリシー管理
- ロール付与条件管理
- ロール剥奪条件管理
- ロール排他制御
- ロール依存関係管理
- ロール自動付与
- ロール自動剥奪
- セルフロール管理
- メンバーのアクセス資格管理
- チャネルアクセス制御
- カテゴリアクセス制御
- Permission Overwrite管理
- アクセス制御ポリシー評価
- Desired State管理
- Actual State取得
- Reconciliationによる状態同期
- オンボーディング関連イベントの購読
- Local Projection管理
- Integration Eventの発行
- サービス固有のOutbox/Inbox管理
- サービス固有のMigration管理

#### 主要Aggregate

- AccessPolicy
- MemberAccess
- ChannelAccessPolicy
- CategoryAccessPolicy

#### 主要Entity

- RoleAssignment

#### 主要Value Object

- RoleId
- PolicyId
- Permission

#### 主要Integration Event

- AccessPolicyCreated
- AccessPolicyUpdated
- RoleGranted
- RoleRevoked
- ChannelAccessChanged
- CategoryAccessChanged

#### 主要購読イベント

- OnboardingCompleted
- OnboardingRevoked

#### 責務外

- オンボーディングフロー管理
- オンボーディング完了条件の評価
- 他サービスのデータベース操作
- Discord Gateway接続管理
- チャネル・カテゴリ自体のライフサイクル管理

## 8. packages

複数のサービスおよびアプリケーションから利用する
共通抽象型、技術基盤、通信契約、テスト支援機能を管理する。

サービス固有のビジネスロジックは配置しない。

### 8.1. shared-kernel

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/shared-kernel |
| パッケージ名 | server-tool-shared-kernel |
| モジュール名 | shared_kernel |

#### 責務

- Entity基底型
- AggregateRoot基底型
- ValueObject基底型
- DomainEvent基底型
- ドメイン共通例外
- 共通識別子型
- Command抽象型
- Query抽象型
- Handler抽象型
- UnitOfWork抽象型
- Clock抽象インターフェース
- ID Generator抽象インターフェース
- システム時刻取得実装
- UUID生成実装

#### 設計制約

- 原則としてPython標準ライブラリのみ使用する。
- 外部フレームワークに依存しない。
- 他のWorkspace Memberに依存しない。
- サービス固有のドメインモデルを配置しない。
- SQLModel・Discord.py・Pydanticに依存しない。

### 8.2. contracts

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/contracts |
| パッケージ名 | server-tool-contracts |
| モジュール名 | contracts |

#### 責務

- サービス間通信契約
- Integration Event定義
- Integration Command定義
- Query Request定義
- Query Response定義
- Event Envelope定義
- イベントペイロード定義
- イベントスキーマのバージョン管理
- 通信データのバリデーション
- シリアライズ・デシリアライズ用モデル

#### 主要技術

- Pydantic

#### 設計制約

- サービスの実装に依存しない。
- 他のWorkspace Memberに依存しない。
- ドメインエンティティを公開しない。
- SQLModelの永続化モデルを公開しない。
- Discord.pyのオブジェクトを公開しない。
- 通信契約とビジネスロジックを分離する。
- 後方互換性を考慮する。

### 8.3. persistence

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/persistence |
| パッケージ名 | server-tool-persistence |
| モジュール名 | persistence |

#### 責務

- SQLAlchemy AsyncEngine生成
- AsyncSession生成
- Session Factory管理
- コネクションプール管理
- データベース接続管理
- UnitOfWork共通実装
- トランザクション管理
- Commit・Rollback制御
- Metadata生成支援
- DB制約の命名規則
- Outbox Repository共通実装
- Inbox Repository共通実装
- Outbox配送処理の共通化
- 永続化共通例外
- データベースHealthcheck

#### 主要技術

- SQLModel
- SQLAlchemy
- asyncpg
- PostgreSQL

#### 設計制約

- サービス固有のSQLModelを所有しない。
- サービス固有のRepositoryを所有しない。
- サービス固有のMigrationを所有しない。
- 全サービス共通のMetadataを使用しない。
- 全サービス共通のAsyncSessionを使用しない。
- サービス間トランザクションを提供しない。
- Outbox/Inboxのテーブルは各サービスが所有する。

### 8.4. messaging

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/messaging |
| パッケージ名 | server-tool-messaging |
| モジュール名 | messaging |

#### 責務

- Event Bus抽象インターフェース
- Event Publisher抽象インターフェース
- Event Subscriber抽象インターフェース
- Event Dispatcher
- In-memory Event Bus
- RabbitMQ Event Bus
- RabbitMQ接続管理
- RabbitMQチャネル管理
- Exchange・Queue・Binding管理
- Routing Key管理
- Publisher Confirm管理
- Consumer ACK・NACK管理
- メッセージ配送失敗時の再試行
- Retry Queue管理
- Dead Letter Queue管理
- イベントシリアライズ
- イベントデシリアライズ
- イベント型レジストリ
- Correlation ID伝搬
- Causation ID伝搬
- メッセージング共通例外

#### 主要技術

- RabbitMQ
- aio-pika
- asyncio

#### 責務外

- サービス固有のイベントハンドラー
- サービス固有のビジネスルール
- サービス固有のOutbox/Inboxテーブル
- サービス固有のIntegration Event定義

### 8.5. discord-platform

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/discord-platform |
| パッケージ名 | server-tool-discord-platform |
| モジュール名 | discord_platform |

#### 責務

- Discord Client共通基盤
- Discord Gateway接続基盤
- Gateway Intents設定支援
- Discord REST API操作の共通化
- Discord API操作キュー
- Discord API再試行処理
- Discord API例外変換
- Discord Rate Limit対応支援
- Discord権限確認処理
- Cog基底型
- View基底型
- Modal基底型
- Interaction共通処理
- Interaction Defer処理支援
- Persistent View登録支援
- Discordオブジェクト変換処理

#### 主要技術

- Discord.py
- asyncio

#### 責務外

- ロール付与条件の決定
- チャネルアクセス条件の決定
- オンボーディング完了条件の決定
- サービス固有のビジネスロジック
- BOT全体のライフサイクル管理

### 8.6. observability

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/observability |
| パッケージ名 | server-tool-observability |
| モジュール名 | observability |

#### 責務

- 構造化ログ基盤
- ログ出力設定
- Logger Factory
- Logger Context管理
- 機密情報マスキング連携
- OpenTelemetry SDK初期化
- Tracer Provider管理
- Meter Provider管理
- Logger Provider管理
- Counter・Histogram・Gauge提供
- Span生成処理
- Trace Context伝搬
- Correlation ID管理支援
- OTLP Exporter設定
- SQLAlchemy Instrumentation
- asyncpg Instrumentation
- aio-pika Instrumentation
- Telemetry Flush
- Telemetry Shutdown

#### 主要技術

- structlog
- OpenTelemetry API
- OpenTelemetry SDK
- OpenTelemetry OTLP Exporter
- OpenTelemetry Instrumentation

#### 外部連携基盤

- OpenTelemetry Collector
- Prometheus
- Loki
- Tempo
- Grafana

#### 責務外

- ビジネスルールの評価
- ドメイン状態の変更
- 業務監査ログの永続化
- イベント配送処理

### 8.7. security

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/security |
| パッケージ名 | server-tool-security |
| モジュール名 | security |

#### 責務

- 機密情報の安全な取り扱い
- シークレット値の表示抑制
- 機密情報マスキング
- 機密情報の除去
- ログへの機密情報流出防止支援
- セキュアな乱数生成
- 定数時間比較
- メッセージ署名
- メッセージ署名検証
- 暗号化・復号処理
- シークレット取得インターフェース
- セキュリティ共通例外

#### 初期実装対象

- 機密情報マスキング
- 機密情報の除去
- シークレット値の安全な取り扱い
- セキュアな乱数生成
- 定数時間比較

#### 将来的な実装対象

- HMAC署名・検証
- データ暗号化・復号
- 暗号鍵管理
- 外部シークレットストア連携
- シークレットローテーション

#### 主要技術

- Pydantic
- secrets
- hmac
- hashlib
- cryptography（必要に応じて）

#### 保護対象

- Discord BOT Token
- PostgreSQL認証情報
- RabbitMQ認証情報
- 外部API Token
- 暗号鍵
- オンボーディングで取得する個人情報
- イベントペイロードに含まれる機密情報

#### 設計制約

- 独自の暗号化アルゴリズムを実装しない。
- 他のWorkspace Memberに依存しない。
- 機密情報をログに出力しない。
- 機密情報を不要なイベントに含めない。
- SecretStrを暗号化機能として扱わない。
- ビジネス上のアクセス制御を実装しない。

### 8.8. testing

| 項目 | 内容 |
| --- | --- |
| ディレクトリ | packages/testing |
| パッケージ名 | server-tool-testing |
| モジュール名 | testing |
| 依存種別 | 開発用依存関係 |

#### 責務

- Fake Clock
- Fake ID Generator
- Fake Event Bus
- Fake Unit of Work
- PostgreSQL共通Fixture
- RabbitMQ共通Fixture
- Discord APIテスト支援
- イベントテストデータ生成
- 共通識別子生成
- 共通Assertion
- イベント配送テスト支援
- Outbox/Inboxテスト支援
- 共通pytest Plugin
- 結合テスト環境管理

#### 主要技術

- pytest
- pytest-asyncio
- unittest.mock

#### 設計制約

- 本番実行環境に含めない。
- 実行時パッケージからの依存を禁止する。
- サービス固有のテストデータは各サービスで管理する。
- サービス固有のFake Repositoryは各サービスで管理する。
- 実際のPostgreSQL・RabbitMQを利用する結合テストを提供する。
- Fakeによるテストのみで外部システムとの整合性を保証しない。

## 9. パッケージ依存関係

### 9.1. 直接依存先

| Member | 直接依存先Member |
| --- | --- |
| server-tool | onboarding, access-control, persistence, messaging, discord-platform, observability, security |
| onboarding | shared-kernel, contracts, persistence, messaging, discord-platform, observability |
| access-control | shared-kernel, contracts, persistence, messaging, discord-platform, observability |
| shared-kernel | なし |
| contracts | なし |
| persistence | shared-kernel |
| messaging | shared-kernel, contracts |
| discord-platform | なし |
| observability | security |
| security | なし |
| testing | shared-kernel, contracts, persistence, messaging, discord-platform |

直接importするパッケージは、各Memberのpyproject.tomlに明示する。

### 9.2. 依存方向

```text
apps
  |
  +----------> services
  |                |
  |                v
  +----------> packages
```

### 9.3. 共通パッケージ間の依存方向

```text
persistence
    |
    +------> shared-kernel

messaging
    |
    +------> shared-kernel
    |
    +------> contracts

observability
    |
    +------> security

testing
    |
    +------> shared-kernel
    +------> contracts
    +------> persistence
    +------> messaging
    +------> discord-platform
```

### 9.4. 依存制約

- appsからservicesへの依存を許可する。
- appsからpackagesへの依存を許可する。
- servicesからpackagesへの依存を許可する。
- services間の直接依存を禁止する。
- servicesからappsへの依存を禁止する。
- packagesからservicesへの依存を禁止する。
- packagesからappsへの依存を禁止する。
- packages間の循環依存を禁止する。
- shared-kernelは他のMemberに依存しない。
- contractsは他のMemberに依存しない。
- securityは他のMemberに依存しない。
- 実行時パッケージからtestingへの依存を禁止する。

## 10. DDDレイヤー構成

### 10.1. 基本構成

```text
service/
├── domain/
├── application/
├── infrastructure/
└── presentation/
```

### 10.2. Domain

ビジネスルールおよびドメインモデルを管理する。

```text
domain/
├── aggregates/
├── entities/
├── value_objects/
├── repositories/
├── events/
├── policies/
├── services/
└── exceptions.py
```

#### 責務

- ドメインモデル
- ビジネスルール
- 不変条件
- ドメインイベント
- Repository抽象インターフェース
- ドメインポリシー
- ドメインサービス
- ドメイン例外

#### 依存制約

- applicationに依存しない。
- infrastructureに依存しない。
- presentationに依存しない。
- SQLModelに依存しない。
- SQLAlchemyに依存しない。
- Discord.pyに依存しない。
- Pydanticに依存しない。
- RabbitMQに依存しない。
- Observabilityの具体実装に依存しない。
- securityの具体実装に依存しない。

### 10.3. Application

ユースケースおよびドメインモデルの操作を管理する。

```text
application/
├── commands/
├── queries/
├── handlers/
├── dto/
└── ports/
```

#### 責務

- ユースケース実行
- Command処理
- Query処理
- Integration Event処理
- ドメインモデル操作
- トランザクション境界の決定
- 外部システム連携用Port
- Application DTO

#### 依存制約

- domainへの依存を許可する。
- shared-kernelへの依存を許可する。
- contractsへの依存を許可する。
- messagingの抽象インターフェースへの依存を許可する。
- infrastructureへの依存を禁止する。
- presentationへの依存を禁止する。
- SQLModelの具体実装への依存を禁止する。
- Discord.pyの具体実装への依存を禁止する。
- RabbitMQ Adapterへの依存を禁止する。

### 10.4. Infrastructure

永続化および外部システムとの具体的な連携を管理する。

```text
infrastructure/
├── persistence/
│   ├── models/
│   ├── mappers/
│   ├── repositories/
│   └── projections/
├── messaging/
└── adapters/
```

#### 責務

- SQLModel永続化モデル
- Repository実装
- UnitOfWork実装
- ドメインモデルと永続化モデルの変換
- Outbox/Inbox実装
- Local Projection実装
- Integration Event変換
- Event Publisher
- Event Subscriber
- Discord API Adapter
- 外部システムAdapter

### 10.5. Presentation

Discordユーザーインターフェースを管理する。

```text
presentation/
└── discord/
    ├── cogs/
    ├── listeners/
    ├── views/
    └── modals/
```

#### 責務

- Slash Command
- Context Menu
- Discord Event Listener
- Button
- Select Menu
- Modal
- Interaction処理
- 入力値変換
- Application Use Case呼び出し
- 処理結果の表示
- ユーザー向けエラーメッセージ

#### 依存制約

- applicationへの依存を許可する。
- Discord.pyへの依存を許可する。
- discord-platformへの依存を許可する。
- Repositoryの直接操作を禁止する。
- SQLModelの直接操作を禁止する。
- データベースの直接操作を禁止する。
- infrastructureへの直接依存を禁止する。

### 10.6. レイヤー依存方向

```text
presentation      infrastructure
      |                 |
      +--------+--------+
               |
               v
          application
               |
               v
             domain
               |
               v
         shared-kernel
```

## 11. イベント駆動アーキテクチャ

### 11.1. サービス間連携方式

| 連携目的 | 採用方式 |
| --- | --- |
| 状態変更通知 | Integration Event |
| 非同期処理要求 | Integration Command |
| 頻繁なデータ参照 | Local Projection |
| 即時性が必要なデータ参照 | 同期Query |
| イベント配送保証 | Transactional Outbox |
| イベント重複処理防止 | Transactional Inbox |
| 複数サービス間の長期処理 | Saga |
| Discordとの状態同期 | Reconciliation |

### 11.2. Domain EventとIntegration Event

Domain Eventはサービス内部のドメイン状態変更を表現する。

Integration Eventはサービス外部に公開する通信契約を表現する。

```text
Domain Event
    |
    v
Integration Event Mapper
    |
    v
Integration Event
    |
    v
Transactional Outbox
    |
    v
RabbitMQ
```

Domain Eventを直接他サービスへ公開しない。

Integration Eventはcontractsパッケージで管理する。

### 11.3. イベント配送フロー

```text
Onboarding Service
        |
        v
Domain Event
        |
        v
Integration Event
        |
        v
PostgreSQL Transaction
        |
        +-- Aggregate Update
        |
        +-- Outbox Insert
        |
        v
Commit
        |
        v
Outbox Publisher
        |
        v
RabbitMQ Topic Exchange
        |
        v
Access Control Queue
        |
        v
Event Consumer
        |
        v
PostgreSQL Transaction
        |
        +-- Inbox Insert
        |
        +-- Local Projection Update
        |
        +-- Aggregate Update
        |
        +-- Outbox Insert
        |
        v
Commit
        |
        v
Consumer ACK
```

Discord API操作はDBトランザクションと原子的に実行できないため、
永続化されたDesired Stateや操作要求に基づいて実行する。

### 11.4. Event Envelope

イベントには以下のメタデータを付与する。

| フィールド | 内容 |
| --- | --- |
| event_id | イベント識別子 |
| event_type | イベント種別 |
| event_version | イベントスキーマバージョン |
| occurred_at | イベント発生日時 |
| producer | イベント発行元 |
| aggregate_id | Aggregate識別子 |
| aggregate_version | Aggregateバージョン |
| correlation_id | 一連の処理を識別するID |
| causation_id | 原因となったイベント・CommandのID |
| payload | イベントデータ |

Trace Contextは必要に応じてメッセージヘッダーで伝搬する。

### 11.5. イベント処理方針

- At-least-once配送を前提とする。
- イベントの重複受信を許容する。
- イベント処理の冪等性を保証する。
- イベントの順序逆転を考慮する。
- Aggregateバージョンによって古い状態更新を識別する。
- DBトランザクションのCommit後にACKする。
- Publisher Confirm後にOutboxの配送状態を更新する。
- イベント配送失敗時は再送する。
- 一時的な処理失敗はリトライする。
- 恒久的な処理失敗はDLQに配送する。
- イベント契約の後方互換性を維持する。
- 機密情報を不要なイベントに含めない。

### 11.6. Transactional Outbox

ドメイン状態の更新とイベントの保存を同一トランザクションで行う。

```text
Transaction
├── Aggregate Update
└── Outbox Insert
```

Outbox Publisherが未配送イベントを取得し、
RabbitMQへの配送を行う。

配送成功後にOutboxの配送状態を更新する。

配送成功から配送状態更新までの障害による重複配送を許容する。

### 11.7. Transactional Inbox

受信イベントの処理済み状態と業務データの更新を
同一トランザクションで管理する。

```text
Transaction
├── Inbox Insert
├── Aggregate Update
└── Projection Update
```

イベントIDなどに一意制約を設定し、重複処理を防止する。

### 11.8. Local Projection

他サービスの状態を必要に応じてローカルDBに投影する。

```text
Onboarding Service
        |
        v
OnboardingCompleted
        |
        v
RabbitMQ
        |
        v
Access Control Service
        |
        v
MemberEligibility Projection
        |
        v
Access Policy Evaluation
```

Access Control ServiceはOnboarding ServiceのDBを直接参照しない。

Local Projectionは結果整合性を前提とする。

権限付与・剥奪などで最新状態が必須の場合は、
同期Queryや安全側に倒す判定を利用する。

### 11.9. 同期Query

即時性が必要なデータ参照には同期Queryを使用する。

```text
Access Control Application
        |
        v
OnboardingStatus Port
        |
        v
In-process Adapter
        |
        v
Onboarding Public Query API
```

In-process AdapterはComposition Root側で組み立てる。

将来的なマイクロサービス化では、
In-process AdapterをHTTPまたはgRPC Adapterに置き換える。

## 12. RabbitMQ

### 12.1. 基本構成

| 項目 | 設定値 |
| --- | --- |
| Virtual Host | server-tool |
| Exchange | server-tool.events |
| Exchange Type | topic |
| Durable | true |
| Auto Delete | false |
| Publisher Confirm | true |
| Consumer ACK | manual |
| Message Delivery | persistent |

### 12.2. Exchange・Queue構成

```text
RabbitMQ
└── Virtual Host: server-tool
    ├── Exchanges
    │   ├── server-tool.events
    │   ├── server-tool.retry
    │   └── server-tool.dlx
    │
    └── Queues
        ├── onboarding.events
        ├── onboarding.retry
        ├── onboarding.dlq
        ├── access-control.events
        ├── access-control.retry
        └── access-control.dlq
```

### 12.3. Routing Key

| Routing Key | イベント |
| --- | --- |
| onboarding.started.v1 | OnboardingStarted |
| onboarding.step_completed.v1 | OnboardingStepCompleted |
| onboarding.completed.v1 | OnboardingCompleted |
| onboarding.revoked.v1 | OnboardingRevoked |
| access_control.policy.created.v1 | AccessPolicyCreated |
| access_control.policy.updated.v1 | AccessPolicyUpdated |
| access_control.role.granted.v1 | RoleGranted |
| access_control.role.revoked.v1 | RoleRevoked |
| access_control.channel.changed.v1 | ChannelAccessChanged |
| access_control.category.changed.v1 | CategoryAccessChanged |

### 12.4. 障害対策

- RabbitMQ接続の再確立
- Publisher Confirm
- Consumer ACK
- Transactional Outbox
- Transactional Inbox
- Retry Queue
- Dead Letter Queue
- 指数バックオフ
- 最大リトライ回数の制限
- イベント処理の冪等性
- イベント処理失敗の監視
- DLQ滞留の監視
- Outbox滞留の監視

リトライ時の再配送が確認できるまでは、
元のメッセージをACKしない。

## 13. データベース

### 13.1. 基本方針

PostgreSQLを使用し、サービス単位でスキーマを分離する。

各サービスは独立したSQLModel Metadata、
AsyncSession Factory、Repository、Migrationを所有する。

### 13.2. データベース構成

```text
PostgreSQL
└── server_tool
    ├── onboarding
    │   ├── onboarding_flows
    │   ├── onboarding_steps
    │   ├── onboarding_sessions
    │   ├── outbox
    │   ├── inbox
    │   └── alembic_version
    │
    └── access_control
        ├── access_policies
        ├── member_access
        ├── role_assignments
        ├── channel_access_policies
        ├── category_access_policies
        ├── member_eligibility
        ├── outbox
        ├── inbox
        └── alembic_version
```

### 13.3. DBユーザー

| DBユーザー | 責務 |
| --- | --- |
| server_tool_admin | 初期構築・管理 |
| onboarding_user | onboardingスキーマ操作 |
| access_control_user | access_controlスキーマ操作 |

本番環境では必要に応じてMigration実行ユーザーと
アプリケーション実行ユーザーを分離する。

### 13.4. データベース制約

- サービス単位でDBユーザーを分離する。
- サービス単位でMetadataを分離する。
- サービス単位でSession Factoryを分離する。
- サービス単位でMigrationを管理する。
- サービス単位でalembic_versionを管理する。
- サービス間のテーブル直接参照を禁止する。
- サービス間のJOINを禁止する。
- サービス間の外部キー制約を禁止する。
- サービス間のORM Relationshipを禁止する。
- サービス間のRepository共有を禁止する。
- サービス間のトランザクション共有を禁止する。
- PostgreSQLのアクセス権限によってDB境界を強制する。

### 13.5. Migration

各サービスは独立したAlembic設定を所有する。

```text
services/
├── onboarding/
│   ├── alembic.ini
│   └── migrations/
│       ├── env.py
│       ├── script.py.mako
│       └── versions/
│
└── access-control/
    ├── alembic.ini
    └── migrations/
        ├── env.py
        ├── script.py.mako
        └── versions/
```

Migrationは対象サービスのMetadataおよびスキーマのみを操作する。

## 14. Discord連携

### 14.1. 基本方針

- Discord Gateway接続はappsで管理する。
- Discord.pyをドメイン層に持ち込まない。
- DiscordオブジェクトはAdapterで変換する。
- Discord API操作はPortを経由する。
- Interactionの初期応答期限を考慮する。
- 長時間処理ではDeferを使用する。
- Discord APIのRate Limitを考慮する。
- Discord API操作の失敗を業務状態と区別する。
- BOTに不要なAdministrator権限を付与しない。
- ロール階層およびBOTの操作可能範囲を検証する。

### 14.2. Desired StateとActual State

Access Control Serviceは期待する状態をDesired Stateとして管理する。

Discord上の実際の状態をActual Stateとして取得する。

```text
Access Policy
      |
      v
Desired State
      |
      v
Reconciliation <------ Actual State
      |                      ^
      v                      |
Discord API Operation -------+
```

### 14.3. Reconciliation

- Desired StateとActual Stateを比較する。
- 不足している管理対象ロールを付与する。
- 不要になった管理対象ロールを剥奪する。
- 管理対象Permission Overwriteを同期する。
- Discord API操作失敗時は再試行する。
- BOT停止中に発生した状態変更を検出する。
- 削除されたロール・チャネルを検出する。
- カテゴリとの権限同期状態を考慮する。
- BOTの管理対象外の設定を不用意に変更しない。
- 手動変更との競合を考慮する。

## 15. Observability

### 15.1. 基本構成

```text
ServerTool
    |
    | OTLP gRPC
    v
OpenTelemetry Collector
    |
    +------> Loki
    |
    +------> Prometheus
    |
    +------> Tempo
                |
                v
             Grafana
```

GrafanaはLoki、Prometheus、TempoをDatasourceとして参照する。

### 15.2. Logging

- structlogによる構造化ログ
- JSON形式のログ出力
- ログレベル管理
- Trace IDの付与
- Span IDの付与
- Correlation IDの付与
- Service Nameの付与
- 機密情報のマスキング
- 機密情報の除去
- 例外情報の記録

### 15.3. Metrics

主な監視対象を以下とする。

- Discord Gateway接続状態
- Discord Gatewayレイテンシ
- Discord APIリクエスト数
- Discord APIエラー数
- Discord API Rate Limit発生数
- Interaction処理時間
- Use Case実行時間
- DB接続状態
- DBクエリ実行時間
- DBトランザクション失敗数
- RabbitMQ接続状態
- イベント発行数
- イベント受信数
- イベント処理時間
- イベント処理失敗数
- イベントリトライ数
- Outbox滞留数
- DLQ滞留数
- Reconciliation実行数
- Reconciliation失敗数

メトリクスのラベルにユーザーIDなどの
高カーディナリティな値を不用意に使用しない。

### 15.4. Tracing

- Use Case単位のSpan生成
- SQLAlchemy Instrumentation
- asyncpg Instrumentation
- aio-pika Instrumentation
- イベント配送時のTrace Context伝搬
- 非同期処理のTrace Context伝搬
- サービス間処理の追跡

### 15.5. 機密情報保護

observabilityはsecurityに機密情報除去処理を委譲する。

```text
Application Log
      |
      v
structlog Processor
      |
      v
security Redaction
      |
      v
OpenTelemetry Exporter
```

ログだけでなく、Span属性や例外情報などに含まれる
機密情報についても出力前に確認する。

## 16. セキュリティ

### 16.1. 基本方針

- 最小権限の原則を採用する。
- シークレットをソースコードに記述しない。
- .envをGit管理対象外とする。
- .env.exampleをGit管理対象とする。
- Discord BOT Tokenをログに出力しない。
- DB認証情報をログに出力しない。
- RabbitMQ認証情報をログに出力しない。
- 個人情報の収集を必要最小限にする。
- 個人情報の保存期間を必要に応じて定義する。
- イベントに不要な個人情報を含めない。
- 独自の暗号化アルゴリズムを実装しない。
- 本番環境では開発用パスワードを使用しない。
- 本番環境では適切なシークレット管理機構を使用する。

### 16.2. securityとaccess-controlの責務分離

| 責務 | 所有Member |
| --- | --- |
| シークレット保護 | security |
| 暗号化・復号 | security |
| 署名・検証 | security |
| 機密情報マスキング | security |
| ロール付与条件 | access-control |
| ロール剥奪条件 | access-control |
| チャネルアクセス制御 | access-control |
| カテゴリアクセス制御 | access-control |
| メンバーのアクセス資格 | access-control |
| アクセス制御ポリシー | access-control |

securityは技術的なセキュリティ基盤を担当する。

access-controlは業務上のアクセス制御を担当する。

## 17. Dev Container

### 17.1. コンテナ構成

| コンテナ | 用途 | 導入方針 |
| --- | --- | --- |
| devcontainer | Python・uv・開発環境 | 必須 |
| postgres | 永続化・Outbox/Inbox | 必須 |
| rabbitmq | イベント配送 | 必須 |
| otel-collector | Telemetry収集・転送 | 標準 |
| prometheus | メトリクス管理 | 標準 |
| loki | ログ管理 | 標準 |
| tempo | 分散トレーシング | 標準 |
| grafana | ダッシュボード | 標準 |
| redis | キャッシュ・分散ロック | 任意 |
| pgadmin | PostgreSQL管理GUI | 任意 |

### 17.2. Docker Compose Profiles

| Profile | コンテナ |
| --- | --- |
| デフォルト | devcontainer, postgres, rabbitmq |
| observability | otel-collector, prometheus, loki, tempo, grafana |
| cache | redis |
| admin | pgadmin |

### 17.3. コンテナ数

| 構成 | コンテナ数 |
| --- | --- |
| 最小構成 | 3 |
| 標準開発構成 | 8 |
| Redisを含む構成 | 9 |
| 全機能構成 | 10 |

### 17.4. ポート構成

| コンテナ | 内部ポート | ホスト公開 |
| --- | --- | --- |
| postgres | 5432 | 任意 |
| rabbitmq | 5672 | 不要 |
| rabbitmq Management | 15672 | 15672 |
| redis | 6379 | 不要 |
| otel-collector gRPC | 4317 | 不要 |
| otel-collector HTTP | 4318 | 不要 |
| prometheus | 9090 | 9090 |
| loki | 3100 | 不要 |
| tempo | 3200 | 不要 |
| grafana | 3000 | 3000 |
| pgadmin | 80 | 5050 |

### 17.5. 管理画面

| 管理画面 | URL |
| --- | --- |
| RabbitMQ Management | http://localhost:15672 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |
| pgAdmin | http://localhost:5050 |

### 17.6. ネットワーク方針

- コンテナ間通信にはDocker Composeのサービス名を使用する。
- PostgreSQLを原則としてホストに公開しない。
- RabbitMQのAMQPポートをホストに公開しない。
- Redisをホストに公開しない。
- Loki・Tempoをホストに公開しない。
- 管理画面のみ必要に応じて公開する。
- ホストへのポート公開は127.0.0.1に限定する。

## 18. ディレクトリ構成

```text
server-tool/
├── .devcontainer/
│   ├── devcontainer.json
│   ├── Dockerfile
│   ├── compose.yaml
│   └── scripts/
│       └── post-create.sh
│
├── .vscode/
│   ├── extensions.json
│   ├── launch.json
│   ├── settings.json
│   └── tasks.json
│
├── apps/
│   └── discord-bot/
│       ├── pyproject.toml
│       ├── src/
│       │   └── server_tool/
│       │       ├── __init__.py
│       │       ├── __main__.py
│       │       ├── py.typed
│       │       ├── bot.py
│       │       ├── settings.py
│       │       │
│       │       ├── bootstrap/
│       │       │   ├── __init__.py
│       │       │   ├── container.py
│       │       │   ├── lifecycle.py
│       │       │   ├── module_registry.py
│       │       │   ├── persistence.py
│       │       │   ├── messaging.py
│       │       │   ├── security.py
│       │       │   └── observability.py
│       │       │
│       │       ├── adapters/
│       │       │   ├── __init__.py
│       │       │   └── in_process/
│       │       │       ├── __init__.py
│       │       │       └── onboarding_status.py
│       │       │
│       │       └── jobs/
│       │           ├── __init__.py
│       │           ├── reconciliation.py
│       │           ├── outbox_publisher.py
│       │           └── event_consumer.py
│       │
│       └── tests/
│           ├── __init__.py
│           ├── conftest.py
│           ├── unit/
│           │   └── __init__.py
│           └── integration/
│               └── __init__.py
│
├── packages/
│   ├── shared-kernel/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── shared_kernel/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── domain/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── entity.py
│   │   │       │   ├── aggregate_root.py
│   │   │       │   ├── value_object.py
│   │   │       │   ├── domain_event.py
│   │   │       │   └── exceptions.py
│   │   │       ├── application/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── command.py
│   │   │       │   ├── query.py
│   │   │       │   ├── handler.py
│   │   │       │   └── unit_of_work.py
│   │   │       ├── ports/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── clock.py
│   │   │       │   └── id_generator.py
│   │   │       ├── adapters/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── system_clock.py
│   │   │       │   └── uuid_generator.py
│   │   │       └── types/
│   │   │           ├── __init__.py
│   │   │           └── identifiers.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       └── unit/
│   │           └── __init__.py
│   │
│   ├── contracts/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── contracts/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── envelope.py
│   │   │       ├── events/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── integration_event.py
│   │   │       │   ├── onboarding/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── started.py
│   │   │       │   │   ├── step_completed.py
│   │   │       │   │   ├── completed.py
│   │   │       │   │   └── revoked.py
│   │   │       │   └── access_control/
│   │   │       │       ├── __init__.py
│   │   │       │       ├── policy_created.py
│   │   │       │       ├── policy_updated.py
│   │   │       │       ├── role_granted.py
│   │   │       │       ├── role_revoked.py
│   │   │       │       ├── channel_access_changed.py
│   │   │       │       └── category_access_changed.py
│   │   │       ├── commands/
│   │   │       │   └── __init__.py
│   │   │       └── queries/
│   │   │           └── __init__.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       └── unit/
│   │           └── __init__.py
│   │
│   ├── persistence/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── persistence/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── engine.py
│   │   │       ├── session.py
│   │   │       ├── settings.py
│   │   │       ├── metadata.py
│   │   │       ├── naming_convention.py
│   │   │       ├── unit_of_work.py
│   │   │       ├── exceptions.py
│   │   │       ├── healthcheck.py
│   │   │       ├── outbox/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── repository.py
│   │   │       │   └── publisher.py
│   │   │       └── inbox/
│   │   │           ├── __init__.py
│   │   │           └── repository.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── unit/
│   │       │   └── __init__.py
│   │       └── integration/
│   │           └── __init__.py
│   │
│   ├── messaging/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── messaging/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── exceptions.py
│   │   │       ├── settings.py
│   │   │       ├── ports/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── event_bus.py
│   │   │       │   ├── publisher.py
│   │   │       │   └── subscriber.py
│   │   │       ├── serialization/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── serializer.py
│   │   │       │   └── registry.py
│   │   │       └── adapters/
│   │   │           ├── __init__.py
│   │   │           ├── in_memory/
│   │   │           │   ├── __init__.py
│   │   │           │   ├── event_bus.py
│   │   │           │   └── dispatcher.py
│   │   │           └── rabbitmq/
│   │   │               ├── __init__.py
│   │   │               ├── connection.py
│   │   │               ├── channel.py
│   │   │               ├── event_bus.py
│   │   │               ├── publisher.py
│   │   │               ├── subscriber.py
│   │   │               ├── topology.py
│   │   │               ├── routing.py
│   │   │               ├── retry.py
│   │   │               └── dead_letter.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── unit/
│   │       │   └── __init__.py
│   │       └── integration/
│   │           └── __init__.py
│   │
│   ├── discord-platform/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── discord_platform/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── client.py
│   │   │       ├── intents.py
│   │   │       ├── exceptions.py
│   │   │       ├── operations/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── queue.py
│   │   │       │   └── retry.py
│   │   │       ├── checks/
│   │   │       │   ├── __init__.py
│   │   │       │   └── permissions.py
│   │   │       └── ui/
│   │   │           ├── __init__.py
│   │   │           ├── cog.py
│   │   │           ├── view.py
│   │   │           └── modal.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── unit/
│   │       │   └── __init__.py
│   │       └── integration/
│   │           └── __init__.py
│   │
│   ├── observability/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── observability/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── bootstrap.py
│   │   │       ├── settings.py
│   │   │       ├── logging/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── configuration.py
│   │   │       │   ├── logger.py
│   │   │       │   ├── provider.py
│   │   │       │   ├── processors.py
│   │   │       │   ├── context.py
│   │   │       │   └── redaction.py
│   │   │       ├── metrics/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── provider.py
│   │   │       │   ├── counter.py
│   │   │       │   ├── histogram.py
│   │   │       │   └── gauge.py
│   │   │       ├── tracing/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── provider.py
│   │   │       │   ├── tracer.py
│   │   │       │   └── propagation.py
│   │   │       ├── instrumentation/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── sqlalchemy.py
│   │   │       │   ├── asyncpg.py
│   │   │       │   └── aio_pika.py
│   │   │       └── exporters/
│   │   │           ├── __init__.py
│   │   │           ├── console.py
│   │   │           └── otlp.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── unit/
│   │       │   └── __init__.py
│   │       └── integration/
│   │           └── __init__.py
│   │
│   ├── security/
│   │   ├── pyproject.toml
│   │   ├── src/
│   │   │   └── security/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── exceptions.py
│   │   │       ├── secrets/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── masking.py
│   │   │       │   └── redaction.py
│   │   │       ├── crypto/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── signing.py
│   │   │       │   └── verification.py
│   │   │       ├── random/
│   │   │       │   ├── __init__.py
│   │   │       │   └── generator.py
│   │   │       └── ports/
│   │   │           ├── __init__.py
│   │   │           └── secret_provider.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       └── unit/
│   │           ├── __init__.py
│   │           ├── test_masking.py
│   │           ├── test_redaction.py
│   │           └── test_signing.py
│   │
│   └── testing/
│       ├── pyproject.toml
│       ├── src/
│       │   └── testing/
│       │       ├── __init__.py
│       │       ├── py.typed
│       │       ├── fakes/
│       │       │   ├── __init__.py
│       │       │   ├── clock.py
│       │       │   ├── id_generator.py
│       │       │   ├── event_bus.py
│       │       │   └── unit_of_work.py
│       │       ├── fixtures/
│       │       │   ├── __init__.py
│       │       │   ├── postgres.py
│       │       │   ├── rabbitmq.py
│       │       │   └── discord.py
│       │       ├── factories/
│       │       │   ├── __init__.py
│       │       │   ├── identifiers.py
│       │       │   └── events.py
│       │       ├── assertions/
│       │       │   ├── __init__.py
│       │       │   ├── events.py
│       │       │   └── persistence.py
│       │       └── plugins/
│       │           ├── __init__.py
│       │           └── pytest.py
│       └── tests/
│           ├── __init__.py
│           ├── unit/
│           │   └── __init__.py
│           └── integration/
│               └── __init__.py
│
├── services/
│   ├── onboarding/
│   │   ├── pyproject.toml
│   │   ├── alembic.ini
│   │   ├── migrations/
│   │   │   ├── env.py
│   │   │   ├── script.py.mako
│   │   │   └── versions/
│   │   │       └── .gitkeep
│   │   ├── src/
│   │   │   └── onboarding/
│   │   │       ├── __init__.py
│   │   │       ├── py.typed
│   │   │       ├── module.py
│   │   │       ├── public.py
│   │   │       ├── domain/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── exceptions.py
│   │   │       │   ├── aggregates/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── onboarding_flow.py
│   │   │       │   │   └── onboarding_session.py
│   │   │       │   ├── entities/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   └── onboarding_step.py
│   │   │       │   ├── value_objects/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── flow_id.py
│   │   │       │   │   ├── session_id.py
│   │   │       │   │   └── session_status.py
│   │   │       │   ├── repositories/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── flow_repository.py
│   │   │       │   │   └── session_repository.py
│   │   │       │   ├── events/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── onboarding_started.py
│   │   │       │   │   ├── onboarding_step_completed.py
│   │   │       │   │   ├── onboarding_completed.py
│   │   │       │   │   └── onboarding_revoked.py
│   │   │       │   └── policies/
│   │   │       │       ├── __init__.py
│   │   │       │       └── completion_policy.py
│   │   │       ├── application/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── commands/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── create_flow.py
│   │   │       │   │   ├── start_onboarding.py
│   │   │       │   │   ├── complete_step.py
│   │   │       │   │   ├── complete_onboarding.py
│   │   │       │   │   └── revoke_onboarding.py
│   │   │       │   ├── queries/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── get_flow.py
│   │   │       │   │   ├── get_session.py
│   │   │       │   │   └── get_onboarding_status.py
│   │   │       │   ├── handlers/
│   │   │       │   │   └── __init__.py
│   │   │       │   ├── dto/
│   │   │       │   │   └── __init__.py
│   │   │       │   └── ports/
│   │   │       │       ├── __init__.py
│   │   │       │       └── notification.py
│   │   │       ├── infrastructure/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── persistence/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── base.py
│   │   │       │   │   ├── unit_of_work.py
│   │   │       │   │   ├── models/
│   │   │       │   │   │   ├── __init__.py
│   │   │       │   │   │   ├── flow.py
│   │   │       │   │   │   ├── step.py
│   │   │       │   │   │   ├── session.py
│   │   │       │   │   │   ├── outbox.py
│   │   │       │   │   │   └── inbox.py
│   │   │       │   │   ├── mappers/
│   │   │       │   │   │   └── __init__.py
│   │   │       │   │   └── repositories/
│   │   │       │   │       └── __init__.py
│   │   │       │   ├── messaging/
│   │   │       │   │   ├── __init__.py
│   │   │       │   │   ├── event_mapper.py
│   │   │       │   │   ├── event_publisher.py
│   │   │       │   │   └── event_subscriber.py
│   │   │       │   └── adapters/
│   │   │       │       ├── __init__.py
│   │   │       │       └── discord/
│   │   │       │           └── __init__.py
│   │   │       └── presentation/
│   │   │           ├── __init__.py
│   │   │           └── discord/
│   │   │               ├── __init__.py
│   │   │               ├── cogs/
│   │   │               │   └── __init__.py
│   │   │               ├── listeners/
│   │   │               │   └── __init__.py
│   │   │               ├── views/
│   │   │               │   └── __init__.py
│   │   │               └── modals/
│   │   │                   └── __init__.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── conftest.py
│   │       ├── unit/
│   │       │   ├── __init__.py
│   │       │   ├── domain/
│   │       │   │   └── __init__.py
│   │       │   └── application/
│   │       │       └── __init__.py
│   │       ├── integration/
│   │       │   ├── __init__.py
│   │       │   ├── test_outbox.py
│   │       │   └── test_inbox.py
│   │       └── migration/
│   │           └── __init__.py
│   │
│   └── access-control/
│       ├── pyproject.toml
│       ├── alembic.ini
│       ├── migrations/
│       │   ├── env.py
│       │   ├── script.py.mako
│       │   └── versions/
│       │       └── .gitkeep
│       ├── src/
│       │   └── access_control/
│       │       ├── __init__.py
│       │       ├── py.typed
│       │       ├── module.py
│       │       ├── public.py
│       │       ├── domain/
│       │       │   ├── __init__.py
│       │       │   ├── exceptions.py
│       │       │   ├── aggregates/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── access_policy.py
│       │       │   │   ├── member_access.py
│       │       │   │   ├── channel_access_policy.py
│       │       │   │   └── category_access_policy.py
│       │       │   ├── entities/
│       │       │   │   ├── __init__.py
│       │       │   │   └── role_assignment.py
│       │       │   ├── value_objects/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── role_id.py
│       │       │   │   ├── policy_id.py
│       │       │   │   └── permission.py
│       │       │   ├── repositories/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── policy_repository.py
│       │       │   │   └── member_access_repository.py
│       │       │   ├── events/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── role_granted.py
│       │       │   │   ├── role_revoked.py
│       │       │   │   ├── channel_access_changed.py
│       │       │   │   └── category_access_changed.py
│       │       │   ├── policies/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── role_policy.py
│       │       │   │   └── exclusive_role_policy.py
│       │       │   └── services/
│       │       │       ├── __init__.py
│       │       │       └── policy_evaluator.py
│       │       ├── application/
│       │       │   ├── __init__.py
│       │       │   ├── commands/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── grant_role.py
│       │       │   │   ├── revoke_role.py
│       │       │   │   ├── create_policy.py
│       │       │   │   ├── reconcile_roles.py
│       │       │   │   ├── reconcile_channels.py
│       │       │   │   └── reconcile_categories.py
│       │       │   ├── queries/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── get_member_roles.py
│       │       │   │   └── get_policy.py
│       │       │   ├── handlers/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── onboarding_completed.py
│       │       │   │   └── onboarding_revoked.py
│       │       │   ├── dto/
│       │       │   │   └── __init__.py
│       │       │   └── ports/
│       │       │       ├── __init__.py
│       │       │       ├── role_gateway.py
│       │       │       ├── channel_gateway.py
│       │       │       ├── onboarding_status.py
│       │       │       └── member_eligibility.py
│       │       ├── infrastructure/
│       │       │   ├── __init__.py
│       │       │   ├── persistence/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── base.py
│       │       │   │   ├── unit_of_work.py
│       │       │   │   ├── models/
│       │       │   │   │   ├── __init__.py
│       │       │   │   │   ├── policy.py
│       │       │   │   │   ├── member_access.py
│       │       │   │   │   ├── role_assignment.py
│       │       │   │   │   ├── channel_access_policy.py
│       │       │   │   │   ├── category_access_policy.py
│       │       │   │   │   ├── outbox.py
│       │       │   │   │   └── inbox.py
│       │       │   │   ├── mappers/
│       │       │   │   │   └── __init__.py
│       │       │   │   ├── repositories/
│       │       │   │   │   └── __init__.py
│       │       │   │   └── projections/
│       │       │   │       ├── __init__.py
│       │       │   │       ├── member_eligibility.py
│       │       │   │       └── repository.py
│       │       │   ├── messaging/
│       │       │   │   ├── __init__.py
│       │       │   │   ├── event_mapper.py
│       │       │   │   ├── event_publisher.py
│       │       │   │   └── event_subscriber.py
│       │       │   └── adapters/
│       │       │       ├── __init__.py
│       │       │       └── discord/
│       │       │           ├── __init__.py
│       │       │           ├── role_gateway.py
│       │       │           └── channel_gateway.py
│       │       └── presentation/
│       │           ├── __init__.py
│       │           └── discord/
│       │               ├── __init__.py
│       │               ├── cogs/
│       │               │   └── __init__.py
│       │               ├── listeners/
│       │               │   └── __init__.py
│       │               ├── views/
│       │               │   └── __init__.py
│       │               └── modals/
│       │                   └── __init__.py
│       └── tests/
│           ├── __init__.py
│           ├── conftest.py
│           ├── unit/
│           │   ├── __init__.py
│           │   ├── domain/
│           │   │   └── __init__.py
│           │   └── application/
│           │       └── __init__.py
│           ├── integration/
│           │   ├── __init__.py
│           │   ├── test_outbox.py
│           │   ├── test_inbox.py
│           │   └── test_member_eligibility.py
│           └── migration/
│               └── __init__.py
│
├── deployments/
│   ├── postgres/
│   │   └── init/
│   │       ├── 001_create_roles.sql
│   │       ├── 002_create_schemas.sql
│   │       └── 003_grant_permissions.sql
│   ├── rabbitmq/
│   │   ├── rabbitmq.conf
│   │   └── definitions.json
│   ├── redis/
│   │   └── redis.conf
│   └── observability/
│       ├── otel-collector/
│       │   └── config.yaml
│       ├── prometheus/
│       │   └── prometheus.yaml
│       ├── loki/
│       │   └── config.yaml
│       ├── tempo/
│       │   └── config.yaml
│       └── grafana/
│           ├── dashboards/
│           │   ├── application.json
│           │   ├── messaging.json
│           │   └── persistence.json
│           └── provisioning/
│               ├── dashboards/
│               │   └── dashboards.yaml
│               └── datasources/
│                   └── datasources.yaml
│
├── scripts/
│   ├── __init__.py
│   └── migrate_all.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── architecture/
│   │   ├── __init__.py
│   │   ├── test_dependencies.py
│   │   ├── test_metadata_isolation.py
│   │   ├── test_service_isolation.py
│   │   ├── test_domain_purity.py
│   │   ├── test_contract_isolation.py
│   │   ├── test_security_isolation.py
│   │   └── test_testing_isolation.py
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_event_delivery.py
│   │   ├── test_event_idempotency.py
│   │   ├── test_event_retry.py
│   │   ├── test_dead_letter.py
│   │   ├── test_outbox_inbox.py
│   │   ├── test_projection_consistency.py
│   │   ├── test_database_permissions.py
│   │   └── test_secret_redaction.py
│   └── e2e/
│       ├── __init__.py
│       ├── test_onboarding_flow.py
│       └── test_access_control_flow.py
│
├── docs/
│   ├── architecture/
│   │   ├── overview.md
│   │   ├── dependencies.md
│   │   ├── bounded_contexts.md
│   │   ├── workspace_members.md
│   │   ├── event_driven.md
│   │   ├── database_isolation.md
│   │   ├── observability.md
│   │   ├── security.md
│   │   └── testing.md
│   ├── development/
│   │   ├── setup.md
│   │   ├── devcontainer.md
│   │   ├── uv_workspace.md
│   │   ├── vscode_tasks.md
│   │   ├── migration.md
│   │   └── quality_check.md
│   ├── domain/
│   │   ├── glossary.md
│   │   ├── onboarding.md
│   │   └── access_control.md
│   ├── contracts/
│   │   ├── integration_events.md
│   │   ├── integration_commands.md
│   │   ├── routing_keys.md
│   │   └── versioning.md
│   └── adr/
│       ├── 0001-modular-monolith.md
│       ├── 0002-uv-workspace.md
│       ├── 0003-sqlmodel.md
│       ├── 0004-database-isolation.md
│       ├── 0005-event-driven-architecture.md
│       ├── 0006-rabbitmq.md
│       ├── 0007-transactional-outbox-inbox.md
│       ├── 0008-local-projection.md
│       ├── 0009-observability.md
│       ├── 0010-security.md
│       └── 0011-testing-strategy.md
│
├── .env
├── .env.example
├── .gitignore
├── .dockerignore
├── .python-version
├── .pre-commit-config.yaml
├── .importlinter
├── .pyscn.toml
├── pyproject.toml
├── uv.lock
├── Dockerfile
├── compose.yaml
└── README.md
```

## 19. 環境変数

.env.example

```dotenv
###############################################################################
# Application
###############################################################################
APP_ENV=development
APP_NAME=server-tool
LOG_LEVEL=DEBUG
TZ=Asia/Tokyo

###############################################################################
# Discord
###############################################################################
DISCORD_TOKEN=

###############################################################################
# PostgreSQL
###############################################################################
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=server_tool
POSTGRES_USER=server_tool_admin
POSTGRES_PASSWORD=development

ONBOARDING_DATABASE_URL=postgresql+asyncpg://onboarding_user:development@postgres:5432/server_tool
ACCESS_CONTROL_DATABASE_URL=postgresql+asyncpg://access_control_user:development@postgres:5432/server_tool

###############################################################################
# RabbitMQ
###############################################################################
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=server_tool
RABBITMQ_PASSWORD=development
RABBITMQ_VHOST=server-tool

RABBITMQ_URL=amqp://server_tool:development@rabbitmq:5672/server-tool

###############################################################################
# Redis
###############################################################################
REDIS_ENABLED=false
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_URL=redis://redis:6379/0

###############################################################################
# OpenTelemetry
###############################################################################
OTEL_SDK_DISABLED=false
OTEL_SERVICE_NAME=server-tool
OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4317
OTEL_EXPORTER_OTLP_PROTOCOL=grpc
OTEL_EXPORTER_OTLP_INSECURE=true

###############################################################################
# Grafana
###############################################################################
GF_SECURITY_ADMIN_USER=admin
GF_SECURITY_ADMIN_PASSWORD=development
```

上記の認証情報はローカル開発環境用とする。

本番環境では安全な認証情報に置き換える。

Observabilityコンテナを起動しない場合は、
Telemetryの初期化および送信を無効化する。

## 20. 開発環境構築

### 20.1. 前提条件

- Git
- Docker
- Docker Compose
- Visual Studio Code
- Dev Containers Extension
- Discord Developer Portalで作成したBOT

### 20.2. 環境変数の準備

```bash
cp .env.example .env
```

.envにDiscord BOT Tokenを設定する。

### 20.3. Dev Container起動

Visual Studio Codeでプロジェクトを開き、
以下のコマンドを実行する。

```text
Dev Containers: Reopen in Container
```

### 20.4. 最小構成の起動

```bash
docker compose \
    --env-file .env \
    -f .devcontainer/compose.yaml \
    up -d
```

### 20.5. 標準開発構成の起動

```bash
docker compose \
    --env-file .env \
    -f .devcontainer/compose.yaml \
    --profile observability \
    up -d
```

### 20.6. 全コンテナ起動

```bash
docker compose \
    --env-file .env \
    -f .devcontainer/compose.yaml \
    --profile observability \
    --profile cache \
    --profile admin \
    up -d
```

### 20.7. Pythonのインストール

```bash
uv python install 3.15
```

### 20.8. Pythonバージョンの固定

```bash
uv python pin 3.15
```

### 20.9. 依存関係のインストール

```bash
uv sync --all-packages --locked
```

初回構築など、uv.lockが存在しない場合は以下を実行する。

```bash
uv lock
uv sync --all-packages
```

### 20.10. pre-commitのインストール

```bash
uv run --all-packages pre-commit install
```

### 20.11. Migration実行

```bash
uv run --all-packages python scripts/migrate_all.py
```

### 20.12. アプリケーション起動

```bash
uv run --package server-tool start
```

## 21. uvコマンド

### 21.1. Workspace

```bash
uv sync --all-packages
uv sync --all-packages --locked
uv lock
uv lock --check
uv lock --upgrade
uv tree
uv tree --outdated
```

### 21.2. パッケージ更新

```bash
uv lock --upgrade-package <package-name>
```

### 21.3. 実行時依存関係の追加

```bash
uv add --package <workspace-member> <package-name>
```

### 21.4. Workspace内依存関係の追加

```bash
uv add --package <workspace-member> <workspace-package>
```

Workspace内パッケージはworkspace = trueとして管理する。

### 21.5. 開発用依存関係の追加

```bash
uv add --dev <package-name>
```

### 21.6. 依存関係の削除

```bash
uv remove --package <workspace-member> <package-name>
```

### 21.7. 開発用依存関係の削除

```bash
uv remove --dev <package-name>
```

### 21.8. パッケージビルド

```bash
uv build --all-packages
```

個別パッケージをビルドする場合は以下を実行する。

```bash
uv build --package <workspace-member>
```

### 21.9. 本番用依存関係のインストール

```bash
uv sync \
    --package server-tool \
    --no-dev \
    --no-editable \
    --locked
```

本番環境ではtestingおよび開発用ツールをインストールしない。

## 22. Alembicコマンド

### 22.1. Onboarding Migration生成

```bash
uv run --package server-tool-onboarding \
    alembic \
    -c services/onboarding/alembic.ini \
    revision --autogenerate \
    -m "migration message"
```

### 22.2. Onboarding Migration実行

```bash
uv run --package server-tool-onboarding \
    alembic \
    -c services/onboarding/alembic.ini \
    upgrade head
```

### 22.3. Access Control Migration生成

```bash
uv run --package server-tool-access-control \
    alembic \
    -c services/access-control/alembic.ini \
    revision --autogenerate \
    -m "migration message"
```

### 22.4. Access Control Migration実行

```bash
uv run --package server-tool-access-control \
    alembic \
    -c services/access-control/alembic.ini \
    upgrade head
```

### 22.5. 全サービスMigration実行

```bash
uv run --all-packages python scripts/migrate_all.py
```

### 22.6. Migration管理方針

- 自動生成されたMigrationを必ずレビューする。
- 対象サービス以外のスキーマを変更しない。
- 本番デプロイ時はMigrationの多重実行を防止する。
- 破壊的なMigrationは事前に影響範囲を確認する。
- 本番データのバックアップを考慮する。
- サービスの後方互換性を考慮する。

## 23. テスト

### 23.1. テスト分類

| 分類 | 責務 |
| --- | --- |
| Unit | ドメイン・ユースケース単体検証 |
| Integration | DB・RabbitMQ・Adapter連携検証 |
| Architecture | 依存方向・サービス境界検証 |
| Migration | DBスキーマ変更検証 |
| E2E | システム全体の業務フロー検証 |
| Regression | 過去の不具合の再発防止 |

### 23.2. テスト配置

各Memberは自身のテストを所有する。

複数Memberを横断するテストはルートのtestsに配置する。

```text
tests/
├── architecture/
├── integration/
└── e2e/
```

### 23.3. テスト方針

- ドメイン層は外部システムなしでテスト可能とする。
- Application層はPortをFakeに置き換えてテストする。
- Repositoryは実際のPostgreSQLでテストする。
- RabbitMQ Adapterは実際のRabbitMQでテストする。
- Discord APIはFakeまたはMockでテストする。
- 必要に応じて専用Discordテストサーバーを使用する。
- 本番環境の認証情報をテストに使用しない。
- テスト用DBと開発用DBを分離する。
- テスト用RabbitMQ Virtual Hostを分離する。
- テストの実行順序に依存しない。
- テスト終了後に作成したリソースを解放する。

### 23.4. イベント駆動テスト

- イベント正常配送
- イベント重複配送
- イベント順序逆転
- イベント処理失敗
- イベントリトライ
- DLQ配送
- RabbitMQ接続切断
- RabbitMQ再接続
- Outbox配送失敗
- Outbox重複配送
- Inbox重複処理防止
- トランザクションRollback
- Local Projection整合性
- Reconciliationによる状態復旧

### 23.5. セキュリティテスト

- Discord BOT Tokenのマスキング
- DB認証情報のマスキング
- RabbitMQ認証情報のマスキング
- ログからの機密情報除去
- Telemetryへの機密情報流出防止
- サービス間DBアクセス権限
- 管理対象外ロールの保護
- 管理対象外チャネル権限の保護
- メッセージ署名検証（導入時）

### 23.6. テスト実行

```bash
uv run --all-packages pytest
```

### 23.7. Unit Test

```bash
uv run --all-packages pytest -m unit --no-cov
```

### 23.8. Integration Test

```bash
uv run --all-packages pytest -m integration --no-cov
```

### 23.9. Architecture Test

```bash
uv run --all-packages pytest -m architecture --no-cov
```

### 23.10. Migration Test

```bash
uv run --all-packages pytest -m migration --no-cov
```

### 23.11. E2E Test

```bash
uv run --all-packages pytest -m e2e --no-cov
```

### 23.12. Coverage

```bash
uv run --all-packages coverage report
uv run --all-packages coverage html
```

Coverageの品質基準は80%以上とする。

部分的なテスト実行ではCoverage判定を無効化する。

## 24. コード品質

### 24.1. Ruff

- select = ["ALL"]を基本とする。
- プロジェクト要件に応じて必要最小限のルールを除外する。
- Ruff Formatterを使用する。
- 行長は79文字とする。
- インデントは4スペースとする。
- 改行コードはLFとする。
- Python 3.15を対象とする。

```bash
uv run --all-packages ruff check .
uv run --all-packages ruff check --fix .
uv run --all-packages ruff format .
uv run --all-packages ruff format --check .
```

### 24.2. MyPy

- strict = trueを使用する。
- 引数および戻り値に型アノテーションを付与する。
- Anyの使用を必要最小限にする。
- 型安全な識別子を使用する。
- Protocolによる抽象インターフェースを使用する。
- 不要なtype: ignoreを禁止する。
- 各Memberの型情報をpy.typedによって公開する。

```bash
uv run --all-packages mypy
```

### 24.3. Docstring

- Googleスタイルを採用する。
- 日本語で記述する。
- module、class、functionの先頭文として配置する。
- Args、Returns、Raisesなどのセクションを使用する。
- 全角の括弧を使用しない。
- Ruffのpydocstyleルールに従う。

### 24.4. Import Linter

以下のアーキテクチャ制約を検証する。

- サービス間の直接依存禁止
- packagesからservicesへの依存禁止
- packagesからappsへの依存禁止
- servicesからappsへの依存禁止
- DDDレイヤー境界
- Domain層の独立性
- Application層の技術基盤への依存制限
- Presentation層の永続化基盤への依存禁止
- shared-kernelの独立性
- contractsの独立性
- securityの独立性
- testingへの実行時依存禁止

```bash
uv run --all-packages lint-imports
```

### 24.5. pyscn

Import Linterによる明示的な依存制約の検証に加え、
コード構造の静的解析を行う。

主な確認対象を以下とする。

- 循環依存
- コード複雑度
- コード重複
- デッドコード
- 結合度
- 凝集度
- 保守性

Import Linterとpyscnは異なる目的で併用する。

### 24.6. pre-commit

コミット前に以下の品質検証を実行する。

- uv Lock Check
- Ruff Check
- Ruff Format
- MyPy Check
- Import Linter Check

```bash
uv run --all-packages pre-commit install
uv run --all-packages pre-commit run --all-files
```

時間のかかる結合テストおよびE2Eテストは、
原則としてCIまたは明示的な品質確認時に実行する。

## 25. Visual Studio Code

### 25.1. 設定ファイル

| ファイル | 責務 |
| --- | --- |
| extensions.json | 推奨拡張機能 |
| settings.json | エディター・Python・品質管理設定 |
| launch.json | BOT・pytestデバッグ設定 |
| tasks.json | uv・品質管理・Migration実行タスク |

### 25.2. 主要タスク

| タスク | 責務 |
| --- | --- |
| uv: Python Install | Pythonインストール |
| uv: Sync | Workspace依存関係同期 |
| uv: Sync Locked | Lock固定同期 |
| uv: Lock | Lock生成 |
| uv: Lock Check | Lock整合性確認 |
| uv: Upgrade | 依存関係更新 |
| uv: Tree | 依存関係確認 |
| Ruff: Check | Lint |
| Ruff: Fix | 自動修正 |
| Ruff: Format | Format |
| Ruff: Format Check | Format確認 |
| MyPy: Check | 型チェック |
| Import Linter: Check | アーキテクチャ検証 |
| pyscn関連タスク | コード構造解析 |
| pytest: All | 全テスト |
| pytest: Unit | Unit Test |
| pytest: Integration | Integration Test |
| pytest: Architecture | Architecture Test |
| pytest: Migration | Migration Test |
| pytest: E2E | E2E Test |
| Alembic: Revision | Migration生成 |
| Alembic: Upgrade | Migration実行 |
| Alembic: Upgrade All | 全Migration実行 |
| Application: Discord Bot | BOT起動 |

### 25.3. Workflow

| Workflow | 責務 |
| --- | --- |
| Workflow: Setup | 初期開発環境構築 |
| Workflow: Format and Fix | コード整形・自動修正 |
| Workflow: Static Analysis | 静的解析 |
| Workflow: Quality Check | 総合品質確認 |
| Workflow: Development Start | 開発用BOT起動 |

## 26. 将来的なマイクロサービス化

### 26.1. 現在の構成

```text
Modular Monolith
|
├── Discord BOT Process
│   ├── Discord Gateway
│   ├── Onboarding Service
│   ├── Access Control Service
│   ├── Outbox Publisher
│   └── Event Consumer
│
├── RabbitMQ
│
└── PostgreSQL
    ├── onboarding schema
    └── access_control schema
```

### 26.2. 将来的な構成

```text
Microservices
|
├── Discord Gateway Service
│
├── Onboarding Service
│   ├── Application
│   ├── Outbox Publisher
│   └── Event Consumer
│
├── Access Control Service
│   ├── Application
│   ├── Outbox Publisher
│   └── Event Consumer
│
├── RabbitMQ
│
├── Onboarding Database
│
├── Access Control Database
│
└── Observability
    ├── OpenTelemetry Collector
    ├── Prometheus
    ├── Loki
    ├── Tempo
    └── Grafana
```

### 26.3. 移行方針

- Discord Gatewayを独立したプロセスに分離する。
- サービス単位でプロセスを分離する。
- サービス単位でコンテナを分離する。
- サービス単位でデータベースを分離する。
- サービス単位でMigrationを実行する。
- サービス単位で独立デプロイを可能にする。
- RabbitMQによるイベント配送を継続する。
- Integration Eventの通信契約を維持する。
- Outbox/Inboxパターンを継続する。
- Local Projectionを継続する。
- 同期Query AdapterをHTTPまたはgRPCに変更する。
- Discord API操作の責務を再配置する。
- OpenTelemetryによる分散トレーシングを継続する。

### 26.4. 移行判断基準

- サービス単位の独立スケーリングが必要になった場合
- サービス単位の独立デプロイが必要になった場合
- 障害分離が必要になった場合
- サービスごとの負荷特性が大きく異なる場合
- 開発チームをサービス単位で分離する場合
- モジュラーモノリスの運用上の制約が顕在化した場合

将来的なマイクロサービス化を前提とするが、
明確な必要性が発生するまではモジュラーモノリスを維持する。

## 27. 将来的な追加Member

### 27.1. services

| ディレクトリ | パッケージ名 | 責務 |
| --- | --- | --- |
| community | server-tool-community | コミュニティ設定管理 |
| membership | server-tool-membership | メンバー・在籍状態管理 |
| channel-management | server-tool-channel-management | チャネル・カテゴリ構成管理 |
| moderation | server-tool-moderation | 警告・BAN・違反管理 |
| audit | server-tool-audit | 業務監査ログ・操作履歴 |
| notification | server-tool-notification | 通知・DM管理 |
| scheduling | server-tool-scheduling | 定期実行・予約処理 |
| ticket | server-tool-ticket | 問い合わせ管理 |
| verification | server-tool-verification | 本人確認・外部認証 |
| automation | server-tool-automation | 条件ベースの自動処理 |

### 27.2. packages

| ディレクトリ | パッケージ名 | 責務 |
| --- | --- | --- |
| caching | server-tool-caching | Redis・キャッシュ・分散ロック |
| rpc | server-tool-rpc | HTTP・gRPC通信基盤 |
| resilience | server-tool-resilience | Retry・Circuit Breaker・Timeout |

追加Memberは具体的なビジネス要件または技術要件が
明確になった段階で実装する。

## 28. 開発ロードマップ

### Phase 1: 開発環境構築

- [ ] uv Workspace構築
- [ ] Python 3.15環境構築
- [ ] 各Memberのpyproject.toml作成
- [ ] Dev Container構築
- [ ] PostgreSQL構築
- [ ] RabbitMQ構築
- [ ] OpenTelemetry Collector構築
- [ ] Prometheus構築
- [ ] Loki構築
- [ ] Tempo構築
- [ ] Grafana構築
- [ ] VS Code設定
- [ ] Ruff設定
- [ ] MyPy設定
- [ ] Import Linter設定
- [ ] pyscn設定
- [ ] pytest設定
- [ ] pre-commit設定

### Phase 2: 共通抽象型・通信契約

- [ ] shared-kernel実装
- [ ] Entity基底型実装
- [ ] AggregateRoot基底型実装
- [ ] ValueObject基底型実装
- [ ] DomainEvent基底型実装
- [ ] UnitOfWork抽象型実装
- [ ] Clock抽象型実装
- [ ] ID Generator抽象型実装
- [ ] contracts実装
- [ ] Event Envelope実装
- [ ] Integration Event定義

### Phase 3: Security・Observability

- [ ] security実装
- [ ] シークレット管理支援
- [ ] 機密情報マスキング
- [ ] 機密情報除去
- [ ] セキュア乱数生成
- [ ] observability実装
- [ ] 構造化ログ実装
- [ ] OpenTelemetry初期化
- [ ] Metrics実装
- [ ] Tracing実装
- [ ] OTLP Exporter実装
- [ ] Instrumentation実装

### Phase 4: 技術基盤

- [ ] persistence実装
- [ ] AsyncEngine実装
- [ ] Session Factory実装
- [ ] UnitOfWork実装
- [ ] Metadata分離
- [ ] Outbox共通実装
- [ ] Inbox共通実装
- [ ] messaging実装
- [ ] In-memory Event Bus実装
- [ ] RabbitMQ Event Bus実装
- [ ] Publisher実装
- [ ] Subscriber実装
- [ ] Retry Queue実装
- [ ] DLQ実装
- [ ] discord-platform実装
- [ ] Discord Client共通基盤
- [ ] Discord API操作基盤
- [ ] Interaction共通処理

### Phase 5: テスト基盤

- [ ] testing実装
- [ ] Fake Clock実装
- [ ] Fake ID Generator実装
- [ ] Fake Event Bus実装
- [ ] Fake UnitOfWork実装
- [ ] PostgreSQL Fixture実装
- [ ] RabbitMQ Fixture実装
- [ ] Discord APIテスト支援
- [ ] Architecture Test実装
- [ ] イベント配送テスト支援

各共通パッケージの単体テストは、
Phase 2以降の実装と並行して作成する。

### Phase 6: Onboarding Service

- [ ] ドメインモデリング
- [ ] Aggregate実装
- [ ] Entity実装
- [ ] Value Object実装
- [ ] Repository抽象型実装
- [ ] Application Use Case実装
- [ ] SQLModel実装
- [ ] Repository実装
- [ ] Migration実装
- [ ] Outbox/Inbox実装
- [ ] Integration Event発行
- [ ] Discord UI実装
- [ ] Unit Test実装
- [ ] Integration Test実装

### Phase 7: Access Control Service

- [ ] ドメインモデリング
- [ ] Access Policy実装
- [ ] Member Access実装
- [ ] Role Assignment実装
- [ ] Channel Access Policy実装
- [ ] Category Access Policy実装
- [ ] Application Use Case実装
- [ ] SQLModel実装
- [ ] Repository実装
- [ ] Migration実装
- [ ] Outbox/Inbox実装
- [ ] Local Projection実装
- [ ] Integration Event購読
- [ ] Integration Event発行
- [ ] Discord Role Gateway実装
- [ ] Discord Channel Gateway実装
- [ ] Reconciliation実装
- [ ] Discord UI実装
- [ ] Unit Test実装
- [ ] Integration Test実装

### Phase 8: アプリケーション統合

- [ ] Composition Root実装
- [ ] DIコンテナ構築
- [ ] Discord BOT起動処理
- [ ] サービス初期化
- [ ] Cog登録
- [ ] Listener登録
- [ ] Persistent View登録
- [ ] Event Consumer起動
- [ ] Outbox Publisher起動
- [ ] Reconciliation起動
- [ ] Graceful Shutdown実装
- [ ] E2E Test実装

### Phase 9: 運用基盤

- [ ] 本番用Dockerfile作成
- [ ] 本番用Docker Compose作成
- [ ] CI構築
- [ ] CD構築
- [ ] DBバックアップ
- [ ] DBリストア検証
- [ ] RabbitMQ障害復旧検証
- [ ] Grafana Dashboard作成
- [ ] アラート設定
- [ ] シークレット管理
- [ ] 運用ドキュメント作成

## 29. 実装時の確認事項

- [ ] Python 3.15と各ライブラリの互換性確認
- [ ] Dockerイメージのバージョン固定
- [ ] Docker Compose Healthcheck設定
- [ ] Dev ContainerとCompose Profilesの整合性確認
- [ ] uv Workspace依存関係の検証
- [ ] 各MemberのWheelビルド検証
- [ ] MigrationリソースのWheel同梱検証
- [ ] SQLModel Metadata分離検証
- [ ] PostgreSQLスキーマアクセス権限検証
- [ ] Alembic Migration分離検証
- [ ] RabbitMQ配送保証検証
- [ ] Outbox/Inboxトランザクション整合性検証
- [ ] イベント重複処理防止検証
- [ ] イベント順序逆転時の動作検証
- [ ] Local Projection整合性検証
- [ ] Discord API操作の冪等性検証
- [ ] Discord権限階層検証
- [ ] Reconciliationの障害復旧検証
- [ ] 機密情報マスキング検証
- [ ] OpenTelemetry Logs連携検証
- [ ] Trace Context伝搬検証
- [ ] Grafana Datasource自動設定検証
- [ ] Import Linter依存制約検証
- [ ] pyscn解析設定検証
- [ ] MyPy strict検証
- [ ] Ruff品質検証
- [ ] testingの本番環境除外検証

## 30. ドキュメント管理

設計の詳細はdocsディレクトリで管理する。

| ディレクトリ | 内容 |
| --- | --- |
| docs/architecture | アーキテクチャ設計 |
| docs/development | 開発環境・開発手順 |
| docs/domain | ドメイン設計・ユビキタス言語 |
| docs/contracts | サービス間通信契約 |
| docs/adr | Architecture Decision Records |

重要な設計判断はADRとして記録する。

READMEはプロジェクト全体の概要、基本方針、
開発環境構築手順および主要コマンドを管理する。

## 31. 開発状況

本プロジェクトは設計・初期開発段階とする。

記載されたディレクトリ構成、パッケージ構成、
アーキテクチャおよび開発ロードマップは目標構成であり、
すべての機能が実装済みであることを意味しない。

Python 3.15のライブラリ互換性、コンテナ起動、
イベント配送、Migration、アーキテクチャ制約については、
実装時に検証する。

## 32. License

未定。