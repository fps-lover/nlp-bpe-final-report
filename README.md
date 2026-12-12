# 学習用 BPE デモの改修

機械翻訳の前処理に使われる Byte Pair Encoding（BPE）の学習デモです。
空白で区切った単語を文字単位の記号に分け、出現頻度の高い隣接ペアから順に結合します。

## 変更元

- 論文：[Rico Sennrich, Barry Haddow and Alexandra Birch, Neural Machine Translation of Rare Words with Subword Units（ACL 2016）](https://aclanthology.org/P16-1162/)
- コード：[rsennrich/subword-nmt の `bpe_toy.py`](https://github.com/rsennrich/subword-nmt/blob/92d6139d07d30e12735a0af9e7f7f925ebe62c54/subword_nmt/bpe_toy.py)
- ライセンス：変更元の [MIT ライセンス](LICENSE) を同梱。

## 実行方法

uv をインストールし、クローンしたリポジトリのルートで実行します。
`.python-version` で Python 3.12 を指定しています。

```sh
uv sync --locked
uv run --locked bpe-toy
```

引数なしの場合は、元のデモと同じ13組が同じ順序で表示されます。
UTF-8で保存した `corpus.txt` に `猫猫 猫猫` と書いて実行すると、`('猫', '猫</w>')` が表示されます。

```sh
uv run --locked bpe-toy --input corpus.txt --merges 5 --min-frequency 2
```

`--merges` は結合の上限、`--min-frequency` は結合に必要なペアの最小出現回数です。
`</w>` は単語末尾を表します。入力は空白で分割されるため、複数の日本語単語を扱う場合は空白で区切ってください。
出力は学習した結合ペアの一覧です。学習処理は反復ごとに語彙を走査する教育用の実装です。

## 改修と確認

- 学習処理とコマンドライン処理を `src/bpe_toy/` に分け、引数と戻り値に型ヒントを追加しました。
- 単語の内部表現を空白区切りの文字列から記号のタプルに変更しました。隣接する記号を直接比較して結合し、結合後に同じ記号列になった場合は頻度を合算します。
- pytest で元のデモとの出力一致、ペアの頻度、同頻度の結合順、境界値、UTF-8ファイルと異常入力を確認します。
- `pyproject.toml` と `uv.lock` を共有し、pytest と Ruff を開発依存として管理します。

```sh
uv run --locked pytest
uv run --locked ruff check
uv run --locked ruff format --check
```
