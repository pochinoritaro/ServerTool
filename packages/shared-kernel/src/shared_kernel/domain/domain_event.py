# Copyright (c) 2026 pochimoritaro

"""ドメインイベントの基底クラスを提供するモジュール。"""

from typing import override
lazy from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict


class DomainEvent(BaseModel):
    """ドメイン内で発生した事実を表現するイベント。

    Attributes:
        event_id: イベントを一意に識別する識別子。
        occurred_at: イベントの発生日時。
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="never",
    )

    event_id: UUID
    occurred_at: AwareDatetime

    @property
    def event_type(self) -> str:
        """ドメインイベントの種別を取得する。

        Returns:
            ドメインイベントのクラス名。
        """
        return type(self).__name__

    @override
    def __eq__(self, other: object) -> bool:
        """ドメインイベントの同一性を判定する。

        Args:
            other: 比較対象のオブジェクト。

        Returns:
            型とイベント識別子が一致する場合はTrue。
        """
        if not isinstance(other, DomainEvent):
            return NotImplemented

        return type(self) is type(other) and self.event_id == other.event_id

    @override
    def __hash__(self) -> int:
        """ドメインイベントのハッシュ値を生成する。

        Returns:
            型とイベント識別子に基づくハッシュ値。
        """
        return hash((type(self), self.event_id))
