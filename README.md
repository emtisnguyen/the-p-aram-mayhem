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
  trong đội/đang giao tranh/game đã ghi, danh bạ + tiến độ, bảng phong độ
  và lịch sử trận gần nhất; chưa có dữ liệu thì các mục đó để trống. Vào mục Custom là nhạc nền nổi lên: danh sách
  32 bài nhạc chọn tướng / nhạc map ARAM chính thức của League of Legends
  Music (Apple Music preview, mỗi bài ~30 giây nối tiếp nhau ~16 phút,
  mở đầu Howling Abyss — Champion Select rồi Bridge of Progress), hết bài
  tự chuyển, có nút Bài tiếp với dòng tên bài đang phát và nút Âm thanh
  bật/tắt, không hiện trình phát.
- `bot/discord_bot.py` — bot Discord với bộ lệnh slash hiện công khai
  trong kênh (xem được hồ sơ của nhau): hồ sơ/phong độ (`/profile`,
  `/card`, `/stats`, `/streak`, `/today`, `/records`), tra theo tướng/
  lõi/đồng đội (`/champion`, `/augments`, `/duo`, `/compare`), lịch sử
  đấu (`/history` lật trang chọn trận, `/detail` theo mã trận), trận
  đang chơi (`/ingame`, `/radar`), cả đội (`/leaderboard`, `/top`,
  `/danhba`), hệ thống (`/health`, `/tien-do`, `/ping`, `/help`) và
  `/link` gắn Riot ID để bot tự track trận ARAM/Mayhem mới qua Riot API.
  Sau mỗi lần ghi trận, link hoặc chạm mốc 5/25, bot xuất dữ liệu đã lọc
  cho trang công khai và đẩy `data/public.json` lên repo qua GitHub API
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
pip install "discord.py>=2.3"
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

`DISCORD_CHANNEL_ID` là kênh nhận thông báo thành viên mới (mốc 5 game),
lấy bằng cách bật Developer Mode trong Discord rồi chuột phải vào kênh →
Copy Channel ID. Không set thì bot nhắn ngay kênh đang gõ lệnh. Mốc
25 game không dùng kênh này, luôn DM riêng.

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
- `/compare <người 1> [người 2]` — so sánh hai người chơi, bỏ trống
  người thứ hai là so với chính mình.
- `/history [thành viên]` — lịch sử đấu, bấm lật trang và chọn một
  trận trong menu để xem báo cáo.
- `/detail [thành viên] [mã trận]` — báo cáo sau trận của mình hoặc của
  thành viên được tag; bỏ trống mã trận là trận mới nhất của người đó,
  chỉ kèm mã trận thì tra theo mã như trước.
- `/ingame [thành viên]` — trận đang chơi của một người (tướng, chế độ,
  map nếu xác định được, đã chơi bao lâu, đồng đội cùng phòng).
- `/radar` — mọi phòng ARAM/Mayhem đang chạy có thành viên đội.
- `/leaderboard [số người] [tiêu chí]` — bảng xếp hạng theo số game,
  winrate hoặc KDA.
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
mất. Test phần Riot API và xuất dữ liệu công khai bằng dữ liệu giả:
`python -m unittest bot/test_riot_track.py bot/test_public_export.py bot/test_live_games.py`.

## Ghi chú

Dự án cá nhân làm chơi cho vui, mọi người cùng vui là được. Không liên quan
tới Riot Games, ảnh tướng của Riot lấy qua Data Dragon.
