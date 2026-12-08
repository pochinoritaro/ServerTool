# Copyright (c) 2026 pochimoritaro

"""標準アダプターを検証するテスト。"""

from datetime import UTC

from shared_kernel import Clock, IdGenerator, SystemClock, UuidGenerator

_UUID_VERSION = 4


def test_standard_adapters_implement_protocols() -> None:
    """標準アダプターが対応するProtocolへ適合する。"""
    clock: Clock = SystemClock()
    id_generator: IdGenerator = UuidGenerator()

    assert isinstance(clock, SystemClock)
    assert isinstance(id_generator, UuidGenerator)


def test_system_clock_returns_aware_utc_datetime() -> None:
    """SystemClockがUTCのタイムゾーン付き日時を返す。"""
    current_time = SystemClock().now()

    assert current_time.tzinfo is UTC


def test_uuid_generator_returns_uuid_version_4() -> None:
    """UuidGeneratorがUUID version 4を返す。"""
    generated_id = UuidGenerator().generate()

    assert generated_id.version == _UUID_VERSION
