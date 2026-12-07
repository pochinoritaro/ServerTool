# 開発ルール
- 既存ファイルを変更する場合は、原則として `apply_patch` を使用すること。
- 既存コードへの変更は必要最小限にすること。
- リポジトリ内のファイルを読み込む際、許可を求める必要はない。
- ユーザーへの説明および回答は日本語で行うこと。
- 新規Pythonファイルの先頭には次のcopyright表記を追加すること。`# Copyright (c) 2026 XXXXX`
- 小規模な修正では、既存の構造で十分対応できる場合、新しいプライベートメソッドやヘルパー関数を追加しないこと。
- PythonのdocstringはGoogleスタイルとする。
  module、class、public functionにはdocstringを記述する。
  docstringは日本語で記述する。
  `Args:`, `Returns:`, `Raises:` を必要に応じて使用する。
- migrationファイルは明示的な依頼がない限り生成しないこと。

## 検証
- import順序および整形はRuffの設定に従うこと。
- Pythonコードを変更した場合は `uv run ruff check .` を実行すること。
- Pythonコードを変更した場合は `uv run mypy src` を実行すること。
- Ruffの警告を `noqa` で安易に抑制しないこと。

Pythonコードを変更した場合は、作業完了前に以下を実行すること。
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run mypy src`
- 関連するテスト
