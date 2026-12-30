# Bot Discord của The P-ARAM Mayhem
# Lệnh slash (gõ /help trong server để xem hết): /profile [thành viên] xem thẻ
# hồ sơ của mình hoặc của người khác, /top bảng xếp hạng, /danhba danh sách
# thành viên, /tien-do xem còn thiếu mấy game, /ping kiểm tra bot còn sống.
# Mấy lệnh này hiện công khai trong kênh cho cả đội cùng xem.
# Đủ 5 game vào danh bạ, bot chào trong kênh. Đủ 25 game mở full stats,
# mốc này chỉ DM riêng cho người đó, không nhắn kênh chung.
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


def sorted_profiles():
    """Mọi hồ sơ đã track, nhiều game trước, hòa thì xếp theo tên cho ổn định."""
    uniq = {id(p): p for p in profiles.values()}
    return sorted(uniq.values(), key=lambda p: (-p.games, p.name.lower()))


def _progress_note(p):
    # chưa mở stats (hoặc chưa liên kết Riot) thì chỉ nói tiến độ,
    # tuyệt đối không kèm winrate/KDA vào bảng xếp hạng hay danh bạ
    if p.stats_visible:
        note = f"winrate {p.winrate:.1f}% · KDA {p.kda:.2f}"
        if p.main_champ:
            note += f" · tướng tủ {p.main_champ}"
        return note
    if p.stats_open:
        return "đủ 25 game, chờ liên kết Riot ID để hiện stats"
    if p.is_member:
        return f"còn {MOC_STATS - p.games} game nữa mở stats"
    return f"còn {MOC_THANH_VIEN - p.games} game nữa vào danh bạ"


def top_embed(limit=10):
    ranked = sorted_profiles()[:limit]
    if not ranked:
        return discord.Embed(
            title="🏆 Bảng xếp hạng The P-ARAM Mayhem",
            description="Chưa track game nào hết. Cả đội lên cầu làm vài trận đi!",
            colour=discord.Colour.gold())
    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for i, p in enumerate(ranked):
        hang = medals[i] if i < len(medals) else f"{i + 1}."
        lines.append(f"{hang} **{p.name}** — {p.games} game · {_progress_note(p)}")
    e = discord.Embed(title="🏆 Bảng xếp hạng The P-ARAM Mayhem",
                      description="\n".join(lines),
                      colour=discord.Colour.gold())
    e.set_footer(text="Xếp theo số game đã track cùng đội · "
                      "đủ 25 game + liên kết Riot ID mới hiện winrate/KDA")
    return e


def danhba_embed(limit=25):
    everyone = sorted_profiles()
    members = [p for p in everyone if p.is_member]
    waiting = [p for p in everyone if not p.is_member]
    e = discord.Embed(title="📒 Danh bạ The P-ARAM Mayhem",
                      colour=discord.Colour.blue())
    if members:
        lines = [f"**{p.name}** — {p.progress_bar()} "
                 f"{min(p.games, MOC_STATS)}/{MOC_STATS} game · {_progress_note(p)}"
                 for p in members[:limit]]
        if len(members) > limit:
            lines.append(f"…và {len(members) - limit} thành viên nữa")
        e.add_field(name=f"Thành viên ({len(members)})", inline=False,
                    value="\n".join(lines))
    else:
        e.add_field(name="Thành viên (0)", inline=False,
                    value=f"Chưa ai đủ {MOC_THANH_VIEN} game. "
                          "Chơi cùng đội vài trận là có tên ở đây!")
    if waiting:
        lines = [f"**{p.name}** — {p.games}/{MOC_THANH_VIEN} game · "
                 f"{_progress_note(p)}" for p in waiting[:limit]]
        if len(waiting) > limit:
            lines.append(f"…và {len(waiting) - limit} người nữa")
        e.add_field(name=f"Đang cày vào đội ({len(waiting)})", inline=False,
                    value="\n".join(lines))
    e.set_footer(text=f"Đủ {MOC_THANH_VIEN} game vào danh bạ · "
                      f"đủ {MOC_STATS} game mở full stats")
    return e


def tiendo_embed(p, name=None):
    """Còn thiếu mấy game tới mốc 5/25. p=None nghĩa là chưa track game nào."""
    name = name or (p.name if p else "")
    games = p.games if p else 0
    if p and p.stats_visible:
        desc = (f"**{name}** đã mở full stats rồi ({games} game). "
                "Gõ `/profile` xem thẻ đầy đủ nhé!")
        color = discord.Colour.gold()
    elif p and p.stats_open:
        desc = (f"**{name}** đủ {MOC_STATS} game rồi, chỉ còn chờ liên kết "
                "Riot ID là stats hiện lên thẻ.")
        color = discord.Colour.gold()
    elif games >= MOC_THANH_VIEN:
        desc = (f"**{name}** đã vào danh bạ ({games} game), còn "
                f"**{MOC_STATS - games} game** nữa là mở full stats.")
        color = discord.Colour.blue()
    else:
        desc = (f"**{name}** đang có {games} game, còn "
                f"**{MOC_THANH_VIEN - games} game** nữa vào danh bạ, "
                f"**{MOC_STATS - games} game** nữa mở full stats.")
        color = discord.Colour.greyple()
    bar = p.progress_bar() if p else "▱" * 10
    e = discord.Embed(title="🧭 Tiến độ lên cầu", description=desc, colour=color)
    e.add_field(name="Tiến độ",
                value=f"{bar} {min(games, MOC_STATS)}/{MOC_STATS} game")
    return e


def help_embed():
    e = discord.Embed(
        title="🏹 Lệnh của bot The P-ARAM Mayhem",
        description="Mọi người xem được hồ sơ của nhau, cứ gõ thẳng trong kênh.",
        colour=discord.Colour.teal())
    e.add_field(name="/profile [thành viên]", inline=False,
                value="Xem thẻ hồ sơ của mình, hoặc tag một người để xem thẻ của họ.")
    e.add_field(name="/top", inline=False,
                value="Bảng xếp hạng theo số game đã track cùng đội.")
    e.add_field(name="/danhba", inline=False,
                value="Danh sách thành viên với tiến độ, kèm mấy bạn đang cày vào đội.")
    e.add_field(name="/tien-do [thành viên]", inline=False,
                value=f"Còn thiếu mấy game nữa tới mốc {MOC_THANH_VIEN} "
                      f"(vào danh bạ) với mốc {MOC_STATS} (mở full stats).")
    e.add_field(name="/ping", inline=False,
                value="Kiểm tra bot còn sống không, độ trễ bao nhiêu.")
    e.add_field(name="/help", inline=False, value="Hiện bảng lệnh này.")
    e.set_footer(text=f"Cơ chế: đủ {MOC_THANH_VIEN} game vào danh bạ, bot chào trong kênh · "
                      f"đủ {MOC_STATS} game mở full stats, bot DM riêng báo mốc · "
                      "chưa liên kết Riot ID thì chưa hiện stats")
    return e


def ping_text(latency_seconds):
    # bot chưa nối xong thì latency là nan, đừng in "nan ms" ra kênh
    if latency_seconds != latency_seconds:  # nan
        return "🏓 Pong! Bot còn sống, đang nối lại nên chưa đo được độ trễ."
    return f"🏓 Pong! Bot còn sống, độ trễ {round(latency_seconds * 1000)} ms."


intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
_synced = False


@bot.event
async def on_ready():
    global _synced
    if not _synced:
        await bot.tree.sync()  # đăng ký mấy slash command với Discord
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
        # hiện công khai luôn, cả đội xem được hồ sơ của nhau
        await interaction.response.send_message(
            f"Chưa có hồ sơ cho **{user.display_name}**. "
            f"Chơi đủ {MOC_THANH_VIEN} game cùng đội là vào danh bạ nhé!")
        return
    avatar = user.display_avatar.url if user.display_avatar else None
    await interaction.response.send_message(embed=profile_embed(p, avatar))


@bot.tree.command(name="top", description="Bảng xếp hạng theo số game đã track")
async def top_slash(interaction: discord.Interaction):
    await interaction.response.send_message(embed=top_embed())


@bot.tree.command(name="danhba", description="Danh sách thành viên và tiến độ")
async def danhba_slash(interaction: discord.Interaction):
    await interaction.response.send_message(embed=danhba_embed())


@bot.tree.command(name="tien-do",
                  description="Còn thiếu mấy game nữa tới mốc 5/25")
@app_commands.describe(member="Xem tiến độ của người này (bỏ trống là của mình)")
async def tien_do_slash(interaction: discord.Interaction,
                        member: discord.Member = None):
    user = member or interaction.user
    await interaction.response.send_message(
        embed=tiendo_embed(_profile_for(user), user.display_name))


@bot.tree.command(name="help", description="Liệt kê các lệnh của bot")
async def help_slash(interaction: discord.Interaction):
    await interaction.response.send_message(embed=help_embed())


@bot.tree.command(name="ping", description="Kiểm tra bot còn sống không")
async def ping_slash(interaction: discord.Interaction):
    await interaction.response.send_message(ping_text(bot.latency))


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
