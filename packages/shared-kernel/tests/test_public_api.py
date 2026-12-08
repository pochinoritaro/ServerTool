# Copyright (c) 2026 pochimoritaro

"""ルートパッケージの公開APIを検証するテスト。"""

import shared_kernel

_EXPECTED_PUBLIC_API = {
    "AggregateRoot",
    "Clock",
    "Command",
    "CommandHandler",
    "CompositeValueObject",
    "DomainError",
    "DomainEvent",
    "Entity",
    "Handler",
    "IdGenerator",
    "InvariantViolationError",
    "Query",
    "QueryHandler",
    "SystemClock",
    "UnitOfWork",
    "UuidGenerator",
    "ValueObject",
}


def test_root_package_exposes_supported_api() -> None:
    """ルートパッケージがサポート対象のAPIだけを公開する。"""
    assert set(shared_kernel.__all__) == _EXPECTED_PUBLIC_API
    assert all(hasattr(shared_kernel, name) for name in _EXPECTED_PUBLIC_API)
