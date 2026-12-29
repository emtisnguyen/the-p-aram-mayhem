# Cơ chế track & mốc thành viên

Cách nhóm tính thành viên, đơn giản thôi:

1. Vào chơi ARAM cùng đội trong server Discord.
2. Mỗi game được track lại: thắng/thua, tướng, KDA, đồ đã lên.
3. Đủ **5 game** → tự vào danh bạ thành viên, bot nhắn chào mừng trong kênh.
4. Đủ **25 game** (thêm 20 game nữa) → mở full stats trên hồ sơ, bot báo mốc.
5. Gõ `!profile` trong Discord là bot trả thẻ: winrate, KDA, K/D/A trung
   bình, tướng tủ, mấy trận gần nhất.

## Nối với Discord cần gì

- **Webhook**: bot gửi thông báo mốc với thẻ profile vào kênh của đội.
- **Bot token** (tùy chọn): muốn gõ lệnh trực tiếp trong kênh cho bot trả lời
  thì cần, code ở `bot/discord_bot.py`, token để ở biến môi trường
  `DISCORD_TOKEN`.
- **Riot ID**: mỗi người gắn một lần để đối chiếu lịch sử đấu.

Webhook với Riot ID thật chưa có nên phần track tự động chưa chạy đầu-cuối
được. Hiện bot mới track tay bằng lệnh `!track` để test mốc 5/25.
