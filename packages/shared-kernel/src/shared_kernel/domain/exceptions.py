# Copyright (c) 2026 pochimoritaro

"""ドメイン層で使用する例外を提供するモジュール。"""


class DomainError(Exception):
    """ドメインルール違反を表す基底例外。"""


class InvariantViolationError(DomainError):
    """集約の不変条件違反を表す例外。"""
