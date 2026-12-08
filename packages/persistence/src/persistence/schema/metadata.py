# Copyright (c) 2026 pochimoritaro

"""サービス単位で独立したメタデータを生成する。"""

from sqlmodel import MetaData


def create_metadata(*, schema: str | None = None) -> MetaData:
    """共通の命名規約を適用したメタデータを生成する。

    CHECK制約の名前には、サービス側で指定した名前を使用する。

    Args:
        schema: テーブルの既定スキーマ名。

    Returns:
        呼び出しごとに独立したメタデータ。
    """
    return MetaData(
        schema=schema,
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": (
                "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s"
            ),
            "pk": "pk_%(table_name)s",
        },
    )
