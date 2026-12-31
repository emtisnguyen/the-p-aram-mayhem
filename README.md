# The P-ARAM Mayhem

Trang nhà làm cho nhóm chơi ARAM. Ý tưởng đơn giản: cứ chơi cùng đội là được
track tự động, đủ **5 game** thành thành viên, đủ **25 game** mở full stats
(winrate, KDA, tướng tủ, lịch sử trận). Thẻ hồ sơ xem trong Discord bằng
lệnh `/profile`.

Bản chạy thật của nhóm là một web space riêng, repo này để bản tĩnh + code bot
+ tài liệu, ai muốn xem/chia sẻ/phát triển tiếp thì lấy ở đây.

## Có gì trong này

- `index.html` — trang tĩnh 1 file (HTML/CSS/JS thuần), menu chỉ còn
  **Trang chủ / Custom**. Trang chủ có hero cầu băng với 5 checkpoint:
  Giao tranh, Phong độ, Danh bạ, Tin cầu băng, Build đồ & lõi Mayhem
  (tra core build/lõi cho 173 tướng, patch 26.24). Phần **Custom** chạy
  thật: nhập tên vào phòng chờ, ghim người vào Xanh/Đỏ, bấm chia đội bốc
  ngẫu nhiên đủ hai đội. Trang đọc `data/public.json` để hiện số người
  trong đội/đang giao tranh/game đã ghi, bảng phong độ và lịch sử trận
  gần nhất; chưa có dữ liệu thì các mục đó để trống. **Danh bạ** là lưới
  thẻ thành viên: banner + avatar Discord (chưa có banner thì nền tướng
  tủ thật từ Riot), tên, @username, Riot ID, nhãn Đang cày vào đội/
  Thành viên/Full stats/Đang trên cầu, thanh tiến độ mốc 5 và 25, ngày
  gia nhập, bấm Xem hồ sơ mở panel chi tiết; có tìm kiếm theo tên/
  @username/Riot ID, lọc Tất cả/Đã link/Thành viên/Full stats, sắp xếp
  Mới gia nhập/Tiến độ/Tên, đổi lưới/danh sách và phân trang 12 người. Vào mục Custom là nhạc nền nổi lên: một bài
  full Howling Abyss — Champion Select (bản Updated Client) phát lặp,
  rời mục thì dừng, có dòng tên bài đang phát, thanh chỉnh âm lượng nhớ
  mức đã chỉnh và nút Âm thanh bật/tắt, không hiện trình phát.
- `bot/discord_bot.py` + `bot/the_anh.py` — bot Discord với bộ lệnh slash
  hiện công khai trong kênh (xem được hồ sơ của nhau): hồ sơ/phong độ
  (`/profile`, `/card`, `/stats`, `/streak`, `/today`, `/records`), tra
  theo tướng/lõi/đồng đội (`/champion`, `/augments`, `/duo`), thẻ ảnh
  đối đầu theo cửa sổ 20/50/100 trận (`/compare`), lịch sử đấu
  (`/history` 5 trận/trang, Trước/Làm mới/Tiếp, chọn trận xem thẻ),
  thẻ báo cáo sau trận kèm menu Phân tích trận đấu (`/detail`: tổng
  quan, MVP & ACE, sát thương gây ra/gánh chịu, vàng, so sánh hai đội,
  lõi nâng cấp, thẻ riêng từng người), trận đang chơi (`/ingame`,
  `/radar` thẻ phòng live chọn trận chụp snapshot hai đội 5v5), thẻ
  xếp hạng top 5 chọn bảng phong độ/chỉ số/sát thương và cửa sổ trận
  (`/leaderboard`), cả đội (`/top`, `/danhba`), hệ thống (`/health`,
  `/tien-do`, `/ping`, `/help`) và `/link` gắn Riot ID để bot tự track
  trận ARAM/Mayhem mới qua Riot API. Thẻ ảnh cần Pillow (xem
  `requirements.txt`); thiếu Pillow bot tự gửi bản chữ, không chết.
  Sau mỗi lần ghi trận, link hoặc chạm mốc 5/25, bot xuất dữ liệu đã lọc
  cho trang công khai và đẩy `data/public.json` lên repo qua GitHub API.
  Bot cũng ghi lại tên hiển thị/@username/avatar/banner/màu nhấn Discord
  của người đã track mỗi khi thấy họ (khởi động thì quét + fetch một lượt)
  để thẻ danh bạ có ảnh thật; restart bot là avatar/banner mới hiện ra
  nếu máy chạy bot có `GITHUB_TOKEN`; chưa có token thì bỏ qua, bot vẫn
  chạy bình thường.
  Đủ 5 game bot chào mừng trong kênh, đủ 25 game bot **DM riêng** cho
  người đó (không nhắn kênh chung). Lệnh nào chưa có dữ liệu thì bot
  báo chưa có, không bịa số.
- `docs/` — ghi lại tính năng với cơ chế track cho khỏi quên:
  [tinh-nang.md](docs/tinh-nang.md), [co-che-track.md](docs/co-che-track.md).

Ảnh tướng/icon lấy hết từ Data Dragon của Riot. Giao diện tự thiết kế
riêng cho nhóm.

## Cơ chế 5 / 25 game

1. Vào chơi ARAM cùng đội trong server Discord của nhóm.
2. Mỗi game được track lại: thắng/thua, tướng, KDA, CS, đồ đã lên.
3. Đủ 5 game → tự vào danh bạ thành viên, bot nhắn chào mừng trong kênh.
4. Đủ 25 game (thêm 20) → mở full stats trên hồ sơ, bot DM riêng báo mốc,
   không đăng lên kênh chung. Trước mốc này thẻ chỉ hiện tiến độ.
5. Gõ `/profile` trong Discord để xem thẻ của mình, hoặc `/profile` rồi
   chọn một thành viên để xem thẻ của người đó. Chưa liên kết Riot ID
   thì chưa hiện stats.

## Chạy thử trang tĩnh

Mở thẳng `index.html` bằng trình duyệt là được, hoặc:

```bash
python -m http.server 8000
# mở http://localhost:8000
```

Lưu ý nhỏ: mở thẳng file bằng trình duyệt thì phần đọc
`data/public.json` có thể bị chặn, chạy `python -m http.server` như trên
là xem được. File trong repo hiện là bản trống (0 người, 0 game) cho tới
khi bot đẩy dữ liệu thật lên; trang không bịa tên hay số liệu. Phần chia
đội Custom, nhạc với tra build dùng thật được ngay. Ảnh tướng tải từ CDN
của Riot nên cần mạng mới hiện.

## Mời bot vào server

1. Vào [Discord Developer Portal](https://discord.com/developers/applications),
   bấm **New Application**, đặt tên bot rồi tạo.
2. Vào mục **Bot** → **Add Bot**. Kéo xuống bật **Server Members Intent**
   và **Message Content Intent** (lệnh track tay của admin cần đọc tin nhắn),
   rồi bấm **Save Changes**.
3. Vẫn ở mục **Bot**, bấm **Reset Token** để lấy token. Token này là mật khẩu
   của bot: chỉ để ở biến môi trường trên máy chạy bot (mục dưới),
   **tuyệt đối không ghi vào code, README hay commit lên repo**. Lỡ lộ thì
   vào đây Reset Token lại ngay. Webhook cũng vậy, không đưa vào repo.
4. Vào **OAuth2 → URL Generator**, tick scope `bot` và
   `applications.commands` (scope thứ hai để có slash command `/profile`).
   Ở phần Bot Permissions tick: **View Channels**, **Send Messages**,
   **Embed Links**, **Read Message History**.
5. Copy link ở cuối trang, mở link đó, chọn server của nhóm, bấm
   **Authorize**. Bot vào server là xong phần mời.

## Chạy bot

Cần Python 3.10+. Cài thư viện rồi nhập token qua biến môi trường —
mỗi lần mở terminal mới phải set lại, token không nằm trong repo:

```bash
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
$env:DISCORD_TOKEN = "dan-token-cua-bot-vao-day"
$env:DISCORD_CHANNEL_ID = "123456789012345678"  # tùy chọn, xem dưới
python bot/discord_bot.py
```

Windows (Command Prompt):

```bat
set DISCORD_TOKEN=dan-token-cua-bot-vao-day
python bot/discord_bot.py
```

macOS / Linux:

```bash
export DISCORD_TOKEN="dan-token-cua-bot-vao-day"
export DISCORD_CHANNEL_ID="123456789012345678"  # tùy chọn, xem dưới
python bot/discord_bot.py
```

Muốn bot tự track trận thì thêm khóa Riot API (lấy ở
[developer.riotgames.com](https://developer.riotgames.com), khóa dev hết
hạn sau 24 giờ) vào `.env` cùng chỗ với token:

```
RIOT_API_KEY=dan-khoa-riot-vao-day
```

Chưa set khóa thì bot vẫn chạy bình thường, chỉ là `/link` với quét trận
tự động tạm tắt, `/health` sẽ báo chưa có khóa. Có khóa rồi, mỗi người gõ
`/link Tên#TAG` một lần, bot tự quét trận ARAM/Mayhem mới của người đó
mỗi 3 phút (chỉnh bằng `RIOT_POLL_MINUTES` trong `.env`) rồi ghi vào hồ
sơ: thắng/thua, tướng, KDA, CS, đồ, lõi nếu có, sát thương, chống chịu,
đồng đội, mã trận, giờ chơi. Trận chơi trước lúc link không tính vào mốc
5/25, trận đã ghi không ghi trùng. Lưu ý nhỏ: ARAM thường lấy được qua
Riot API, còn ARAM Mayhem Riot chưa mở cho API công khai (thường trả
403) — bot vẫn hỏi cả hai, Riot mở lúc nào là track được lúc đó.

Muốn số liệu của bot tự lên trang công khai thì cấp thêm token GitHub
cho bot. Token này chỉ cần quyền ghi đúng một file dữ liệu trong repo
này, làm theo các bước sau:

1. Vào GitHub → **Settings** → **Developer settings** → **Personal access
   tokens** → **Fine-grained tokens** → **Generate new token**.
2. **Resource owner** chọn `emtisnguyen`, **Repository access** chọn
   **Only select repositories** rồi chọn `the-p-aram-mayhem`.
3. Ở **Repository permissions**, mục **Contents** chọn **Read and write**.
   Các quyền còn lại để nguyên mặc định. Chọn thời hạn token tùy ý, hết
   hạn thì tạo token mới dán lại.
4. Bấm **Generate token**, copy token rồi dán vào `.env` trên máy chạy
   bot, cùng chỗ với token Discord/khóa Riot:

   ```
   GITHUB_TOKEN=dan-token-github-vao-day
   ```

5. Khởi động lại bot rồi gõ `/health` trong Discord. Mục **Trang công
   khai** báo "Đã bật" và có giờ đẩy gần nhất là xong; trang GitHub Pages
   sẽ tự cập nhật theo file `data/public.json` mới.

Token GitHub cũng là mật khẩu: không gửi vào chat, không ghi vào code
hay commit lên repo, lỡ lộ thì vào GitHub thu hồi (revoke) ngay. Chưa set
`GITHUB_TOKEN` thì bot bỏ qua bước đẩy dữ liệu, `/health` báo chưa bật,
các lệnh Discord vẫn chạy như thường. Có token rồi, mỗi lần ghi trận,
link Riot ID, chạm mốc 5/25 hoặc có người vào/ra trận đang chơi, bot tự
đẩy lại `data/public.json` (mấy thay đổi sát nhau gộp thành một commit,
dữ liệu không đổi thì không commit thừa). File công khai chỉ có thành
viên đủ 5 game, tiến độ của mọi người, stats/lịch sử của người đủ 25 game
đã link Riot ID, và danh sách người đã link đang trong trận (tướng, chế
độ, map nếu rõ, giờ bắt đầu, đồng đội cùng phòng — không stats) —
không có puuid, Discord ID hay token nào trong đó.

`DISCORD_CHANNEL_ID` là kênh nhận thông báo thành viên mới (mốc 5 game)
và thông báo trận live mới: bot thấy trận mới của người đã link là báo
một lần "Đã track game đấu VN2_... lúc HH:MM (GMT+7)" kèm snapshot hai
đội vào kênh này, chống trùng theo mã trận kể cả khi bot restart giữa
trận. Lấy ID bằng cách bật Developer Mode trong Discord rồi chuột phải
vào kênh → Copy Channel ID. Chưa set thì bot không báo trận mới vào
kênh (chỉ hiện ở `/radar`, `/health` báo rõ), còn chào thành viên mới
thì nhắn ngay kênh đang gõ lệnh. Mốc 25 game không dùng kênh này, luôn
DM riêng.

Dự đoán vui chỉ mở ở trận custom ARAM (spectator-v5 trả
`gameType=CUSTOM_GAME`), tuyệt đối không mở cho ARAM thường/Mayhem
matchmaking: thông báo trận custom trong kênh trên kèm nút chọn đội
thắng và menu chọn MVP trong 10 người của snapshot; chưa cấu hình kênh
thì chọn snapshot trận custom trong `/radar` cũng mở được. Mỗi người một
phiếu, đổi được trước khi khóa — khóa sau 2 phút từ lúc mở hoặc khi đồng
hồ trận qua 5 phút, mốc nào tới trước. Đúng đội thắng +10 điểm vui, đúng
MVP +20, đúng cả hai cộng thêm chuỗi dự đoán; người đứng đầu toàn thời
gian từ 30 điểm mang danh hiệu Nhà tiên tri cầu băng trong `/profile`.
Match-v5 với khóa thường không trả kết quả custom (lịch sử custom cần
người chơi đồng ý qua RSO hoặc tournament code) nên bot không tự chốt:
trận xong, người đã link có mặt trong trận custom đó hoặc quản trị vào
`/du-doan-mo` chốt đội thắng + MVP theo bảng cuối trận, bot ghi rõ người
chốt, trả điểm một lần theo mã trận kể cả khi restart, rồi đăng kết quả
vào kênh thông báo một lần. Trận remake thì hủy dự đoán ở cùng menu.
Custom không tính vào mốc 5/25, không vào stats và không xuất ra trang
công khai.

Chạy trên Wispbyte (gói free hiện tại): repo có sẵn `requirements.txt`
ở gốc và trong `bot/` (discord.py + Pillow). Nếu panel Wispbyte có mục
cài packages/requirements thì trỏ vào file đó; nếu startup command tự
chạy `pip install` thì thêm `Pillow` vào cùng chỗ với discord.py, ví dụ
`pip install "discord.py>=2.3" "Pillow>=10.0"`. Cài xong khởi động lại
bot và gõ `/health` kiểm tra dòng "Thẻ ảnh" đã bật chưa. Chưa cài được
Pillow thì bot vẫn chạy bình thường, các lệnh thẻ gửi bản chữ thay ảnh.

Bot online thì gõ `/help` trong server là thấy hết lệnh. Mọi lệnh xem
thông tin/lịch sử/stats đều hiện công khai trong kênh (không ephemeral),
tag thêm thành viên để xem của người khác được, bỏ trống là xem của
mình. Chỉ `/link` trả riêng cho người gõ lệnh:

- `/link <Tên#TAG>` — gắn Riot ID, bot tự track trận mới từ lúc đó
  (trả riêng, không hiện trong kênh).
- `/profile [thành viên]` — thẻ hồ sơ đầy đủ.
- `/card [thành viên]` — thẻ gọn kèm tướng thường dùng.
- `/stats [thành viên]` — phong độ mùa (winrate, KDA, CS, tướng tủ).
- `/streak [thành viên]` — chuỗi thắng/thua hiện tại và dài nhất.
- `/today [thành viên]` — tổng kết các trận hôm nay theo giờ GMT+7.
- `/records [thành viên]` — kỷ lục sát thương/chống chịu một trận.
- `/champion <tướng> [thành viên] [số trận]` — thống kê một tướng,
  tính trên tối đa 100 trận gần nhất.
- `/augments [thành viên]` — lõi thường chọn kèm tỉ lệ thắng theo lõi.
- `/duo [thành viên]` — đồng đội hay chơi cùng kèm tỉ lệ thắng chung.
- `/compare <người 1> [người 2] [cửa sổ]` — thẻ ảnh đối đầu hai người
  theo 20/50/100 trận gần nhất của mỗi người (số trận thực tế, tỉ lệ
  thắng, KDA, thanh so sánh sát thương/chống chịu/vàng/hạ gục/hỗ trợ/
  CS/mũ poro/cầu tuyết trúng), đổi cửa sổ ở menu dưới thẻ. Bỏ trống
  người thứ hai là so với chính mình.
- `/history [thành viên]` — lịch sử đấu 5 trận/trang, nút
  Trước/Làm mới/Tiếp (Làm mới đọc dữ liệu mới nhất của hồ sơ), chọn một
  trận trong menu để xem thẻ báo cáo.
- `/detail [thành viên] [mã trận]` — thẻ báo cáo sau trận (splash tướng
  thật, đội thắng/thua, K/D/A, cấp, CS, sát thương/chống chịu/vàng kèm
  % tổng đội, lõi tiếng Việt kèm icon, trang bị icon thật) và menu
  Phân tích trận đấu: Tổng quan, MVP & ACE, Sát thương gây ra, Sát
  thương gánh chịu, Vàng kiếm được, So sánh hai đội, Lõi nâng cấp, thẻ
  riêng từng người trong trận. Bỏ trống mã trận là trận mới nhất, chỉ
  kèm mã trận thì tra theo mã. Trận track trước khi bot lưu snapshot
  đủ 10 người thì phần đội/MVP ghi rõ chưa có dữ liệu.
- `/ingame [thành viên]` — trận đang chơi của một người (tướng, chế độ,
  map nếu xác định được, đã chơi bao lâu, đồng đội cùng phòng).
- `/radar` — thẻ ảnh danh sách phòng ARAM/Mayhem đang chạy có người của
  đội (số phòng, chế độ, mã trận, đồng hồ trận hoặc "Đang xác minh",
  người đã link kèm tướng), menu chọn trận chụp snapshot hai đội 5v5
  (splash tướng thật, Riot ID, tướng, phép bổ trợ, đánh dấu người đội
  mình, mã trận VN, đồng hồ trận; cấp tài khoản chỉ hiện nếu spectator
  thật sự trả), nút Trước/Tiếp lật trang phòng.
- `/du-doan-mo` — trận custom ARAM đang mở Dự đoán vui kèm số phiếu hai
  đội, bỏ/đổi phiếu ngay tại đây; trận custom đã kết thúc thì người đã
  link trong trận hoặc quản trị chốt đội thắng + MVP bằng menu ở lệnh này.
- `/du-doan` — bảng điểm Dự đoán vui tuần này (thứ Hai–Chủ nhật, GMT+7)
  và toàn thời gian.
- `/leaderboard [bảng] [cửa sổ]` — thẻ xếp hạng top 5, lật trang, menu
  chọn bảng (Phong độ: tỉ lệ thắng/KDA; Chỉ số: tổng hạ gục, vua lên
  bảng, hỗ trợ, CS, vàng, mũ poro, cầu tuyết trúng; Sát thương: kỷ lục
  gây sát thương, kỷ lục chống chịu, tổng sát thương, tổng chống chịu)
  và cửa sổ 20/50/100 trận gần nhất của từng người.
- `/top` — bảng xếp hạng theo số game đã track.
- `/danhba` — danh sách thành viên kèm tiến độ.
- `/tien-do [thành viên]` — còn thiếu mấy game tới mốc 5/25.
- `/health` — tình trạng kết nối Discord, mùa hiện tại, lượng dữ liệu
  đã track và trạng thái đẩy dữ liệu lên trang công khai (set
  `ARAM_SEASON` trong `.env` để hiện tên mùa).
- `/ping` — kiểm tra bot còn sống không.
- `/help` — bảng lệnh.

Chưa đủ 25 game thì mấy lệnh tra stats/lịch sử chỉ hiện tiến độ, chưa
liên kết Riot ID thì không hiện stats. Riêng `/ingame` với `/radar`: ai đã
link Riot ID cũng hiện đang chơi kể cả chưa đủ 25 game, nhưng chỉ tướng/
chế độ/map/thời gian/đồng đội, không kèm stats nào. Còn `/augments`, `/duo`,
`/records`, `/detail` có số khi trận đã track có ghi lõi/đồng đội/sát
thương/mã trận — chưa có thì bot báo chưa có chứ không bịa. Lệnh phụ:
`!profile [@thành-viên]`, với `!track @thành-viên <W|L> [k d a] [tướng]`
(admin, track tay để test mốc 5/25).

Hồ sơ, link Riot ID với mã trận đã ghi lưu ở `bot/data/profiles.json`
trên máy chạy bot (đã gitignore, không lên repo), khởi động lại không
mất. Trận mới track lưu thêm vàng, cấp tướng, đội, snapshot đủ 10
người, mũ poro (`challenges.poroExplosions`) và cầu tuyết trúng
(`challenges.snowballsHit`) nếu Riot trả; tên lõi tiếng Việt lấy từ dữ
liệu game bản Việt qua CommunityDragon như trang web, thiếu thì hiện
"Lõi #id". Hồ sơ cũ vẫn đọc được, phần chưa có ghi rõ chưa có dữ liệu.
Test bằng dữ liệu giả:
`python -m unittest discover -s bot -p "test_*.py"`.
Tạo ảnh mẫu các thẻ bằng dữ liệu giả để xem bố cục:
`python bot/mau_the_anh.py` (xuất vào thư mục `mau-the-anh/`).

## Ghi chú

Dự án cá nhân làm chơi cho vui, mọi người cùng vui là được. Không liên quan
tới Riot Games, ảnh tướng của Riot lấy qua Data Dragon.
