# 交接：樂譜專區與樂譜商店（給在使用者電腦上的 Claude）

日期：2026-11-09
分支：`claude/admiring-cori-17cqzu`（已推上 GitHub，**還沒合併到 main，網站上還看不到**）

## 使用者想要的

在家教網站 chenyuyeh92.github.io 開「樂譜專區」，賣自己改編的鋼琴譜。買家看前 4 行預覽、聽完整音檔，用**綠界信用卡**付款，付款後畫面出現下載按鈕，同時寄 email。使用者希望操作越簡單越好。

## 已經做好的（都在這個分支）

| 東西 | 位置 | 狀態 |
|---|---|---|
| 設計文件 | `docs/superpowers/specs/2026-11-09-sheet-music-shop-design.md` | 使用者已確認 |
| 實作計畫 | `docs/superpowers/plans/2026-11-09-sheet-music-shop.md` | 全部完成 |
| 樂譜專區頁面 | `sheet-music/index.html`、`style.css`、首頁選單和作品區連結、`sitemap.xml` | 完成，含兩首預覽圖和 mp3 |
| 預覽圖工具 | `tools/make-preview.py` | 完成，兩首預覽圖已產生並人工檢查 |
| 樂譜商店（Cloudflare Worker） | `score-shop/` | 程式完成，52 個測試通過，**還沒部署** |
| 一鍵設定程式 | `score-shop/scripts/setup.mjs`（`npm run setup`） | 寫好、部分測試，**還沒在真的 Cloudflare 跑過** |
| 部署說明 | `score-shop/README.md` | 完成 |

商品：`love-like-you`「Love Like You」NT$100、`sabzeruz`「Genshin Dance of Sabzeruz」NT$120（價格以 `score-shop/src/catalog.js` 為準）。
2026-11-10 新增：`fontaine-easy`「Genshin Fontaine Theme（簡單版）」NT$100、`fontaine-medium`「Genshin Fontaine Theme（中等版）」NT$150（PDF 已手動上傳 R2；`scripts/setup.mjs` 只會處理最早的兩首）。
2026-11-11：簡單版、中等版換成新版譜與音檔；新增 `fontaine-duet`「Genshin Fontaine Theme（四手聯彈）」NT$150。三份 PDF 都已上傳 R2 並比對過跟原檔相同。
2026-11-12 新增：`my-dearest`「My Dearest」NT$120（PDF 已上傳 R2 並比對過）。
2026-11-17 新增免費樂譜：〈巧克力薯餅〉PDF 直接放在 `sheet-music/free/`（`.gitignore` 對這個資料夾開例外），不經過商店。
聯絡信箱：使用者指定 `chenyouye493@gmail.com`（已寫在 `score-shop/wrangler.toml` 的 `CONTACT_EMAIL`）。

## 還沒做的（接手後要做的）

1. **部署 score-shop 到使用者的 Cloudflare 帳號**（先用綠界測試環境）：
   - 在 `score-shop/` 執行 `npm install`，再 `npm run setup`（或照 README 第 0～6 步手動做）。
   - 需要：`npx wrangler login`（使用者在瀏覽器按 Allow）、建立 KV `ORDERS` 並把 id 填進 `wrangler.toml`、建立 R2 bucket `score-files`、上傳兩份完整 PDF 成 `love-like-you.pdf` 和 `sabzeruz.pdf`、`wrangler deploy`、設定 secrets（測試環境用綠界公開測試金鑰 `3002607` / `pwFHCqoQZGmho4w6` / `EkRm7iFT261dpevs`，加上 `MAIL_FROM`）。
   - **完整 PDF 在使用者電腦上**，不在 GitHub（`.gitignore` 排除了 `*.pdf`，請不要 commit）。
2. **確認商店網址**：頁面預設連到 `https://score-shop.mozart-shop.workers.dev`（假設跟現有的 mozart-shop 同一個 workers.dev 子網域）。部署後網址不同的話，改 `sheet-music/index.html` 兩個購買按鈕和 `score-shop/scripts/reissue.mjs` 最後一行，commit 並推到同一個分支。
3. **用綠界測試卡試買**：`4311-9522-2222-2222`、背面 `222`、任何未來的有效期限。測試環境下載到的是「TEST FILE」假檔案，這是故意的（見下方安全事項）。
4. **Brevo（寄下載信）**：使用者註冊 brevo.com，驗證寄件 email，產生 API 金鑰，用 `npx wrangler secret put BREVO_API_KEY` 設定。沒設定時不會寄信，但下載按鈕照常可用。
5. **換正式環境**：使用者在綠界廠商後台→系統開發管理→系統介接設定，取得正式的特店編號、HashKey、HashIV（跟莫札特遊戲用同一組），用 `wrangler secret put` 設定；`wrangler.toml` 改 `ECPAY_ENV = "prod"` 再部署；用真卡買一份確認拿到真的 PDF。
6. **最後才公開**：確認正式環境沒問題後，再把分支合併到 main（GitHub Pages 才會顯示樂譜專區）。

## 重要的安全事項（請不要改掉）

- **測試環境只給假 PDF**：綠界測試金鑰是公開的，任何人都能偽造付款，所以 `ECPAY_ENV` 不是 `prod` 時，`/dl` 只回傳 `src/testpdf.js` 產生的 TEST FILE。
- **樂譜專區要等正式環境好了才合併到 main**，不然買家會被帶去綠界測試頁、買到假檔案。
- 金鑰只放 Cloudflare secrets，不要寫進任何檔案或 commit。
- 綠界簽章（CheckMacValue）已用綠界官方範例驗證過，`src/ecpay.js` 不需要改。

## 背景

- 現有的「莫札特遊戲電腦版」也是用綠界 + Cloudflare Worker（`mozart-shop`）賣的，但它的程式碼不在 GitHub。使用者說之前沒這麼複雜，**它可能在這台電腦上**（找含有 `wrangler.toml` 或 `wrangler.jsonc` 的資料夾，或名稱含 `mozart-shop` 的資料夾）。如果找到，可以參考它當初怎麼部署、wrangler 是否已經登入、寄信用什麼服務。**不要修改 mozart-shop。**
- 雲端那邊的 Claude 沒辦法操控使用者電腦，使用者也不想把 Cloudflare 權杖交給雲端，所以改在電腦上接手。
- 版權：兩首都是有版權作品（Steven Universe、原神）的改編。使用者已被告知風險並決定上架，被檢舉就下架（下架方法見 README）。

## 怎麼驗證

```bash
cd score-shop && npm install && npm test
python3 -m pytest -q tools/test_make_preview.py
```

本機試跑商店：在 `score-shop/` 建 `.dev.vars`（內容同上面的測試金鑰，已被 `.gitignore` 排除），執行 `npx wrangler dev`，打開 `http://127.0.0.1:8787/buy?item=love-like-you`。

## 2026-11-17（二）新增〈人生は夢だらけ〉
- id `jinsei-yume-darake`，NT$100，5 頁，作曲椎名林檎、改編 Marco Yeh；試聽音檔 4 分 00 秒
- 預覽 `--cut 1:0.77`（第 1 頁前 4 行清楚，自動偵測只抓到 3 行，不可信）
- R2 已上傳並核對 sha1 一致（384c9c76…），Worker 已部署

## 2026-11-19（四）新增〈We Are Number One〉
- id `we-are-number-one`，NT$80（負責人 2026-11-19 確認），1 頁，試聽 47 秒
- 只有 1 頁，所以只給看前 2 行（`--cut 1:0.398`）；網頁說明的「前 4 行」改成「前幾行」

## 2026-11-20（五）新增〈When You Wish Upon a Star〉
- id `wish-upon-a-star`，NT$120（負責人指定），2 頁，爵士風改編，試聽 1 分 37 秒
- 預覽 `--cut 1:0.803`（0.785 會切到第 4 行低音譜的加線）

## 2026-11-20（五）新增〈When You Wish Upon a Star〉簡易版兩份
- `wish-easy-staff`（五線譜）、`wish-easy-jianpu`（簡譜），各 NT$80（負責人指定），各 2 頁，初級
- 兩張卡片共用音檔 `audio/wish-easy.mp3`（1 分 37 秒）
- 預覽 `--cut 1:0.68`（五線譜）、`--cut 1:0.69`（簡譜）

## 2026-11-21（六）新增〈童年〉簡易版簡譜
- id `tong-nian`，NT$80（負責人指定），1 頁，初級，羅大佑作曲，試聽 1 分 45 秒
- 只有 1 頁，所以只給看前 2 行（`--cut 1:0.425`）

## 2026-11-27（五）新增〈Deck the Halls〉兩份免費樂譜
- `sheet-music/free/deck-the-halls-duet.pdf`（師生合奏：第 1 頁四行總譜、第 2 頁學生分譜）、`deck-the-halls-easy.pdf`（簡易版 1 頁）
- 音檔各一：duet 45 秒、easy 44 秒（兩個檔名都是亂碼，用低頻音量判斷：合奏版低音多約 10 dB）
- 預覽 `--cut 99:0`（免費不打馬賽克），有 Marco Yeh 浮水印；免費曲不進 catalog.js、不用部署 Worker

## 2026-11-27（五）新增〈White Christmas〉聖誕爵士版
- id `white-christmas`，NT$80（負責人指定），2 頁，中級（Slow Ballad 爵士和聲），Irving Berlin 作曲，試聽 2 分 12 秒
- 預覽 `--cut 1:0.772`（第 1 頁共 5 行，露前 4 行）

## 2026-11-28（六）新增〈Can't Help Falling in Love〉兩個版本
- `cant-help-simple`（簡樸版・簡譜，2 頁，初級）NT$80；`cant-help-medium`（中等華麗版・五線譜，3 頁，中級）NT$100（負責人指定）
- 音檔各一：simple 1 分 57 秒（上傳檔名 `Cant_Help_Falling_in_Love____.mp3`）、medium 2 分 31 秒（用頁數／長度對應，尚待負責人用耳朵確認）
- 預覽 `--cut 1:0.812`（simple）、`--cut 1:0.79`（medium），都是露前 4 行

## 2026-11-30（一）新增〈梁祝 The Butterfly Lovers〉三份
- `butterfly-duet`（四手聯彈，19 頁）NT$150，音檔 `audio/butterfly-duet.mp3`（14 分鐘，14.7 MB）
- `butterfly-easy-staff`（五線譜）、`butterfly-easy-jianpu`（簡譜），各 2 頁、初級、NT$80，共用 `audio/butterfly-easy.mp3`（1 分 50 秒）
- 價格由負責人指定。預覽 `--cut 1:0.713`（duet，露前 2 大行＝前 8 小節）、`--cut 1:0.707`（五線譜）、`--cut 1:0.646`（簡譜）
- 這次改用程式找第 1 頁各行之間的空白帶再決定 cut（目測的比例三份都切錯）

## 2026-12-03（四）〈梁祝〉四手聯彈換新版＋新增中等版
- `butterfly-duet` 換成新的組曲簡單版（21 頁，取代 11-30 的 19 頁版），標題改「四手聯彈・簡單版」，仍 NT$150；R2 檔案、預覽圖、音檔都換新
- 新增 `butterfly-duet-medium`「四手聯彈・中等版」（23 頁）NT$200（價格和名稱是建議、負責人同意）
- 兩個音檔都約 13 分 38 秒、檔名都是亂碼：用開頭 20 秒低音判斷，有連續低音震音的配中等版，另一個（和舊簡單版音檔一樣是一下一下的長音）配簡單版
- 預覽：簡單版 `--cut 1:0.737`（前 2 大行＝前 8 小節）；中等版 `--cut 2:0`（第 1 頁整頁＝前 7 小節，因為 2 大行只有 4 小節、切 3 大行會切到一半）

## 2026-12-05（六）新增〈海の声〉三份
- `umi-easy-staff`（簡單版・五線譜，C 大調，2 頁）、`umi-easy-jianpu`（簡單版・簡譜，2 頁）各 NT$80，共用 `audio/umi-easy.mp3`（2 分 42 秒，檔名尾巴 C）
- `umi-original`（原調版・E 大調，3 頁，中級）NT$100，音檔 `audio/umi-original.mp3`（2 分 42 秒，檔名尾巴 E）
- 價格和名稱是建議、負責人同意。預覽 `--cut 1:0.692`（五線譜）、`1:0.655`（簡譜，第 15 行上方的 4/4 小字要切在下面）、`1:0.676`（原調版），都露前 4 行

## 2026-12-05（六）樂譜頁加分類按鈕
- `sheet-music/index.html` 每張 `.score-card` 都有 `data-tags`：easy（簡單版）、medium（中等版）、jianpu（簡譜）、duet（四手聯彈・合奏）、free（免費），可多個、空白隔開
- **以後新增樂譜，卡片一定要加 `data-tags`**，不然那張只會出現在「全部」；按鈕上的數量是程式自動算的
- 樣式在 `style.css` 最後的 `.score-filter`；程式在 index.html 最下面的 `<script>`

### 2026-12-06 更換海の声原調版
- 負責人傳來新版 `umi-original`（同樣 3 頁、E 大調，第 2、3 頁音符有修改）和新音檔。已換掉雲端付費 PDF（比對過一致）、第 2–3 頁試看圖、`audio/umi-original.mp3`；第 1 頁沒變。網址加 `?v=2` 讓手機不吃舊快取。價格 NT$100 不變。

### 2026-12-07 新增梁祝鋼琴獨奏版
- `butterfly-solo`（6 頁、中級、分類「中等版」）NT$120，音檔 `audio/butterfly-solo.mp3`（5 分 46 秒），試看第 1 頁前 4 行。雲端 PDF 比對一致，商店已部署，購買頁顯示 NT$120。

### 2026-12-09 新增 Snowman（Sia）
- `snowman-staff`（五線譜・降 D 大調，3 頁，中級，分類 medium）NT$100；`snowman-jianpu`（簡譜・C 大調，3 頁，分類 easy jianpu）NT$80。同一首改編，調不同，所以**各用自己的音檔**（`audio/snowman-staff.mp3`、`audio/snowman-jianpu.mp3`，都是 2 分 50 秒）。音檔配對先用檔名推，再用音高分析確認過（五線譜音檔以降 D 大調的音為主、簡譜音檔以 C 大調的音為主），沒有人耳聽過。雲端 PDF 比對一致，商店已部署。

### 2026-12-11 新增千本桜（黒うさP）
- `senbonzakura-jianpu`（簡單版・簡譜）NT$80、`senbonzakura-easy`（簡單版・五線譜）NT$80、`senbonzakura-medium`（中等版・五線譜）NT$100，各 5 頁。簡譜和簡單版五線譜共用 `audio/senbonzakura-easy.mp3`（5 分 22 秒，♩=116）；中等版用 `audio/senbonzakura-medium.mp3`（4 分 21 秒，♩=144）。音檔配對是用速度比例推算（長度比 1.235 對 144/116=1.241），沒有人耳聽過。雲端 PDF 比對一致，商店已部署。

### 2026-12-12 新增戀人（李榮浩）
- `lianren-jianpu`（簡單版・簡譜，C 調）NT$80、`lianren-easy`（簡單版・五線譜，C 大調）NT$80、`lianren-medium`（中等版・五線譜，降 A 大調）NT$100，各 3 頁。價格沿用千本桜（負責人說「一樣」）。簡譜和簡單版共用 `audio/lianren-easy.mp3`（4 分 19 秒，♩=74）；中等版用 `audio/lianren-medium.mp3`（4 分 41 秒，♩=68）。配對用檔名和速度比例推算，沒有人耳聽過。雲端 PDF 比對一致，商店已部署。

### 2026-12-12 新增三拜紅塵涼（尹昔眠）
- `sanbai-jianpu`（簡單版・簡譜，C 調，2 頁）NT$80、`sanbai-easy`（簡單版・五線譜，C 大調，3 頁）NT$80、`sanbai-medium`（中等版・五線譜，F 大調，3 頁）NT$100。價格、分類照戀人。簡譜和簡單版共用 `audio/sanbai-easy.mp3`，中等版用 `audio/sanbai-medium.mp3`（都是 3 分 1 秒，♩=69，兩個檔內容不同＝兩個調）。配對用檔名有沒有 C 推算，沒有人耳聽過。雲端 PDF 比對一致，商店已部署。

### 2026-12-13 裝瀏覽統計
- 首頁和樂譜頁加了 Cloudflare Web Analytics（token 是公開的，放在網頁裡沒關係）。頁尾原本寫「沒有追蹤碼」，改成「用 Cloudflare 統計瀏覽次數（不使用 cookie、不記錄個人資料）」。App 介紹／隱私權頁沒有裝。數字在 Cloudflare 後台 Web Analytics 看。

### 2026-12-14 分類按鈕點進歌曲頁也只顯示那一類
- 總覽頁按分類（例：四手聯彈）後，每首歌的連結會帶 `?only=duet`，價格那行也換成只算那一類（梁祝：兩種版本・NT$150 起）。網址會記住分類，從歌曲頁按上一頁回來還是同一類。
- 歌曲頁看到 `?only=` 就只顯示那一類的版本，標題變「四手聯彈・合奏：兩種版本」，上面有「這首歌另外還有三種版本」和「看全部五種版本」按鈕。全部版本都符合（或都不符合）時不篩。
- 版本的分類一樣來自 `tools/score-cards.html` 每張卡片的 `data-tags`，產生器會自動帶到歌曲頁，新增歌曲不用另外做事。程式在 `sheet-music/song-page.js` 最後一段和總覽頁最下面的 `<script>`。總覽頁新增分類按鈕時，`song-page.js` 的 `NAMES` 也要加一筆。按分類時縮圖也會換成那一類的譜（不是四手聯彈時優先用獨奏的譜）。

### 2026-12-16 新增 A Dream Is a Wish Your Heart Makes（仙履奇緣）
- 歌曲頁 `sheet-music/a-dream-is-a-wish-your-heart-makes/`。`dream-jianpu`（簡單版・簡譜，C 調）NT$80、`dream-easy`（簡單版・五線譜，C 大調）NT$80、`dream-medium`（中等版・五線譜，降 E 大調，開頭自由速度、爵士和聲）NT$100，各 3 頁。價格、分類照三拜紅塵涼。
- 簡譜和簡單版共用 `audio/dream-easy.mp3`（2 分 30 秒），中等版用 `audio/dream-medium.mp3`（2 分 26 秒）。配對先用檔名有沒有 C，再用音高分析確認（一個幾乎沒有降 E、一個降 E 最多），沒有人耳聽過。
- 預覽 `--cut 1:0.769`（簡譜）、`1:0.704`（簡單版）、`1:0.702`（中等版），都露前 4 行；位置是程式找行間空白算的。雲端 PDF 比對一致，商店已部署，購買頁曲名價格正確。

### 2026-12-17 新增 You Are Not Alone（Michael Jackson）
- 歌曲頁 `sheet-music/you-are-not-alone/`。`alone-jianpu`（簡單版・簡譜，C 調，2 頁）NT$80、`alone-easy`（簡單版・五線譜，C 大調，2 頁）NT$80、`alone-medium`（中等版・五線譜，B 大調，3 頁）NT$100。價格、分類照仙履奇緣（負責人沒說價錢，沿用同一組）。
- 簡譜和簡單版共用 `audio/alone-easy.mp3`（3 分 15 秒，♩=66），中等版用 `audio/alone-medium.mp3`（3 分 24 秒，♩=63）。配對先用檔名有沒有 C，再用長度比（204/195=1.046，對 66/63=1.048）確認，沒有人耳聽過。
- 預覽 `--cut 1:0.692`（簡譜）、`1:0.61`（簡單版）、`1:0.972`（中等版第 1 頁剛好 4 行，整頁清楚、第 2–3 頁馬賽克）。雲端 PDF 比對一致，商店已部署，三個購買頁曲名價格正確。

### 2026-12-18 新增 Billie Jean（Michael Jackson）
- 歌曲頁 `sheet-music/billie-jean/`。`billie-jianpu`（簡單版・簡譜，C 調／A 小調，4 頁）NT$80、`billie-easy`（簡單版・五線譜，A 小調，4 頁）NT$80、`billie-funk`（中等華麗版・Funk Ver.，升 F 小調，4 頁，分類 medium）NT$120。價格是負責人說的（簡單版 80、中等華麗版 120）。
- 簡譜和簡單版共用 `audio/billie-easy.mp3`（3 分 27 秒，♩=108，檔名尾巴 A），Funk 版用 `audio/billie-funk.mp3`（3 分 28 秒，♩=108）。速度相同所以不能靠長度比，配對只靠檔名（有 Funk 的是 Funk 版），沒有人耳聽過。
- 預覽 `--cut 1:0.804`（簡譜）、`1:0.688`（簡單版）、`1:0.681`（Funk 版），都露前 4 行。`make-song-pages.py` 的 `EN_PARTS` 加了「Funk Ver.」。雲端 PDF 比對一致，商店已部署，三個購買頁曲名價格正確。

### 2026-12-20 新增 Get Lucky（Daft Punk）
- 歌曲頁 `sheet-music/get-lucky/`。只有一個版本 `get-lucky-funk`（中等華麗版・Funk Ver.，升 F 小調，3 頁，分類 medium）NT$100（負責人說的價格）。版本名稱照 Billie Jean 的 Funk 版。
- 音檔 `audio/get-lucky-funk.mp3`（2 分 16 秒，♩=116）。預覽 `--cut 1:0.691`，露前 4 行。雲端 PDF 比對一致，商店已部署，購買頁曲名價格正確。

### 2026-12-22 新增 世界の約束（霍爾的移動城堡）
- 歌曲頁 `sheet-music/sekai-no-yakusoku/`。`yakusoku-jianpu`（簡單版・簡譜，C 調，2 頁）NT$80、`yakusoku-easy`（簡單版・五線譜，C 大調，2 頁）NT$80、`yakusoku-medium`（中等版・五線譜，降 D 大調，5 頁）NT$100。負責人說「一樣」，沿用這組價格。
- 簡譜和簡單版共用 `audio/yakusoku-easy.mp3`（1 分 57 秒，檔名尾巴 C），中等版用 `audio/yakusoku-medium.mp3`（3 分 32 秒，檔名尾巴 D）。沒有人耳聽過。
- 預覽 `--cut 1:0.692`（簡譜）、`1:0.612`（簡單版）、`1:0.7`（中等版），都露前 4 行。雲端 PDF 比對一致，商店已部署，三個購買頁曲名價格正確。

### 2026-12-23 新增 Stayin' Alive（Bee Gees）
- 歌曲頁 `sheet-music/stayin-alive/`。`stayin-funk`（Funk Ver.，F 小調，♩=104，3 頁）、`stayin-ragtime`（Ragtime Ver.，F 小調，♩=80，3 頁），都是分類 medium、各 NT$100。負責人沒寫價格，暫照 Get Lucky 的 Funk 版。
- 音檔 `audio/stayin-funk.mp3`（2 分 27 秒）、`audio/stayin-ragtime.mp3`（2 分 36 秒），依檔名配對，沒有人耳聽過。
- 預覽 `--cut 1:0.815`，都露前 4 行。`EN_PARTS` 加了「Ragtime Ver.」。雲端 PDF 比對一致，商店已部署，兩個購買頁曲名價格正確。

### 2026-12-23 Stayin' Alive 換檔＋兩份簡單版
- 負責人換了 Funk、Ragtime 的 PDF 和 MP3（檔名照舊 `stayin-funk`、`stayin-ragtime`，R2 直接覆蓋；長度和頁數沒變，價格仍 100）。
- 新增 `stayin-jianpu`（簡譜，C 調／A 小調，2 頁）、`stayin-easy`（五線譜，A 小調，2 頁），各 NT$80（負責人說的），共用 `audio/stayin-easy.mp3`（1 分 53 秒，♩=104）。
- 預覽 `--cut 1:0.684`（簡譜）、`1:0.669`（五線譜），Funk／Ragtime 仍 `1:0.815`，都露前 4 行。

### 2026-12-25 新增 널 (You)（Lee Sora）三份＋歌曲頁
- 商品：`sora-you-jianpu`（簡譜，C 調，2 頁，NT$80）、`sora-you-easy`（五線譜，C 大調，2 頁，NT$80）、`sora-you-medium`（中等版，B 大調，3 頁，NT$100）。價格是照之前同型三版本的慣例定的（負責人這次沒說）。
- 音檔：簡單版兩份共用 `audio/sora-you-easy.mp3`（2 分 22 秒）；中等版 `audio/sora-you-medium.mp3`（3 分 48 秒）。
- 預覽 cut：medium `1:0.81`、jianpu `1:0.875`、easy `1:0.945`，都露前 4 行。
- 歌曲頁 `sheet-music/lee-sora-you/`。

### 2026-12-28 新增 Smooth Criminal（Michael Jackson）三份＋歌曲頁
- 商品：`smooth-jianpu`（簡譜，C 調／A 小調，2 頁，NT$80）、`smooth-easy`（五線譜，A 小調，2 頁，NT$80）、`smooth-funk`（Funk Ver.，A 小調，3 頁，NT$100）。價格照之前的慣例定的（負責人這次沒說）。
- 音檔：簡單版兩份共用 `audio/smooth-easy.mp3`（1 分 51 秒，♩=104）；Funk `audio/smooth-funk.mp3`（2 分 19 秒，♩=118）。
- 預覽 cut：jianpu `1:0.718`、easy／funk `1:0.68`，都露前 4 行。
- 歌曲頁 `sheet-music/smooth-criminal/`。

### 2026-12-30 新增 Velours（Anomalie）＋歌曲頁
- 商品：`velours`（鋼琴獨奏版五線譜，升 G 小調，2 頁，中高級，NT$120，負責人定的）。
- 音檔：`audio/velours.mp3`（2 分 4 秒）。
- 預覽 cut：`1:0.60`，露前 4 行。
- 歌曲頁 `sheet-music/velours/`。

### 2026-12-30 新增兩首免費聖誕歌
- `sheet-music/free/jingle-bells-easy.pdf`（2 頁）、`we-wish-you-a-merry-christmas-easy.pdf`（1 頁），都是 C 大調簡易版，沒有音檔，不經過商店。
- 歌曲頁 `sheet-music/jingle-bells/`、`sheet-music/we-wish-you-a-merry-christmas/`。

### 2026-12-30 新增免費樂譜 Passacaglia 三份
- `sheet-music/free/passacaglia-jianpu.pdf`（2 頁）、`passacaglia-easy.pdf`（2 頁）、`passacaglia-medium.pdf`（4 頁），A 小調，不經過商店。
- 音檔：簡單版兩份共用 `audio/passacaglia-easy.mp3`（1 分 38 秒）；中等版 `audio/passacaglia-medium.mp3`（2 分 23 秒）。
- 歌曲頁 `sheet-music/passacaglia/`。

### 2027-01-02 新增 BEASTARS -pf solo- 三份＋歌曲頁
- 商品：`beastars-jianpu`（簡譜，A 小調，2 頁，NT$80）、`beastars-easy`（五線譜，A 小調，2 頁，NT$80）、`beastars-medium`（中等版，D 小調，3 頁，NT$100）。價格是負責人說的 80 和 100。
- 音檔：簡單版兩份共用 `audio/beastars-easy.mp3`（1 分 47 秒）；中等版 `audio/beastars-medium.mp3`（2 分 36 秒）。
- 預覽 cut：medium `1:0.80`、jianpu `1:0.73`、easy `1:0.675`，都露前 4 行。
- 歌曲頁 `sheet-music/beastars/`。
