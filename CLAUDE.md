# AIニュースクエスト（作業メモ）

- このリポジトリは **公開（public）**。GitHub Pages で配信している
- 個人情報（本名・住所・勤務先・家族・お金・仕事の実績）は、コード・コミット・README に一切書かない
- 記事データ `data/` は `scripts/build.py` が生成する。手で編集しない
- 読了記録はブラウザの localStorage（キー `anq.v1`）だけに置く。サーバーへ送る仕組みは作らない
- キャラやXPのルールの変更は `config/characters.json` で済ませる。画面の変更は `index.html`
- `sw.js` の画面部品を変えたら、`CACHE` の名前（anq-v1 → anq-v2）を上げて古いキャッシュを捨てさせる
- 外部ライブラリは使わない（標準の HTML・CSS・JavaScript と Python 標準ライブラリだけ）
- 公開ページ（GitHub Pages）を更新したら、最後に URL と、スマホで読み取れる QR コードを毎回出す
- 画面の部品を変えたら、スマホでは「アプリを一度閉じて開き直す」と新しい版になることを伝える

## ファイルの場所（2026-12-12 時点）
- 使い手の記録（レベル・XP・メモ）は端末ごとの localStorage だけ。スマホとパソコンで記録が一致しないのは仕様
- 流通BMSクエストの問題：`quests/bms.json`（Lv.1〜4 が各15問。2026-12-12 に Lv.3〜4 を追加）
- 用語集：`data/terms.json`（`python3 scripts/build.py --terms` で作り直す）。英語と日本語の表記違いは `scripts/term-aliases.json` でまとめる
- 画面：`index.html` の中に、ホーム（成長画面・今日やること）／流通BMS／単語帳／記録（1行メモ）／用語集／設定 がある

## 続きの作業（まだやっていないこと）
- 流通BMSの問題を足すときは、公開資料だけを使い、各問に出典を付ける。出典のPDFは macOS の `osascript -l JavaScript`（PDFKit）で文字にして中身を確かめられる
- 流通BMSの「役に立つ／ずれてる」の結果は、使い手が設定の「書き出す」で貼ってくれたら、`fb` の中身を見て問題を直す
- 毎朝の自動更新で `data/terms.json` も push されているか確認する（されていなければ、毎朝の作業の手順に足す）
- 新しい表記違いの重複が出てきたら `scripts/term-aliases.json` に足す
