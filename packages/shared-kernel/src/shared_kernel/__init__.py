# Copyright (c) 2026 pochimoritaro

"""各サービスで共有するドメインモデルおよび抽象型のルートパッケージ。"""

from shared_kernel.adapters import SystemClock, UuidGenerator
from shared_kernel.application import (
    Command,
    CommandHandler,
    Handler,
    Query,
    QueryHandler,
    UnitOfWork,
)
from shared_kernel.domain import (
    AggregateRoot,
    CompositeValueObject,
    DomainError,
    DomainEvent,
    Entity,
    InvariantViolationError,
    ValueObject,
)
from shared_kernel.ports import Clock, IdGenerator

__all__ = [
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
]
