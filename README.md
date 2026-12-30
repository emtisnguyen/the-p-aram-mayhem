# The P-ARAM Mayhem

Trang nhà làm cho nhóm chơi ARAM. Ý tưởng đơn giản: cứ chơi cùng đội là được
track tự động, đủ **5 game** thành thành viên, đủ **25 game** mở full stats
(winrate, KDA, tướng tủ, lịch sử trận). Xem được cả trên web lẫn gõ
`!profile` trong Discord.

Bản chạy thật của nhóm là một web space riêng, repo này để bản tĩnh + code bot
+ tài liệu, ai muốn xem/chia sẻ/phát triển tiếp thì lấy ở đây.

## Có gì trong này

- `index.html` — trang tĩnh 1 file (HTML/CSS/JS thuần): hero cầu băng, lobby
  trận đang diễn ra (đồng hồ trận, Game ID, số trận hôm nay, huy hiệu LIVE),
  mục thành viên, bảng xếp hạng, thẻ hồ sơ (huy hiệu, ngày gia nhập, giờ
  chơi), lịch sử trận (lọc thắng/thua, tìm tướng, chi tiết K/D/A, CS, phép bổ
  trợ, trang bị, lõi nâng cấp) và phần **Custom 5vs5** chạy thật (nhập tên
  vào phòng chờ, ghim người vào Xanh/Đỏ, bấm chia đội bốc ngẫu nhiên đủ
  5 vs 5). Vào mục Custom là nhạc nền nổi lên: danh sách 32 bài nhạc chọn
  tướng / nhạc map ARAM chính thức của League of Legends Music (Apple Music
  preview, mỗi bài ~30 giây nối tiếp nhau ~16 phút, mở đầu Howling Abyss —
  Champion Select rồi Bridge of Progress), hết bài tự chuyển, có nút Bài
  tiếp với dòng tên bài đang phát và nút Âm thanh bật/tắt, không hiện trình
  phát.
- `bot/discord_bot.py` — bot Discord: `!profile [tên]` trả thẻ hồ sơ, chạm
  mốc 5/25 game thì tự nhắn thông báo.
- `docs/` — ghi lại tính năng với cơ chế track cho khỏi quên:
  [tinh-nang.md](docs/tinh-nang.md), [co-che-track.md](docs/co-che-track.md).

Ảnh tướng/icon lấy hết từ Data Dragon của Riot, không dùng ảnh AI.
Giao diện tự thiết kế riêng cho nhóm.

## Cơ chế 5 / 25 game

1. Vào chơi ARAM cùng đội trong server Discord của nhóm.
2. Mỗi game được track lại: thắng/thua, tướng, KDA, đồ đã lên.
3. Đủ 5 game → tự vào danh bạ thành viên, bot nhắn chào mừng.
4. Đủ 25 game (thêm 20) → mở full stats trên hồ sơ, bot báo luôn.
5. Gõ `!profile` trong Discord để xem thẻ của mình (hoặc `!profile <tên>`
   xem của người khác).

## Chạy thử trang tĩnh

Mở thẳng `index.html` bằng trình duyệt là được, hoặc:

```bash
python -m http.server 8000
# mở http://localhost:8000
```

Lưu ý nhỏ: bản tĩnh không có cơ sở dữ liệu nên lobby/thành viên/bảng xếp
hạng/hồ sơ/lịch sử trận đang để trạng thái trống rõ ràng (ghi rõ là mẫu/chưa
có dữ liệu, không bịa số). Dữ liệu người chơi thật lưu ở bản đầy đủ của nhóm;
bản công khai muốn hiện số thật thì cần nối cơ sở dữ liệu ngoài. Phần chia
đội 5vs5 với nhạc Custom thì dùng thật được ngay. Ảnh tướng tải từ CDN của
Riot nên cần mạng mới hiện.

## Chạy bot

Cần Python 3.10+, tạo bot ở Discord Developer Portal và bật
**Message Content Intent**.

```bash
pip install "discord.py>=2.3"
export DISCORD_TOKEN="token-cua-bot"          # Windows: set DISCORD_TOKEN=...
export DISCORD_CHANNEL_ID="123456789012345678" # tùy chọn: kênh nhận thông báo mốc
python bot/discord_bot.py
```

Token để ở biến môi trường, đừng ghi thẳng vào code rồi push lên nhé.

Lệnh: `!profile`, `!profile <tên>`, với `!track <tên> <W|L> [k d a] [tướng]`
(admin, để track tay test mốc 5/25).

Bot hiện giữ dữ liệu trong RAM, tắt là mất, chưa nối Riot API/DB. Sau này nối
dữ liệu thật thì sửa `get_profile()` với `add_game()` trong
`bot/discord_bot.py` là đủ, phần lệnh giữ nguyên.

## Ghi chú

Dự án cá nhân làm chơi cho vui, mọi người cùng vui là được. Không liên quan
tới Riot Games, ảnh tướng của Riot lấy qua Data Dragon.
