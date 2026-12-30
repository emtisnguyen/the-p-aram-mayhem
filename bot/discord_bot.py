# Bot Discord của The P-ARAM Mayhem
# /profile [thành viên] -> thẻ hồ sơ. Đủ 5 game vào danh bạ, bot chào trong kênh.
# Đủ 25 game mở full stats, mốc này chỉ DM riêng cho người đó, không nhắn kênh chung.
# Dữ liệu đang để trong RAM (khởi động lại là mất), chưa nối Riot API/DB.
# Chạy: pip install "discord.py>=2.3" rồi set DISCORD_TOKEN, python bot/discord_bot.py
# Không set biến môi trường thì bot tự đọc file .env ở thư mục gốc hoặc thư mục bot/
# (DISCORD_TOKEN=..., DISCORD_CHANNEL_ID=...). File .env đã có trong .gitignore,
# token tuyệt đối không ghi vào code/repo.
# Bật Message Content Intent + Server Members Intent trong Developer Portal
# (lệnh !track của admin cần đọc nội dung tin nhắn).

import os
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands


def doc_env():
    """Biến môi trường trống thì đọc thêm file .env ở gốc repo và thư mục bot.

    Biến môi trường set sẵn luôn thắng, .env trong bot/ thắng .env ở gốc.
    Tự parse cho đỡ phải cài thêm python-dotenv, format KEY=value là đủ.
    """
    thu_muc_bot = Path(__file__).resolve().parent
    gia_tri = {}
    for duong_dan in (thu_muc_bot.parent / ".env", thu_muc_bot / ".env"):
        if not duong_dan.is_file():
            continue
        for dong in duong_dan.read_text(encoding="utf-8").splitlines():
            dong = dong.strip()
            if not dong or dong.startswith("#") or "=" not in dong:
                continue
            ten, _, gt = dong.partition("=")
            ten = ten.strip().removeprefix("export ").strip()
            gt = gt.strip().strip('"').strip("'")
            if ten:
                gia_tri[ten] = gt
    for ten, gt in gia_tri.items():
        if not os.environ.get(ten, "").strip():
            os.environ[ten] = gt


doc_env()

TOKEN = os.environ.get("DISCORD_TOKEN", "").strip()
# kênh nhận thông báo thành viên mới (mốc 5), không set thì bot nhắn ngay kênh gõ lệnh.
# Mốc 25 không dùng kênh này, luôn DM riêng.
CHANNEL_ID = os.environ.get("DISCORD_CHANNEL_ID", "").strip()
CHANNEL_ID = int(CHANNEL_ID) if CHANNEL_ID.isdigit() else None

MOC_THANH_VIEN = 5
MOC_STATS = 25

DDRAGON = "14.24.1"  # version Data Dragon để lấy icon tướng


def champ_icon(champ):
    return f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON}/img/champion/{champ}.png"


@dataclass
class Profile:
    name: str
    discord_id: int = None
    riot_id: str = ""
    games: int = 0
    wins: int = 0
    k: int = 0
    d: int = 0
    a: int = 0
    cs: int = 0
    playtime_minutes: int = 0
    joined_at: str = ""          # ngày đủ 5 game, chính thức vào đội
    badges: list = field(default_factory=list)
    champ_counts: Counter = field(default_factory=Counter)
    item_counts: Counter = field(default_factory=Counter)
    recent: list = field(default_factory=list)  # dict từng trận, mới nhất trước

    @property
    def is_member(self):
        return self.games >= MOC_THANH_VIEN

    @property
    def stats_open(self):
        return self.games >= MOC_STATS

    @property
    def stats_visible(self):
        # chưa liên kết Riot ID thì không hiện stats, dù đã đủ 25 game
        return self.stats_open and bool(self.riot_id)

    @property
    def losses(self):
        return self.games - self.wins

    @property
    def winrate(self):
        return self.wins / self.games * 100 if self.games else 0

    @property
    def kda(self):
        return (self.k + self.a) / max(self.d, 1)  # tránh chia cho 0

    @property
    def main_champ(self):
        return self.champ_counts.most_common(1)[0][0] if self.champ_counts else ""

    def avg_kda(self):
        if not self.games:
            return "— / — / —"
        g = self.games
        return f"{self.k/g:.1f} / {self.d/g:.1f} / {self.a/g:.1f}"

    def progress_bar(self):
        filled = min(10, round(self.games / MOC_STATS * 10))
        return "▰" * filled + "▱" * (10 - filled)

    def playtime_text(self):
        if not self.playtime_minutes:
            return "—"
        h, m = divmod(self.playtime_minutes, 60)
        return f"{h} giờ {m} phút" if h else f"{m} phút"

    def badge_text(self):
        badges = list(self.badges)
        if self.is_member and "Thành viên" not in badges:
            badges.insert(0, "Thành viên")
        if self.stats_open and "Mở full stats" not in badges:
            badges.append("Mở full stats")
        return " · ".join(badges) if badges else "—"


# danh bạ tạm trong RAM, key là discord_id nếu có, không thì tên viết thường
# TODO nối DB/Riot API thì sửa get_profile + add_game là xong, phần dưới giữ nguyên
profiles = {}


def _key(name, discord_id=None):
    return discord_id if discord_id else name.strip().lower()


def get_profile(name, discord_id=None):
    if discord_id and discord_id in profiles:
        return profiles[discord_id]
    return profiles.get(name.strip().lower())


def add_game(name, won, k=0, d=0, a=0, champ="", cs=0, minutes=0,
             items=None, spells=None, augments=None,
             discord_id=None, riot_id=""):
    """Track thêm 1 game. Trả (profile, mốc vừa chạm hoặc None)."""
    p = get_profile(name, discord_id)
    if p is None:
        p = Profile(name=name.strip(), discord_id=discord_id)
        profiles[_key(name, discord_id)] = p
    if discord_id and not p.discord_id:
        # trước track bằng tên, giờ biết discord_id thì chuyển key qua id
        profiles.pop(name.strip().lower(), None)
        p.discord_id = discord_id
        profiles[discord_id] = p
    if riot_id:
        p.riot_id = riot_id

    p.games += 1
    p.wins += bool(won)
    p.k += k
    p.d += d
    p.a += a
    p.cs += cs
    p.playtime_minutes += minutes
    if champ:
        p.champ_counts[champ] += 1
    for item in items or []:
        p.item_counts[item] += 1
    p.recent = ([{
        "won": bool(won), "champ": champ, "k": k, "d": d, "a": a, "cs": cs,
        "items": list(items or []), "spells": list(spells or []),
        "augments": list(augments or []),
    }] + p.recent)[:10]

    if p.games == MOC_THANH_VIEN:
        p.joined_at = date.today().strftime("%d/%m/%Y")
        return p, "member"
    if p.games == MOC_STATS:
        return p, "stats"
    return p, None


def _recent_lines(p):
    lines = []
    for r in p.recent[:5]:
        line = ("🟢 Thắng" if r["won"] else "🔴 Thua")
        if r["champ"]:
            line += f" · {r['champ']}"
        line += f" · {r['k']}/{r['d']}/{r['a']}"
        if r["cs"]:
            line += f" · {r['cs']} CS"
        if r["items"]:
            line += "\n   Đồ: " + ", ".join(r["items"])
        if r["spells"]:
            line += "\n   Phép: " + ", ".join(r["spells"])
        if r["augments"]:
            line += "\n   Lõi: " + ", ".join(r["augments"])
        lines.append(line)
    return "\n".join(lines)


def profile_embed(p, avatar_url=None):
    if p.stats_visible:
        status, color = "Đã mở full stats (≥ 25 game)", discord.Colour.gold()
    elif p.stats_open:
        status = "Đủ 25 game nhưng chưa liên kết Riot ID — chưa hiện stats"
        color = discord.Colour.gold()
    elif p.is_member:
        status = f"Thành viên — còn {MOC_STATS - p.games} game nữa mở stats"
        color = discord.Colour.blue()
    else:
        status = f"Chưa vào danh bạ — còn {MOC_THANH_VIEN - p.games} game nữa"
        color = discord.Colour.greyple()

    e = discord.Embed(title=f"🏹 {p.name} — The P-ARAM Mayhem",
                      description=status, colour=color)
    if avatar_url:
        e.set_author(name=p.name, icon_url=avatar_url)

    e.add_field(name="Riot ID", value=p.riot_id or "Chưa liên kết")
    e.add_field(name="Tiến độ", value=f"{p.progress_bar()} {min(p.games, MOC_STATS)}/{MOC_STATS} game")
    e.add_field(name="Game đã track", value=str(p.games))
    if p.joined_at:
        e.add_field(name="Ngày vào đội", value=p.joined_at)
    e.add_field(name="Huy hiệu", value=p.badge_text())

    if p.stats_visible:
        e.add_field(name="Thắng – Thua", value=f"{p.wins} – {p.losses}")
        e.add_field(name="Winrate", value=f"{p.winrate:.1f}%")
        e.add_field(name="KDA", value=f"{p.kda:.2f}")
        e.add_field(name="K/D/A trung bình", value=p.avg_kda())
        e.add_field(name="CS trung bình",
                    value=f"{p.cs / p.games:.1f}" if p.games else "—")
        e.add_field(name="Tướng tủ", value=p.main_champ or "—")
        top_items = [name for name, _ in p.item_counts.most_common(3)]
        e.add_field(name="Đồ hay lên", value=", ".join(top_items) or "—")
        e.add_field(name="Tổng thời gian chơi", value=p.playtime_text())
        if p.recent:
            e.add_field(name="Trận gần nhất (mới → cũ)", inline=False,
                        value=_recent_lines(p))
    elif not p.stats_open:
        # trước mốc 25 chỉ hiện tiến độ, không lộ số stats
        e.add_field(name="Stats", inline=False,
                    value=f"Đủ {MOC_STATS} game cùng đội là mở full stats: "
                          "winrate, KDA, tướng tủ, đồ hay lên, lịch sử trận.")

    if p.stats_visible and p.main_champ:
        e.set_thumbnail(url=champ_icon(p.main_champ))
    elif avatar_url:
        e.set_thumbnail(url=avatar_url)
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
        description=f"Chúc mừng **{p.name}**, bạn vừa chạm mốc **{MOC_STATS} game** "
                    "cùng đội. Hồ sơ giờ hiện đủ winrate, KDA, tướng tủ, đồ hay lên "
                    "với lịch sử trận. Gõ `/profile` trong server xem thử đi.",
        colour=discord.Colour.gold())


intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
_synced = False


@bot.event
async def on_ready():
    global _synced
    if not _synced:
        await bot.tree.sync()  # đăng ký slash command /profile với Discord
        _synced = True
    print(f"Bot online: {bot.user}")


def _profile_for(user):
    p = get_profile(user.display_name, user.id)
    return p or get_profile(user.name)


@bot.tree.command(name="profile", description="Xem thẻ hồ sơ The P-ARAM Mayhem")
@app_commands.describe(member="Xem hồ sơ của người này (bỏ trống là xem của mình)")
async def profile_slash(interaction: discord.Interaction,
                        member: discord.Member = None):
    user = member or interaction.user
    p = _profile_for(user)
    if not p:
        await interaction.response.send_message(
            f"Chưa có hồ sơ cho **{user.display_name}**. "
            f"Chơi đủ {MOC_THANH_VIEN} game cùng đội là vào danh bạ nhé!",
            ephemeral=True)
        return
    avatar = user.display_avatar.url if user.display_avatar else None
    await interaction.response.send_message(embed=profile_embed(p, avatar))


@bot.command(help="Xem thẻ hồ sơ: !profile (lệnh chính là /profile)")
async def profile(ctx, member: discord.Member = None):
    user = member or ctx.author
    p = _profile_for(user)
    if not p:
        await ctx.send(f"Chưa có hồ sơ cho **{user.display_name}**. "
                       f"Chơi đủ {MOC_THANH_VIEN} game cùng đội là vào danh bạ nhé!")
        return
    avatar = user.display_avatar.url if user.display_avatar else None
    await ctx.send(embed=profile_embed(p, avatar))


# lệnh này để test mốc 5/25 thôi, bản thật track tự động từ lịch sử đấu
@bot.command(help="(admin) Track tay 1 game: !track @thành-viên <W|L> [k d a] [tướng]")
@commands.has_permissions(manage_messages=True)
async def track(ctx, member: discord.Member, result,
                k: int = 0, d: int = 0, a: int = 0, champ=""):
    won = result.strip().upper().startswith("W")
    p, moc = add_game(member.display_name, won, k, d, a, champ,
                      discord_id=member.id)
    await ctx.send(f"Đã track game thứ **{p.games}** cho **{p.name}** "
                   f"({'thắng' if won else 'thua'}).")
    if moc:
        await notify(ctx, p, moc, member)


async def notify(ctx, p, moc, member=None):
    if moc == "stats":
        # mốc 25 chỉ DM riêng, không nhắn kênh chung kể cả khi DM lỗi
        user = member
        if user is None and p.discord_id:
            user = bot.get_user(p.discord_id)
            if user is None:
                try:
                    user = await bot.fetch_user(p.discord_id)
                except discord.HTTPException:
                    user = None
        if user is None:
            print(f"Mốc 25 của {p.name}: không tìm thấy user để DM, bỏ qua.")
            return
        avatar = user.display_avatar.url if user.display_avatar else None
        try:
            await user.send(embeds=[milestone_embed(p, moc),
                                    profile_embed(p, avatar)])
        except (discord.Forbidden, discord.HTTPException) as err:
            # người đó tắt DM từ người lạ trong server thì đành chịu,
            # không tự ý đăng lên kênh chung thay thế
            print(f"Mốc 25 của {p.name}: DM không được ({err}).")
        return

    embed = milestone_embed(p, moc)
    channel = bot.get_channel(CHANNEL_ID) if CHANNEL_ID else None
    if isinstance(channel, discord.abc.Messageable):
        await channel.send(embed=embed)
    else:
        await ctx.send(embed=embed)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Chưa có DISCORD_TOKEN. Set biến môi trường, hoặc tạo file .env "
                         "ở thư mục gốc/thư mục bot với dòng DISCORD_TOKEN=... rồi chạy lại.")
    bot.run(TOKEN)
