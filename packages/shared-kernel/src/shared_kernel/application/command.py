# Copyright (c) 2026 pochimoritaro

"""Commandの基底クラスを提供するモジュール。"""

from pydantic import BaseModel, ConfigDict


class Command(BaseModel):
    """アプリケーションの状態変更要求を表現する不変モデル。"""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="always",
    )
