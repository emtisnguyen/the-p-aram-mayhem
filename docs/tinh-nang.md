# Tính năng hiện có

Ghi lại cho khỏi quên dự án đang có gì. Bản chạy thật của nhóm là web space
riêng; repo này giữ bản tĩnh, code bot với tài liệu.

## Trang cộng đồng

- Hero cầu băng, giới thiệu nhóm, danh bạ thành viên, bảng xếp hạng theo
  winrate/KDA.
- Custom 5vs5: nhập tên, phòng chờ, ghim người vào đội Xanh/Đỏ, chia ngẫu
  nhiên đủ 5 vs 5 (đã ghim thì không bị bốc lại), chia lại/xóa hết được.
- Thẻ profile: winrate, KDA, K/D/A trung bình, tướng tủ, mấy trận gần nhất,
  đồ đã lên trong lịch sử trận (di chuột xem chỉ số), huy hiệu, ngày gia
  nhập, giờ chơi.
- Lobby trận đang diễn ra: đồng hồ trận, Game ID, số trận hôm nay, huy hiệu
  LIVE. Lịch sử trận lọc thắng/thua, tìm theo tên tướng, chi tiết từng trận
  gồm K/D/A, CS, phép bổ trợ, trang bị, lõi nâng cấp.
- Nhạc Custom: 32 bài nhạc chọn tướng / nhạc map ARAM chính thức (Apple
  Music preview của League of Legends Music, ~30 giây/bài nối tiếp ~16 phút,
  mở đầu Howling Abyss — Champion Select, bài hai Bridge of Progress), thẻ
  audio ẩn phát trong cú chạm vào mục Custom, rời mục dừng, hết bài tự
  chuyển, có nút Bài tiếp + tên bài đang phát + nút Âm thanh bật/tắt.
- Ảnh tướng/icon thật từ Data Dragon của Riot, không xài ảnh AI.

## Track & mốc thành viên

Chi tiết ở [co-che-track.md](co-che-track.md), tóm lại: chơi cùng đội là
được track, 5 game vào danh bạ, 25 game mở full stats, bot Discord báo mốc
và trả thẻ khi gõ `!profile`.

Phần nối Discord cần webhook (bot gửi thông báo/thẻ profile vào kênh đội),
bot token nếu muốn gõ lệnh trực tiếp, và Riot ID của từng người để đối chiếu
lịch sử đấu. Mấy cái này chưa có thật nên track tự động đầu-cuối chưa test
được, đừng tưởng nó chạy rồi nhé.

## Trong repo này

- `index.html`: bản tĩnh 1 file, mở bằng trình duyệt là xem được. Chia đội
  5vs5 với nhạc Custom chạy thật; lobby/thành viên/xếp hạng/hồ sơ/lịch sử
  trận là mẫu trống vì bản tĩnh không có cơ sở dữ liệu, không bịa tên hay số
  liệu. Dữ liệu người chơi lưu ở bản đầy đủ; bản công khai muốn hiện số thật
  thì cần cơ sở dữ liệu ngoài.
- `bot/discord_bot.py`: bot discord.py, `!profile` trả embed hồ sơ, thông
  báo mốc 5/25, `!track` để admin track tay test mốc. Token đọc từ
  `DISCORD_TOKEN`, dữ liệu để trong RAM nên khởi động lại là trống.

## Chưa làm

- Nối dữ liệu thật (DB/Riot API) cho trang tĩnh và bot.
- Webhook + Riot ID thật để track tự động.
- Test bot chạy thật trong server của đội.
