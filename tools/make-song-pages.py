"""每首歌一個網頁＋樂譜總覽頁的目錄。

用法（在資料夾根目錄）：.venv/Scripts/python -I tools/make-song-pages.py

資料從哪來：
- tools/score-cards.html：每份樂譜一張卡片（名稱、程度、頁數、試看圖、音檔、價格、購買連結）
- 這個檔的 SONGS：每首歌的網址代號、歌名、英文、作者、包含哪幾張卡片、每個版本「適合誰」

會產生：
- sheet-music/<slug>/index.html（每首歌一頁，不要手改）
- sheet-music/index.html 裡「目錄開始～目錄結束」中間那一段
- sitemap.xml 裡每首歌的網址

要上架新樂譜：先在 tools/score-cards.html 加卡片，再到 SONGS 加一首歌（或把卡片 id 加進已經有的歌），執行一次。
漏了哪張卡片、版本名稱沒有英文，程式都會停下來用中文說明。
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
CARDS = ROOT / "tools" / "score-cards.html"
CATALOG = ROOT / "sheet-music" / "index.html"
SITE = "https://chenyuyeh92.github.io"

# 每首歌一筆。欄位：
#   slug    網址代號（英文小寫加連字號，定了就不要改，改了舊網址會失效）
#   name    畫面上的大字歌名
#   sub     歌名下面的小字（常用的中文名或出處）；沒有就不寫
#   en      英文或拼音歌名；歌名本身就是英文就不寫
#   by      標題裡放的歌手或出處（給 Google 看）；沒有就不寫
#   credit  作曲、演唱、改編那一行
#   cards   這首歌的卡片 id，照「簡單到難」排
#   hints   每張卡片一句「適合誰」
#   labels  版本名稱；不寫就用卡片標題括號裡的字。卡片標題沒有括號時一定要寫
#   same    True＝簡譜和簡單版五線譜是同一份改編，頁面上會多一句說明
#   title、description  不寫就自動產生
SONGS = [
    {
        "slug": "umi-no-koe",
        "name": "海の声",
        "sub": "海之聲",
        "en": "Umi no Koe",
        "title": "海の声（海之聲）鋼琴譜 Umi no Koe Piano Sheet Music｜簡譜・五線譜・原調版｜Marco Yeh 改編",
        "credit": "作曲：島袋優（BEGIN）・演唱：浦島太郎（桐谷健太）・鋼琴改編：Marco Yeh",
        "description": "海の声（海之聲）鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、E 大調原調版。可先看前 4 行、聽完整音檔，信用卡付款後立刻下載 PDF。",
        "cards": ["umi-easy-jianpu", "umi-easy-staff", "umi-original"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "跟原曲同一個調"],
        "same": True,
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
        "same": True,
    },
    {
        "slug": "a-dream-is-a-wish-your-heart-makes",
        "name": "A Dream Is a Wish Your Heart Makes",
        "sub": "仙履奇緣",
        "by": "仙履奇緣 Cinderella",
        "title": "A Dream Is a Wish Your Heart Makes 鋼琴譜 Piano Sheet Music｜仙履奇緣 Cinderella｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "出自：仙履奇緣 Cinderella・作曲：Mack David、Al Hoffman、Jerry Livingston・鋼琴改編：Marco Yeh",
        "description": "仙履奇緣（灰姑娘）A Dream Is a Wish Your Heart Makes 鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、降 E 大調中等版（爵士和聲）。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["dream-jianpu", "dream-easy", "dream-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、喜歡爵士和聲，降 E 大調"],
        "same": True,
    },
    {
        "slug": "you-are-not-alone",
        "name": "You Are Not Alone",
        "sub": "Michael Jackson",
        "by": "Michael Jackson",
        "title": "You Are Not Alone 鋼琴譜 Piano Sheet Music｜Michael Jackson｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "演唱：Michael Jackson・作曲：R. Kelly・鋼琴改編：Marco Yeh",
        "description": "Michael Jackson〈You Are Not Alone〉鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、B 大調中等版（更豐富的和聲）。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["alone-jianpu", "alone-easy", "alone-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、想要更豐富的聲音，B 大調"],
        "same": True,
    },
    {
        "slug": "billie-jean",
        "name": "Billie Jean",
        "sub": "Michael Jackson",
        "by": "Michael Jackson",
        "title": "Billie Jean 鋼琴譜 Piano Sheet Music｜Michael Jackson｜簡譜・五線譜・Funk 版｜Marco Yeh 改編",
        "credit": "演唱・作曲：Michael Jackson・鋼琴改編：Marco Yeh",
        "description": "Michael Jackson〈Billie Jean〉鋼琴譜，三種版本：數字簡譜、A 小調簡單版五線譜、升 F 小調中等華麗版（Funk Ver.）。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["billie-jianpu", "billie-easy", "billie-funk"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，A 小調", "彈過一陣子、想彈出 Funk 律動，升 F 小調"],
        "same": True,
    },
    {
        "slug": "get-lucky",
        "name": "Get Lucky",
        "sub": "Daft Punk",
        "by": "Daft Punk",
        "title": "Get Lucky 鋼琴譜 Piano Sheet Music｜Daft Punk｜Funk 版五線譜｜Marco Yeh 改編",
        "credit": "演唱：Daft Punk feat. Pharrell Williams・作曲：Thomas Bangalter、Guy-Manuel de Homem-Christo、Nile Rodgers、Pharrell Williams・鋼琴改編：Marco Yeh",
        "description": "Daft Punk〈Get Lucky〉鋼琴譜，中等華麗版（Funk Ver.）五線譜。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["get-lucky-funk"],
        "hints": ["彈過一陣子、想彈出 Funk 律動，升 F 小調"],
    },
    {
        "slug": "sekai-no-yakusoku",
        "name": "世界の約束",
        "sub": "世界的約定",
        "en": "Sekai no Yakusoku",
        "by": "霍爾的移動城堡",
        "title": "世界の約束（世界的約定）鋼琴譜 Sekai no Yakusoku Piano Sheet Music｜霍爾的移動城堡｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "出自：電影《霍爾的移動城堡》主題曲・作曲：木村弓・鋼琴改編：Marco Yeh",
        "description": "《霍爾的移動城堡》主題曲〈世界の約束〉（世界的約定）鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、降 D 大調中等版。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["yakusoku-jianpu", "yakusoku-easy", "yakusoku-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、想要更豐富的和聲，降 D 大調"],
        "same": True,
    },
    {
        "slug": "stayin-alive",
        "name": "Stayin' Alive",
        "sub": "Bee Gees",
        "by": "Bee Gees",
        "title": "Stayin' Alive 鋼琴譜 Piano Sheet Music｜Bee Gees｜簡譜・簡單版・Funk 版・Ragtime 版｜Marco Yeh 改編",
        "credit": "演唱：Bee Gees・作曲：Barry Gibb、Robin Gibb、Maurice Gibb・鋼琴改編：Marco Yeh",
        "description": "Bee Gees〈Stayin' Alive〉鋼琴譜，簡單版（數字簡譜、五線譜）、Funk 版和 Ragtime 版。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["stayin-jianpu", "stayin-easy", "stayin-funk", "stayin-ragtime"],
        "hints": ["剛開始學、看數字就能彈，C 調（A 小調）", "想看五線譜、從簡單的彈起，A 小調", "想彈出 Funk 律動，速度 104，F 小調", "想彈 Ragtime（散拍）風格，速度 80，F 小調"],
    },
    {
        "slug": "lee-sora-you",
        "name": "널 (You)",
        "sub": "Lee Sora",
        "en": "Neol",
        "by": "Lee Sora",
        "title": "널 (You) 鋼琴譜 Lee Sora Neol Piano Sheet Music｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "演唱：Lee Sora（이소라）・作曲：안재환・鋼琴改編：Marco Yeh",
        "description": "Lee Sora〈널 (You)〉鋼琴譜，三種版本：數字簡譜、C 大調簡單版五線譜、B 大調中等版。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["sora-you-jianpu", "sora-you-easy", "sora-you-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，C 大調", "彈過一陣子、想要更豐富的和聲，B 大調"],
        "same": True,
    },
    {
        "slug": "smooth-criminal",
        "name": "Smooth Criminal",
        "sub": "Michael Jackson",
        "by": "Michael Jackson",
        "title": "Smooth Criminal 鋼琴譜 Piano Sheet Music｜Michael Jackson｜簡譜・五線譜・Funk 版｜Marco Yeh 改編",
        "credit": "演唱・作曲：Michael Jackson・鋼琴改編：Marco Yeh",
        "description": "Michael Jackson〈Smooth Criminal〉鋼琴譜，三種版本：數字簡譜、A 小調簡單版五線譜、Funk Ver.。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["smooth-jianpu", "smooth-easy", "smooth-funk"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，A 小調", "彈過一陣子、想彈出 Funk 律動"],
        "same": True,
    },
    {
        "slug": "velours",
        "name": "Velours",
        "sub": "Anomalie",
        "by": "Anomalie",
        "title": "Velours 鋼琴譜 Piano Sheet Music｜Anomalie｜鋼琴獨奏版五線譜｜Marco Yeh 改編",
        "credit": "原曲：Anomalie・鋼琴改編：Marco Yeh",
        "description": "Anomalie〈Velours〉鋼琴譜，鋼琴獨奏版五線譜（升 G 小調）。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["velours"],
        "hints": ["彈琴多年、喜歡爵士和聲與律動，升 G 小調"],
    },
    {
        "slug": "beastars",
        "name": "BEASTARS",
        "sub": "pf solo",
        "by": "Satoru Kosaki、Ryuichi Takada",
        "title": "BEASTARS 鋼琴譜 Piano Sheet Music｜簡譜・五線譜｜Marco Yeh 改編",
        "credit": "作曲：Satoru Kosaki、Ryuichi Takada・鋼琴改編：Marco Yeh",
        "description": "BEASTARS -pf solo- 鋼琴譜，三種版本：數字簡譜、A 小調簡單版五線譜、D 小調中等版。可先看前 4 行、聽完整音檔，付款後立刻下載 PDF。",
        "cards": ["beastars-jianpu", "beastars-easy", "beastars-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人，A 小調", "彈過一陣子、想要更豐富的和聲，D 小調"],
        "same": True,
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
        "same": True,
    },
    {
        "slug": "senbonzakura",
        "name": "千本桜",
        "sub": "千本櫻",
        "en": "Senbonzakura",
        "by": "黒うさP・初音ミク",
        "credit": "作曲：黒うさP・鋼琴改編：Marco Yeh",
        "cards": ["senbonzakura-jianpu", "senbonzakura-easy", "senbonzakura-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人", "彈過一陣子、想要更豐富的聲音"],
        "same": True,
    },
    {
        "slug": "snowman",
        "name": "Snowman",
        "by": "Sia",
        "credit": "演唱：Sia・鋼琴改編：Marco Yeh",
        "cards": ["snowman-jianpu", "snowman-staff"],
        "hints": ["不會看五線譜也能彈，C 調沒有黑鍵", "五線譜，降 D 大調，5 個降記號"],
    },
    {
        "slug": "liang-zhu-butterfly-lovers",
        "name": "梁祝",
        "sub": "梁山伯與祝英台",
        "en": "The Butterfly Lovers",
        "credit": "作曲：何占豪、陳鋼・鋼琴改編：Marco Yeh",
        "cards": ["butterfly-easy-jianpu", "butterfly-easy-staff", "butterfly-solo", "butterfly-duet", "butterfly-duet-medium"],
        "hints": [
            "不會看五線譜也能彈",
            "剛學琴的人",
            "一個人彈，彈過一陣子的人",
            "兩個人一起彈，剛開始合奏的人",
            "兩個人一起彈，想要更豐富的聲音",
        ],
        "same": True,
    },
    {
        "slug": "cant-help-falling-in-love",
        "name": "Can't Help Falling in Love",
        "sub": "貓王 Elvis Presley",
        "by": "貓王 Elvis Presley",
        "credit": "演唱：貓王 Elvis Presley・鋼琴改編：Marco Yeh",
        "cards": ["cant-help-simple", "cant-help-medium"],
        "hints": ["不會看五線譜也能彈", "五線譜，彈過一陣子、想要華麗一點的聲音"],
    },
    {
        "slug": "when-you-wish-upon-a-star",
        "name": "When You Wish Upon a Star",
        "sub": "木偶奇遇記",
        "by": "木偶奇遇記 Pinocchio",
        "credit": "出自：木偶奇遇記 Pinocchio・作曲：Leigh Harline・鋼琴改編：Marco Yeh",
        "cards": ["wish-easy-jianpu", "wish-easy-staff", "wish-upon-a-star"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人", "喜歡爵士和聲的人"],
        "same": True,
    },
    {
        "slug": "white-christmas",
        "name": "White Christmas",
        "sub": "聖誕經典・慢板爵士",
        "by": "Irving Berlin",
        "credit": "作曲：Irving Berlin・鋼琴改編：Marco Yeh",
        "cards": ["white-christmas"],
        "labels": ["鋼琴獨奏"],
        "hints": ["慢板爵士抒情，適合聖誕節彈"],
    },
    {
        "slug": "tong-nian",
        "name": "童年",
        "en": "Tong Nian (Childhood)",
        "by": "羅大佑",
        "credit": "作曲：羅大佑・鋼琴改編：Marco Yeh",
        "cards": ["tong-nian"],
        "hints": ["不會看五線譜也能彈"],
    },
    {
        "slug": "we-are-number-one",
        "name": "We Are Number One",
        "sub": "LazyTown",
        "by": "LazyTown",
        "credit": "出自：LazyTown・作曲：Máni Svavarsson・鋼琴改編：Marco Yeh",
        "cards": ["we-are-number-one"],
        "labels": ["鋼琴獨奏"],
        "hints": ["短短一頁，很快就能彈起來"],
    },
    {
        "slug": "jinsei-wa-yume-darake",
        "name": "人生は夢だらけ",
        "en": "Jinsei wa Yume Darake",
        "by": "椎名林檎 Sheena Ringo",
        "credit": "作曲：椎名林檎・鋼琴改編：Marco Yeh",
        "cards": ["jinsei-yume-darake"],
        "labels": ["鋼琴獨奏"],
        "hints": ["彈過一陣子的人"],
    },
    {
        "slug": "my-dearest",
        "name": "My Dearest",
        "sub": "罪惡王冠 OP1",
        "by": "罪惡王冠 Guilty Crown",
        "credit": "出自：罪惡王冠 Guilty Crown 片頭曲・鋼琴改編：Marco Yeh",
        "cards": ["my-dearest"],
        "labels": ["鋼琴獨奏"],
        "hints": ["彈過一陣子的人"],
    },
    {
        "slug": "genshin-fontaine-theme",
        "name": "Fontaine Theme",
        "sub": "原神・楓丹主題曲",
        "by": "原神 Genshin Impact 楓丹",
        "credit": "出自：原神 Genshin Impact・鋼琴改編：Marco Yeh",
        "cards": ["fontaine-easy", "fontaine-medium", "fontaine-duet"],
        "hints": ["簡單簡短，剛學琴的人", "完整版，彈過一陣子的人", "兩個人一起彈"],
    },
    {
        "slug": "genshin-dance-of-sabzeruz",
        "name": "Dance of Sabzeruz",
        "sub": "原神",
        "by": "原神 Genshin Impact",
        "credit": "出自：原神 Genshin Impact・鋼琴改編：Marco Yeh",
        "cards": ["sabzeruz"],
        "labels": ["鋼琴獨奏"],
        "hints": ["彈過一陣子的人"],
    },
    {
        "slug": "love-like-you",
        "name": "Love Like You",
        "sub": "Steven Universe",
        "by": "Steven Universe",
        "credit": "出自：Steven Universe・鋼琴改編：Marco Yeh",
        "cards": ["love-like-you"],
        "labels": ["鋼琴獨奏"],
        "hints": ["彈過一陣子的人，C 大調"],
    },
    {
        "slug": "passacaglia",
        "name": "Passacaglia",
        "sub": "帕薩卡利亞・免費",
        "credit": "作曲：G. F. Handel – J. Halvorsen・鋼琴改編：Marco Yeh",
        "cards": ["passacaglia-jianpu", "passacaglia-easy", "passacaglia-medium"],
        "hints": ["不會看五線譜也能彈", "剛學琴的人", "彈過一陣子、想要更流動的聲音"],
        "same": True,
    },
    {
        "slug": "jingle-bells",
        "name": "Jingle Bells",
        "sub": "聖誕歌・免費",
        "credit": "作曲：James Pierpont・鋼琴改編：Marco Yeh",
        "cards": ["jingle-bells-easy"],
        "hints": ["初學者，右手旋律、左手一個音"],
    },
    {
        "slug": "we-wish-you-a-merry-christmas",
        "name": "We Wish You a Merry Christmas",
        "sub": "聖誕歌・免費",
        "credit": "英國傳統民謠・鋼琴改編：Marco Yeh",
        "cards": ["we-wish-you-a-merry-christmas-easy"],
        "hints": ["初學者，右手旋律、左手一個音"],
    },
    {
        "slug": "deck-the-halls",
        "name": "Deck the Halls",
        "sub": "聖誕歌・免費",
        "credit": "威爾斯傳統民謠・鋼琴改編：Marco Yeh",
        "cards": ["deck-the-halls-easy", "deck-the-halls-duet"],
        "hints": ["初學者，右手旋律、左手一個音", "學生彈簡單旋律，老師伴奏"],
    },
    {
        "slug": "chocolate-hash-brown",
        "name": "巧克力薯餅",
        "sub": "原創歌曲・免費",
        "en": "Chocolate Hash Brown",
        "credit": "詞曲：Marco Yeh",
        "cards": ["chocolate-hash-brown"],
        "labels": ["歌譜"],
        "hints": ["旋律、歌詞、和弦都有，可以自彈自唱"],
    },
]

ANALYTICS = """  <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "1932b290469541149896f1b1cbefadbd"}'></script><!-- End Cloudflare Web Analytics -->"""
NUM = "一兩三四五六七八"
EN_PARTS = {
    "簡單版": "Easy", "簡易版": "Easy", "簡樸版": "Simple", "中等版": "Intermediate", "中等華麗版": "Intermediate",
    "原調版": "Original key", "爵士版": "Jazz", "簡譜": "Numbered notation", "五線譜": "Staff notation",
    "鋼琴獨奏": "Piano solo", "鋼琴獨奏版": "Piano solo", "四手聯彈": "Piano duet", "師生合奏版": "Teacher & student duet",
    "歌譜": "Lead sheet", "Funk Ver.": "Funk version", "Ragtime Ver.": "Ragtime version",
}
MARK_A = "      <!-- 目錄開始：由 tools/make-song-pages.py 產生，不要手改；卡片資料在 tools/score-cards.html -->\n"
MARK_B = "      <!-- 目錄結束 -->\n"


def esc(s):
    return html.escape(s, quote=True)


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
    return esc(" · ".join(out))


def need(pattern, text, what, flags=0):
    m = re.search(pattern, text, flags)
    if not m:
        sys.exit(f"卡片格式跟預期不同，找不到「{what}」")
    return m


def parse_card(src, card_id, up="../"):
    """把一張卡片拆成零件。up＝圖片音檔路徑要往上幾層（歌曲頁在 sheet-music/<slug>/，所以是 ../）"""
    card = need(r'<article class="score-card" id="' + re.escape(card_id) + r'".*?</article>', src, card_id, re.S).group(0)
    tags = need(r'data-tags="([^"]*)"', card.split(">", 1)[0], f"{card_id} 的 data-tags").group(1).split()
    card = re.sub(r'(src|href)="(img|audio|free)/', rf'\1="{up}\2/', card)
    h2 = need(r"<h2>(.*?)</h2>", card, "標題").group(1)
    version = re.search(r"（(.*?)）", h2)
    facts = re.findall(r"<li>(.*?)</li>", need(r'<ul class="score-facts">(.*?)</ul>', card, "程度頁數", re.S).group(1))
    fig = need(r'<figure class="score-preview">\s*(<img[^>]*>)\s*<figcaption>(.*?)</figcaption>', card, "試看圖", re.S)
    more = re.search(r'<details class="score-more">.*?</details>', card, re.S)
    audio = re.search(r"<audio[^>]*></audio>", card)
    seconds = 0
    if audio:
        note = need(r'<p class="score-audio-note">(.*?)</p>', card, "音檔說明").group(1)
        t = re.search(r"(?:(\d+) 分 )?(\d+) 秒", note)
        if not t:
            sys.exit(f"{card_id}：音檔說明裡讀不到「幾分幾秒」，播放器會顯示 0:00")
        seconds = int(t.group(1) or 0) * 60 + int(t.group(2))
    price = need(r'<p class="score-price">(.*?)</p>', card, "價格").group(1)
    free = price == "免費"
    if not free and not re.fullmatch(r"NT\$\d+", price):
        sys.exit(f"{card_id}：價格「{price}」看不懂，要寫成 NT$80 或 免費")
    btn = need(r'<a class="btn btn-primary" (href="[^"]+"(?: download="[^"]*")?)>', card, "購買或下載連結").group(1)
    if not free and f"buy?item={card_id}\"" not in btn:
        sys.exit(f"{card_id}：購買連結的 item 跟卡片 id 不一樣")
    size = need(r'width="(\d+)" height="(\d+)"', fig.group(1), "試看圖尺寸")
    return {
        "id": card_id,
        "tags": tags,
        "version": version.group(1) if version else None,
        "facts": facts,
        "level": facts[0].replace("・簡譜", ""),
        "img": fig.group(1),
        "img_src": need(r'src="([^"]+)"', fig.group(1), "試看圖網址").group(1),
        "img_w": size.group(1),
        "img_h": size.group(2),
        "caption": fig.group(2),
        "more": re.sub(r"\n\s*", "\n            ", more.group(0)) if more else "",
        "audio": audio.group(0) if audio else "",
        "seconds": seconds,
        "price": price,
        "free": free,
        "price_num": 0 if free else int(price[3:]),
        "btn": btn,
    }


def song_cards(song, src, up="../"):
    cards = [parse_card(src, c, up) for c in song["cards"]]
    labels = song.get("labels")
    for i, c in enumerate(cards):
        if labels:
            c["version"] = labels[i]
        if not c["version"]:
            sys.exit(f"{c['id']}：卡片標題沒有（版本）括號，請在 SONGS 這首歌加 labels，例如 [\"鋼琴獨奏\"]")
    return cards


def price_line(cards):
    """目錄和「其他鋼琴譜」用的一行：三種版本・NT$80 起"""
    n = f"{NUM[len(cards) - 1]}種版本・" if len(cards) > 1 else ""
    paid = sorted({c["price_num"] for c in cards if not c["free"]})
    if not paid:
        return n + "免費下載"
    return n + (f"NT${paid[0]} 起" if len(paid) > 1 else f"NT${paid[0]}")


def title_of(song):
    if song.get("title"):
        return song["title"]
    en = f" {song['en']}" if song.get("en") else ""
    by = f"｜{song['by']}" if song.get("by") else ""
    return f"{song['name']} 鋼琴譜{en} Piano Sheet Music{by}｜Marco Yeh 改編"


def description_of(song, cards):
    if song.get("description"):
        return song["description"]
    sub = f"（{song['sub']}）" if song.get("sub") and "免費" not in song["sub"] else ""
    kinds = "、".join(c["version"].replace("・", "") for c in cards)
    what = f"{NUM[len(cards) - 1]}種版本：{kinds}" if len(cards) > 1 else kinds
    if all(c["free"] for c in cards):
        end = "整份都可以看，免費下載 PDF。"
    else:
        end = "可先試看前幾行、聽完整音檔，信用卡付款後立刻下載 PDF。"
    return f"{song['name']}{sub}鋼琴譜，{what}。{end}"


def howto(catalog):
    block = need(r'<div class="note score-howto">.*?</ul>\s*</div>', catalog, "購買說明", re.S).group(0)
    if 'href="../#contact"' not in block:
        sys.exit("購買說明裡的聯絡連結跟預期不同，歌曲頁的連結會壞掉")
    block = block.replace('href="../#contact"', 'href="../../#contact"')
    block = re.sub(r"\n\s*<li>免費樂譜.*?</li>", "", block)
    return block


def version_html(song, c, hint):
    facts = "".join(f"<li>{f}</li>" for f in c["facts"])
    more = f"\n            {c['more']}" if c["more"] else ""
    player = ""
    if c["audio"]:
        player = f"""
            <p class="player-label">試聽完整音檔</p>
            <div class="player" data-seconds="{c['seconds']}">
              {c['audio']}
            </div>"""
    if c["free"]:
        buy, note = "免費下載 PDF", "不用填資料，按了就下載"
    else:
        buy, note = "購買這份樂譜", "信用卡付款後，馬上可以下載 PDF"
    return f"""        <article class="version" id="{c['id']}" data-tags="{' '.join(c['tags'])}">
          <div class="version-head">
            <h2><small>{esc(song['name'])}</small>{c['version']}</h2>
            <p class="en" lang="en">{version_en(c['version'])}</p>
            <p class="version-hint">{esc(hint)}</p>
            <ul class="score-facts">{facts}</ul>{player}
          </div>
          <div class="version-paper">
            <figure class="score-preview">
              {c['img']}
              <figcaption>{c['caption']}</figcaption>
            </figure>{more}
          </div>
          <div class="version-buy">
            <p class="score-price">{c['price']}</p>
            <a class="btn btn-primary" {c['btn']}>{buy}</a>
            <p class="version-buy-note">{note}</p>
          </div>
        </article>"""


def tile(song, cards, href):
    """目錄和「其他鋼琴譜」共用的一小格：譜的縮圖、歌名、幾種版本和價格"""
    c = cards[-1]
    sub = song.get("sub") or song.get("en")
    sub = f"\n            <span>{esc(sub)}</span>" if sub else ""
    return f"""<a href="{href}">
            <img src="{c['img_src']}" alt="" width="{c['img_w']}" height="{c['img_h']}" loading="lazy">
            <b>{esc(song['name'])}</b>{sub}
            <span class="price">{price_line(cards)}</span>
          </a>"""


def page(song, src, catalog):
    cards = song_cards(song, src)
    url = f"{SITE}/sheet-music/{song['slug']}/"
    hero = cards[-1]  # 最上面那張譜用最後一個版本（音符最多），比較好看
    all_free = all(c["free"] for c in cards)
    pick = ""
    if len(cards) > 1:
        picks = "\n".join(
            f"""          <li data-tags="{' '.join(c['tags'])}"><a href="#{c['id']}">
            <b>{c['version']}</b>
            <span class="en" lang="en">{version_en(c['version'])}</span>
            <span class="hint">{esc(h)}</span>
            <span class="row"><span class="lv">{c['level']}</span><span class="price">{c['price']}</span></span>
          </a></li>"""
            for c, h in zip(cards, song["hints"])
        )
        if all_free:
            note = "每一份都可以整份先看，直接免費下載。"
        else:
            note = "每一份都能先試看、聽完整音檔，喜歡再買。"
        if song.get("same"):
            note += "簡譜版和同程度的五線譜版是同一份改編，只是寫法不同。"
        pick = f"""      <div>
        <h2 class="song-h">{NUM[len(cards) - 1]}種版本，挑適合你的</h2>
        <ul class="version-pick">
{picks}
        </ul>
        <p class="pick-note">{note}</p>
      </div>

"""
    versions = "\n\n".join(version_html(song, c, h) for c, h in zip(cards, song["hints"]))
    # 其他鋼琴譜：從清單裡接在這首後面的 6 首（繞一圈），每頁看到的不一樣
    i = SONGS.index(song)
    related = []
    for k in range(1, min(7, len(SONGS))):
        other = SONGS[(i + k) % len(SONGS)]
        related.append("          <li>" + tile(other, song_cards(other, src), "../" + other["slug"] + "/") + "</li>")
    related = "\n".join(related)
    sub = f"・{esc(song['sub'])}" if song.get("sub") else ""
    en = f"{esc(song['en'])} · " if song.get("en") else ""
    en_meta = song.get("en") or song["name"]
    desc = description_of(song, cards)
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "鋼琴樂譜", "item": f"{SITE}/sheet-music/"},
            {"@type": "ListItem", "position": 2, "name": f"{song['name']} 鋼琴譜", "item": url},
        ],
    }
    how = "" if all_free else f"\n\n      {howto(catalog)}"
    return f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title_of(song))}</title>
<meta name="description" content="{esc(desc)} {esc(en_meta)} piano sheet music (PDF).">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@700;900&amp;display=swap">
<link rel="stylesheet" href="../../style.css">
<link rel="icon" href="../../img/learn-music-icon.png">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(song['name'])} 鋼琴譜 {en}Piano Sheet Music｜Marco Yeh 改編">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/sheet-music/{hero['img_src'].removeprefix('../').split('?')[0]}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="song-page">
<!-- 這頁由 tools/make-song-pages.py 產生，不要直接改：改 tools/score-cards.html 的卡片或腳本裡的 SONGS，再執行一次 -->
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
        <p class="song-en" lang="en">{en}Piano Sheet Music</p>
        <p class="song-credit">{esc(song['credit'])}</p>
      </div>
      <div class="song-paper">
        <img src="{hero['img_src']}" alt="{esc(song['name'])} 鋼琴譜第 1 頁" width="{hero['img_w']}" height="{hero['img_h']}">
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap song-body">
{pick}      <div class="versions">
{versions}
      </div>

      <div>
        <h2 class="song-h">其他鋼琴譜</h2>
        <ul class="related-grid">
{related}
        </ul>
        <p class="related-all"><a class="btn btn-ghost" href="../">看全部樂譜</a></p>
      </div>{how}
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


def update_catalog(src, catalog):
    """總覽頁的目錄：每首歌一格，點進去是那首歌的網頁。舊網址 #卡片id 會自動轉到新的歌曲頁"""
    items, old = [], {}
    for song in SONGS:
        cards = song_cards(song, src, up="")
        tags = sorted({t for c in cards for t in c["tags"]})
        for c in cards:
            old[c["id"]] = song["slug"]
        # 按分類按鈕時，格子裡「幾種版本・NT$幾起」換成只算那一類的（例：梁祝按四手聯彈＝兩種版本・NT$150 起）
        # 縮圖也一樣：換成那一類最後一個版本的譜；不是按四手聯彈時，先挑獨奏的譜（梁祝按簡單版不要出現四手聯彈的譜）
        def thumb(t):
            hit = [c for c in cards if t in c["tags"]]
            solo = [c for c in hit if "duet" not in c["tags"]]
            return (solo if t != "duet" and solo else hit)[-1]["img_src"]
        per_tag = "".join(
            f' data-price-{t}="{esc(price_line([c for c in cards if t in c["tags"]]))}" data-img-{t}="{thumb(t)}"'
            for t in tags
        )
        items.append(f"""        <li class="score-card" data-tags="{' '.join(tags)}"{per_tag}>{tile(song, cards, song['slug'] + '/')}</li>""")
    block = (
        MARK_A
        + '      <ul class="related-grid song-list">\n'
        + "\n".join(items)
        + "\n      </ul>\n"
        + "      <script>/* 舊的連結（#卡片代號）轉到那首歌的網頁 */(function(){var m="
        + json.dumps(old, ensure_ascii=False, separators=(",", ":"))
        + ",h=location.hash.slice(1);if(m.hasOwnProperty(h))location.replace(m[h]+'/#'+h);})();</script>\n"
        + MARK_B
    )
    if MARK_A not in catalog or MARK_B not in catalog:
        sys.exit("sheet-music/index.html 找不到「目錄開始／目錄結束」的記號")
    a, b = catalog.index(MARK_A), catalog.index(MARK_B) + len(MARK_B)
    new = catalog[:a] + block + catalog[b:]
    if '<article class="score-card"' in new:
        sys.exit("sheet-music/index.html 裡有樂譜卡片：卡片現在要加在 tools/score-cards.html，請搬過去")
    CATALOG.write_text(new, encoding="utf-8", newline="\n")
    print("總覽頁目錄更新好了，共", len(items), "首")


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
    src = CARDS.read_text(encoding="utf-8")
    catalog = CATALOG.read_text(encoding="utf-8")
    all_ids = re.findall(r'<article class="score-card" id="([^"]+)"', src)
    used = [c for s in SONGS for c in s["cards"]]
    missing = [i for i in all_ids if i not in used]
    if missing:
        sys.exit("這些卡片還沒有放進任何一首歌（SONGS 的 cards）：" + "、".join(missing))
    if len(used) != len(set(used)):
        sys.exit("有卡片被放進兩首歌裡")
    if len({s["slug"] for s in SONGS}) != len(SONGS):
        sys.exit("有兩首歌的 slug 一樣")
    for song in SONGS:
        if len(song["cards"]) != len(song["hints"]):
            sys.exit(f"{song['name']}：cards 和 hints 的數量不一樣")
        if song.get("labels") and len(song["labels"]) != len(song["cards"]):
            sys.exit(f"{song['name']}：cards 和 labels 的數量不一樣")
        out = ROOT / "sheet-music" / song["slug"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(song, src, catalog), encoding="utf-8", newline="\n")
        print("寫好", out.relative_to(ROOT))
    update_catalog(src, catalog)
    update_sitemap()


if __name__ == "__main__":
    main()
