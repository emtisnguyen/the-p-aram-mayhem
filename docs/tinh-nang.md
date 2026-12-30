# Tính năng hiện có

Ghi lại cho khỏi quên dự án đang có gì. Bản chạy thật của nhóm là web space
riêng; repo này giữ bản tĩnh, code bot với tài liệu.

## Trang cộng đồng

- Hero cầu băng, giới thiệu nhóm, phần Đang giao tranh (ai đã link Riot ID
  đang trong trận ARAM/Mayhem: tướng, chế độ, map nếu xác định được, thời
  gian đã chơi, đồng đội cùng phòng; chưa đủ 25 game vẫn hiện, không stats;
  hết trận tự mất, trang tự tải lại dữ liệu mỗi phút), danh bạ thành viên +
  tiến độ, bảng phong độ theo winrate/KDA và lịch sử trận gần nhất, đọc từ
  `data/public.json` do bot đẩy lên. Chưa có dữ liệu thì để trống.
- Custom: nhập tên, phòng chờ, ghim người vào đội Xanh/Đỏ, chia ngẫu
  nhiên đủ hai đội (đã ghim thì không bị bốc lại), chia lại/xóa hết được.
- Thẻ profile (chỉ trên Discord, gõ `/profile`): Riot ID, tiến độ, ngày
  vào đội, huy hiệu; đủ 25 game mới hiện winrate, KDA, K/D/A trung bình,
  CS trung bình, tướng tủ, đồ hay lên, tổng thời gian chơi, mấy trận
  gần nhất kèm đồ/phép/lõi.
- Nhạc Custom: 32 bài nhạc chọn tướng / nhạc map ARAM chính thức (Apple
  Music preview của League of Legends Music, ~30 giây/bài nối tiếp ~16 phút,
  mở đầu Howling Abyss — Champion Select, bài hai Bridge of Progress), thẻ
  audio ẩn phát trong cú chạm vào mục Custom, rời mục dừng, hết bài tự
  chuyển, có nút Bài tiếp + tên bài đang phát + nút Âm thanh bật/tắt.
- Ảnh tướng/icon thật từ Data Dragon của Riot.

## Track & mốc thành viên

Chi tiết ở [co-che-track.md](co-che-track.md), tóm lại: chơi cùng đội là
được track, 5 game vào danh bạ (bot chào trong kênh), 25 game mở full stats
(bot DM riêng, không nhắn kênh chung), gõ `/profile` là bot trả thẻ.

Phần nối Discord cần bot token (để ở biến môi trường `DISCORD_TOKEN`,
không ghi vào repo) và Riot ID của từng người để đối chiếu lịch sử đấu.
Mấy cái này chưa có thật nên track tự động đầu-cuối chưa test được,
đừng tưởng nó chạy rồi nhé.

## Trong repo này

- `index.html`: bản tĩnh 1 file. Chia đội Custom, nhạc với tra build
  chạy thật; thành viên/phong độ/lịch sử đọc từ `data/public.json`,
  chưa có dữ liệu thì hiện trống, không bịa tên hay số liệu.
- `data/public.json`: bản dữ liệu công khai đã lọc cho trang đọc, bot tự
  đẩy lên qua GitHub API khi máy chạy bot có `GITHUB_TOKEN`. Chỉ người
  đủ 25 game đã link Riot ID mới có stats/lịch sử trong file; người đã
  link đang trong trận thì có tên ở phần live kể cả chưa đủ 25 game.
- `bot/discord_bot.py`: bot discord.py, `/profile` trả embed hồ sơ, mốc
  5 game chào trong kênh, mốc 25 game DM riêng, `/link` gắn Riot ID để
  tự quét trận, tra spectator-v5 (vn2) mỗi 90 giây cho `/ingame`/`/radar`
  với phần Đang giao tranh, `!track` để admin track tay test mốc. Token đọc từ
  `DISCORD_TOKEN`, hồ sơ lưu ở `bot/data/profiles.json` nên khởi động
  lại không mất.

## Chưa làm

- Cấp `GITHUB_TOKEN` thật cho máy chạy bot để dữ liệu tự lên trang
  (chưa cấp thì `/health` báo chưa bật, trang giữ bản trống).
- Test bot chạy thật đầu-cuối trong server của đội với token/khóa thật.
