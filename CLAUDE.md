# AIニュースクエスト（作業メモ）

- このリポジトリは **公開（public）**。GitHub Pages で配信している
- 個人情報（本名・住所・勤務先・家族・お金・仕事の実績）は、コード・コミット・README に一切書かない
- 記事データ `data/` は `scripts/build.py` が生成する。手で編集しない
- 読了記録はブラウザの localStorage（キー `anq.v1`）だけに置く。サーバーへ送る仕組みは作らない
- キャラやXPのルールの変更は `config/characters.json` で済ませる。画面の変更は `index.html`
- `sw.js` の画面部品を変えたら、`CACHE` の名前（anq-v1 → anq-v2）を上げて古いキャッシュを捨てさせる
- 外部ライブラリは使わない（標準の HTML・CSS・JavaScript と Python 標準ライブラリだけ）
