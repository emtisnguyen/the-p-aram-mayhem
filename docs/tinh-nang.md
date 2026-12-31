# Tính năng hiện có

Ghi lại cho khỏi quên dự án đang có gì. Bản chạy thật của nhóm là web space
riêng; repo này giữ bản tĩnh, code bot với tài liệu.

## Trang cộng đồng

- Hero cầu băng, giới thiệu nhóm, phần Đang giao tranh (ai đã link Riot ID
  đang trong trận ARAM/Mayhem: tướng, chế độ, map nếu xác định được, thời
  gian đã chơi, đồng đội cùng phòng; chưa đủ 25 game vẫn hiện, không stats;
  hết trận tự mất, trang tự tải lại dữ liệu mỗi phút), bảng phong độ theo
  winrate/KDA và lịch sử trận gần nhất, đọc từ `data/public.json` do bot
  đẩy lên. Chưa có dữ liệu thì để trống, không số mẫu.
- Danh bạ lưới thẻ thành viên: tổng thành viên/đã link/full stats/đang
  cày tính thật từ `public.json`; mỗi thẻ có banner Discord phủ đầu thẻ
  (chưa có thì nền tướng tủ thật từ Riot, không bịa ảnh người), avatar
  tròn, tên, @username/Riot ID, nhãn Đang cày vào đội/Thành viên/Full
  stats/Đang trên cầu, thanh tiến độ 5 + 25, ngày gia nhập và nút Xem
  hồ sơ mở panel chi tiết (đủ 25 + link mới có winrate/KDA/top tướng/đồ/
  lõi, dưới 25 chỉ tiến độ). Tìm theo tên/@username/Riot ID (không dấu
  cũng khớp), lọc Tất cả/Đã link/Thành viên/Full stats, sắp xếp Mới gia
  nhập/Tiến độ/Tên, đổi lưới/danh sách, phân trang 12 người/trang.
- Custom: nhập tên, phòng chờ, ghim người vào đội Xanh/Đỏ, chia ngẫu
  nhiên đủ hai đội (đã ghim thì không bị bốc lại), chia lại/xóa hết được.
- Thẻ profile (chỉ trên Discord, gõ `/profile`): Riot ID, tiến độ, ngày
  vào đội, huy hiệu; đủ 25 game mới hiện winrate, KDA, K/D/A trung bình,
  CS trung bình, tướng tủ, đồ hay lên, tổng thời gian chơi, mấy trận
  gần nhất kèm đồ/phép/lõi.
- Thẻ ảnh Discord (nền cầu băng teal/vàng riêng của đội, cần Pillow,
  thiếu thì bot gửi bản chữ): `/compare` đối đầu hai người theo cửa sổ
  20/50/100 trận gần nhất; `/leaderboard` top 5 lật trang, chọn bảng
  phong độ/chỉ số/sát thương và cửa sổ trận; `/history` 5 trận/trang
  với Trước/Làm mới/Tiếp và menu chọn trận; `/detail` thẻ post-game
  (splash/icon tướng thật, đội thắng/thua, K/D/A, cấp, CS, sát
  thương/chống chịu/vàng kèm % tổng đội, lõi tiếng Việt kèm icon,
  trang bị icon thật) + menu Phân tích trận đấu gồm Tổng quan,
  MVP & ACE, Sát thương gây ra, Sát thương gánh chịu, Vàng kiếm được,
  So sánh hai đội, Lõi nâng cấp và thẻ riêng từng người (10 người);
  `/radar` thẻ phòng live, chọn trận chụp snapshot hai đội 5v5, lật
  trang Trước/Tiếp. Trận cũ chưa có snapshot 10 người thì phần phân
  tích ghi rõ chưa có dữ liệu.
- Dự đoán vui trận custom (chỉ Discord): chỉ mở khi spectator-v5 trả
  `gameType=CUSTOM_GAME` với gameMode ARAM/KIWI, không mở cho ARAM
  thường/Mayhem matchmaking. Nút chọn đội thắng + menu chọn MVP trong
  snapshot ở thông báo trận custom hoặc khi chọn snapshot trong
  `/radar`; mỗi người một phiếu, đổi trước khi khóa (2 phút từ lúc mở
  hoặc đồng hồ trận qua 5 phút). Đúng đội +10 điểm vui, đúng MVP +20,
  đúng cả hai cộng chuỗi dự đoán; `/du-doan` bảng tuần/toàn thời gian,
  `/du-doan-mo` xem trận đang mở + số phiếu hai đội. Match-v5 khóa
  thường không trả kết quả custom nên người đã link trong trận hoặc
  quản trị chốt tay đội thắng + MVP trong `/du-doan-mo` sau trận, chống
  chốt/trả điểm trùng qua restart, kết quả đăng kênh thông báo một lần.
  Custom không tính mốc 5/25, không vào stats/trang công khai.
- Nhạc Custom: một bài full Howling Abyss — Champion Select (bản Updated
  Client) phát lặp bằng trình phát ẩn khi vào mục Custom, rời mục dừng,
  có tên bài đang phát + thanh chỉnh âm lượng nhớ mức đã chỉnh + nút Âm
  thanh bật/tắt.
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
- `bot/discord_bot.py` + `bot/the_anh.py`: bot discord.py, `/profile`
  trả embed hồ sơ, mốc 5 game chào trong kênh, mốc 25 game DM riêng,
  `/link` gắn Riot ID để tự quét trận, tra spectator-v5 (vn2) mỗi 90
  giây cho `/ingame`/`/radar` với phần Đang giao tranh, thấy trận live
  mới của người đã link mà `DISCORD_CHANNEL_ID` đã cấu hình thì báo một
  lần kèm snapshot vào kênh đó (chống trùng theo mã trận, nhớ qua
  restart), `!track` để admin track tay test mốc. Token đọc từ
  `DISCORD_TOKEN`, hồ sơ lưu ở `bot/data/profiles.json` nên khởi động
  lại không mất. `requirements.txt` (gốc repo và `bot/`) gồm discord.py
  + Pillow cho thẻ ảnh; `bot/mau_the_anh.py` tạo ảnh mẫu bằng dữ liệu
  giả để kiểm tra bố cục.

## Chưa làm

- Cấp `GITHUB_TOKEN` thật cho máy chạy bot để dữ liệu tự lên trang
  (chưa cấp thì `/health` báo chưa bật, trang giữ bản trống).
- Test bot chạy thật đầu-cuối trong server của đội với token/khóa thật.
