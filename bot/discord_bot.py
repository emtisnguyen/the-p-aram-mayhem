# Bot Discord của The P-ARAM Mayhem
# !profile [tên] -> thẻ hồ sơ, đủ 5 game vào danh bạ, đủ 25 game mở full stats.
# Dữ liệu đang để trong RAM (khởi động lại là mất), chưa nối Riot API/DB.
# Chạy: pip install "discord.py>=2.3" rồi set DISCORD_TOKEN, python bot/discord_bot.py
# Nhớ bật Message Content Intent trong Developer Portal không bot không đọc được lệnh.

import os
from dataclasses import dataclass, field

import discord
from discord.ext import commands

TOKEN = os.environ.get("DISCORD_TOKEN", "")
# kênh nhận thông báo mốc, không set thì bot trả lời ngay tại kênh gõ lệnh
CHANNEL_ID = os.environ.get("DISCORD_CHANNEL_ID", "")
CHANNEL_ID = int(CHANNEL_ID) if CHANNEL_ID.isdigit() else None

MOC_THANH_VIEN = 5
MOC_STATS = 25

DDRAGON = "14.24.1"  # version Data Dragon để lấy icon tướng


def champ_icon(champ):
    return f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON}/img/champion/{champ}.png"


@dataclass
class Profile:
    name: str
    riot_id: str = ""
    games: int = 0
    wins: int = 0
    k: int = 0
    d: int = 0
    a: int = 0
    main_champ: str = ""
    recent: list = field(default_factory=list)  # ['W','L',...] mới nhất trước

    @property
    def is_member(self):
        return self.games >= MOC_THANH_VIEN

    @property
    def stats_open(self):
        return self.games >= MOC_STATS

    @property
    def winrate(self):
        return self.wins / self.games * 100 if self.games else 0

    @property
    def kda(self):
        return (self.k + self.a) / max(self.d, 1)  # tránh chia cho 0

    def avg_kda(self):
        if not self.games:
            return "— / — / —"
        g = self.games
        return f"{self.k/g:.1f} / {self.d/g:.1f} / {self.a/g:.1f}"


# danh bạ tạm trong RAM, key là tên viết thường
# TODO nối DB/Riot API thì sửa get_profile + add_game là xong, phần dưới giữ nguyên
profiles = {}


def get_profile(name):
    return profiles.get(name.strip().lower())


def add_game(name, won, k=0, d=0, a=0, champ=""):
    """Track thêm 1 game. Trả (profile, mốc vừa chạm hoặc None)."""
    key = name.strip().lower()
    p = profiles.get(key) or Profile(name=name.strip())
    profiles[key] = p

    p.games += 1
    p.wins += won
    p.k += k
    p.d += d
    p.a += a
    if champ:
        p.main_champ = champ
    p.recent = (["W" if won else "L"] + p.recent)[:10]

    if p.games == MOC_THANH_VIEN:
        return p, "member"
    if p.games == MOC_STATS:
        return p, "stats"
    return p, None


def profile_embed(p):
    if p.stats_open:
        status, color = "Đã mở full stats (≥ 25 game)", discord.Colour.gold()
    elif p.is_member:
        status = f"Thành viên — còn {MOC_STATS - p.games} game nữa mở stats"
        color = discord.Colour.blue()
    else:
        status = f"Chưa vào danh bạ — còn {MOC_THANH_VIEN - p.games} game nữa"
        color = discord.Colour.greyple()

    e = discord.Embed(title=f"🏹 {p.name} — The P-ARAM Mayhem",
                      description=status, colour=color)
    if p.riot_id:
        e.add_field(name="Riot ID", value=p.riot_id)
    e.add_field(name="Game đã track", value=str(p.games))
    e.add_field(name="Winrate", value=f"{p.winrate:.1f}%")
    e.add_field(name="KDA", value=f"{p.kda:.2f}")
    e.add_field(name="K/D/A trung bình", value=p.avg_kda())
    e.add_field(name="Tướng tủ", value=p.main_champ or "—")
    if p.recent:
        e.add_field(name="Trận gần nhất (mới → cũ)", inline=False,
                    value=" ".join("🟢" if r == "W" else "🔴" for r in p.recent))
    if p.main_champ:
        e.set_thumbnail(url=champ_icon(p.main_champ))
    e.set_footer(text="Ảnh tướng: Data Dragon (Riot) · trang nhà làm, phi thương mại")
    return e


def milestone_embed(p, moc):
    if moc == "member":
        return discord.Embed(
            title="🎉 Thành viên mới!",
            description=f"**{p.name}** chơi đủ **{MOC_THANH_VIEN} game** cùng đội, "
                        "chính thức vào danh bạ The P-ARAM Mayhem. Chào mừng lên cầu băng!",
            colour=discord.Colour.blue())
    return discord.Embed(
        title="🏆 Mở full stats!",
        description=f"**{p.name}** chạm mốc **{MOC_STATS} game** cùng đội. "
                    "Hồ sơ giờ hiện đủ winrate, KDA, tướng tủ với lịch sử trận. "
                    "Gõ `!profile` xem thử đi.",
        colour=discord.Colour.gold())


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")


@bot.command(help="Xem thẻ hồ sơ: !profile [tên]")
async def profile(ctx, *, name=None):
    name = name or ctx.author.display_name
    p = get_profile(name)
    if not p:
        await ctx.send(f"Chưa có hồ sơ cho **{name}**. "
                       f"Chơi đủ {MOC_THANH_VIEN} game cùng đội là vào danh bạ nhé!")
        return
    await ctx.send(embed=profile_embed(p))


# lệnh này để test mốc 5/25 thôi, bản thật track tự động từ lịch sử đấu
@bot.command(help="(admin) Track tay 1 game: !track <tên> <W|L> [k d a] [tướng]")
@commands.has_permissions(manage_messages=True)
async def track(ctx, name, result, k: int = 0, d: int = 0, a: int = 0, champ=""):
    won = result.strip().upper().startswith("W")
    p, moc = add_game(name, won, k, d, a, champ)
    await ctx.send(f"Đã track game thứ **{p.games}** cho **{p.name}** "
                   f"({'thắng' if won else 'thua'}).")
    if moc:
        await notify(ctx, p, moc)


async def notify(ctx, p, moc):
    embed = milestone_embed(p, moc)
    channel = bot.get_channel(CHANNEL_ID) if CHANNEL_ID else None
    if isinstance(channel, discord.abc.Messageable):
        await channel.send(embed=embed)
    else:
        await ctx.send(embed=embed)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Chưa set DISCORD_TOKEN. Set token của bot vào biến môi trường rồi chạy lại.")
    bot.run(TOKEN)
