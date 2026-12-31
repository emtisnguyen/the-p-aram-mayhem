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
  CS, cấp tướng, vàng, đội, đồ/lõi/phép theo mã, sát thương, chống
  chịu, mũ poro (`challenges.poroExplosions`), cầu tuyết trúng
  (`challenges.snowballsHit`), snapshot đủ 10 người trong trận (không
  lưu puuid của ai), đồng đội, mã trận, giờ chơi. Tên lõi tiếng Việt
  tra từ dữ liệu game bản Việt qua CommunityDragon như trang web,
  thiếu thì hiện "Lõi #id". Trận chơi trước lúc link chỉ chốt để tránh
  ghi trùng, không tính vào mốc 5/25. Hồ sơ cũ chưa có các trường mới
  vẫn đọc được; chỗ nào thiếu dữ liệu bot ghi rõ chưa có, không coi là 0.
- **Khóa Riot API**: để ở `RIOT_API_KEY` trong `.env` trên máy chạy bot,
  tuyệt đối không ghi vào repo. Chưa có khóa thì bot vẫn chạy, `/link`
  với quét tự động tắt, `/health` báo chưa có khóa. Khóa dev hết hạn sau
  24 giờ, hết hạn thì tạo khóa mới dán lại.

Lưu ý: ARAM thường (queue 450) lấy được qua match-v5, còn ARAM Mayhem
(queue 2400) Riot chưa mở cho API công khai, thường trả 403. Bot vẫn
quét cả hai queue, gặp 403 thì bỏ qua trận đó, Riot mở lúc nào là track
được lúc đó. Hồ sơ lưu ở `bot/data/profiles.json` (gitignore) nên
restart không mất link, không ghi trùng trận.

## Hiện trận đang chơi

Bot tra spectator-v5 ở khu vực vn2 mỗi 90 giây (`RIOT_LIVE_POLL_SECONDS`
trong `.env`, 60-120 giây) cho mọi người đã link Riot ID. Ai đang trong
trận ARAM (queue 450) hoặc ARAM Mayhem (queue 2400) thì hiện ở `/ingame`,
thẻ `/radar` (số phòng, chế độ, mã trận VN, đồng hồ trận hoặc "Đang xác
minh" khi spectator chưa chốt giờ bắt đầu, người đã link kèm tướng; chọn
trận để chụp snapshot hai đội 5v5) và phần Đang giao tranh trên trang
chủ. Thấy trận mới của người đã link mà `DISCORD_CHANNEL_ID` đã cấu hình
thì bot báo một lần vào kênh đó kèm snapshot, chống trùng theo mã trận
và nhớ qua restart (lưu cùng `profiles.json`); chưa cấu hình kênh thì
chỉ `/radar` hiện, `/health` báo rõ. Cấp tài khoản trong snapshot chỉ
hiện nếu spectator thật sự trả trường đó. Hết trận Riot trả 404, bot tự
xóa khỏi danh sách live và đẩy lại dữ liệu trang. Chưa đủ 25 game vẫn hiện
đang chơi theo đúng phần này, nhưng không lộ stats nào (spectator cũng
không trả KDA). Tên map chỉ hiện khi xác định chắc chắn từ mã map Riot
trả về: cả ba cầu Howling Abyss, Butcher's Bridge, Koeshin's Crossing hiện
cùng một mã map nên bot báo chưa rõ cầu nào thay vì đoán; sau này Riot tách
mã thì khai thêm qua `RIOT_LIVE_MAP_IDS` trong `.env`.

## Dự đoán vui trận custom

Spectator-v5 phân biệt loại trận bằng `gameType`
(`CUSTOM_GAME`/`MATCHED_GAME`/`TUTORIAL_GAME`), custom có
`gameQueueConfigId` 0. Bot chỉ mở Dự đoán vui khi `gameType` là
`CUSTOM_GAME` và `gameMode` là ARAM/KIWI; thiếu `gameType` thì không mở,
trận ARAM thường/Mayhem matchmaking không bao giờ có dự đoán. Phòng
custom của người đã link vẫn hiện ở `/ingame`/`/radar` (ghi "Custom
ARAM") nhưng không xuất ra trang công khai, không tính vào mốc 5/25 hay
stats — vòng quét match-v5 chỉ hỏi queue 450/2400 và `parse_match` chặn
thẳng trận `CUSTOM_GAME`/queueId 0.

Phiếu lưu cùng `profiles.json` theo mã trận: mỗi người Discord một
phiếu (đội thắng + MVP), đổi được tới mốc khóa là 2 phút sau khi mở
hoặc đồng hồ trận 5 phút, mốc nào tới trước; sau khóa nút/menu báo rõ
đã khóa, trận đã kết thúc thì không nhận phiếu. Match-v5 với khóa
thường không trả lịch sử/kết quả custom (cần người chơi đồng ý qua RSO
hoặc tournament code) nên bot không tự bịa kết quả: khi radar không còn
thấy trận, người đã link có mặt trong trận custom đó (spectator không
cho biết ai tạo phòng) hoặc quản trị chốt đội thắng + MVP trong
`/du-doan-mo`, ghi rõ người chốt, chỉ chốt một lần theo mã trận kể cả
sau restart, kết quả đăng vào kênh thông báo một lần. Đúng đội +10 điểm
vui, đúng MVP +20, đúng cả hai cộng thêm chuỗi dự đoán; `/du-doan` xem
bảng tuần (thứ Hai–Chủ nhật GMT+7) và toàn thời gian, điểm/danh hiệu
Nhà tiên tri cầu băng hiện trong `/profile` kể cả chưa đủ 25 game.

## Đưa dữ liệu lên trang công khai

Hồ sơ gốc vẫn nằm ở `bot/data/profiles.json` trên máy chạy bot. Sau mỗi
lần ghi trận, link Riot ID, chạm mốc 5/25 hoặc có người vào/ra trận
đang chơi, bot xuất một bản rút gọn
thành `data/public.json` rồi đẩy lên repo `emtisnguyen/the-p-aram-mayhem`
qua GitHub API để trang tĩnh đọc. Muốn bật thì set `GITHUB_TOKEN` trong
`.env` trên máy chạy bot (token fine-grained, chỉ chọn repo này, quyền
Contents: Read and write; cách tạo chi tiết trong README). Chưa có token
thì bot bỏ qua bước này và `/health` báo chưa bật.

Bản công khai chỉ gồm: tổng số, tiến độ + thẻ danh bạ của mọi người đã
track (tên hiển thị, @username, avatar/banner/màu nhấn Discord nếu tài
khoản thật sự có, Riot ID khi đã link, tướng tủ, ngày vào danh bạ/tiến
độ, trạng thái đang cày 0-4/thành viên 5+/full stats 25+/đang live),
thành viên đủ 5 game, stats/lịch sử trận gần nhất của người đủ 25 game đã
link Riot ID, và người đã link đang trong trận (tướng, chế độ, map nếu rõ,
giờ bắt đầu, đồng đội cùng phòng). Bot ghi lại thông tin Discord công
khai mỗi khi thấy người đó trong server/lệnh và quét + fetch hồ sơ một
lượt lúc khởi động (banner/màu nhấn chỉ lấy được qua fetch; restart bot
là thẻ có ảnh mới), người cũ chưa được thấy lại thì thẻ dùng nền tướng
tủ/nền cầu băng. Người chưa đủ 25 chỉ hiện tiến độ với trận đang chơi,
không winrate/KDA; chưa link thì không hiện live; trận custom không ra
trang công khai. Puuid, Discord ID và token không bao giờ vào file này
(URL avatar/banner là link CDN công khai của Discord).
