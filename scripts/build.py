#!/usr/bin/env python3
"""ai-news-digest の Markdown を、アプリが読む JSON に変換する。

使い方:
    python3 scripts/build.py <ai-news-digest のフォルダ>

出力:
    data/index.json        日付の一覧（新しい順）と、クイズの選択肢に使う用語の一覧
    data/days/<日付>.json  その日の記事と用語解説
    data/terms.json        用語集（全日分の用語と意味。初めて出た日と出た回数つき）

用語集だけ作り直すとき（data/days から作る）:
    python3 scripts/build.py --terms

標準ライブラリだけで動く（クラウドエージェントでもそのまま実行できるようにするため）。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DAYS = ROOT / "data" / "days"
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})\.md$")
TITLE_RE = re.compile(r"^##\s+\[(.+?)\]\((.+?)\)\s*$")
FIELD_RE = re.compile(r"^-\s*(カテゴリ|要約|注目ポイント|出典)\s*[：:]\s*(.*)$")
TERM_RE = re.compile(r"^-\s*\*\*(.+?)\*\*\s*[：:]\s*(.*)$")
FIELD_KEYS = {"カテゴリ": "category", "要約": "summary", "注目ポイント": "point", "出典": "source"}


def parse(text: str) -> dict:
    lines = text.splitlines()
    lead, articles, terms = [], [], []
    section = "lead"
    current = None
    for line in lines:
        s = line.strip()
        if s.startswith("# "):
            continue
        if s.startswith("## "):
            m = TITLE_RE.match(s)
            if m:
                current = {"title": m.group(1), "url": m.group(2), "category": "その他",
                           "summary": "", "point": ""}
                articles.append(current)
                section = "article"
            elif "用語解説" in s:
                section = "terms"
                current = None
            else:
                # リンクなしの見出しも記事として扱う（URL は「出典」から取る）
                current = {"title": s[3:].strip(), "url": "", "category": "その他",
                           "summary": "", "point": ""}
                articles.append(current)
                section = "article"
            continue
        if section == "lead" and s:
            lead.append(s)
        elif section == "article" and current is not None:
            m = FIELD_RE.match(s)
            if m:
                current[FIELD_KEYS[m.group(1)]] = m.group(2).strip()
        elif section == "terms":
            m = TERM_RE.match(s)
            if m:
                terms.append({"term": m.group(1).replace("`", "").strip(), "desc": m.group(2).strip()})
    articles = [a for a in articles if a["summary"]]
    for a in articles:
        src = a.pop("source", "")
        if not a["url"]:
            a["url"] = src
        if "気づき" in a["category"]:
            a["category"] = "他者の気づき"
    return {"lead": " ".join(lead), "articles": articles, "terms": terms}


def term_key(name: str) -> str:
    """括弧の前の部分を取り出し、大文字・小文字、空白・中黒・ハイフンの違いをそろえる（表記違いをまとめるため）。"""
    base = re.split(r"[（(]", name)[0].strip().lower()
    return re.sub(r"[\s・\-_'’]", "", base)


def load_aliases() -> tuple[dict, dict]:
    """scripts/term-aliases.json から「用語の key → まとめ先」と「まとめ先 → 表示名」を作る。"""
    path = ROOT / "scripts" / "term-aliases.json"
    if not path.exists():
        return {}, {}
    to_group, names = {}, {}
    for g in json.loads(path.read_text(encoding="utf-8"))["groups"]:
        head = term_key(g["keys"][0])
        names[head] = g["name"]
        for k in g["keys"]:
            to_group[term_key(k)] = head
    return to_group, names


def build_terms() -> int:
    """data/days の全ファイルから用語集 data/terms.json を作る。

    括弧の前が同じ用語（例: 「/clear」と「/clear（スラッシュコマンド）」）は1つにまとめる。
    英語と日本語など書き方が違うものは、scripts/term-aliases.json の対応表でまとめる。
    表示名は対応表の name か、補足がいちばん長いもの。意味はいちばん新しい日のもの、回数は合計。
    """
    to_group, names = load_aliases()
    terms = {}
    for p in sorted(OUT_DAYS.glob("*.json")):
        day = json.loads(p.read_text(encoding="utf-8"))
        for t in day.get("terms", []):
            name, key = t["term"], term_key(t["term"])
            key = to_group.get(key, key)
            if not key:
                continue
            if key in terms:
                x = terms[key]
                x["n"] += 1
                x["desc"] = t["desc"]  # 日付順に読むので、最後に入るのがいちばん新しい日
                if len(name) > len(x["term"]):
                    x["term"] = name
            else:
                terms[key] = {"term": name, "desc": t["desc"], "first": day["date"], "n": 1}
    for key, name in names.items():
        if key in terms:
            terms[key]["term"] = name
    out = sorted(terms.values(), key=lambda x: x["term"].lower())
    (ROOT / "data" / "terms.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    return len(out)


def main() -> None:
    if sys.argv[1:] == ["--terms"]:
        print(f"用語集を作りました（{build_terms()}語）")
        return
    if len(sys.argv) != 2:
        sys.exit("使い方: python3 scripts/build.py <ai-news-digest のフォルダ>")
    src = Path(sys.argv[1]).expanduser()
    files = sorted(p for p in src.rglob("*.md") if DATE_RE.search(p.name))
    if not files:
        sys.exit(f"記事ファイルが見つかりません: {src}")

    OUT_DAYS.mkdir(parents=True, exist_ok=True)
    days, all_terms = [], {}
    for p in files:
        date = DATE_RE.search(p.name).group(1)
        day = parse(p.read_text(encoding="utf-8"))
        if not day["articles"]:
            continue
        day["date"] = date
        for i, a in enumerate(day["articles"]):
            a["id"] = f"{date}-{i}"
        (OUT_DAYS / f"{date}.json").write_text(
            json.dumps(day, ensure_ascii=False, indent=1), encoding="utf-8")
        days.append({"date": date, "count": len(day["articles"]),
                     "titles": [a["title"] for a in day["articles"]]})
        for t in day["terms"]:
            all_terms.setdefault(t["term"], True)

    days.sort(key=lambda d: d["date"], reverse=True)
    index = {"days": days, "terms": sorted(all_terms)}
    (ROOT / "data" / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    n_terms = build_terms()
    print(f"用語集: {n_terms}語")
    print(f"{len(days)}日分・{sum(d['count'] for d in days)}本を変換しました（最新: {days[0]['date']}）")


if __name__ == "__main__":
    main()
