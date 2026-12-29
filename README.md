# The P-ARAM Mayhem

Trang cộng đồng ARAM (Liên Minh Huyền Thoại) của nhóm **The P-ARAM Mayhem**:
chơi ARAM cùng đội là được ghi track tự động, đủ 5 game thành thành viên,
đủ 25 game mở stats đầy đủ — tỉ lệ thắng, KDA, tướng tủ và lịch sử trận hiện
trên hồ sơ web và thẻ profile Discord.

Repo này chứa **cả code chạy được và mô tả** của dự án: bản trang tĩnh tái
hiện trang chủ, khung bot Discord, và tài liệu tính năng/cơ chế. Bản chạy trực
tiếp của cộng đồng là một web space; bản tĩnh ở đây dùng để xem, chia sẻ và
phát triển tiếp.

## Tính năng

- **Trang chủ cộng đồng**: hero cầu băng ARAM, giới thiệu nhóm, mục thành viên,
  bảng xếp hạng theo tỉ lệ thắng / KDA, thẻ profile thành viên.
- **Custom 5vs5**: nhập tên vào phòng chờ, cố định người vào đội Xanh hoặc đội
  Đỏ trước, rồi chia ngẫu nhiên phần còn lại cho đủ 5 vs 5 (người đã cố định
  không bị bốc lại); có chia lại, xóa hết và điền tên mẫu để thử.
- **Thẻ profile**: tỉ lệ thắng, KDA, K/D/A trung bình, tướng tủ, dãy trận gần
  nhất; lịch sử trận hiển thị trang bị đã lên kèm chỉ số khi di chuột.
- **Bot Discord**: lệnh `!profile [tên]` trả thẻ hồ sơ dạng embed; tự nhắn
  thông báo khi thành viên chạm mốc 5 game và 25 game.
- **Ảnh thật từ Riot**: mọi ảnh tướng/icon lấy từ Data Dragon CDN của Riot
  Games, không dùng ảnh AI. Thiết kế trang là bản gốc riêng của nhóm.

Danh sách chi tiết: [`docs/tinh-nang.md`](docs/tinh-nang.md).

## Cơ chế track 5 / 25 game

1. Người chơi tham gia trận ARAM cùng đội trong server Discord của nhóm.
2. Hệ thống tự ghi track từng game: người chơi, thắng/thua, tướng, KDA,
   trang bị đã lên.
3. Đủ **5 game** chơi cùng đội: tự động thêm vào danh bạ thành viên,
   bot Discord nhắn thông báo chào mừng.
4. Đủ **25 game** (thêm 20 game): mở stats đầy đủ trên hồ sơ,
   bot Discord nhắn thông báo mở stats.
5. Gõ lệnh profile trên Discord để nhận thẻ gồm tỉ lệ thắng, KDA,
   K/D/A trung bình, tướng tủ và dãy trận gần nhất.

Chi tiết cơ chế và liên kết Discord (webhook, bot token, Riot ID):
[`docs/co-che-track.md`](docs/co-che-track.md).

## Cấu trúc repo

```
.
├── index.html              # Trang tĩnh độc lập (HTML/CSS/JS thuần, 1 file)
├── bot/
│   └── discord_bot.py      # Khung bot Discord (discord.py)
└── docs/
    ├── tinh-nang.md        # Liệt kê tính năng hiện có
    └── co-che-track.md     # Cơ chế track & mốc 5/25 game
```

## Cách chạy trang tĩnh

Không cần cài gì thêm — mở trực tiếp file `index.html` bằng trình duyệt,
hoặc chạy một server tĩnh đơn giản:

```bash
python -m http.server 8000
# rồi mở http://localhost:8000
```

Lưu ý: bản tĩnh chưa nối dữ liệu thật nên mục thành viên, bảng xếp hạng và
thẻ profile để trống/mẫu (ghi rõ là mẫu). Phần Custom 5vs5 hoạt động thật
ngay trong trình duyệt. Ảnh tướng tải từ Data Dragon CDN nên cần có mạng
để hiện ảnh.

## Cách chạy bot Discord

Yêu cầu Python 3.10+ và một bot Discord của riêng bạn
(tạo tại Discord Developer Portal, bật **Message Content Intent**).

```bash
pip install "discord.py>=2.3"

# Token đọc từ biến môi trường — không ghi token thật vào code/repo
export DISCORD_TOKEN="token-cua-bot"                    # Windows: set DISCORD_TOKEN=...
export DISCORD_CHANNEL_ID="123456789012345678"          # tùy chọn: kênh nhận thông báo mốc

python bot/discord_bot.py
```

Lệnh trong Discord:

| Lệnh | Mô tả |
| --- | --- |
| `!profile` | Xem thẻ hồ sơ của mình |
| `!profile <tên>` | Xem thẻ hồ sơ của thành viên khác |
| `!track <tên> <W\|L> [kills deaths assists] [tướng]` | (Quản trị, khung thử) Ghi track 1 game; chạm mốc 5/25 bot tự thông báo |

Đây là khung sẵn: dữ liệu hiện giữ trong bộ nhớ và rỗng khi khởi động, chưa
nối Riot API / cơ sở dữ liệu. Khi nối dữ liệu thật, thay thân hàm
`lay_ho_so()` và `ghi_track_game()` trong `bot/discord_bot.py`, phần lệnh và
thông báo giữ nguyên.

## Nguồn ảnh

Ảnh tướng và icon lấy từ **Data Dragon CDN** của Riot Games
(`ddragon.leagueoflegends.com`), ví dụ:

- Splash art: `https://ddragon.leagueoflegends.com/cdn/img/champion/splash/Ashe_0.jpg`
- Ảnh loading: `https://ddragon.leagueoflegends.com/cdn/img/champion/loading/Ashe_0.jpg`
- Icon tướng: `https://ddragon.leagueoflegends.com/cdn/14.24.1/img/champion/Ashe.png`

## Ghi chú

Dự án cộng đồng **phi thương mại**, do nhóm tự làm, **không liên kết, không
được Riot Games tài trợ hay xác nhận**. Liên Minh Huyền Thoại (League of
Legends) là thương hiệu của Riot Games, Inc. Mọi ảnh tướng thuộc về Riot Games
và được dùng qua Data Dragon theo chính sách nội dung dành cho cộng đồng của Riot.
