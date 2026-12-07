# Copyright (c) 2026 pochimoritaro

"""access-controlサービスのAlembic実行環境。"""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import MetaData, engine_from_config, pool

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

database_url = os.getenv("SERVER_TOOL_MIGRATION_DATABASE_URL")
if database_url is not None:
    config.set_main_option("sqlalchemy.url", database_url)

# モデル実装後にサービス固有のMetaDataへ置き換える。
target_metadata: MetaData | None = None


def run_migrations_offline() -> None:
    """データベース接続なしでマイグレーションを実行する。"""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        version_table="alembic_version_access_control",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """データベースへ接続してマイグレーションを実行する。"""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table="alembic_version_access_control",
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
