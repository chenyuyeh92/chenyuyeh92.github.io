"""每首歌一個網頁：從 sheet-music/index.html 抓出那首歌的卡片，產生 sheet-music/<slug>/index.html。

用法（在資料夾根目錄）：.venv/Scripts/python -I tools/make-song-pages.py
要加一首歌：在 SONGS 加一筆（cards＝index.html 裡卡片的 id，hints＝每個版本一句「適合誰」），再執行一次。
價格、試看圖、音檔以 index.html 的卡片為準，改卡片後重新執行就會同步。
版面樣式在 style.css 最後一段；播放器在 sheet-music/song-page.js。
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "sheet-music" / "index.html"
SITE = "https://chenyuyeh92.github.io"

SONGS = [
    {
        "slug": "umi-no-koe",
        "name": "海の声",
        "sub": "海之聲",  # 畫面上歌名下面的小字（常用的中文名）；沒有就不寫
        "en": "Umi no Koe",  # 英文或拼音歌名，給用英文搜尋的人和 Google 看
        "title": "海の声（海之聲）鋼琴譜 Umi no Koe Piano Sheet Music｜簡譜・五線譜・原調版｜Marco Yeh 改編",
        "credit": "作曲：島袋優（BEGIN）・演唱：浦島太郎（桐谷健太）・鋼琴改編：Marco Yeh",
        "description": "海の声（海之聲）鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、E 大調原調版。可先看前 4 行、聽完整音檔，信用卡付款後立刻下載 PDF。",
        "cards": ["umi-easy-jianpu", "umi-easy-staff", "umi-original"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "跟原曲同一個調"],
    },
    {
        "slug": "san-bai-hong-chen-liang",
        "name": "三拜紅塵涼",
        "en": "San Bai Hong Chen Liang",
        "title": "三拜紅塵涼 鋼琴譜 San Bai Hong Chen Liang Piano Sheet Music｜尹昔眠｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "作曲：廉山、是珊珊阿・演唱：尹昔眠・鋼琴改編：Marco Yeh",
        "description": "三拜紅塵涼（三拜红尘凉）鋼琴譜，尹昔眠演唱。三種版本：數字簡譜、C 大調簡單版五線譜、F 大調中等版。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["sanbai-jianpu", "sanbai-easy", "sanbai-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、想要更豐富的聲音，F 大調"],
    },
    {
        "slug": "lian-ren",
        "name": "戀人",
        "en": "Lian Ren",
        "title": "戀人 鋼琴譜 Lian Ren Piano Sheet Music｜李榮浩 Li Ronghao｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "作曲：李榮浩・鋼琴改編：Marco Yeh",
        "description": "李榮浩〈戀人〉（恋人）鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、降 A 大調中等版。可先看前 4 行、聽完整音檔，信用卡付款後立刻下載 PDF。",
        "cards": ["lianren-jianpu", "lianren-easy", "lianren-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、想要更豐富的聲音，降 A 大調"],
    },
]

ANALYTICS = """  <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "1932b290469541149896f1b1cbefadbd"}'></script><!-- End Cloudflare Web Analytics -->"""
NUM = "一二三四五六"
EN_PARTS = {"簡單版": "Easy", "中等版": "Intermediate", "原調版": "Original key", "簡譜": "Numbered notation", "五線譜": "Staff notation"}


def version_en(version):
    """版本名稱的英文小字，例如「簡單版・簡譜」→ Easy · Numbered notation"""
    out = []
    for part in version.split("・"):
        key = re.fullmatch(r"(降 )?([A-G]) 大調", part)
        if key:
            out.append(f"{key.group(2)}{'-flat' if key.group(1) else ''} major")
        elif part in EN_PARTS:
            out.append(EN_PARTS[part])
        else:
            sys.exit(f"版本名稱「{part}」還沒有英文，請在 EN_PARTS 加一筆")
    return " · ".join(out)


def esc(s):
    return html.escape(s, quote=True)


def need(pattern, text, what, flags=0):
    m = re.search(pattern, text, flags)
    if not m:
        sys.exit(f"卡片格式跟預期不同，找不到「{what}」")
    return m


def parse_card(src, card_id):
    """把總覽頁的一張卡片拆成零件（頁面在 sheet-music/<slug>/，所以路徑都往上一層）"""
    card = need(r'<article class="score-card" id="' + re.escape(card_id) + r'".*?</article>', src, card_id, re.S).group(0)
    card = re.sub(r'(src|href)="(img|audio|free)/', r'\1="../\2/', card)
    h2 = need(r"<h2>(.*?)</h2>", card, "標題").group(1)
    version = re.search(r"（(.*?)）", h2)
    facts = re.findall(r"<li>(.*?)</li>", need(r'<ul class="score-facts">(.*?)</ul>', card, "程度頁數", re.S).group(1))
    fig = need(r'<figure class="score-preview">\s*(<img[^>]*>)\s*<figcaption>(.*?)</figcaption>', card, "試看圖", re.S)
    more = re.search(r'<details class="score-more">.*?</details>', card, re.S)
    note = need(r'<p class="score-audio-note">(.*?)</p>', card, "音檔說明").group(1)
    t = re.search(r"(?:(\d+) 分 )?(\d+) 秒", note)
    price = need(r'<p class="score-price">(.*?)</p>', card, "價格").group(1)
    # 下面三種情況目前的版面沒處理，先停下來，不要靜靜產出怪頁面
    if not version:
        sys.exit(f"{card_id}：標題沒有（版本）括號，歌曲頁的版本名稱會跟歌名重複，先改版面再加這首")
    if not t:
        sys.exit(f"{card_id}：音檔說明裡讀不到「幾分幾秒」，播放器會顯示 0:00")
    if not re.search(r"\d", price):
        sys.exit(f"{card_id}：價格不是數字（免費譜？），歌曲頁目前只做付費譜")
    return {
        "id": card_id,
        "version": version.group(1) if version else h2,
        "facts": facts,
        "level": facts[0].replace("・簡譜", ""),
        "img": fig.group(1),
        "img_src": need(r'src="([^"]+)"', fig.group(1), "試看圖網址").group(1),
        "caption": fig.group(2),
        "more": re.sub(r"\n\s*", "\n            ", more.group(0)) if more else "",
        "audio": need(r"<audio[^>]*></audio>", card, "音檔").group(0),
        "seconds": int(t.group(1) or 0) * 60 + int(t.group(2)) if t else 0,
        "price": price,
        "price_num": int(re.sub(r"\D", "", price) or 0),
        "buy": need(r'<a class="btn btn-primary" href="([^"]+)"', card, "購買連結").group(1),
    }


def song_cards(song, src):
    return [parse_card(src, c) for c in song["cards"]]


def howto(src):
    block = need(r'<div class="note score-howto">.*?</ul>\s*</div>', src, "購買說明", re.S).group(0)
    if 'href="../#contact"' not in block:
        sys.exit("購買說明裡的聯絡連結跟預期不同，歌曲頁的連結會壞掉")
    block = block.replace('href="../#contact"', 'href="../../#contact"')
    block = re.sub(r"\n\s*<li>免費樂譜直接按.*?</li>", "", block)
    return block


def version_html(song, c, hint):
    facts = "".join(f"<li>{f}</li>" for f in c["facts"])
    more = f"\n            {c['more']}" if c["more"] else ""
    return f"""        <article class="version" id="{c['id']}">
          <div class="version-head">
            <h2><small>{esc(song['name'])}</small>{c['version']}</h2>
            <p class="en" lang="en">{version_en(c['version'])}</p>
            <p class="version-hint">{esc(hint)}</p>
            <ul class="score-facts">{facts}</ul>
            <p class="player-label">試聽完整音檔</p>
            <div class="player" data-seconds="{c['seconds']}">
              {c['audio']}
            </div>
          </div>
          <div class="version-paper">
            <figure class="score-preview">
              {c['img']}
              <figcaption>{c['caption']}</figcaption>
            </figure>{more}
          </div>
          <div class="version-buy">
            <p class="score-price">{c['price']}</p>
            <a class="btn btn-primary" href="{c['buy']}">購買這份樂譜</a>
            <p class="version-buy-note">信用卡付款後，馬上可以下載 PDF</p>
          </div>
        </article>"""


def page(song, src):
    cards = song_cards(song, src)
    url = f"{SITE}/sheet-music/{song['slug']}/"
    hero = cards[-1]  # 最上面那張譜用音符最多的版本，比較好看
    picks = "\n".join(
        f"""          <li><a href="#{c['id']}">
            <b>{c['version']}</b>
            <span class="en" lang="en">{version_en(c['version'])}</span>
            <span class="hint">{esc(h)}</span>
            <span class="row"><span class="lv">{c['level']}</span><span class="price">{c['price']}</span></span>
          </a></li>"""
        for c, h in zip(cards, song["hints"])
    )
    versions = "\n\n".join(version_html(song, c, h) for c, h in zip(cards, song["hints"]))
    related = []
    for s in SONGS:
        if s is song:
            continue
        cs = song_cards(s, src)
        related.append(
            f"""          <li><a href="../{s['slug']}/">
            <img src="{cs[-1]['img_src']}" alt="" width="900" height="675" loading="lazy">
            <b>{esc(s['name'])}</b>
            <span>{NUM[len(cs) - 1]}種版本・NT${min(c['price_num'] for c in cs)} 起</span>
          </a></li>"""
        )
    related = "\n".join(related)
    sub = f"・{esc(song['sub'])}" if song.get("sub") else ""
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "鋼琴樂譜", "item": f"{SITE}/sheet-music/"},
            {"@type": "ListItem", "position": 2, "name": f"{song['name']} 鋼琴譜", "item": url},
        ],
    }
    return f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(song['title'])}</title>
<meta name="description" content="{esc(song['description'])} {esc(song['en'])} piano sheet music (PDF).">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@700;900&amp;display=swap">
<link rel="stylesheet" href="../../style.css">
<link rel="icon" href="../../img/learn-music-icon.png">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(song['name'])} 鋼琴譜 {esc(song['en'])} Piano Sheet Music｜Marco Yeh 改編">
<meta property="og:description" content="{esc(song['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/sheet-music/{hero['img_src'].removeprefix('../').split('?')[0]}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="song-page">
<!-- 這頁由 tools/make-song-pages.py 產生，不要直接改：改 sheet-music/index.html 的卡片或腳本裡的 SONGS，再執行一次 -->
<header class="top">
  <div class="wrap">
    <a class="brand" href="../../">葉宸佑 鋼琴課<small>Chen-Yu Yeh Piano</small></a>
    <nav class="nav" aria-label="網站">
      <a href="../../#about">關於我</a>
      <a href="../../#lessons">課程</a>
      <a href="../" aria-current="page">樂譜</a>
      <a href="../../#works">作品</a>
      <a href="../../#contact">預約</a>
    </nav>
  </div>
</header>

<main>
  <section class="song-hero">
    <div class="wrap">
      <div class="song-hero-text">
        <p class="crumbs"><a href="../">全部樂譜</a> › {esc(song['name'])}</p>
        <h1 class="song-title">{esc(song['name'])}<small>鋼琴譜{sub}</small></h1>
        <p class="song-en" lang="en">{esc(song['en'])} · Piano Sheet Music</p>
        <p class="song-credit">{esc(song['credit'])}</p>
      </div>
      <div class="song-paper">
        <img src="{hero['img_src']}" alt="{esc(song['name'])} 鋼琴譜第 1 頁" width="900" height="1273">
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap song-body">
      <div>
        <h2 class="song-h">{NUM[len(cards) - 1]}種版本，挑適合你的</h2>
        <ul class="version-pick">
{picks}
        </ul>
        <p class="pick-note">每一份都能先看前 4 行、聽完整音檔，喜歡再買。簡譜版和簡單版五線譜是同一份改編，只是寫法不同。</p>
      </div>

      <div class="versions">
{versions}
      </div>

      <div>
        <h2 class="song-h">其他鋼琴譜</h2>
        <ul class="related-grid">
{related}
        </ul>
        <p class="related-all"><a class="btn btn-ghost" href="../">看全部樂譜</a></p>
      </div>

      {howto(src)}
    </div>
  </section>
</main>

<footer>
  <p>© 2026 葉宸佑</p>
  <p><a href="../">回全部樂譜</a>　·　<a href="../../">回首頁</a>　·　本頁用 Cloudflare Web Analytics 統計瀏覽次數（不使用 cookie、不記錄個人資料）　·　標題字型由 Google Fonts 提供</p>
</footer>
<script src="../song-page.js"></script>
{ANALYTICS}
</body>
</html>
"""


def update_sitemap():
    """把每首歌的網址加進 sitemap.xml（已經有的不重複加），放在樂譜總覽頁下面"""
    path = ROOT / "sitemap.xml"
    xml = path.read_text(encoding="utf-8")
    today = date.today().isoformat()
    anchor = f"<url><loc>{SITE}/sheet-music/</loc>"
    lines = []
    for song in SONGS:
        loc = f"{SITE}/sheet-music/{song['slug']}/"
        if f"<loc>{loc}</loc>" not in xml:
            lines.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod></url>")
    if lines:
        i = xml.index(anchor)
        i = xml.index("\n", i) + 1
        xml = xml[:i] + "\n".join(lines) + "\n" + xml[i:]
        path.write_text(xml, encoding="utf-8", newline="\n")
        print("sitemap.xml 加了", len(lines), "個網址")


def main():
    src = CATALOG.read_text(encoding="utf-8")
    for song in SONGS:
        if len(song["cards"]) != len(song["hints"]):
            sys.exit(f"{song['name']}：cards 和 hints 的數量不一樣")
        out = ROOT / "sheet-music" / song["slug"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(song, src), encoding="utf-8", newline="\n")
        print("寫好", out.relative_to(ROOT))
    update_sitemap()


if __name__ == "__main__":
    main()
