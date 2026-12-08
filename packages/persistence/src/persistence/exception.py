# Copyright (c) 2026 pochimoritaro

"""永続化基盤が送出する例外を定義する。"""


class PersistenceError(RuntimeError):
    """永続化基盤で発生したエラーの基底例外。"""


class TransactionStateError(PersistenceError):
    """現在の状態でトランザクションを操作できないことを示す。"""
