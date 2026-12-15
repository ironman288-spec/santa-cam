# Santa Cam

A tiny December page for Santa's Kindness tree ornaments. Scanning an ornament's QR code opens this page on any phone. It picks a short official Santa's Kindness YouTube video for the current season and date, and takes turns through that day's A/B/C variants, then immediately sends the phone to that video on YouTube (`https://www.youtube.com/watch?v=…`) so iPhone and Android can open the YouTube app or site.

Each ornament gets its own QR code with its own tag, for example **https://ironman288-spec.github.io/santa-cam/?o=NAME**. Scans of the same ornament share one rotation counter, so the videos take turns no matter which phone scans it.

Live at **https://ironman288-spec.github.io/santa-cam/** (GitHub Pages from this repo's `main` branch).

## Why this exists

The ornament's original QR code (`https://qrco.de/2547j1zqu14`) used to play a short Santa video, but the company stopped hosting the videos and it now just lands on the [Santa's Kindness YouTube playlists](https://www.youtube.com/@santaskindness7429/playlists). This replacement code goes straight to the right video for the day instead.

QR codes are not stored in this repo. Make one for each ornament with `generate-qr.py` (see [Make a QR code for a new ornament](#make-a-qr-code-for-a-new-ornament)). The codes are a deep crimson (`#A8232F`) to match the original ornament print.

## How a video is chosen

- **Season:** `((year - 2026) mod 3) + 1`. December 2026 is Season 1, 2027 is Season 2, 2028 is Season 3, then it repeats.
- **Only in December.** Any other month shows a friendly “Santa is sleeping until December” note. No redirect happens.
- **Date:** December 1–23 each use that season's matching kindness day (the playlists have 23 daily activities). December 24–31 reuse day 23. Official Christmas Eve extras (several morning-to-night prep videos on the 24th, plus one each on the 25th and 26th) are **not** in the public YouTube playlists.
- **Variant:** A/B/C are the three daily messages from the original ornament (“scan a few times a day”). Videos YouTube reported as unavailable are skipped. If only one available variant exists that day, that one plays, even on a repeat scan.

### Per ornament (QR codes with `?o=<tag>`)

Every ornament's QR code links to the page with its own tag, `?o=ken`, `?o=grandma`, and so on. The page asks a small Cloudflare Worker (`worker/`) for that ornament's next variant. The Worker keeps one round-robin counter per tag, so scans of the same ornament go A, B, C, A, B, C, … across every phone in that household, and one ornament's scans never affect another's.

- The Worker waits at most about 1.5 seconds. If it is slow, down, or not deployed yet, or the tag is not valid, the page falls back to the per-phone method below, so a scan always gets a video.
- If the day's available variants change (for example a 2-variant day after a 3-variant day), the counter simply continues modulo the new count.
- **Privacy:** no IP addresses or personal data are stored. The Worker only keeps a counter for each ornament tag. It does not read or save IP addresses, cookies, or browser details, and the page sends no cookies to it.

Until the Worker is deployed and its URL is pasted into `ROTATION_WORKER_URL` near the top of the script in `index.html`, every scan uses the per-phone method.

### Per phone (fallback, or links without `?o=`)

Each scan picks a random available A/B/C variant for that day, never the same video twice in a row on that phone. The last-played video id is stored in `localStorage`, or in a cookie if storage is blocked (for example Safari private mode). This only tracks one phone, so different phones scanning the same ornament can land on the same video.

## Test overrides

Add query parameters to preview a day without waiting. In December the page redirects right away, so add `dry=1` to see the chosen video without leaving the page:

```
?season=2&date=12-24
?season=1&date=2026-12-06
?season=1&date=2026-12-06&dry=1
?o=ken&dry=1         (preview ornament "ken")
?date=11-15          (shows the sleeping note)
```

`date` can be `12-24` or `2026-12-24`. `dry=1` (or just `dry`) shows the title, variant, and YouTube link and does not call `location.replace`. It also shows a **Rotation:** line saying which method picked the video (the ornament's shared counter, or this phone and why). A dry run with an ornament tag only peeks at the counter, so previewing does not use up that ornament's next turn. Combine `o=` with the other overrides as needed, for example `?o=ken&season=1&date=2026-12-06&dry=1`.

## Opening the video

The Santa's Kindness videos have embedding turned off (`playable_in_embed: false`, and YouTube oEmbed returns HTTP 401). So this page does not try to embed. After it picks a video, it shows a short “Taking you to Santa…” screen with a backup tap link, then immediately sends the phone to `https://www.youtube.com/watch?v=ID` with `location.replace`.

A couple of Season 1 and Season 2 IDs were also reported as “not available” (listed in the tables). yt-dlp flagged two Season 2 videos as DRM-protected; they may still play normally in the YouTube app or site, so they stay in the schedule.

## Make a QR code for a new ornament

Pick a short tag for the ornament: lowercase letters, digits and dashes, up to 32 characters, for example `ken`, `grandma`, or `aunt-sue`. Give every ornament a different tag so each one rotates on its own. Tags are case-insensitive (`Ken` and `ken` share a counter).

1. Install the helper's requirements (Python 3):

   ```bash
   pip install -r requirements.txt
   ```

2. Generate the code. Add `--sheet` to also get the printable letter-size sheet:

   ```bash
   python3 generate-qr.py ken --sheet
   python3 generate-qr.py grandma --sheet --out-dir ~/santa-cam-qr
   ```

   This writes `qr-<tag>.png` (print-ready), `qr-<tag>.svg` (sharpest at any size), and with `--sheet`, `qr-<tag>-print-sheet.pdf`. The code links to `https://ironman288-spec.github.io/santa-cam/?o=<tag>`.

   Options:

   | Option | Default | What it does |
   | --- | --- | --- |
   | `--out-dir DIR` | current folder | Where to save the files. Keep them outside the repo, or anywhere you like; generated `qr-*` images are git-ignored. |
   | `--color "#RRGGBB"` | `#A8232F` | QR color. |
   | `--base-url URL` | `https://ironman288-spec.github.io/santa-cam/` | Page the code opens. |
   | `--sheet` | off | Also make the print sheet. |

3. Check it: scan the PNG with a phone camera before printing. It should open the Santa Cam page with `?o=<tag>` at the end.

A new tag needs no setup on the Worker. Its counter starts the first time that ornament is scanned.

### Printing

Print the square, including the white border, so it sits fully inside the ornament's round window (about 1.5 inches). Leave a little margin around the code so the three corner squares stay visible. Error correction is set to H.

`qr-<tag>-print-sheet.pdf` is a letter-size sheet with the code at six exact sizes (0.75", 1", 1.25", 1.5", 2" and 2.5" wide). Print it at **100% / Actual size** with **Fit to page turned off**, then cut out the size that fits the ornament. Printing the PNG directly usually makes the printer stretch it to fill the page.

The ornament that used the old code without a tag keeps working with per-phone rotation, but reprint it with its own tagged code to get per-ornament rotation.

## Deploy the rotation Worker

The Worker in `worker/` runs on the Cloudflare Workers free tier. It uses one SQLite-backed Durable Object per ornament tag, which is available on the free plan and keeps the counter exact even when two scans arrive at the same moment.

1. Create a free account at https://dash.cloudflare.com/sign-up (skip this if you already have one).
2. Install Node.js, then from this repo:

   ```bash
   cd worker
   npx wrangler login
   ```

   This opens Cloudflare in a browser; approve access.
3. Deploy:

   ```bash
   npx wrangler deploy
   ```

   The first deploy creates the Durable Object. Wrangler prints the Worker URL, like `https://santa-cam-rotation.<your-subdomain>.workers.dev`.
4. Check it. Each call should return the next index, cycling 0, 1, 2:

   ```bash
   curl "https://santa-cam-rotation.<your-subdomain>.workers.dev/next?o=ken&n=3"
   ```

5. Paste that URL into `index.html`, on the line near the top of the script:

   ```js
   const ROTATION_WORKER_URL = "https://santa-cam-rotation.<your-subdomain>.workers.dev";
   ```

   Commit and push to `main`. GitHub Pages republishes within a minute or two.
6. Test with `https://ironman288-spec.github.io/santa-cam/?o=ken&dry=1`. The **Rotation:** line should say the ornament's shared counter.

The Worker only allows browser requests from `https://ironman288-spec.github.io`. If the site moves to another domain, change `ALLOWED_ORIGIN` in `worker/worker.js` and redeploy.

## Hosting

GitHub Pages serves this repo's `main` branch (root). Files: `index.html` (the page), `schedule.json` (the video schedule, for reference), `generate-qr.py` and `requirements.txt` (QR helper), and `worker/` (the per-ornament rotation counter). Edit `index.html` to change the schedule, and Pages republishes within a minute or two.

## Schedule

Videos come from [Santa's Kindness](https://www.youtube.com/@santaskindness7429) playlists:

- Season 1: https://www.youtube.com/playlist?list=PLVYsmd_MGuBc
- Season 2: https://www.youtube.com/playlist?list=PLV2OEF_UeaQ0
- Season 3: https://www.youtube.com/playlist?list=PLDesWJkqZ9Pk

### Season 1

| Dec | Activity | A | B | C |
| ---: | --- | --- | --- | --- |
| 1 | Help With Someone Out Around Your Home | [A](https://www.youtube.com/watch?v=aHX1J5AOXSI) | [B](https://www.youtube.com/watch?v=wy3omDWbDaA) | [C](https://www.youtube.com/watch?v=zIeAaGbqafg) |
| 2 | Five Things You Like About Yourself List | [A](https://www.youtube.com/watch?v=nyA6hdtr_lQ) | [B](https://www.youtube.com/watch?v=HHK5mpLv4AA) | [C](https://www.youtube.com/watch?v=JaZmu8nESqM) |
| 3 | Silly Dance Day | [A](https://www.youtube.com/watch?v=1XancflZBMI) | [B](https://www.youtube.com/watch?v=NM-A9rxp6uk) | [C](https://www.youtube.com/watch?v=8SF1jY4_QkU) |
| 4 | Give Everyone A Great Big Hug Day | [A](https://www.youtube.com/watch?v=utTkHH0G2-Q) *(YouTube reported unavailable)* | [B](https://www.youtube.com/watch?v=7Kvj5dWEn-w) | [C](https://www.youtube.com/watch?v=evlPvDtxqDE) |
| 5 | Draw Favorite People | [A](https://www.youtube.com/watch?v=WA2uj-zE5Mk) | [B](https://www.youtube.com/watch?v=2C3KTCgJPtc) | [C](https://www.youtube.com/watch?v=b71ZJ7RUl7A) |
| 6 | Hide & Seek & Hug | [A](https://www.youtube.com/watch?v=zhgXAEYT12w) | [B](https://www.youtube.com/watch?v=SNWxg-NG9-g) | [C](https://www.youtube.com/watch?v=auAMcU08l6Q) |
| 7 | Call Someone And Tell Them You Love Them Day | [A](https://www.youtube.com/watch?v=JUUdYU-Qefk) | [B](https://www.youtube.com/watch?v=74XsELEXnqc) | [C](https://www.youtube.com/watch?v=44H7DeodIZs) |
| 8 | Play St. Nick Tac Toe | [A](https://www.youtube.com/watch?v=0RH2_dtI9yE) | [B](https://www.youtube.com/watch?v=Qum766Nuf5Q) | [C](https://www.youtube.com/watch?v=JaUuJbSBYNM) |
| 9 | Feed Your Favorite Animals | [A](https://www.youtube.com/watch?v=wIUSAu8pIYc) | [B](https://www.youtube.com/watch?v=6H17Ma98aPg) | [C](https://www.youtube.com/watch?v=SWZn_lHnMeU) |
| 10 | Extra Good Manners Day | [A](https://www.youtube.com/watch?v=ieKU8G61Wyo) | [B](https://www.youtube.com/watch?v=2jCjvkVc5VU) | [C](https://www.youtube.com/watch?v=5jyn_XqU6yI) |
| 11 | Draw Your Favorite Holiday Treat | [A](https://www.youtube.com/watch?v=ekfAvY3IP58) | [B](https://www.youtube.com/watch?v=JA4duXkxgmU) | [C](https://www.youtube.com/watch?v=HfDNn7VWob0) |
| 12 | Wrap A Present With Someone | [A](https://www.youtube.com/watch?v=KwNFy-sdQks) | [B](https://www.youtube.com/watch?v=GftSlA-KmGc) | [C](https://www.youtube.com/watch?v=Le7IJFUN5ik) |
| 13 | Give Everyone A Great Big Smile Day | [A](https://www.youtube.com/watch?v=aP0gdxBV6h8) | [B](https://www.youtube.com/watch?v=2Tgt9lOxSms) | [C](https://www.youtube.com/watch?v=H9vTrZsioMs) |
| 14 | Write A Thank You Note To Someone Special | [A](https://www.youtube.com/watch?v=ECsArAiff0Q) | [B](https://www.youtube.com/watch?v=rO99b_yTVNg) | [C](https://www.youtube.com/watch?v=yApXI_Q-j3M) |
| 15 | Play Along To Your Favorite Songs Day | [A](https://www.youtube.com/watch?v=HcV0EC8PxIk) | [B](https://www.youtube.com/watch?v=3XXTeOZIElU) | [C](https://www.youtube.com/watch?v=JrScqgMGSNM) |
| 16 | Make A Snack And Share It Day | [A](https://www.youtube.com/watch?v=mCxMcAmjUYM) | [B](https://www.youtube.com/watch?v=NnvEE2G3Czg) | [C](https://www.youtube.com/watch?v=uSsBWaF2pHI) |
| 17 | Snuggle Up And Watch A Xmas Movie Day | [A](https://www.youtube.com/watch?v=p4RdEuulvXg) | [B](https://www.youtube.com/watch?v=QebAYYtKglc) | [C](https://www.youtube.com/watch?v=D19XnCMy448) |
| 18 | Play St. Nick-Tionary | [A](https://www.youtube.com/watch?v=jL86x5OQSIw) | [B](https://www.youtube.com/watch?v=ytMM4Jybn_w) | [C](https://www.youtube.com/watch?v=O5x7JHKVqkg) |
| 19 | Make A Present For Someone | [A](https://www.youtube.com/watch?v=bE-WvLKrkLY) | [B](https://www.youtube.com/watch?v=GVc2VHrlWkU) | [C](https://www.youtube.com/watch?v=8wvuVQUdNgA) |
| 20 | Write A Short Kindness Story | [A](https://www.youtube.com/watch?v=g3S99z_YdeQ) | [B](https://www.youtube.com/watch?v=9gfi--V0UrM) | [C](https://www.youtube.com/watch?v=hPScT_a7QgI) |
| 21 | Exercise Together | [A](https://www.youtube.com/watch?v=SKnFS_BoAYE) | [B](https://www.youtube.com/watch?v=peTZRjF0AWA) | [C](https://www.youtube.com/watch?v=8g7P3RU8ZTs) |
| 22 | Make Paper Chain Ornaments Together | [A](https://www.youtube.com/watch?v=bdvewqGlUhk) | [B](https://www.youtube.com/watch?v=RCiNKUCDZlc) | [C](https://www.youtube.com/watch?v=3TPJ6xTKbSk) |
| 23–31 | Write About Your Favorite Acts Of Kindness | [A](https://www.youtube.com/watch?v=AdU6CDXEgcY) | *missing B* | [C](https://www.youtube.com/watch?v=u3F4o8XHbk0) |

### Season 2

| Dec | Activity | A | B | C |
| ---: | --- | --- | --- | --- |
| 1 | Make Messes Go Away Day | [A](https://www.youtube.com/watch?v=ucg7burzqN4) | [B](https://www.youtube.com/watch?v=GPBCe6q2jGs) | [C](https://www.youtube.com/watch?v=aEn0DQwphe4) |
| 2 | Say Something Nice to People Day | [A](https://www.youtube.com/watch?v=mQqKY_h-6OE) | [B](https://www.youtube.com/watch?v=j4GmXpaqogA) | [C](https://www.youtube.com/watch?v=evNn2B_SH9I) |
| 3 | Write A Kind Note To Someone Day | [A](https://www.youtube.com/watch?v=nGlI3FDxo6o) | [B](https://www.youtube.com/watch?v=suLUwe1yDuo) | [C](https://www.youtube.com/watch?v=3dR7V9qxKe8) |
| 4 | Sharing Is Caring Day | [A](https://www.youtube.com/watch?v=nIDatTaZPZo) | [B](https://www.youtube.com/watch?v=VAnf45VnjZE) | [C](https://www.youtube.com/watch?v=KfoxI0z_f4o) |
| 5 | Help Make a Meal Day | [A](https://www.youtube.com/watch?v=5oFDPqQlZrc) | [B](https://www.youtube.com/watch?v=TWEHbVjTXf8) | [C](https://www.youtube.com/watch?v=_whuj6G-hO8) |
| 6 | Write All The Ways You Were Kind | [A](https://www.youtube.com/watch?v=baNwmyHHS9w) | [B](https://www.youtube.com/watch?v=cfrDBrit4ds) | [C](https://www.youtube.com/watch?v=ghJsTY02_V8) |
| 7 | Donate Day | [A](https://www.youtube.com/watch?v=wl_HWIfTO9k) | [B](https://www.youtube.com/watch?v=niH03OLzflw) | [C](https://www.youtube.com/watch?v=svd_zuyVrgM) |
| 8 | Play Together Day | [A](https://www.youtube.com/watch?v=aN9VJBKzfMQ) | [B](https://www.youtube.com/watch?v=XECbO1eGal0) | [C](https://www.youtube.com/watch?v=8yTC4wcxCe8) |
| 9 | Please, Thank You And You're Welcome Day | [A](https://www.youtube.com/watch?v=mit57UjMFiQ) | [B](https://www.youtube.com/watch?v=dLDloekXfpo) | [C](https://www.youtube.com/watch?v=MtmXgq-Q-Ys) |
| 10 | Rock, Paper, Scissors and Hug Day | [A](https://www.youtube.com/watch?v=FIsSQzhcLHo) | [B](https://www.youtube.com/watch?v=Tt18fbc8REU) | [C](https://www.youtube.com/watch?v=LIRbFzuqJi4) |
| 11 | Give Someone a Smile Day | [A](https://www.youtube.com/watch?v=RKzyWdvif-w) | [B](https://www.youtube.com/watch?v=BOW1sQtyOh0) | [C](https://www.youtube.com/watch?v=Yc4NDAQ3FSE) |
| 12 | Ask People About Their Day Day | [A](https://www.youtube.com/watch?v=7f_cueRdnqY) | [B](https://www.youtube.com/watch?v=mO0iEVtKkzk) | [C](https://www.youtube.com/watch?v=M42g0odDf8g) |
| 13 | Read Books Together Day | [A](https://www.youtube.com/watch?v=nSS0RJGeJb4) | [B](https://www.youtube.com/watch?v=J6jy21f9PnE) | [C](https://www.youtube.com/watch?v=E_wKHSUeiuI) |
| 14 | Together Time Day | [A](https://www.youtube.com/watch?v=74xnAny4X08) | [B](https://www.youtube.com/watch?v=ohKktdugNH4) | [C](https://www.youtube.com/watch?v=cM2ioEtPF2I) |
| 15 | Make Christmas Cards for Someone Day | [A](https://www.youtube.com/watch?v=-Fia2VRny7I) | [B](https://www.youtube.com/watch?v=RJvCWFFJIwQ) | [C](https://www.youtube.com/watch?v=fMClHGjtRDU) |
| 16 | Help Someone Who Needs It Day | [A](https://www.youtube.com/watch?v=FFX0GQoK_9M) | [B](https://www.youtube.com/watch?v=lUZqt-jbMKk) | [C](https://www.youtube.com/watch?v=1H0Jl6pqekQ) |
| 17 | Find a Heart and Get a Hug | [A](https://www.youtube.com/watch?v=555SGMxT_aY) | [B](https://www.youtube.com/watch?v=zGN1_yvl4Gg) | [C](https://www.youtube.com/watch?v=GWKBoR3KOCc) |
| 18 | Tell Someone You Love Them Day | [A](https://www.youtube.com/watch?v=pC0k-PyDExk) | [B](https://www.youtube.com/watch?v=SEslseflAdM) | [C](https://www.youtube.com/watch?v=d0QYHMAelEw) |
| 19 | Draw A Picture For Someone Day | [A](https://www.youtube.com/watch?v=MLT4FrrTUt0) | [B](https://www.youtube.com/watch?v=EHQFRtZA5gE) | [C](https://www.youtube.com/watch?v=rRNKhyaxhYc) |
| 20 | Dance Party At The North Pole | [A](https://www.youtube.com/watch?v=udgHg74Frg8) | [B](https://www.youtube.com/watch?v=UNbkDa5ksNY) | [C](https://www.youtube.com/watch?v=etwgK3vrJ2Y) |
| 21 | Cookie Decorating Day | [A](https://www.youtube.com/watch?v=DunQRAP412A) | [B](https://www.youtube.com/watch?v=Lp5bCVTP9zE) | [C](https://www.youtube.com/watch?v=dZaL8MsL-SA) |
| 22 | Sing Christmas Carols Together Day | [A](https://www.youtube.com/watch?v=WXd-LFZKXv4) | [B](https://www.youtube.com/watch?v=vh-D5M6Uh-I) | [C](https://www.youtube.com/watch?v=ruDJDgrXSw8) |
| 23–31 | Be Kind To The World Around You | [A](https://www.youtube.com/watch?v=NT_zJM8Ls_U) *(YouTube reported unavailable)* | [B](https://www.youtube.com/watch?v=QmXFmsI8DC8) | *missing C* |

### Season 3

| Dec | Activity | A | B | C |
| ---: | --- | --- | --- | --- |
| 1 | Kindness Season Kickoff Day | [A](https://www.youtube.com/watch?v=Ml6qHTssb3s) | [B](https://www.youtube.com/watch?v=41IS0vUaelM) | [C](https://www.youtube.com/watch?v=5IQfCwJesnA) |
| 2 | Pick Up What Needs Picking Up Day | [A](https://www.youtube.com/watch?v=biEzdPi1T5I) | [B](https://www.youtube.com/watch?v=C6RZfEaX3w0) | [C](https://www.youtube.com/watch?v=9H5QkLKQ7Cc) |
| 3 | Write Kindness Sticky Notes Day | [A](https://www.youtube.com/watch?v=aPRtok1yFsY) | [B](https://www.youtube.com/watch?v=iP5AvwhOg8M) | [C](https://www.youtube.com/watch?v=3Z7lcrlFBOo) |
| 4 | Sing Along Sing Pong Day | [A](https://www.youtube.com/watch?v=RkzBk9D2s6E) | [B](https://www.youtube.com/watch?v=M8EcysVKPoc) | [C](https://www.youtube.com/watch?v=Gj---bdsbss) |
| 5 | Kindness Snowball Fight | [A](https://www.youtube.com/watch?v=v5Jf_WJawYU) | [B](https://www.youtube.com/watch?v=yaN3ITJEMRs) | [C](https://www.youtube.com/watch?v=zX1deQ0DKs0) |
| 6 | Good Manners Goodies Day | [A](https://www.youtube.com/watch?v=1d4fwuB6MT0) | [B](https://www.youtube.com/watch?v=97-cUjtz1s4) | [C](https://www.youtube.com/watch?v=srG2Db3f_Jg) |
| 7 | Decorate Together Day | [A](https://www.youtube.com/watch?v=-4MMaJnFpGQ) | [B](https://www.youtube.com/watch?v=xSYJake81YU) | [C](https://www.youtube.com/watch?v=rPaBbZ4cMNY) |
| 8 | Love You More Than Day | [A](https://www.youtube.com/watch?v=Fcro4-7ibdQ) | [B](https://www.youtube.com/watch?v=4JkZnhVH_tI) | [C](https://www.youtube.com/watch?v=b4UXgQQDkkw) |
| 9 | Count How Many Hugs You Can Give Day | [A](https://www.youtube.com/watch?v=t6J4DFCNzw8) | [B](https://www.youtube.com/watch?v=UfHps3-kk0Q) | [C](https://www.youtube.com/watch?v=Kda1azFQ4Xw) |
| 10 | Make Video Calls Day | [A](https://www.youtube.com/watch?v=zsSzaUvMxMI) | [B](https://www.youtube.com/watch?v=unY4KgSbwYY) | [C](https://www.youtube.com/watch?v=Slzey5Vkh-w) |
| 11 | Text The People You Love Day | [A](https://www.youtube.com/watch?v=XZusyUQiap4) | [B](https://www.youtube.com/watch?v=BU_iFCM84S0) | [C](https://www.youtube.com/watch?v=im4SnnGK6JE) |
| 12 | Pick a Song and Dance Along Day | [A](https://www.youtube.com/watch?v=tEgQisCPScU) | [B](https://www.youtube.com/watch?v=T11Bnz7oZbo) | [C](https://www.youtube.com/watch?v=-JEgdax26kw) |
| 13 | Make Kindness Movies | [A](https://www.youtube.com/watch?v=LCdx4FTCpfA) | [B](https://www.youtube.com/watch?v=3a4Lgj1IO0Y) | [C](https://www.youtube.com/watch?v=7UHUJ0_8paw) |
| 14 | Make Kindness Flowers Day | [A](https://www.youtube.com/watch?v=zfT40UZlVV8) | [B](https://www.youtube.com/watch?v=13pL4uXoqrk) | [C](https://www.youtube.com/watch?v=AcZ6ole9-Xg) |
| 15 | Smile All Day Day | [A](https://www.youtube.com/watch?v=eO94nGe1IzA) | [B](https://www.youtube.com/watch?v=btTXV3_TImQ) | [C](https://www.youtube.com/watch?v=eDF3Ez36gTE) |
| 16 | Take Care of Someone Time | [A](https://www.youtube.com/watch?v=_psGNS1IUVc) | [B](https://www.youtube.com/watch?v=ksuZi_SXXxc) | [C](https://www.youtube.com/watch?v=DqHeaKzdsnM) |
| 17 | Make Kind-y Canes | [A](https://www.youtube.com/watch?v=jTm9vYJj--o) | [B](https://www.youtube.com/watch?v=pp3hsyN9vH0) | [C](https://www.youtube.com/watch?v=S5ONP8DyTCI) |
| 18 | Hotter Colder Seek & Hug Day | [A](https://www.youtube.com/watch?v=Gl6jmDggyhc) | [B](https://www.youtube.com/watch?v=gFwJJP-Twc4) | [C](https://www.youtube.com/watch?v=8RJIrn4dROg) |
| 19 | Draw Pictures of You With Those You Love | [A](https://www.youtube.com/watch?v=8FDN8m0ou8g) | [B](https://www.youtube.com/watch?v=Q7NPAyMzwzY) | [C](https://www.youtube.com/watch?v=yhqMHp4EBoI) |
| 20 | Make Kindness Puppets Day | [A](https://www.youtube.com/watch?v=ddl83OLaP98) | [B](https://www.youtube.com/watch?v=ZFVaRUUBvVM) | [C](https://www.youtube.com/watch?v=RRsDegqHHjQ) |
| 21 | Be Kind To Yourself Day | [A](https://www.youtube.com/watch?v=05BrA-ZvX0Y) | [B](https://www.youtube.com/watch?v=WVmWvmNJTCQ) | [C](https://www.youtube.com/watch?v=gm4vC-u06Xc) |
| 22 | Make Kindness Bookmarks Day | [A](https://www.youtube.com/watch?v=_sSMdAtQ4iA) | [B](https://www.youtube.com/watch?v=Tyep-So3dvI) | [C](https://www.youtube.com/watch?v=loMxADpbcyU) |
| 23–31 | Be Kind Today, Tomorrow and The Whole Year Through | [A](https://www.youtube.com/watch?v=LVec2kqgdts) | *missing B* | *missing C* |

Outside December, the page does not redirect. It shows: “Santa is sleeping until December.”

