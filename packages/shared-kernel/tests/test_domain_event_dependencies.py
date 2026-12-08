# Copyright (c) 2026 pochimoritaro

"""DomainEventが生成済みの値だけを保持することを検証するテスト。"""

from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError
from shared_kernel import DomainEvent

_FIXED_EVENT_ID = UUID("a96eaa07-d03b-420d-b740-933a64342319")
_FIXED_OCCURRED_AT = datetime(2026, 12, 8, 12, 34, tzinfo=UTC)


def test_domain_event_keeps_explicit_values() -> None:
    """明示した識別子と発生日時を保持する。"""
    event = DomainEvent(
        event_id=_FIXED_EVENT_ID,
        occurred_at=_FIXED_OCCURRED_AT,
    )

    assert event.event_id == _FIXED_EVENT_ID
    assert event.occurred_at == _FIXED_OCCURRED_AT
    assert event.model_dump() == {
        "event_id": _FIXED_EVENT_ID,
        "occurred_at": _FIXED_OCCURRED_AT,
    }


def test_domain_event_requires_generated_values() -> None:
    """識別子と発生日時の省略を拒否する。"""
    with pytest.raises(ValidationError):
        DomainEvent()  # type: ignore[call-arg]
