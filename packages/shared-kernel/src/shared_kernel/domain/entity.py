# Copyright (c) 2026 pochimoritaro

"""エンティティの基底クラスを提供するモジュール。"""

from collections.abc import Hashable
from typing import Self, override

from pydantic import BaseModel, ConfigDict


class Entity[IdT: Hashable](BaseModel):
    """識別子によって同一性を判定するエンティティ。

    Attributes:
        id: エンティティを一意に識別する識別子。
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        validate_default=True,
        revalidate_instances="always",
    )

    id: IdT

    @override
    def __eq__(self, other: object) -> bool:
        """エンティティの同一性を判定する。

        Args:
            other: 比較対象のオブジェクト。

        Returns:
            型と識別子が一致する場合はTrue。
        """
        if not isinstance(other, Entity):
            return NotImplemented

        return type(self) is type(other) and self.id == other.id

    @override
    def __hash__(self) -> int:
        """エンティティのハッシュ値を生成する。

        Returns:
            型と識別子に基づくハッシュ値。
        """
        return hash((type(self), self.id))

    def _evolve(self, **changes: object) -> Self:
        """状態変更後のエンティティを生成する。

        元のインスタンスを変更せず、変更内容を適用した
        新しいインスタンスを生成する。

        Args:
            **changes: 変更対象のフィールド名と値。

        Returns:
            バリデーション済みの新しいエンティティ。

        Raises:
            ValueError: 識別子の変更が指定された場合。
            ValidationError: 変更後の状態が不正な場合。
        """
        if "id" in changes:
            msg = "エンティティの識別子は変更できません。"
            raise ValueError(msg)

        values: dict[str, object] = {
            name: getattr(self, name) for name in type(self).model_fields
        }
        values.update(changes)

        return type(self).model_validate(
            values,
            by_alias=False,
            by_name=True,
        )
