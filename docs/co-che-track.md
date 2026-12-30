# Cơ chế track & mốc thành viên

Cách nhóm tính thành viên, đơn giản thôi:

1. Vào chơi ARAM cùng đội trong server Discord.
2. Mỗi game được track lại: thắng/thua, tướng, KDA, đồ đã lên.
3. Đủ **5 game** → tự vào danh bạ thành viên, bot nhắn chào mừng trong kênh.
4. Đủ **25 game** (thêm 20 game nữa) → mở full stats trên hồ sơ, bot DM
   riêng báo mốc, không nhắn kênh chung.
5. Gõ `/profile` trong Discord là bot trả thẻ: Riot ID, tiến độ, ngày vào
   đội, huy hiệu, và khi đã mở stats thì thêm winrate, KDA, K/D/A trung
   bình, CS trung bình, tướng tủ, đồ hay lên, tổng thời gian chơi, mấy
   trận gần nhất. Trước mốc 25 chỉ hiện tiến độ, chưa liên kết Riot ID
   thì chưa hiện stats.

## Nối với Discord cần gì

- **Bot token**: để bot trả `/profile`, chào thành viên mới và DM mốc 25.
  Code ở `bot/discord_bot.py`, token để ở biến môi trường `DISCORD_TOKEN`
  trên máy chạy bot, tuyệt đối không ghi vào repo. Cách mời bot với nhập
  token có trong README.
- **Riot ID**: mỗi người gõ `/link Tên#TAG` một lần, bot tra account-v1
  lấy puuid gắn với tài khoản Discord, rồi vài phút quét match-v5 (khu
  vực asia) một lần để ghi trận ARAM/Mayhem mới: thắng/thua, tướng, KDA,
  CS, đồ, lõi nếu có, sát thương, chống chịu, đồng đội, mã trận, giờ
  chơi. Trận chơi trước lúc link chỉ chốt để tránh ghi trùng, không tính
  vào mốc 5/25.
- **Khóa Riot API**: để ở `RIOT_API_KEY` trong `.env` trên máy chạy bot,
  tuyệt đối không ghi vào repo. Chưa có khóa thì bot vẫn chạy, `/link`
  với quét tự động tắt, `/health` báo chưa có khóa. Khóa dev hết hạn sau
  24 giờ, hết hạn thì tạo khóa mới dán lại.

Lưu ý: ARAM thường (queue 450) lấy được qua match-v5, còn ARAM Mayhem
(queue 2400) Riot chưa mở cho API công khai, thường trả 403. Bot vẫn
quét cả hai queue, gặp 403 thì bỏ qua trận đó, Riot mở lúc nào là track
được lúc đó. Hồ sơ lưu ở `bot/data/profiles.json` (gitignore) nên
restart không mất link, không ghi trùng trận.

## Đưa dữ liệu lên trang công khai

Hồ sơ gốc vẫn nằm ở `bot/data/profiles.json` trên máy chạy bot. Sau mỗi
lần ghi trận, link Riot ID hoặc chạm mốc 5/25, bot xuất một bản rút gọn
thành `data/public.json` rồi đẩy lên repo `emtisnguyen/the-p-aram-mayhem`
qua GitHub API để trang tĩnh đọc. Muốn bật thì set `GITHUB_TOKEN` trong
`.env` trên máy chạy bot (token fine-grained, chỉ chọn repo này, quyền
Contents: Read and write; cách tạo chi tiết trong README). Chưa có token
thì bot bỏ qua bước này và `/health` báo chưa bật.

Bản công khai chỉ gồm: tổng số, tiến độ của mọi người đã track, thành
viên đủ 5 game, và stats/lịch sử trận gần nhất của người đủ 25 game đã
link Riot ID. Người chưa đủ 25 hoặc chưa link chỉ hiện tiến độ. Puuid,
Discord ID và token không bao giờ vào file này.
