# Copyright (c) 2026 pochimoritaro

"""値オブジェクトの基底クラスを提供するモジュール。"""

from collections.abc import Hashable
from typing import override

from pydantic import BaseModel, ConfigDict, RootModel


class ValueObject[ValueT: Hashable](RootModel[ValueT]):
    """単一の不変値を表現する値オブジェクト。

    Attributes:
        root: 値オブジェクトが保持する内部値。
    """

    model_config = ConfigDict(
        frozen=True,
        validate_default=True,
        revalidate_instances="always",
    )

    @property
    def value(self) -> ValueT:
        """値オブジェクトの内部値を取得する。

        Returns:
            値オブジェクトが保持する値。
        """
        return self.root

    @override
    def __eq__(self, other: object) -> bool:
        """値オブジェクトの等価性を判定する。

        Args:
            other: 比較対象のオブジェクト。

        Returns:
            型と内部値が一致する場合はTrue。
        """
        if not isinstance(other, ValueObject):
            return NotImplemented

        return type(self) is type(other) and self.root == other.root

    @override
    def __hash__(self) -> int:
        """値オブジェクトのハッシュ値を生成する。

        Returns:
            型と内部値に基づくハッシュ値。
        """
        return hash((type(self), self.root))

    @override
    def __str__(self) -> str:
        """値オブジェクトの文字列表現を取得する。

        Returns:
            内部値の文字列表現。
        """
        return str(self.root)


class CompositeValueObject(BaseModel):
    """複数の不変値で構成される値オブジェクト。"""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="always",
    )
