# Copyright (c) 2026 pochimoritaro

"""集約ルートの基底クラスを提供するモジュール。"""

from collections.abc import Hashable
from typing import Self

from pydantic import Field

from .entity import Entity
lazy from .domain_event import DomainEvent


class AggregateRoot[IdT: Hashable](Entity[IdT]):
    """集約の整合性とドメインイベントを管理する集約ルート。

    Attributes:
        domain_events: 未処理のドメインイベント。
    """

    domain_events: tuple[DomainEvent, ...] = Field(
        default_factory=tuple,
        exclude=True,
        repr=False,
    )

    def _record_event(self, event: DomainEvent) -> Self:
        """ドメインイベントを記録する。

        Args:
            event: 記録対象のドメインイベント。

        Returns:
            イベント記録後の新しい集約ルート。
        """
        return self._evolve(
            domain_events=(*self.domain_events, event),
        )

    def _record_events(
        self,
        *events: DomainEvent,
    ) -> Self:
        """複数のドメインイベントを記録する。

        Args:
            *events: 記録対象のドメインイベント。

        Returns:
            イベント記録後の新しい集約ルート。
        """
        if not events:
            return self

        return self._evolve(
            domain_events=(*self.domain_events, *events),
        )

    def _evolve_with_events(
        self,
        *events: DomainEvent,
        **changes: object,
    ) -> Self:
        """状態変更とドメインイベントの記録を同時に行う。

        Args:
            *events: 記録対象のドメインイベント。
            **changes: 変更対象のフィールド名と値。

        Returns:
            状態変更およびイベント記録後の集約ルート。

        Raises:
            ValueError: イベントの直接変更が指定された場合。
            ValidationError: 変更後の状態が不正な場合。
        """
        if "domain_events" in changes:
            msg = "ドメインイベントを直接変更できません。"
            raise ValueError(msg)

        return self._evolve(
            **changes,
            domain_events=(*self.domain_events, *events),
        )

    def clear_events(self) -> Self:
        """未処理のドメインイベントを消去する。

        Returns:
            イベント消去後の集約ルート。
        """
        if not self.domain_events:
            return self

        return self._evolve(domain_events=())

    def pull_events(
        self,
    ) -> tuple[Self, tuple[DomainEvent, ...]]:
        """未処理のドメインイベントを取り出す。

        元のインスタンスは変更せず、イベント消去後の
        インスタンスと取り出したイベントを返す。

        Returns:
            イベント消去後の集約ルートとイベントの組。
        """
        return self.clear_events(), self.domain_events

    @property
    def has_events(self) -> bool:
        """未処理のドメインイベントの存在を判定する。

        Returns:
            未処理のイベントが存在する場合はTrue。
        """
        return bool(self.domain_events)
