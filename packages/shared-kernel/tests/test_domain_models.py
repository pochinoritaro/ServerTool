# Copyright (c) 2026 pochimoritaro

"""共有ドメインモデルの基底動作を検証するテスト。"""

from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError
from shared_kernel import (
    AggregateRoot,
    CompositeValueObject,
    DomainEvent,
    Entity,
    ValueObject,
)

_ENTITY_ID = UUID("80dc28a7-c4b0-47b4-8efb-94a7acb49097")
_OTHER_ENTITY_ID = UUID("a51cb782-302e-4647-914d-642a6451df61")
_EVENT_ID = UUID("e73d7a4e-e949-4380-86b5-c2e914fbd773")
_OTHER_EVENT_ID = UUID("af20c35c-825c-4ba0-be6f-77ca9993e36e")
_OCCURRED_AT = datetime(2026, 12, 8, 12, 34, tzinfo=UTC)


class User(Entity[UUID]):
    """テスト用のユーザーエンティティ。"""

    name: str

    def rename(self, name: str) -> User:
        """名前を変更した新しいユーザーを返す。

        Args:
            name: 変更後の名前。

        Returns:
            名前を変更したユーザー。
        """
        return self._evolve(name=name)


class Administrator(Entity[UUID]):
    """型の異なるテスト用エンティティ。"""


class UserName(ValueObject[str]):
    """テスト用のユーザー名。"""


class DisplayName(ValueObject[str]):
    """型の異なるテスト用の表示名。"""


class Address(CompositeValueObject):
    """テスト用の住所値オブジェクト。"""

    city: str
    street: str


class UserRenamed(DomainEvent):
    """テスト用のユーザー名変更イベント。"""

    name: str


class UserRegistered(DomainEvent):
    """型の異なるテスト用イベント。"""


class UserAggregate(AggregateRoot[UUID]):
    """テスト用のユーザー集約。"""

    name: str

    def rename(self, name: str, event: DomainEvent) -> UserAggregate:
        """名前を変更してイベントを記録する。

        Args:
            name: 変更後の名前。
            event: 記録するイベント。

        Returns:
            変更後のユーザー集約。
        """
        return self._evolve_with_events(event, name=name)

    def record(self, *events: DomainEvent) -> UserAggregate:
        """イベントを記録する。

        Args:
            *events: 記録するイベント。

        Returns:
            イベント記録後のユーザー集約。
        """
        return self._record_events(*events)

    def replace_events(self, events: tuple[DomainEvent, ...]) -> UserAggregate:
        """イベントの直接変更を試みる。

        Args:
            events: 置換対象のイベント。

        Returns:
            変更後のユーザー集約。
        """
        return self._evolve_with_events(domain_events=events)


def _event(
    event_id: UUID = _EVENT_ID,
    name: str = "変更後",
) -> UserRenamed:
    """テスト用イベントを生成する。

    Args:
        event_id: イベント識別子。
        name: 変更後の名前。

    Returns:
        テスト用イベント。
    """
    return UserRenamed(
        event_id=event_id,
        occurred_at=_OCCURRED_AT,
        name=name,
    )


def test_entity_compares_by_exact_type_and_id() -> None:
    """エンティティは型と識別子で同一性を判定する。"""
    user = User(id=_ENTITY_ID, name="初期")

    assert user == User(id=_ENTITY_ID, name="別名")
    assert hash(user) == hash(User(id=_ENTITY_ID, name="別名"))
    assert user != User(id=_OTHER_ENTITY_ID, name="初期")
    assert user != Administrator(id=_ENTITY_ID)
    assert user != object()


def test_entity_evolves_without_mutating_original_or_id() -> None:
    """エンティティの状態変更は元の値と識別子を保持する。"""
    user = User(id=_ENTITY_ID, name="初期")

    renamed = user.rename("変更後")

    assert renamed == user
    assert renamed is not user
    assert renamed.name == "変更後"
    assert user.name == "初期"
    with pytest.raises(ValueError, match="識別子は変更できません"):
        user._evolve(id=_OTHER_ENTITY_ID)
    with pytest.raises(ValidationError):
        user._evolve(unknown="値")


def test_value_objects_compare_by_exact_type_and_value() -> None:
    """値オブジェクトは型と内部値で等価性を判定する。"""
    name = UserName("名前")

    assert name.value == "名前"
    assert str(name) == "名前"
    assert name == UserName("名前")
    assert hash(name) == hash(UserName("名前"))
    assert name != UserName("別名")
    assert name != DisplayName("名前")
    assert name != object()


def test_composite_value_object_is_frozen_and_forbids_extra_fields() -> None:
    """複合値オブジェクトは不変で未定義フィールドを拒否する。"""
    address = Address(city="東京", street="丸の内")

    assert address == Address(city="東京", street="丸の内")
    with pytest.raises(ValidationError):
        Address.model_validate(
            {"city": "東京", "street": "丸の内", "country": "日本"}
        )
    with pytest.raises(ValidationError):
        address.city = "大阪"


def test_domain_event_compares_by_exact_type_and_id() -> None:
    """ドメインイベントは型と識別子で同一性を判定する。"""
    event = _event()

    assert event.event_type == "UserRenamed"
    assert event == _event(name="異なる内容")
    assert hash(event) == hash(_event(name="異なる内容"))
    assert event != _event(_OTHER_EVENT_ID)
    assert event != UserRegistered(
        event_id=_EVENT_ID,
        occurred_at=_OCCURRED_AT,
    )
    assert event != object()


def test_aggregate_records_pulls_and_clears_events_immutably() -> None:
    """集約はイベントを順序どおり記録し不変に取り出す。"""
    aggregate = UserAggregate(id=_ENTITY_ID, name="初期")
    first = _event()
    second = _event(_OTHER_EVENT_ID)

    assert aggregate.record() is aggregate
    assert aggregate.clear_events() is aggregate
    assert not aggregate.has_events

    changed = aggregate.rename("変更後", first).record(second)
    cleared, events = changed.pull_events()

    assert aggregate.name == "初期"
    assert aggregate.domain_events == ()
    assert changed.name == "変更後"
    assert changed.has_events
    assert events == (first, second)
    assert cleared.domain_events == ()
    assert not cleared.has_events


def test_aggregate_rejects_direct_event_replacement() -> None:
    """集約はイベント一覧の直接変更を拒否する。"""
    aggregate = UserAggregate(id=_ENTITY_ID, name="初期")

    with pytest.raises(ValueError, match="直接変更できません"):
        aggregate.replace_events((_event(),))
