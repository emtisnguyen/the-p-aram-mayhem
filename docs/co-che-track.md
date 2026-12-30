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
- **Riot ID**: mỗi người gắn một lần để đối chiếu lịch sử đấu.

Bot token với Riot ID thật chưa có nên phần track tự động chưa chạy đầu-cuối
được. Hiện bot mới track tay bằng lệnh `!track` để test mốc 5/25.
