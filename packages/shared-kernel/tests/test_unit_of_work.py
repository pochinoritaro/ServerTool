# Copyright (c) 2026 pochimoritaro

"""Unit of Work Protocolの契約を検証するテスト。"""

from inspect import iscoroutinefunction
from typing import get_protocol_members, is_protocol

from shared_kernel import UnitOfWork

_EXPECTED_MEMBERS = {
    "__aenter__",
    "__aexit__",
    "commit",
    "rollback",
}


def test_unit_of_work_is_protocol() -> None:
    """UnitOfWorkが具体実装から独立したProtocolである。"""
    assert is_protocol(UnitOfWork)


def test_unit_of_work_exposes_transaction_contract() -> None:
    """UnitOfWorkがトランザクション境界に必要な操作を公開する。"""
    assert get_protocol_members(UnitOfWork) == _EXPECTED_MEMBERS


def test_unit_of_work_operations_are_async() -> None:
    """UnitOfWorkの全操作が非同期である。"""
    assert all(
        iscoroutinefunction(getattr(UnitOfWork, member))
        for member in _EXPECTED_MEMBERS
    )
