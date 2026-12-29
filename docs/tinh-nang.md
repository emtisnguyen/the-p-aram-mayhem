# Tính năng hiện có — The P-ARAM Mayhem

Tài liệu này liệt kê những gì dự án hiện có. Phần chạy trực tiếp của cộng đồng
là một web space; repo này chứa bản trang tĩnh tái hiện trang chủ, khung bot
Discord và tài liệu mô tả để đưa toàn bộ dự án lên GitHub.

## 1. Trang cộng đồng (web space chạy trực tiếp)

- Trang chủ cộng đồng ARAM với hero cầu băng, giới thiệu nhóm.
- Mục thành viên (danh bạ) và bảng xếp hạng theo tỉ lệ thắng / KDA.
- Custom 5vs5: nhập tên, phòng chờ, cố định người vào đội Xanh/Đỏ, chia đội 5vs5.
- Thẻ profile thành viên: tỉ lệ thắng, KDA, K/D/A trung bình, tướng tủ,
  dãy trận gần nhất, trang bị đã lên trong lịch sử trận (hiển thị kèm chỉ số khi di chuột).
- Ảnh tướng và icon thật từ Data Dragon / wiki của Riot — không dùng ảnh AI.

## 2. Cơ chế track & mốc thành viên

Chi tiết ở [`co-che-track.md`](co-che-track.md). Tóm tắt:

1. Người chơi tham gia trận ARAM cùng đội trong server Discord.
2. Hệ thống tự ghi track từng game: người chơi, thắng/thua, tướng, KDA, trang bị đã lên.
3. Đủ **5 game**: tự thêm vào danh bạ thành viên, bot Discord nhắn thông báo.
4. Đủ **25 game** (thêm 20 game): mở stats đầy đủ trên hồ sơ, bot Discord nhắn thông báo.
5. Lệnh profile trên Discord trả thẻ gồm tỉ lệ thắng, KDA, K/D/A trung bình,
   tướng tủ và dãy trận gần nhất.

Liên kết Discord gồm webhook (bot gửi thông báo và thẻ profile vào kênh của đội),
bot token riêng tùy chọn (gõ lệnh trực tiếp trong kênh), và Riot ID gắn một lần
cho mỗi thành viên để đối chiếu lịch sử đấu. Webhook/Riot ID thật chưa được cung
cấp nên phần nhắn tin/track qua Discord chưa kiểm chứng đầu-cuối.

## 3. Bản trang tĩnh trong repo này (`index.html`)

Bản HTML/CSS/JS thuần trong một file, mở trực tiếp bằng trình duyệt, tái hiện
trang chủ với thiết kế gốc riêng:

- Hero cầu băng ARAM với ảnh tướng thật từ Data Dragon CDN.
- Mục cơ chế 5/25 game, mục thành viên và bảng xếp hạng — để trống/mẫu ghi rõ
  là mẫu vì bản tĩnh chưa nối dữ liệu thật, không bịa dữ liệu thành viên.
- Custom 5vs5 hoạt động thật bằng JS: nhập tên vào phòng chờ, cố định đội
  Xanh/Đỏ (người đã cố định không bị bốc lại), chia ngẫu nhiên đủ 5vs5,
  chia lại, xóa hết, điền 10 tên mẫu để thử.
- Thẻ profile mẫu trống.

## 4. Bot Discord trong repo này (`bot/discord_bot.py`)

Khung bot viết bằng discord.py:

- Lệnh `!profile [tên]` trả thẻ embed: tỉ lệ thắng, KDA, K/D/A trung bình,
  tướng tủ (kèm icon Data Dragon), dãy trận gần nhất, trạng thái mốc.
- Thông báo mốc 5 game (thêm thành viên) và 25 game (mở stats) bằng embed.
- Lệnh khung `!track` (quản trị) để thử cơ chế mốc; bản thật sẽ tự ghi track
  từ lịch sử đấu khi nối dữ liệu.
- Đọc token từ biến môi trường `DISCORD_TOKEN`, kênh thông báo tùy chọn qua
  `DISCORD_CHANNEL_ID`. Code không chứa token thật; dữ liệu hiện để trong bộ
  nhớ và rỗng khi khởi động, sẵn sàng thay bằng DB / Riot API.

## 5. Chưa làm / chờ dữ liệu thật

- Nối dữ liệu thành viên thật vào trang tĩnh và bot (DB / Riot API).
- Webhook Discord và Riot ID của thành viên để track tự động đầu-cuối.
- Kiểm chứng bot chạy thật trong server Discord của đội.
