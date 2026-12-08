# Copyright (c) 2026 pochimoritaro

"""Queryの基底クラスを提供するモジュール。"""

from pydantic import BaseModel, ConfigDict


class Query(BaseModel):
    """アプリケーションの状態参照要求を表現する不変モデル。"""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="always",
    )
