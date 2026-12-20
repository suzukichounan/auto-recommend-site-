import json
import html
import shutil
from pathlib import Path
from datetime import date

ROOT = Path(__file__).parent
SERVICES_FILE = ROOT / "services.json"
WORKS_FILE = ROOT / "works.json"
OUTPUT_DIR = ROOT / "public"

SITE_URL = "https://suzukichounan.github.io/auto-recommend-site-/"
SITE_NAME = "サブスク多すぎて選べないからアニメ特化で見る時用のメモ"
SITE_TAGLINE = "アニメ見放題サービスの料金・作品数・無料期間を事実データで比較します。"
GSV_META = "WrZyRp8m3nz5I-GorXWoi-pEZGwUzyVIQ-wghxEcWSU"
DATA_AS_OF = "2026年12月20日時点"  # services.json の調査日
WORKS_DATA_AS_OF = "2026年11月18日時点"  # works.json の8社配信状況の調査日
WORKS_DATA_MONTH = "2026年11月時点"  # 配信状況の未確認を表すときの月単位の表記

# デザイン: E案「ライトポップ」（白基調＋コーラル×オレンジのグラデーション、
# 丸角カード、ピル型バッジ）。design-mockups/v2/design-e-light-pop.html が正。
CSS = """
:root {
    --bg: #fff9f4; --card: #ffffff; --ink: #2b2320; --sub: #756a63;
    --coral: #ff5a3c; --coral-dark: #d63d22; --orange: #ff9f1a;
    --teal: #0e9594; --purple: #7c5cd6; --line: #ffe1d3;
    --sans: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Yu Gothic UI", "Yu Gothic", sans-serif;
}
* { box-sizing: border-box; }
body {
    font-family: var(--sans);
    font-size: 15.5px;
    line-height: 1.85;
    margin: 0;
    background: var(--bg);
    color: var(--ink);
}
a { color: var(--coral-dark); }
.wrap { max-width: 920px; margin: 0 auto; padding: 0 20px; }

/* ---------- PRバー（全ページ冒頭） ---------- */
.pr-bar {
    background: var(--ink); color: #ffe9df; font-size: 12px;
    text-align: center; padding: 8px 16px; letter-spacing: .05em;
}

/* ---------- ヒーロー ---------- */
.hero {
    margin-top: 28px;
    background: linear-gradient(120deg, #ff5a3c, #ff8a3c);
    border-radius: 28px; padding: 36px 32px 32px; color: #fff;
    box-shadow: 0 12px 28px rgba(255,90,60,.28);
}
.hero-chip {
    display: inline-block; background: #fff; color: var(--coral-dark);
    font-size: 12px; font-weight: 800; padding: 4px 14px;
    border-radius: 999px; letter-spacing: .08em;
}
.hero h1 { font-size: 34px; font-weight: 900; letter-spacing: .06em; margin: 14px 0 0; line-height: 1.35; }
.hero p { margin: 10px 0 0; font-size: 15px; font-weight: 500; }
.hero-stats { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 20px; }
.hero-stats span {
    background: rgba(255,255,255,.22); border: 2px solid rgba(255,255,255,.55);
    padding: 5px 14px; border-radius: 999px; font-size: 13px; font-weight: 700;
}
.hero.compact { padding: 22px 26px; border-radius: 24px; }
.hero.compact h1 { font-size: 23px; margin: 0; }
.hero.compact h1 a { color: #fff; text-decoration: none; }
.hero .hero-brand { margin: 0 0 4px; font-size: 13px; font-weight: 700; }
.hero .hero-brand a { color: #fff; text-decoration: none; opacity: .92; }
.hero.compact p { margin-top: 4px; font-size: 13.5px; }

/* ---------- セクション見出し ---------- */
section.sec { margin-top: 36px; }
.sec-head { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; }
.sec-bar { width: 10px; height: 30px; border-radius: 6px; background: var(--coral); flex: none; }
.sec-bar.teal { background: var(--teal); }
.sec-bar.orange { background: var(--orange); }
.sec-bar.purple { background: var(--purple); }
.sec-title { font-size: 23px; font-weight: 900; letter-spacing: .03em; margin: 0; }
.sec-sub { color: var(--sub); font-size: 13px; margin-left: auto; }

/* ---------- カード ---------- */
.card {
    background: var(--card); border: 2px solid var(--line); border-radius: 20px;
    padding: 24px 28px; box-shadow: 0 6px 16px rgba(43,35,32,.05);
    margin-bottom: 18px;
}
.lead { margin-top: 26px; }
.lead p { margin: 0; }
.lead p + p { margin-top: 12px; }
.lead strong { color: var(--coral-dark); }
.lead strong.t { color: var(--teal); }
.card h2 { font-size: 24px; font-weight: 900; line-height: 1.5; margin: 8px 0 10px; }
.card h3 {
    font-size: 17px; font-weight: 900; margin-top: 26px;
    border-left: 6px solid var(--coral); border-radius: 3px; padding-left: 10px;
}
.card li { margin-bottom: 7px; }
.category {
    display: inline-block; background: var(--coral); color: #fff;
    font-size: 12px; font-weight: 800; padding: 3px 13px;
    border-radius: 999px; letter-spacing: .04em;
}
.note {
    background: #fff6ef; border: 1px solid var(--line);
    padding: 12px 14px; border-radius: 12px; font-size: 13px;
}
.table-note { margin-top: 12px; font-size: 12.5px; color: var(--sub); }

/* ---------- パンくず ---------- */
nav.breadcrumb { font-size: 13px; margin: 20px 0 12px; color: var(--sub); }
nav.breadcrumb a { color: var(--coral-dark); }

/* ---------- ボタン ---------- */
.button {
    display: block; text-align: center;
    background: linear-gradient(120deg, #ff5a3c, #ff8a3c);
    color: #fff; padding: 15px 12px; border-radius: 999px;
    text-decoration: none; font-weight: 900; letter-spacing: .03em;
    margin-top: 22px; box-shadow: 0 8px 20px rgba(255,90,60,.30);
}

/* ---------- テーブル ---------- */
.table-wrap {
    overflow-x: auto; -webkit-overflow-scrolling: touch;
    background: var(--card); border: 2px solid var(--line); border-radius: 20px;
    box-shadow: 0 6px 16px rgba(43,35,32,.05);
}
.card .table-wrap { box-shadow: none; }
table.compare, table.spec {
    border-collapse: collapse; width: 100%;
    font-size: 14px; line-height: 1.7;
}
table.compare { min-width: 620px; }
table.compare th, table.compare td,
table.spec th, table.spec td {
    padding: 10px 14px; text-align: left; vertical-align: top;
}
table.compare th, table.compare td { vertical-align: middle; }
table.compare td.num { white-space: nowrap; }
table.compare thead th {
    background: #fff1e8; color: var(--coral-dark); font-weight: 800;
    font-size: 13px; letter-spacing: .05em; white-space: nowrap;
    border-bottom: 2px solid var(--line);
}
table.compare tbody th, table.compare tbody td { border-bottom: 2px dotted #f3e2d8; }
table.compare tbody tr:last-child th, table.compare tbody tr:last-child td { border-bottom: none; }
table.compare tbody tr:hover { background: #fffaf6; }
table.compare tbody th { font-weight: 800; white-space: nowrap; }
table.compare tbody th a { color: var(--ink); text-decoration: none; }
table.compare tbody th a:hover { color: var(--coral-dark); }
table.compare td.price { font-weight: 900; font-size: 17px; color: var(--coral-dark); white-space: nowrap; }
.badge {
    display: inline-block; margin-left: 8px; padding: 2px 11px; border-radius: 999px;
    font-size: 11.5px; font-weight: 800; vertical-align: 2px; white-space: nowrap;
}
.badge-cheap { background: var(--coral); color: #fff; }
.badge-count { background: var(--teal); color: #fff; }
table.spec th {
    background: #fff1e8; color: var(--coral-dark);
    width: 34%; font-weight: 800; border-bottom: 2px dotted #f3e2d8;
}
table.spec td { border-bottom: 2px dotted #f3e2d8; }
table.spec tr:last-child th, table.spec tr:last-child td { border-bottom: none; }

/* ---------- グリッドカード（目的別／サービス一覧） ---------- */
.cards { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.cards .card { margin-bottom: 0; padding: 24px; }
.card-tag {
    display: inline-block; font-size: 12px; font-weight: 800; padding: 3px 13px;
    border-radius: 999px; color: #fff; letter-spacing: .04em;
}
.tag-coral { background: var(--coral); }
.tag-teal { background: var(--teal); }
.tag-purple { background: var(--purple); }
.tag-orange { background: var(--orange); color: #4a2c00; }
.purpose-card h3, .svc-card h3 {
    border: none; padding: 0; margin-top: 12px; font-size: 19px;
}
.purpose-card p { margin: 8px 0 0; font-size: 14px; }
.purpose-card .svc-links { font-size: 13.5px; color: var(--sub); }
.svc-card h3 { margin-top: 0; }
.svc-card h3 a { color: var(--ink); text-decoration: none; }
.svc-card h3 a:hover { color: var(--coral-dark); }
.card-price { margin-top: 2px; font-size: 14px; color: var(--sub); }
.card-price b { font-size: 21px; color: var(--coral-dark); }
.svc-card p { margin: 8px 0 0; font-size: 14px; }
.svc-card .meta { font-size: 13px; color: var(--sub); }
.work-list { margin: 0; padding-left: 20px; }
.work-list li { margin-bottom: 8px; }

/* ---------- トップの導線カード（冬アニメ／チェッカー並列） ---------- */
.promo-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.promo-grid .card { margin-bottom: 0; }
.promo-card h3 { border: none; padding: 0; margin: 10px 0 6px; font-size: 19px; }
.promo-card p { margin: 0; font-size: 14px; }
.promo-card .promo-link { margin-top: 10px; font-weight: 800; }

/* ---------- サービス一覧（コンパクト行） ---------- */
.svc-list { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.svc-row {
    display: block; background: var(--card); border: 2px solid var(--line);
    border-radius: 16px; padding: 14px 18px; text-decoration: none; color: var(--ink);
    box-shadow: 0 6px 16px rgba(43,35,32,.05);
}
.svc-row:hover { border-color: var(--coral); }
.svc-row .svc-row-head { display: flex; align-items: baseline; gap: 10px; }
.svc-row .svc-row-name { font-weight: 900; font-size: 16px; }
.svc-row .svc-row-price { margin-left: auto; font-weight: 900; color: var(--coral-dark); white-space: nowrap; }
.svc-row .svc-row-summary { display: block; margin-top: 2px; font-size: 13px; color: var(--sub); line-height: 1.6; }

/* ---------- フッター ---------- */
footer.site { margin-top: 56px; background: var(--ink); color: #e8ded9; }
.foot-inner { padding: 26px 0 40px; font-size: 12.5px; }
.foot-inner p { margin: 0; }
.foot-inner p + p { margin-top: 8px; }
.foot-inner a { color: #ffc4b2; }

@media (max-width: 640px) {
    body { font-size: 15px; }
    .hero { padding: 28px 22px; }
    .hero h1 { font-size: 27px; }
    .hero.compact { padding: 18px 20px; }
    .hero.compact h1 { font-size: 20px; }
    .cards { grid-template-columns: 1fr; }
    .promo-grid, .svc-list { grid-template-columns: 1fr; }
    .sec-sub { display: none; }
    .card { padding: 20px; }
    .lead { padding: 20px; }
    .card h2 { font-size: 21px; }
}
"""


def esc(value):
    return html.escape(str(value), quote=True)


def yen(value):
    return f"{value:,}円"


def json_ld(data):
    payload = json.dumps(data, ensure_ascii=False)
    return f'<script type="application/ld+json">{payload}</script>'


def render_page(title, description, path, body, structured=None, is_top=False, h1_text=None):
    """共通レイアウトで1ページ分のHTMLを返す。path はサイトルート相対（末尾スラッシュ）。

    h1_text を渡すと、compact ヒーローの h1 をサイト名ではなくその文言にし、
    サイト名は小さなブランド表記に降格する（作品ページ用）。
    """
    url = SITE_URL + path
    gsv = f'\n<meta name="google-site-verification" content="{GSV_META}" />' if is_top else ""
    if structured is None:
        ld = ""
    elif isinstance(structured, list):
        ld = "".join(f"\n{json_ld(item)}" for item in structured)
    else:
        ld = f"\n{json_ld(structured)}"
    if is_top:
        hero = f"""
  <header class="hero">
    <span class="hero-chip">アニメ見放題くらべ</span>
    <h1>{SITE_NAME}</h1>
    <p>{SITE_TAGLINE}</p>
    <div class="hero-stats">
      <span>最安は月額550円</span>
      <span>作品数 最大7,400作品以上</span>
      <span>無料期間 最大31日間</span>
    </div>
  </header>"""
    elif h1_text:
        hero = f"""
  <header class="hero compact">
    <p class="hero-brand"><a href="{SITE_URL}">{SITE_NAME}</a></p>
    <h1>{esc(h1_text)}</h1>
    <p>{SITE_TAGLINE}</p>
  </header>"""
    else:
        hero = f"""
  <header class="hero compact">
    <h1><a href="{SITE_URL}">{SITE_NAME}</a></h1>
    <p>{SITE_TAGLINE}</p>
  </header>"""
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">{gsv}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(url)}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
<link rel="canonical" href="{esc(url)}">{ld}
<style>{CSS}</style>
</head>
<body>
<div class="pr-bar"><strong>PR：</strong>当サイトはアフィリエイト広告を利用しています。</div>
<main class="wrap">{hero}
{body}
</main>
<footer class="site">
  <div class="wrap foot-inner">
    <p>※当サイトはアフィリエイト広告を利用しています。</p>
    <p>料金・作品数などの情報は{DATA_AS_OF}の各社公式発表に基づきます。最新情報は各サービスの公式サイトでご確認ください。</p>
    <p><a href="{SITE_URL}">トップ</a> ／ <a href="{SITE_URL}privacy/">プライバシーポリシー・広告について</a></p>
  </div>
</footer>
<script data-goatcounter="https://anime-memo-jp.goatcounter.com/count"
        async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""


def breadcrumb(items):
    """items: [(label, url or None), ...]"""
    parts = []
    for label, url in items:
        if url:
            parts.append(f'<a href="{esc(url)}">{esc(label)}</a>')
        else:
            parts.append(esc(label))
    joined = " ＞ ".join(parts)
    return f'<nav class="breadcrumb">{joined}</nav>'


def breadcrumb_ld(items):
    """items: [(label, url), ...] から BreadcrumbList 構造化データを作る。

    表示側パンくず（breadcrumb()）と同じ階層・文言で渡すこと。
    """
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": label, "item": url}
            for i, (label, url) in enumerate(items)
        ],
    }


def affiliate_button(service):
    """affiliate_url がある場合だけ申込ボタンを出す。"""
    url = str(service.get("affiliate_url", "")).strip()
    if not url.startswith("https://"):
        return ""
    return (
        f'<a class="button" href="{esc(url)}" '
        f'rel="nofollow sponsored noopener" target="_blank">'
        f'{esc(service["name"])}の公式サイトを見る →</a>'
    )


def sec_head(title, bar_class="", sub=""):
    sub_html = f'<div class="sec-sub">{esc(sub)}</div>' if sub else ""
    return (
        f'<div class="sec-head"><div class="sec-bar {bar_class}"></div>'
        f'<h2 class="sec-title">{esc(title)}</h2>{sub_html}</div>'
    )


# note「アニメ配信メモ」の記事（サイトからの導線用）
NOTE_ARTICLES = {
    "conclusion": "https://note.com/anime_memo_jp/n/n5d725a594e44",  # 8社比較の結論記事
    "season": "https://note.com/anime_memo_jp/n/n29f79f8250e4",  # 今期アニメ見放題先まとめ
    "practice": "https://note.com/anime_memo_jp/n/n3cdc71ae8e45",  # 導線設計の実践記録
}


def note_link(url, label):
    return (
        f'<p class="note">{label}'
        f'<a href="{esc(url)}" target="_blank" rel="noopener">noteで読む →</a></p>'
    )


# アニメ視聴数チェッカー（サイト内 checker/ ページ。ソースは checker.html）
CHECKER_URL = SITE_URL + "checker/"


def checker_card():
    return f"""
    <div class="card promo-card">
      <p class="category">遊べるチェック</p>
      <h3>アニメ視聴数チェッカー</h3>
      <p>1999〜2026年 全4,762作品、あなたは何作品見た？ポチポチするだけでAI判定と称号が出ます。</p>
      <p class="promo-link"><a href="{CHECKER_URL}">数えてみる →</a></p>
    </div>"""


def checker_section():
    return f"""
  <section class="sec">{checker_card()}
  </section>"""


# 目的別のおすすめ（事実ベースの編集セクション）
PURPOSES = [
    {
        "tag": "アニメだけを安く",
        "tag_class": "tag-coral",
        "title": "アニメだけをとにかく安く見たい",
        "text": "月額が最安なのはDMM TVの550円（Web登録）。アニメ専門で作品数を求めるなら、7,400作品以上のdアニメストア（660円）が候補になります。",
        "slugs": ["dmm-tv", "d-anime-store"],
    },
    {
        "tag": "まとめて見たい",
        "tag_class": "tag-purple",
        "title": "アニメ以外もまとめて見たい",
        "text": "見放題作品数で選ぶならU-NEXT（44万本以上）。買い物などの特典も含めて考えたい場合は、プライム特典込みのAmazonプライム（月額600円）があります。",
        "slugs": ["u-next", "amazon-prime-video"],
    },
    {
        "tag": "無料で試す",
        "tag_class": "tag-teal",
        "title": "まず無料で試したい",
        "text": "無料期間が長いのはU-NEXTとdアニメストアの31日間、Amazonプライムの30日間。Netflix、Hulu、Disney+には現在無料トライアルがありません。",
        "slugs": ["u-next", "d-anime-store", "amazon-prime-video"],
    },
    {
        "tag": "家族で使う",
        "tag_class": "tag-orange",
        "title": "家族と分け合って同時視聴したい",
        "text": "同時視聴台数はU-NEXTとHuluが最大4台、Disney+はプレミアムプランで4台、Netflixはプレミアムで4台です。同一作品の同時視聴には制限があるサービスもあります。",
        "slugs": ["u-next", "hulu", "disney-plus"],
    },
]

# 比較表のサービス名に付けるバッジ（slug -> (文言, クラス)）
TABLE_BADGES = {
    "dmm-tv": ("最安", "badge-cheap"),
    "d-anime-store": ("作品数が多い", "badge-count"),
}

# 比較表用の短い表記。services.json の長文（括弧内の条件説明など）をそのまま
# 表に入れると行が縦に伸びて空白が目立つため、表では要点だけを出す。
# 条件の詳細は各サービスページのスペック表に全文が残る。
COMPARE_NAME = {
    "dmm-tv": "DMM TV",
    "amazon-prime-video": "Amazonプライム・ビデオ",
    "disney-plus": "Disney+",
}
COMPARE_SHORT = {
    # slug: (無料期間, アニメ作品数, 同時視聴, ダウンロード)
    "dmm-tv": ("14日間", "約6,800作品", "最大4台", "可"),
    "d-anime-store": ("31日間", "7,400作品以上", "未確認", "可"),
    "u-next": ("31日間", "約7,000作品", "最大4台", "可"),
    "amazon-prime-video": ("30日間", "非公表", "最大3台", "可"),
    "netflix": ("なし", "非公表", "最大4台", "可"),
    "hulu": ("なし", "非公表", "最大4台", "可"),
    "disney-plus": ("なし", "非公表", "最大4台", "可"),
    "abema-premium": ("未確認", "非公表", "最大2台", "プレミアムのみ可"),
}


def cmp_name(s):
    return COMPARE_NAME.get(s["slug"], s["name"])


def cmp_short(s, index, key):
    """比較表用の短い値。未登録のサービスは括弧内の説明を落として使う。"""
    short = COMPARE_SHORT.get(s["slug"])
    if short:
        return short[index]
    return str(s[key]).split("（")[0].strip()


def build_top(services, works, by_slug):
    rows = []
    for s in services:
        badge = ""
        if s["slug"] in TABLE_BADGES:
            label, cls = TABLE_BADGES[s["slug"]]
            badge = f'<span class="badge {cls}">{label}</span>'
        rows.append(
            "<tr>"
            f'<th><a href="{SITE_URL}service/{s["slug"]}/">{esc(cmp_name(s))}</a>{badge}</th>'
            f'<td class="price">{esc(s["price_monthly"])}</td>'
            f'<td class="num">{esc(cmp_short(s, 0, "free_trial"))}</td>'
            f'<td class="num">{esc(cmp_short(s, 1, "anime_count"))}</td>'
            f'<td class="num">{esc(cmp_short(s, 2, "simultaneous"))}</td>'
            f'<td class="num">{esc(cmp_short(s, 3, "download"))}</td>'
            "</tr>"
        )
    table = (
        '<div class="table-wrap"><table class="compare">'
        "<thead><tr><th>サービス</th><th>月額料金（税込）</th><th>無料期間</th>"
        "<th>アニメ作品数</th><th>同時視聴</th><th>ダウンロード</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )

    purpose_cards = []
    for p in PURPOSES:
        links = "、".join(
            f'<a href="{SITE_URL}service/{slug}/">{esc(by_slug[slug]["name"])}</a>'
            for slug in p["slugs"]
            if slug in by_slug
        )
        purpose_cards.append(
            '<article class="card purpose-card">'
            f'<span class="card-tag {p["tag_class"]}">{esc(p["tag"])}</span>'
            f"<h3>{esc(p['title'])}</h3>"
            f"<p>{esc(p['text'])}</p>"
            f'<p class="svc-links">該当サービス：{links}</p>'
            "</article>"
        )

    cards = []
    for s in services:
        cards.append(
            f'<a class="svc-row" href="{SITE_URL}service/{s["slug"]}/">'
            '<span class="svc-row-head">'
            f'<span class="svc-row-name">{esc(cmp_name(s))}</span>'
            f'<span class="svc-row-price">月額{esc(s["price_monthly"])}</span></span>'
            f'<span class="svc-row-summary">{esc(s["summary"])}</span>'
            "</a>"
        )

    works_section = ""
    if works:
        items = "".join(
            f'<li><a href="{SITE_URL}work/{w["slug"]}/">{esc(w["title"])}はどこで見れる？</a></li>'
            for w in works
        )
        works_section = f"""
  <section class="sec">
    {sec_head("作品から探す", "purple")}
    <div class="card">
      <ul class="work-list">{items}</ul>
      {note_link(NOTE_ARTICLES["season"], "今期（2026年秋）アニメの見放題先は、noteの記事でも10作品まとめて紹介しています。")}
    </div>
  </section>"""

    body = f"""
  <div class="card lead">
    <p>アニメだけを安く見たいなら、月額<strong>550円</strong>のDMM TVか、作品数<strong>7,400作品以上</strong>のdアニメストア（<strong>660円</strong>）が軸になります。映画やドラマもまとめて見たいなら、見放題<strong class="t">440,000本以上</strong>のU-NEXT（<strong>2,189円</strong>）が候補です。</p>
    <p>このページでは主要8サービスを、料金・無料期間・作品数といった同じ条件で並べました。数字はすべて各社の公式発表にもとづきます（{DATA_AS_OF}）。</p>
  </div>
  <section class="sec">
    {sec_head("アニメ見放題サービス 比較表", "", "料金は税込")}
    {table}
    <p class="table-note">料金は税込。月額料金は登録方法（Web／アプリ）で異なる場合があります。無料期間・同時視聴・ダウンロードの条件の詳細は、サービス名をタップした先のページに書いています。作品数が「非公表」のサービスは、公式に本数を発表していません。</p>
    {note_link(NOTE_ARTICLES["conclusion"], "この8社比較の結論は、noteの記事でもまとめています。")}
  </section>
  <section class="sec">
    <div class="promo-grid">
      <div class="card promo-card">
        <p class="category">2027年冬アニメ</p>
        <h3>2027年冬アニメはどこで見れる？</h3>
        <p>2027年1月開始の注目作9作品の配信先を、公式発表ベースでまとめました。</p>
        <p class="promo-link"><a href="{SITE_URL}season/2027-winter/">配信まとめを見る →</a></p>
      </div>{checker_card()}
    </div>
  </section>
  <section class="sec">
    {sec_head("目的別のおすすめ", "teal", "迷ったらここから")}
    <div class="cards">{''.join(purpose_cards)}</div>
  </section>
  <section class="sec">
    {sec_head("サービス一覧", "orange", "各サービスの詳細ページへ")}
    <div class="svc-list">{''.join(cards)}</div>
  </section>{works_section}
  <section class="sec">
    <div class="card">
      {note_link(NOTE_ARTICLES["practice"], "このサイトの運営記録は、noteの記事「フォロワー0、完全な無名。寝てる間に収益が出る仕組み」に書いています。")}
    </div>
  </section>
"""

    item_list = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "アニメ見放題サービス比較一覧",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": s["name"],
                "url": f"{SITE_URL}service/{s['slug']}/",
            }
            for i, s in enumerate(services)
        ],
    }
    structured = [item_list, breadcrumb_ld([("トップ", SITE_URL)])]
    return render_page(
        f"{SITE_NAME}｜アニメ見放題サービスの料金・作品数を比較",
        "DMM TV、dアニメストア、U-NEXTなど主要8つのアニメ見放題サービスを、月額料金・無料期間・アニメ作品数・同時視聴台数で比較。事実データのみで選べます。",
        "",
        body,
        structured=structured,
        is_top=True,
    )


def build_service_page(s, services, works):
    plans_rows = "".join(
        f"<tr><th>{esc(p['name'])}</th><td>月額{esc(yen(p['price']))}（税込）</td></tr>"
        for p in s.get("plans", [])
    )
    spec_rows = (
        f"<tr><th>月額料金</th><td>{esc(s['price_monthly'])}</td></tr>"
        f"<tr><th>無料期間</th><td>{esc(s['free_trial'])}</td></tr>"
        f"<tr><th>アニメ作品数</th><td>{esc(s['anime_count'])}</td></tr>"
        f"<tr><th>総作品数（見放題など）</th><td>{esc(s['total_count'])}</td></tr>"
        f"<tr><th>同時視聴</th><td>{esc(s['simultaneous'])}</td></tr>"
        f"<tr><th>ダウンロード視聴</th><td>{esc(s['download'])}</td></tr>"
    )
    strengths = "".join(f"<li>{esc(x)}</li>" for x in s.get("strengths", []))
    cautions = "".join(f"<li>{esc(x)}</li>" for x in s.get("cautions", []))

    others = [o for o in services if o["slug"] != s["slug"]]
    others_links = "、".join(
        f'<a href="{SITE_URL}service/{o["slug"]}/">{esc(o["name"])}</a>'
        for o in others
    )

    # このサービスで見放題の作品（当サイトに作品ページがあるものだけ）
    available = [w for w in works if s["slug"] in w.get("services", [])]
    works_section = ""
    if available:
        items = "".join(
            f'<li><a href="{SITE_URL}work/{w["slug"]}/">{esc(w["title"])}はどこで見れる？</a></li>'
            for w in available
        )
        works_section = f"""
  <section class="card">
    <h2>このサービスで見放題の作品</h2>
    <ul class="work-list">{items}</ul>
    <p class="table-note">当サイトで配信情報を掲載している作品のみを表示しています（全作品ではありません）。</p>
  </section>"""

    body = f"""
  {breadcrumb([("トップ", SITE_URL), (s['name'], None)])}
  <article class="card">
    <p class="category">サービス個別ページ</p>
    <h2>{esc(s['name'])}</h2>
    <p>{esc(s['summary'])}</p>
    <h3>基本情報</h3>
    <div class="table-wrap"><table class="spec"><tbody>{spec_rows}</tbody></table></div>
    <h3>料金プラン</h3>
    <div class="table-wrap"><table class="spec"><tbody>{plans_rows}</tbody></table></div>
    <p class="note">{esc(s['price_notes'])}</p>
    <h3>強み</h3>
    <ul>{strengths}</ul>
    <h3>注意点</h3>
    <ul>{cautions}</ul>
    {affiliate_button(s)}
  </article>{works_section}
  <section class="card">
    <h2>ほかのサービスと比較する</h2>
    <p>{others_links}</p>
    {note_link(NOTE_ARTICLES["conclusion"], "主要8サービスの比較の結論は、noteの記事でもまとめています。")}
    <p><a href="{SITE_URL}">トップの比較表に戻る</a></p>
  </section>
"""

    product = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": s["name"],
        "description": s["summary"],
        "url": f"{SITE_URL}service/{s['slug']}/",
        "offers": {
            "@type": "Offer",
            "priceCurrency": "JPY",
            "price": s["price_from"],
        },
    }
    structured = [
        product,
        breadcrumb_ld([("トップ", SITE_URL), (s["name"], f"{SITE_URL}service/{s['slug']}/")]),
    ]
    return render_page(
        f"{s['name']}の料金・作品数・無料期間｜{SITE_NAME}",
        f"{s['name']}の月額料金（{s['price_monthly']}）、無料期間（{s['free_trial']}）、アニメ作品数（{s['anime_count']}）を公式発表ベースでまとめました。強みと注意点も確認できます。",
        f"service/{s['slug']}/",
        body,
        structured=structured,
    )


def build_privacy_page():
    body = f"""
  {breadcrumb([("トップ", SITE_URL), ("プライバシーポリシー・広告について", None)])}
  <article class="card">
    <h2>プライバシーポリシー・広告について</h2>
    <h3>アフィリエイト広告について</h3>
    <p>当サイト「{SITE_NAME}」は、アフィリエイトプログラムを利用した広告を掲載しています。当サイト内のリンクを経由してサービスへの申込や商品の購入が行われた場合、当サイト運営者に報酬が支払われることがあります。</p>
    <p>当サイトでは、料金・作品数などの事実データに基づいて情報を掲載しており、報酬の有無によって比較内容や掲載順を変更することはありません。</p>
    <h3>掲載情報について</h3>
    <p>当サイトの料金・作品数などの情報は、{DATA_AS_OF}に各サービスの公式サイト・公式発表で確認したものです。料金改定等により実際と異なる場合があります。申込の際は、必ず各サービスの公式サイトで最新情報をご確認ください。</p>
    <h3>アクセス解析について</h3>
    <p>当サイトでは、サイトの利用状況を把握するためにアクセス解析ツールを使用する場合があります。これらのツールはCookieを使用してデータを収集しますが、個人を特定する情報は含まれません。ブラウザの設定によりCookieを無効にすることも可能です。</p>
    <h3>個人情報の取り扱い</h3>
    <p>当サイトでは、氏名・住所・メールアドレスなどの個人情報を収集する機能は設けていません。各サービスへの申込時に提供する個人情報の取り扱いについては、申込先の各事業者のプライバシーポリシーをご確認ください。</p>
    <h3>免責事項</h3>
    <p>当サイトの情報の正確性については万全を期していますが、その内容を保証するものではありません。当サイトの利用により生じた損害について、運営者は一切の責任を負いかねます。</p>
  </article>
"""
    return render_page(
        f"プライバシーポリシー・広告について｜{SITE_NAME}",
        "当サイトのアフィリエイト広告の利用、掲載情報の出典、個人情報の取り扱いについて説明します。",
        "privacy/",
        body,
        structured=breadcrumb_ld(
            [("トップ", SITE_URL), ("プライバシーポリシー・広告について", f"{SITE_URL}privacy/")]
        ),
    )


def _status_of(w, slug):
    """works.json の services_status から1サービスの配信状況文字列を返す。"""
    return str(w.get("services_status", {}).get(slug, ""))


def _is_svod(status):
    return status.startswith("見放題あり")


def _has_rental(status):
    return "レンタル" in status


def _has_free_catchup(status):
    return "無料見逃し" in status


def _is_unavailable(status):
    return "配信なし" in status


def _svc_sentence(w, by_slug, slug):
    """1サービスの配信状況を、FAQ回答用の1文にする。"""
    s = by_slug[slug]
    status = _status_of(w, slug)
    if _is_svod(status):
        return f"{s['name']}では見放題で配信しています。"
    if "レンタルのみ" in status:
        return f"{s['name']}では見放題ではなく、レンタル（都度課金）での取り扱いです。"
    if _has_free_catchup(status):
        return f"{s['name']}では見放題の取り扱いは確認できていません。無料プランでの見逃し配信があります。"
    if _is_unavailable(status):
        return f"{s['name']}では配信していません（{WORKS_DATA_AS_OF}）。"
    return f"{s['name']}での見放題配信は確認できていません（{WORKS_DATA_MONTH}）"


def build_work_page(w, by_slug, works, services):
    """works.json の1作品分のページ。w: slug, title, services(見放題slug配列),
    services_status(8社分の配信状況), note。表は8社すべてを表示する。"""
    rows = []
    buttons = []
    for s in services:
        slug = s["slug"]
        status = _status_of(w, slug)
        if not status:
            status = "未確認"
        rows.append(
            "<tr>"
            f'<th><a href="{SITE_URL}service/{slug}/">{esc(cmp_name(s))}</a></th>'
            f'<td class="price">{esc(s["price_monthly"])}</td>'
            f'<td class="num">{esc(cmp_short(s, 0, "free_trial"))}</td>'
            f"<td>{esc(status)}</td>"
            "</tr>"
        )
        btn = affiliate_button(s)
        if btn:
            buttons.append(btn)
    note = w.get("note", "")
    note_html = f'<p class="note">{esc(note)}</p>' if note else ""

    # FAQ: 掲載データ（8社の配信状況・各社の無料期間）から機械的に組み立てる。
    # 未検証のサービスについては「確認できていません」と明記し、断定しない。
    streamers = [by_slug[slug] for slug in w.get("services", []) if slug in by_slug]
    names = "、".join(s["name"] for s in streamers)
    trial_svcs = [
        s
        for s in streamers
        if not str(s["free_trial"]).startswith(("なし", "未確認"))
    ]
    no_trial_svcs = [
        s for s in streamers if str(s["free_trial"]).startswith("なし")
    ]
    unknown_trial_svcs = [
        s for s in streamers if str(s["free_trial"]).startswith("未確認")
    ]
    if trial_svcs:
        t_names = "、".join(s["name"] for s in trial_svcs)
        t_trials = "、".join(
            f'{s["name"]}（無料期間：{s["free_trial"]}）' for s in trial_svcs
        )
        q1_a = (
            f"見放題で配信しているサービスのうち、{t_names}には無料トライアルがあります（{t_trials}）。"
            "トライアル期間中は月額料金なしで見放題で視聴できます。"
        )
    else:
        q1_a = f"見放題で配信している{names}には、現在無料トライアルがありません。"
    if no_trial_svcs:
        q1_a += (
            f"{'、'.join(s['name'] for s in no_trial_svcs)}には現在無料トライアルがありません。"
        )
    if unknown_trial_svcs:
        q1_a += (
            f"{'、'.join(s['name'] for s in unknown_trial_svcs)}"
            "の無料トライアルの有無は公式に明記されていません。"
        )
    free_catchup_names = [
        s["name"] for s in services if _has_free_catchup(_status_of(w, s["slug"]))
    ]
    if free_catchup_names:
        q1_a += (
            f"また、{'、'.join(free_catchup_names)}では最新話を放送から1週間無料で視聴できます（無料プラン）。"
        )
    q2_a = _svc_sentence(w, by_slug, "netflix") + _svc_sentence(w, by_slug, "amazon-prime-video")
    q3_a = "".join(
        _svc_sentence(w, by_slug, slug) for slug in ("hulu", "disney-plus", "abema-premium")
    )
    rental_names = [
        s["name"] for s in services if _has_rental(_status_of(w, s["slug"]))
    ]
    if rental_names:
        q4_a = (
            f"{'、'.join(rental_names)}では、この作品のレンタル（都度課金）も取り扱っています"
            "（見放題と併設の場合があります）。"
            "DMM TVやU-NEXTはレンタル作品も取り扱っているため、各サービスの作品ページでこの作品のレンタル可否をご確認ください。"
            "このページの表は見放題・レンタル・無料見逃しの配信状況です。"
        )
    else:
        q4_a = (
            "レンタル・購入（都度課金）の取り扱いはサービスごとに異なります。"
            "DMM TVやU-NEXTはレンタル作品も取り扱っているため、各サービスの作品ページでこの作品のレンタル可否をご確認ください。"
            "このページの表は見放題・レンタル・無料見逃しの配信状況です。"
        )
    faq_items = [
        (
            f"「{w['title']}」を無料で見る方法はありますか？",
            q1_a,
        ),
        (
            f"「{w['title']}」はNetflixやAmazonプライム・ビデオで見れますか？",
            q2_a,
        ),
        (
            f"「{w['title']}」はHulu・Disney+・ABEMAプレミアムで見れますか？",
            q3_a,
        ),
        (
            f"「{w['title']}」をレンタル・購入して見ることはできますか？",
            q4_a,
        ),
    ]
    faq_html = "".join(
        f"<h3>Q. {esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq_items
    )

    # 関連作品: 同じシーズンの作品を優先し、最大4件
    related = [o for o in works if o["slug"] != w["slug"]]
    related.sort(key=lambda o: 0 if o.get("season") == w.get("season") else 1)
    related = related[:4]
    related_html = ""
    if related:
        items = "".join(
            f'<li><a href="{SITE_URL}work/{o["slug"]}/">「{esc(o["title"])}」はどこで見れる？</a></li>'
            for o in related
        )
        related_html = f"""
  <section class="card">
    <h2>ほかの作品の配信情報</h2>
    <ul class="work-list">{items}</ul>
  </section>"""

    body = f"""
  {breadcrumb([("トップ", SITE_URL), (f"「{w['title']}」はどこで見れる？", None)])}
  <article class="card">
    <p class="category">作品の配信情報</p>
    <h2>配信状況</h2>
    <p>「{esc(w['title'])}」の配信状況は以下のとおりです（{WORKS_DATA_AS_OF}）。見放題・レンタル・無料見逃しの区別もあわせて確認できます。「未確認」は見放題配信を確認できていないサービスです。</p>
    <div class="table-wrap"><table class="compare">
      <thead><tr><th>サービス</th><th>月額料金（税込）</th><th>無料期間</th><th>配信状況</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table></div>
    {note_html}
    {''.join(buttons)}
  </article>
  <section class="sec">
    {sec_head("よくある質問", "teal")}
    <div class="card">{faq_html}</div>
  </section>{related_html}
"""
    structured = [
        breadcrumb_ld(
            [("トップ", SITE_URL), (f"「{w['title']}」はどこで見れる？", f"{SITE_URL}work/{w['slug']}/")]
        ),
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faq_items
            ],
        },
    ]
    return render_page(
        f"「{w['title']}」はどこで見れる？配信サービスまとめ｜{SITE_NAME}",
        f"アニメ「{w['title']}」を見放題で配信しているサービスをまとめました。各サービスの月額料金と無料期間もあわせて確認できます。",
        f"work/{w['slug']}/",
        body,
        structured=structured,
        h1_text=f"「{w['title']}」はどこで見れる？",
    )


# ===== 2027年冬アニメ ハブページ =====
# 配信情報は各作品の公式サイト・公式発表で確認したものだけを掲載する。
# 確認日: 2026年12月20日。出典は各エントリの sources に記録（ページには表示しない）。
# 並び順は放送開始日順（読者が放送スケジュール順に追えるようにするため）。
HUB_DATA_AS_OF = "2026年12月20日時点"

WINTER_2027_WORKS = [
    {
        "title": "雑用付与術師が自分の最強に気付くまで",
        "slug": "zatsuyofuyo",
        "fastest": "Netflix（第1話・第2話を同時配信し、第2話以降は地上波先行配信）",
        "conclusion": "最速で追うならNetflix。第2話以降は地上波より先に配信される",
        "broadcast": "2027年1月4日（月）22:00〜 TOKYO MX・MBS・BS11ほか全国約20局",
        "streaming": "Netflixで第1話・第2話を同時配信（第2話以降は地上波先行配信）。U-NEXT・dアニメストア・Prime Video・ABEMAなどでも、第1話から地上波最速放送と同時配信",
        "services": ["netflix", "u-next", "d-anime-store", "amazon-prime-video", "abema-premium"],
        "sources": [
            "https://zatsuyofuyo-pr.com/ （公式サイト 2026.12.08「放送情報＆配信情報 詳細決定！」）",
            "公式第3弾PV概要欄（YouTube）の配信情報",
        ],
    },
    {
        "title": "魔入りました！入間くん if Episode of 魔フィア",
        "slug": "iruma-kun-if",
        "fastest": "U-NEXT（1月5日12:00から先行配信。アニメタイムズ・アニメ放題も同時刻から）",
        "conclusion": "最速はU-NEXTの1月5日先行配信。DMM TVでも1月7日から見れる",
        "broadcast": "2027年1月4日（月）23:00〜 NHK総合（全12話）",
        "streaming": "U-NEXT・アニメタイムズ・アニメ放題で1月5日12:00から先行配信。DMM TV・dアニメストア・Disney+・Hulu・ABEMAプレミアムなどは1月7日12:00から配信",
        "services": ["u-next", "dmm-tv", "d-anime-store", "disney-plus", "hulu", "abema-premium"],
        "sources": [
            "https://www.nhk-character.com/chara/irumafia/streaming/ （公式サイト STREAMING）",
            "https://www.nhk.jp/g/blog/0ydej9l72e/ （NHK公式：放送枠・初回放送日）",
        ],
    },
    {
        "title": "結界師の一輪華",
        "slug": "kekkaishi-no-ichirinka",
        "fastest": "Netflix（1月6日23:00から地上波同時・先行配信）",
        "conclusion": "確認できている配信は今のところNetflixだけ。地上波と同時に最速で見れる",
        "broadcast": "2027年1月6日（水）23:00〜 TOKYO MXほか（第1話は1時間スペシャル）",
        "streaming": "Netflixで1月6日23:00から地上波同時・先行配信。そのほかの配信サイトは順次配信予定で、サービス名は未発表（2026年12月10日時点）",
        "services": ["netflix"],
        "sources": [
            "TVアニメ「結界師の一輪華」公式サイト 放送・配信情報（公式発表）",
            "Netflix Japan公式発表（Netflixに作品ページあり）",
        ],
    },
    {
        "title": "ヒストリエ",
        "slug": "historie",
        "fastest": "Prime Video（1月8日25:53から最速配信）",
        "conclusion": "最速はPrime Video。他のサービスは1月13日から順次なので、早く見たいならPrime Video",
        "broadcast": "2027年1月8日（金）25:23〜 MBS・TBS系「アニメイズム」枠ほか（初回は2話連続放送）",
        "streaming": "Prime Videoで1月8日25:53から最速配信。そのほかの配信プラットフォームは1月13日25:53から順次配信開始で、サービス名は公式サイトで未公表（2026年12月10日時点）",
        "services": ["amazon-prime-video"],
        "sources": [
            "https://www.historie.info/ （公式サイト 放送・配信情報）",
        ],
    },
    {
        "title": "ひらやすみ",
        "slug": "hirayasumi",
        "fastest": "Netflix・U-NEXT（放送終了後の深夜1:15から配信）",
        "conclusion": "配信はNetflixとU-NEXTの2サービスだけ。どちらかに入っていれば見れる",
        "broadcast": "2027年1月9日（土）23:45〜 NHK総合",
        "streaming": "Netflix・U-NEXTで、放送終了後の深夜1:15から配信",
        "services": ["netflix", "u-next"],
        "sources": [
            "https://www.nhk.jp/g/blog/jejwsqf6wrfy/ （NHK公式：放送予定）",
            "https://hirayasumi-anime.jp/ （公式サイト：Netflix・U-NEXTで2027年1月配信予定）",
        ],
    },
    {
        "title": "あかね噺 第2期",
        "slug": "akane-banashi-2",
        "fastest": "ABEMA・Netflix（1月10日0:00から先行配信）",
        "conclusion": "ABEMAならクール中ずっと無料で見れる。お金をかけずに追うならABEMA",
        "broadcast": "2027年1月9日（土）23:30〜 テレビ朝日系「IMAnimation」枠",
        "streaming": "ABEMA・Netflixで1月10日（日）0:00から先行配信（ABEMAはクール中、最新話まで全話無料）。そのほかの配信プラットフォームも順次配信予定だが、開始日時は未発表（2026年12月10日時点）",
        "services": ["abema-premium", "netflix"],
        "sources": [
            "https://akane-banashi.com/onair/ （公式サイト 放送・配信情報）",
            "株式会社AbemaTV プレスリリース（PR TIMES、2026年11月）：ABEMA最速無料配信",
        ],
    },
    {
        "title": "マッシュル-MASHLE- 三魔対争神覚者最終試験編",
        "slug": "mashle-sanma-taiso",
        "fastest": "未確認（ABEMA・dアニメストアほか各配信プラットフォームで順次配信開始と発表済み。開始日時の詳細は2026年12月10日時点で未公表）",
        "conclusion": "配信が確認できているのはABEMAとdアニメストア。開始日時の詳細は未確認",
        "broadcast": "2027年1月9日（土）24:00〜 TOKYO MX・BS11ほか",
        "streaming": "ABEMA・dアニメストアほか各配信プラットフォームで順次配信開始。そのほかのサービス名は公式発表で未公表（2026年12月10日時点）",
        "services": ["abema-premium", "d-anime-store"],
        "sources": [
            "アニプレックス公式ニュース（2026年11月11日発表の放送・配信情報）",
            "TVアニメ「マッシュル-MASHLE-」公式サイト https://mashle.pw/",
        ],
    },
    {
        "title": "シャングリラ・フロンティア 3rd Season",
        "slug": "shangri-la-frontier-3rd",
        "fastest": "ABEMA・Prime Video・DMM TV・dアニメストア・Netflix・U-NEXTなど（1月10日17:30から順次配信開始）",
        "conclusion": "配信先は22サービスと幅広い。DMM TVでも放送当日の17:30から見れる",
        "broadcast": "2027年1月10日（日）17:00〜 MBS/TBS系全国28局ネット「日5」枠（連続2クール）",
        "streaming": "1月10日（日）17:30から、ABEMA・Amazon Prime Video・DMM TV・dアニメストア・FOD・Hulu・Lemino・Netflix・TELASA・TVer・U-NEXT・ディズニープラスなど22サービスで順次配信開始（公式サイトの配信先一覧より）",
        "services": ["abema-premium", "amazon-prime-video", "dmm-tv", "d-anime-store", "hulu", "netflix", "u-next", "disney-plus"],
        "sources": [
            "https://anime.shangrilafrontier.com/ （公式サイト：放送・配信情報。1/10 17:00放送開始、17:30順次配信開始、配信22サービス一覧）",
            "SPICE 2026-12-08（公式発表：メインPV公開、OP/ED、配信情報）",
        ],
    },
    {
        "title": "SAKAMOTO DAYS 第2期",
        "slug": "sakamoto-days-2",
        "fastest": "Netflix（第1話をTV放送と同時に先行配信）",
        "conclusion": "お金をかけずに追うならABEMA（クール中は最新話まで全話無料）。第1話の最速はNetflixで、ほかの冬アニメとまとめて見るならDMM TVでも順次見れる",
        "broadcast": "2027年1月18日（月）24:00〜 テレ東系",
        "streaming": "ABEMAアニメチャンネルで1月18日24:30から毎週月曜に無料放送（クール中は最新話まで全話無料。第1期も2026年12月21日24:30から2027年1月18日24:30まで全話無料）。Netflixでは第1話を先行配信（第1話のみTV放送と同時配信）。DMM TV・dアニメストア・U-NEXT・Prime Video・Hulu・Disney+などでも、TV放送後に順次配信（公式サイトの配信先一覧より）",
        "services": ["netflix", "dmm-tv", "d-anime-store", "u-next", "amazon-prime-video", "hulu", "disney-plus", "abema-premium"],
        "sources": [
            "https://sakamotodays.jp/onair/ （公式サイト ON AIR）",
            "https://prtimes.jp/main/html/rd/p/000004434.000064643.html （ABEMA公式発表：無料放送・第1期全話無料）",
        ],
    },
]


def build_hub_page(by_slug):
    cards = []
    for w in WINTER_2027_WORKS:
        links = "、".join(
            f'<a href="{SITE_URL}service/{slug}/">{esc(by_slug[slug]["name"])}</a>'
            for slug in w["services"]
            if slug in by_slug
        )
        cards.append(
            '<article class="card">'
            f"<h3 style=\"margin-top:0;border:none;padding:0;font-size:19px;\">{esc(w['title'])}</h3>"
            f"<p style=\"margin:6px 0 0;\"><strong>放送開始：</strong>{esc(w['broadcast'])}</p>"
            f"<p style=\"margin:6px 0 0;\"><strong>配信：</strong>{esc(w['streaming'])}</p>"
            f'<p class="meta" style="font-size:13px;color:var(--sub);">サービス詳細：{links}</p>'
            f'<p style="margin:8px 0 0;"><a href="{SITE_URL}season/2027-winter/{w["slug"]}/">「{esc(w["title"])}」の配信ページを見る →</a></p>'
            "</article>"
        )

    dmm = by_slug["dmm-tv"]
    dmm_titles = [w for w in WINTER_2027_WORKS if "dmm-tv" in w["services"]]
    dmm_items = "".join(f"<li>{esc(w['title'])}</li>" for w in dmm_titles)
    dmm_section = f"""
  <section class="sec">
    {sec_head("DMM TVで見れる2027年冬アニメ", "teal")}
    <div class="card">
      <p>この9作品のうち、公式発表でDMM TVでの配信が確認できたのは次の作品です（{HUB_DATA_AS_OF}）。</p>
      <ul>{dmm_items}</ul>
      <p class="table-note">DMM TVの月額料金は{esc(dmm['price_monthly'])}、無料期間は{esc(dmm['free_trial'])}です（{DATA_AS_OF}）。</p>
      {affiliate_button(dmm)}
    </div>
  </section>"""

    body = f"""
  {breadcrumb([("トップ", SITE_URL), ("2027年冬アニメはどこで見れる？見放題配信まとめ", None)])}
  <div class="card lead">
    <p>2027年1月から始まる冬アニメのうち、注目作9作品について、<strong>各作品の公式サイト・公式発表で確認できた配信情報</strong>だけをまとめました（{HUB_DATA_AS_OF}）。</p>
    <p>配信先は放送開始日順に並べています。公式発表で名前が出ていないサービスは「未確認」として載せていません（配信が決まっていないという意味ではありません）。発表が進み次第、随時更新します。</p>
  </div>
  <section class="sec">
    {sec_head("2027年冬アニメ 作品別・配信まとめ", "", "放送開始日順")}
    {''.join(cards)}
    <p class="table-note">各サービスの月額料金・無料期間は<a href="{SITE_URL}">トップの比較表</a>と各サービスの詳細ページで確認できます。配信スケジュールは変更になる場合があります。最新情報は各作品・各サービスの公式サイトでご確認ください。</p>
  </section>{dmm_section}
  <section class="sec">
    <div class="card">
      <h2 style="margin-top:0;">サービス選びに迷ったら</h2>
      <p>冬アニメ以外の作品も含めてサービスを比べたい場合は、主要8サービスを料金・無料期間・作品数で並べた<a href="{SITE_URL}">トップの比較表</a>をご覧ください。</p>
    </div>
  </section>{checker_section()}
"""
    structured = [
        breadcrumb_ld(
            [("トップ", SITE_URL), ("2027年冬アニメはどこで見れる？見放題配信まとめ", f"{SITE_URL}season/2027-winter/")]
        ),
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": "2027年冬アニメ 配信まとめ",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": w["title"]}
                for i, w in enumerate(WINTER_2027_WORKS)
            ],
        },
    ]
    return render_page(
        f"2027年冬アニメはどこで見れる？見放題配信まとめ｜{SITE_NAME}",
        "2027年1月開始の冬アニメ9作品（SAKAMOTO DAYS 第2期、シャングリラ・フロンティア 3rd Season、入間くん ifほか）の配信サービスを、各作品の公式発表ベースでまとめました。放送開始日順に確認できます。",
        "season/2027-winter/",
        body,
        structured=structured,
        h1_text="2027年冬アニメはどこで見れる？見放題配信まとめ",
    )


def build_winter_work_page(w, by_slug):
    """2027年冬アニメ ハブ配下の作品別ページ（season/2027-winter/<slug>/）。

    掲載内容は WINTER_2027_WORKS の公式確認済みデータのみ。
    結論1行（conclusion）と最速配信（fastest）も同データから引いた事実ベース。
    """
    hub_url = f"{SITE_URL}season/2027-winter/"
    page_path = f"season/2027-winter/{w['slug']}/"

    spec_rows = (
        f"<tr><th>放送開始</th><td>{esc(w['broadcast'])}</td></tr>"
        f"<tr><th>配信</th><td>{esc(w['streaming'])}</td></tr>"
        f"<tr><th>最速配信</th><td>{esc(w['fastest'])}</td></tr>"
    )

    svc_rows = []
    buttons = []
    for slug in w["services"]:
        if slug not in by_slug:
            continue
        s = by_slug[slug]
        svc_rows.append(
            "<tr>"
            f'<th><a href="{SITE_URL}service/{slug}/">{esc(cmp_name(s))}</a></th>'
            f'<td class="price">{esc(s["price_monthly"])}</td>'
            f'<td class="num">{esc(cmp_short(s, 0, "free_trial"))}</td>'
            "</tr>"
        )
        btn = affiliate_button(s)
        if btn:
            buttons.append(btn)
    svc_table = (
        '<div class="table-wrap"><table class="compare">'
        "<thead><tr><th>サービス</th><th>月額料金（税込）</th><th>無料期間</th></tr></thead>"
        f"<tbody>{''.join(svc_rows)}</tbody></table></div>"
    )

    # FAQ: 確認済みデータ（配信文章・最速・各社の無料期間）からのみ組み立てる。
    trial_names = [
        by_slug[slug]["name"]
        for slug in w["services"]
        if slug in by_slug
        and not str(by_slug[slug]["free_trial"]).startswith(("なし", "未確認"))
    ]
    if trial_names:
        q_free = (
            f"見放題で配信しているサービスのうち、{'、'.join(trial_names)}には無料トライアルがあります。"
            "トライアル期間中は月額料金なしで視聴できます。"
            "無料トライアルがないサービスでも、この作品を配信している場合があります（詳しくは上の表をご覧ください）。"
        )
    else:
        q_free = (
            "見放題で配信しているサービスには、現在無料トライアルがありません"
            f"（{HUB_DATA_AS_OF}）。"
        )
    if w["slug"] == "akane-banashi-2":
        q_free += "なおABEMAでは、この作品をクール中ずっと無料で配信します（公式発表）。"
    if w["slug"] == "sakamoto-days-2":
        q_free += "なおABEMAアニメチャンネルでは、2027年1月18日24:30から毎週月曜に無料放送し、クール中は最新話まで全話無料で見れます。第1期も2026年12月21日24:30から2027年1月18日24:30まで全話無料です（公式発表）。"
    faq_items = [
        (f"「{w['title']}」はどこで見れますか？", w["streaming"]),
        (f"「{w['title']}」を最速で見れるのはどこですか？", w["fastest"]),
        (f"「{w['title']}」を無料で見る方法はありますか？", q_free),
    ]
    faq_html = "".join(
        f"<h3>Q. {esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq_items
    )

    others = [o for o in WINTER_2027_WORKS if o["slug"] != w["slug"]]
    others_items = "".join(
        f'<li><a href="{hub_url}{o["slug"]}/">「{esc(o["title"])}」はどこで見れる？</a></li>'
        for o in others
    )

    body = f"""
  {breadcrumb([("トップ", SITE_URL), ("2027年冬アニメ見放題配信まとめ", hub_url), (f"「{w['title']}」はどこで見れる？", None)])}
  <article class="card">
    <p class="category">2027年冬アニメ 作品の配信情報</p>
    <h2>結論</h2>
    <p><strong>{esc(w['conclusion'])}</strong></p>
    <h3>放送・配信情報（{HUB_DATA_AS_OF}）</h3>
    <div class="table-wrap"><table class="spec"><tbody>{spec_rows}</tbody></table></div>
    <h3>見放題で見れるサービス</h3>
    {svc_table}
    <p class="table-note">料金・無料期間は{DATA_AS_OF}の各社公式発表に基づきます。配信スケジュールは変更になる場合があります。最新情報は各作品・各サービスの公式サイトでご確認ください。</p>
    {''.join(buttons)}
    <p style="margin-top:22px;"><a href="{hub_url}">← 2027年冬アニメ見放題配信まとめ（ハブ）に戻る</a></p>
  </article>
  <section class="sec">
    {sec_head("よくある質問", "teal")}
    <div class="card">{faq_html}</div>
  </section>
  <section class="card">
    <h2>ほかの2027年冬アニメの配信情報</h2>
    <ul class="work-list">{others_items}</ul>
    <p><a href="{hub_url}">2027年冬アニメ見放題配信まとめ（ハブ）を見る →</a></p>
  </section>
"""
    structured = [
        breadcrumb_ld(
            [
                ("トップ", SITE_URL),
                ("2027年冬アニメ見放題配信まとめ", hub_url),
                (f"「{w['title']}」はどこで見れる？", SITE_URL + page_path),
            ]
        ),
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faq_items
            ],
        },
    ]
    return render_page(
        f"「{w['title']}」はどこで見れる？配信サービスまとめ｜{SITE_NAME}",
        f"2027年冬アニメ「{w['title']}」の配信情報を公式発表ベースでまとめました。放送開始日、見放題で見れるサービス、最速配信はどこかを確認できます。結論：{w['conclusion']}",
        page_path,
        body,
        structured=structured,
        h1_text=f"「{w['title']}」はどこで見れる？",
    )


def main():
    with SERVICES_FILE.open("r", encoding="utf-8") as f:
        services = json.load(f)
    works = []
    if WORKS_FILE.exists():
        with WORKS_FILE.open("r", encoding="utf-8") as f:
            works = json.load(f)
    by_slug = {s["slug"]: s for s in services}

    pages = []  # (相対パス, HTML) 相対パスは "" がトップ

    pages.append(("", build_top(services, works, by_slug)))
    for s in services:
        pages.append((f"service/{s['slug']}/", build_service_page(s, services, works)))
    pages.append(("privacy/", build_privacy_page()))
    pages.append(("season/2027-winter/", build_hub_page(by_slug)))
    for w in WINTER_2027_WORKS:
        pages.append(
            (f"season/2027-winter/{w['slug']}/", build_winter_work_page(w, by_slug))
        )
    for w in works:
        pages.append((f"work/{w['slug']}/", build_work_page(w, by_slug, works, services)))

    for path, page_html in pages:
        if path == "":
            out = OUTPUT_DIR / "index.html"
        else:
            out = OUTPUT_DIR / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page_html, encoding="utf-8")
        print(f"生成しました: {out}")

    # チェッカー単体HTMLを public/checker/index.html へ配置（再ビルドでも残る）
    checker_src = ROOT / "checker.html"
    if checker_src.exists():
        checker_out = OUTPUT_DIR / "checker" / "index.html"
        checker_out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(checker_src, checker_out)
        print(f"生成しました: {checker_out}")

    robots = OUTPUT_DIR / "robots.txt"
    robots.write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"生成しました: {robots}")

    today = date.today().isoformat()
    urls = "\n".join(
        f"  <url>\n    <loc>{SITE_URL}{path}</loc>\n    <lastmod>{today}</lastmod>\n  </url>"
        for path, _ in pages + [("checker/", "")]
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n"
    )
    sitemap_file = OUTPUT_DIR / "sitemap.xml"
    sitemap_file.write_text(sitemap, encoding="utf-8")
    print(f"生成しました: {sitemap_file}（URL数: {len(pages)}）")


if __name__ == "__main__":
    main()
