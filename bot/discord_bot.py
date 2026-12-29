#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The P-ARAM Mayhem — Bot Discord (khung sẵn).

Chức năng:
  - Lệnh `!profile [tên]` trả thẻ hồ sơ (embed): tỉ lệ thắng, KDA,
    K/D/A trung bình, tướng tủ và dãy trận gần nhất.
  - Thông báo mốc thành viên:
      * đủ 5 game chơi cùng đội  -> thêm vào danh bạ thành viên,
      * đủ 25 game (thêm 20)     -> mở stats đầy đủ.
  - Đọc token từ biến môi trường DISCORD_TOKEN (không hard-code token thật).

Đây là khung code để nối dữ liệu thật sau: hàm `lay_ho_so()` và
`ghi_track_game()` hiện dùng dữ liệu trong bộ nhớ (rỗng khi khởi động),
chưa nối Riot API / cơ sở dữ liệu. Khi có dữ liệu thật, chỉ cần thay
thân hai hàm đó, phần lệnh và thông báo giữ nguyên.

Cài đặt & chạy:
    pip install "discord.py>=2.3"
    export DISCORD_TOKEN="token-cua-bot"          # Windows: set DISCORD_TOKEN=...
    export DISCORD_CHANNEL_ID="123456789012345678" # (tùy chọn) kênh nhận thông báo mốc
    python bot/discord_bot.py

Lưu ý: bật "Message Content Intent" cho bot trong Discord Developer Portal
để bot đọc được lệnh dạng `!profile`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import discord
from discord.ext import commands

# ---------------------------------------------------------------------------
# Cấu hình
# ---------------------------------------------------------------------------

TOKEN = os.environ.get("DISCORD_TOKEN", "")
# Kênh nhận thông báo mốc 5/25 game (tùy chọn; để trống thì bot chỉ trả lời tại chỗ).
CHANNEL_ID_RAW = os.environ.get("DISCORD_CHANNEL_ID", "")
CHANNEL_ID = int(CHANNEL_ID_RAW) if CHANNEL_ID_RAW.isdigit() else None

MOC_THANH_VIEN = 5    # đủ 5 game cùng đội -> thêm vào danh bạ thành viên
MOC_MO_STATS = 25     # đủ 25 game -> mở stats đầy đủ

# Ảnh tướng thật từ Data Dragon CDN của Riot (không dùng ảnh AI).
DDRAGON_VERSION = "14.24.1"


def anh_tuong(champion_key: str) -> str:
    """URL icon tướng từ Data Dragon, ví dụ anh_tuong('Ashe')."""
    return (
        f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON_VERSION}"
        f"/img/champion/{champion_key}.png"
    )


# ---------------------------------------------------------------------------
# Dữ liệu (khung trong bộ nhớ — thay bằng DB / Riot API khi nối dữ liệu thật)
# ---------------------------------------------------------------------------

@dataclass
class HoSo:
    ten: str
    riot_id: str = ""
    so_game: int = 0
    so_thang: int = 0
    kills: int = 0
    deaths: int = 0
    assists: int = 0
    tuong_tu: str = ""                       # tướng tủ, ví dụ "Ashe"
    tran_gan_nhat: list[str] = field(default_factory=list)  # ["W", "L", ...] mới nhất trước

    @property
    def la_thanh_vien(self) -> bool:
        return self.so_game >= MOC_THANH_VIEN

    @property
    def da_mo_stats(self) -> bool:
        return self.so_game >= MOC_MO_STATS

    @property
    def ti_le_thang(self) -> float:
        return (self.so_thang / self.so_game * 100) if self.so_game else 0.0

    @property
    def kda(self) -> float:
        return (self.kills + self.assists) / max(self.deaths, 1)

    def kda_trung_binh(self) -> str:
        if not self.so_game:
            return "— / — / —"
        return (
            f"{self.kills / self.so_game:.1f} / "
            f"{self.deaths / self.so_game:.1f} / "
            f"{self.assists / self.so_game:.1f}"
        )


# Danh bạ trong bộ nhớ: khóa là tên thường (lowercase). Rỗng khi khởi động —
# không chứa dữ liệu thành viên thật nào trong code.
DANH_BA: dict[str, HoSo] = {}


def lay_ho_so(ten: str) -> HoSo | None:
    """Lấy hồ sơ theo tên. TODO: thay bằng truy vấn DB / Riot API thật."""
    return DANH_BA.get(ten.strip().lower())


def ghi_track_game(
    ten: str,
    thang: bool,
    kills: int = 0,
    deaths: int = 0,
    assists: int = 0,
    tuong: str = "",
) -> tuple[HoSo, str | None]:
    """Ghi track một game chơi cùng đội.

    Trả về (hồ sơ, mốc vừa đạt) với mốc là "thanh_vien" khi chạm đúng
    5 game, "mo_stats" khi chạm đúng 25 game, còn lại None.
    TODO: thay phần lưu trữ bằng DB thật.
    """
    khoa = ten.strip().lower()
    ho_so = DANH_BA.get(khoa)
    if ho_so is None:
        ho_so = HoSo(ten=ten.strip())
        DANH_BA[khoa] = ho_so

    ho_so.so_game += 1
    ho_so.so_thang += 1 if thang else 0
    ho_so.kills += kills
    ho_so.deaths += deaths
    ho_so.assists += assists
    if tuong:
        ho_so.tuong_tu = tuong
    ho_so.tran_gan_nhat.insert(0, "W" if thang else "L")
    ho_so.tran_gan_nhat = ho_so.tran_gan_nhat[:10]

    moc = None
    if ho_so.so_game == MOC_THANH_VIEN:
        moc = "thanh_vien"
    elif ho_so.so_game == MOC_MO_STATS:
        moc = "mo_stats"
    return ho_so, moc


# ---------------------------------------------------------------------------
# Embed: thẻ profile & thông báo mốc
# ---------------------------------------------------------------------------

def embed_profile(ho_so: HoSo) -> discord.Embed:
    """Thẻ hồ sơ: tỉ lệ thắng, KDA, K/D/A trung bình, tướng tủ, trận gần nhất."""
    if ho_so.da_mo_stats:
        trang_thai = "Đã mở stats đầy đủ (≥ 25 game)"
        mau = discord.Colour.gold()
    elif ho_so.la_thanh_vien:
        trang_thai = f"Thành viên — còn {MOC_MO_STATS - ho_so.so_game} game nữa mở stats"
        mau = discord.Colour.blue()
    else:
        trang_thai = f"Chưa vào danh bạ — còn {MOC_THANH_VIEN - ho_so.so_game} game nữa thành thành viên"
        mau = discord.Colour.greyple()

    embed = discord.Embed(
        title=f"🏹 {ho_so.ten} — The P-ARAM Mayhem",
        description=trang_thai,
        colour=mau,
    )
    if ho_so.riot_id:
        embed.add_field(name="Riot ID", value=ho_so.riot_id, inline=True)
    embed.add_field(name="Game đã track", value=str(ho_so.so_game), inline=True)
    embed.add_field(name="Tỉ lệ thắng", value=f"{ho_so.ti_le_thang:.1f}%", inline=True)
    embed.add_field(name="KDA", value=f"{ho_so.kda:.2f}", inline=True)
    embed.add_field(name="K/D/A trung bình", value=ho_so.kda_trung_binh(), inline=True)
    embed.add_field(name="Tướng tủ", value=ho_so.tuong_tu or "—", inline=True)
    if ho_so.tran_gan_nhat:
        day = " ".join("🟢" if r == "W" else "🔴" for r in ho_so.tran_gan_nhat)
        embed.add_field(name="Trận gần nhất (mới → cũ)", value=day, inline=False)
    if ho_so.tuong_tu:
        embed.set_thumbnail(url=anh_tuong(ho_so.tuong_tu))
    embed.set_footer(text="Ảnh tướng: Data Dragon (Riot Games) · Dự án cộng đồng phi thương mại")
    return embed


def embed_moc(ho_so: HoSo, moc: str) -> discord.Embed:
    """Thông báo khi chạm mốc 5 game (thành viên) hoặc 25 game (mở stats)."""
    if moc == "thanh_vien":
        return discord.Embed(
            title="🎉 Thành viên mới của The P-ARAM Mayhem!",
            description=(
                f"**{ho_so.ten}** đã chơi đủ **{MOC_THANH_VIEN} game** cùng đội "
                "và chính thức vào danh bạ thành viên. Chào mừng lên cầu băng!"
            ),
            colour=discord.Colour.blue(),
        )
    return discord.Embed(
        title="🏆 Mở stats đầy đủ!",
        description=(
            f"**{ho_so.ten}** đã chạm mốc **{MOC_MO_STATS} game** cùng đội. "
            "Hồ sơ giờ hiển thị đầy đủ tỉ lệ thắng, KDA, tướng tủ và lịch sử trận. "
            "Gõ `!profile` để xem thẻ hồ sơ."
        ),
        colour=discord.Colour.gold(),
    )


# ---------------------------------------------------------------------------
# Bot
# ---------------------------------------------------------------------------

intents = discord.Intents.default()
intents.message_content = True  # cần bật Message Content Intent trong Developer Portal

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready() -> None:
    print(f"Bot đã đăng nhập: {bot.user} (id={bot.user.id if bot.user else '?'})")


@bot.command(name="profile", help="Xem thẻ hồ sơ: !profile [tên] (bỏ trống = xem của mình)")
async def profile(ctx: commands.Context, *, ten: str | None = None) -> None:
    ten_can_tim = ten or ctx.author.display_name
    ho_so = lay_ho_so(ten_can_tim)
    if ho_so is None:
        await ctx.send(
            f"Chưa có hồ sơ cho **{ten_can_tim}**. "
            f"Chơi đủ {MOC_THANH_VIEN} game cùng đội để vào danh bạ thành viên nhé!"
        )
        return
    await ctx.send(embed=embed_profile(ho_so))


@bot.command(name="track", help="(Khung) Ghi track 1 game: !track <tên> <W|L> [kills deaths assists] [tướng]")
@commands.has_permissions(manage_messages=True)
async def track(
    ctx: commands.Context,
    ten: str,
    ket_qua: str,
    kills: int = 0,
    deaths: int = 0,
    assists: int = 0,
    tuong: str = "",
) -> None:
    """Lệnh khung để thử cơ chế mốc; bản thật sẽ tự ghi từ lịch sử đấu."""
    thang = ket_qua.strip().upper().startswith("W")
    ho_so, moc = ghi_track_game(ten, thang, kills, deaths, assists, tuong)
    await ctx.send(
        f"Đã ghi track game thứ **{ho_so.so_game}** cho **{ho_so.ten}** "
        f"({'thắng' if thang else 'thua'})."
    )
    if moc:
        await thong_bao_moc(ctx, ho_so, moc)


async def thong_bao_moc(ctx: commands.Context, ho_so: HoSo, moc: str) -> None:
    """Gửi thông báo mốc vào kênh cấu hình (DISCORD_CHANNEL_ID) hoặc kênh hiện tại."""
    embed = embed_moc(ho_so, moc)
    kenh = bot.get_channel(CHANNEL_ID) if CHANNEL_ID else None
    if isinstance(kenh, discord.abc.Messageable):
        await kenh.send(embed=embed)
    else:
        await ctx.send(embed=embed)


def main() -> None:
    if not TOKEN:
        raise SystemExit(
            "Thiếu biến môi trường DISCORD_TOKEN. "
            "Đặt token của bot rồi chạy lại, ví dụ: export DISCORD_TOKEN=\"...\""
        )
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
