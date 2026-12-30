# Bot Discord của The P-ARAM Mayhem
# Lệnh slash (gõ /help trong server để xem hết): /profile /card thẻ hồ sơ,
# /stats /streak /today /records phong độ, /champion /augments /duo tra theo
# tướng/lõi/đồng đội, /history /detail lịch sử với báo cáo sau trận,
# /compare so hai người, /leaderboard /top /danhba xếp hạng với danh bạ,
# /ingame /radar trận đang chơi, /health /ping /tien-do kiểm tra tình trạng.
# Mấy lệnh này hiện công khai trong kênh cho cả đội cùng xem.
# Lệnh nào chưa có dữ liệu (chưa nối Riot API, chưa track trận nào...) thì
# bot báo chưa có, không tự chế số.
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
from datetime import date, datetime, timedelta, timezone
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

TZ_VN = timezone(timedelta(hours=7))  # giờ Việt Nam, /today tính theo giờ này
# tên mùa đang chạy, set ARAM_SEASON trong .env nếu muốn /health hiện ra,
# không set thì bot báo chưa cấu hình chứ không tự đoán mùa
MUA_HIEN_TAI = os.environ.get("ARAM_SEASON", "").strip()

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
    champ_wins: Counter = field(default_factory=Counter)
    item_counts: Counter = field(default_factory=Counter)
    augment_counts: Counter = field(default_factory=Counter)
    augment_wins: Counter = field(default_factory=Counter)
    duo_counts: Counter = field(default_factory=Counter)   # tên đồng đội -> số trận chung
    duo_wins: Counter = field(default_factory=Counter)
    best_damage: int = 0        # sát thương cao nhất 1 trận đã track
    best_damage_champ: str = ""
    best_tank: int = 0          # sát thương chống chịu cao nhất 1 trận
    best_tank_champ: str = ""
    recent: list = field(default_factory=list)  # dict từng trận, mới nhất trước, giữ 200 trận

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

# snapshot trận đang chơi, key là discord_id hoặc tên viết thường.
# Chưa nối Riot API nên chỗ này đang trống, /ingame với /radar sẽ báo
# chưa có dữ liệu. Sau này có nguồn trận live thì đổ vào đây:
# {"name", "champ", "minutes", "k", "d", "a", "room", "teammates"}
live_games = {}


def _key(name, discord_id=None):
    return discord_id if discord_id else name.strip().lower()


def get_profile(name, discord_id=None):
    if discord_id and discord_id in profiles:
        return profiles[discord_id]
    return profiles.get(name.strip().lower())


def add_game(name, won, k=0, d=0, a=0, champ="", cs=0, minutes=0,
             items=None, spells=None, augments=None,
             discord_id=None, riot_id="", match_id="", played_at=None,
             teammates=None, damage=0, tank=0):
    # played_at: datetime lúc chơi, bỏ trống thì lấy giờ track (GMT+7),
    # /today dựa vào mốc này. damage/tank = sát thương gây ra/chống chịu.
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
        if won:
            p.champ_wins[champ] += 1
    for item in items or []:
        p.item_counts[item] += 1
    for aug in augments or []:
        p.augment_counts[aug] += 1
        if won:
            p.augment_wins[aug] += 1
    for mate in teammates or []:
        if mate and mate.strip().lower() != p.name.strip().lower():
            p.duo_counts[mate] += 1
            if won:
                p.duo_wins[mate] += 1
    if damage > p.best_damage:
        p.best_damage, p.best_damage_champ = damage, champ
    if tank > p.best_tank:
        p.best_tank, p.best_tank_champ = tank, champ
    luc_choi = played_at or datetime.now(TZ_VN)
    if luc_choi.tzinfo is None:
        luc_choi = luc_choi.replace(tzinfo=TZ_VN)
    p.recent = ([{
        "won": bool(won), "champ": champ, "k": k, "d": d, "a": a, "cs": cs,
        "items": list(items or []), "spells": list(spells or []),
        "augments": list(augments or []),
        "match_id": str(match_id or ""), "minutes": minutes,
        "damage": damage, "tank": tank,
        "teammates": list(teammates or []),
        "played_at": luc_choi.astimezone(TZ_VN).isoformat(),
    }] + p.recent)[:200]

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


def _locked_embed(title, p, name=None):
    """Chưa mở stats thì mọi lệnh tra số đều về đây: chỉ hiện tiến độ."""
    name = name or (p.name if p else "")
    if p is None:
        desc = (f"Chưa có hồ sơ cho **{name}**, chưa track game nào hết. "
                f"Chơi đủ {MOC_THANH_VIEN} game cùng đội là vào danh bạ nhé!")
    elif p.stats_open:
        desc = (f"**{p.name}** đủ {MOC_STATS} game rồi nhưng chưa liên kết "
                "Riot ID, nên chưa hiện stats được.")
    else:
        desc = (f"**{p.name}** đang có {p.games} game, còn "
                f"**{MOC_STATS - p.games} game** nữa mới mở stats. "
                "Trước mốc đó bot chỉ hiện tiến độ thôi.")
    e = discord.Embed(title=title, description=desc,
                      colour=discord.Colour.greyple())
    if p:
        e.add_field(name="Tiến độ",
                    value=f"{p.progress_bar()} {min(p.games, MOC_STATS)}/{MOC_STATS} game")
    return e


def _chua_co(title, desc):
    return discord.Embed(title=title, description=desc,
                         colour=discord.Colour.greyple())


def card_embed(p, avatar_url=None, name=None):
    """Thẻ gọn: hồ sơ + mấy tướng thường dùng nhất."""
    if p is None or not p.stats_visible:
        return _locked_embed("🪪 Thẻ người chơi", p, name)
    e = discord.Embed(title=f"🪪 {p.name} — The P-ARAM Mayhem",
                      description=f"Riot ID: {p.riot_id} · {p.badge_text()}",
                      colour=discord.Colour.gold())
    e.add_field(name="Thắng – Thua", value=f"{p.wins} – {p.losses}")
    e.add_field(name="Winrate", value=f"{p.winrate:.1f}%")
    e.add_field(name="KDA", value=f"{p.kda:.2f}")
    top_champs = p.champ_counts.most_common(3)
    if top_champs:
        lines = []
        for champ, so_tran in top_champs:
            thang = p.champ_wins.get(champ, 0)
            lines.append(f"**{champ}** — {so_tran} trận · "
                         f"thắng {thang / so_tran * 100:.0f}%")
        e.add_field(name="Tướng thường dùng", inline=False,
                    value="\n".join(lines))
    else:
        e.add_field(name="Tướng thường dùng", inline=False,
                    value="Chưa có dữ liệu tướng đã chơi.")
    if p.main_champ:
        e.set_thumbnail(url=champ_icon(p.main_champ))
    elif avatar_url:
        e.set_thumbnail(url=avatar_url)
    e.set_footer(text="Ảnh tướng: Data Dragon (Riot) · gõ /profile xem thẻ đầy đủ")
    return e


def stats_embed(p, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("📊 Phong độ mùa", p, name)
    tieu_de = "📊 Phong độ mùa" + (f" {MUA_HIEN_TAI}" if MUA_HIEN_TAI else "")
    e = discord.Embed(title=f"{tieu_de} — {p.name}",
                      colour=discord.Colour.teal())
    e.add_field(name="Game đã track", value=str(p.games))
    e.add_field(name="Thắng – Thua", value=f"{p.wins} – {p.losses}")
    e.add_field(name="Winrate", value=f"{p.winrate:.1f}%")
    e.add_field(name="KDA", value=f"{p.kda:.2f}")
    e.add_field(name="K/D/A trung bình", value=p.avg_kda())
    e.add_field(name="CS trung bình",
                value=f"{p.cs / p.games:.1f}" if p.games else "—")
    e.add_field(name="Tướng tủ", value=p.main_champ or "—")
    e.add_field(name="Tổng thời gian chơi", value=p.playtime_text())
    e.set_footer(text="Tính trên toàn bộ game đã track, bot chưa tách riêng theo mùa")
    return e


def _streaks(p):
    """Chuỗi hiện tại + chuỗi thắng/thua dài nhất, tính từ trận mới nhất."""
    if not p.recent:
        return None
    dang_thang = p.recent[0]["won"]
    hien_tai = 0
    for r in p.recent:
        if r["won"] != dang_thang:
            break
        hien_tai += 1
    dai_thang = dai_thua = chay = 0
    truoc = None
    for r in reversed(p.recent):
        chay = chay + 1 if r["won"] == truoc else 1
        truoc = r["won"]
        if r["won"]:
            dai_thang = max(dai_thang, chay)
        else:
            dai_thua = max(dai_thua, chay)
    return dang_thang, hien_tai, dai_thang, dai_thua


def streak_embed(p, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("🔥 Chuỗi thắng thua", p, name)
    kq = _streaks(p)
    if not kq:
        return _chua_co("🔥 Chuỗi thắng thua",
                        f"**{p.name}** chưa có trận nào trong lịch sử đã lưu "
                        "nên chưa tính chuỗi được.")
    dang_thang, hien_tai, dai_thang, dai_thua = kq
    chuoi = (f"🔥 Đang thắng **{hien_tai} trận** liên tiếp" if dang_thang
             else f"🧊 Đang thua **{hien_tai} trận** liên tiếp")
    e = discord.Embed(title=f"🔥 Chuỗi thắng thua — {p.name}",
                      description=chuoi, colour=discord.Colour.orange())
    e.add_field(name="Chuỗi thắng dài nhất", value=f"{dai_thang} trận")
    e.add_field(name="Chuỗi thua dài nhất", value=f"{dai_thua} trận")
    e.set_footer(text=f"Tính trên {len(p.recent)} trận gần nhất bot đã lưu")
    return e


def today_embed(p, name=None, now=None):
    if p is None or not p.stats_visible:
        return _locked_embed("🌅 Tổng kết hôm nay", p, name)
    hom_nay = (now or datetime.now(TZ_VN)).astimezone(TZ_VN).date()
    tran_hom_nay = []
    for r in p.recent:
        luc = r.get("played_at", "")
        try:
            ngay = datetime.fromisoformat(luc).astimezone(TZ_VN).date()
        except (ValueError, AttributeError):
            continue
        if ngay == hom_nay:
            tran_hom_nay.append(r)
    ngay_text = hom_nay.strftime("%d/%m/%Y")
    if not tran_hom_nay:
        return _chua_co("🌅 Tổng kết hôm nay",
                        f"Hôm nay ({ngay_text}, GMT+7) **{p.name}** chưa có "
                        "trận nào được track. Chưa có dữ liệu thì bot không đoán.")
    thang = sum(1 for r in tran_hom_nay if r["won"])
    k = sum(r["k"] for r in tran_hom_nay)
    d = sum(r["d"] for r in tran_hom_nay)
    a = sum(r["a"] for r in tran_hom_nay)
    tuong = Counter(r["champ"] for r in tran_hom_nay if r["champ"])
    e = discord.Embed(title=f"🌅 Hôm nay của {p.name} — {ngay_text} (GMT+7)",
                      colour=discord.Colour.teal())
    e.add_field(name="Số trận", value=str(len(tran_hom_nay)))
    e.add_field(name="Thắng – Thua",
                value=f"{thang} – {len(tran_hom_nay) - thang}")
    e.add_field(name="Winrate hôm nay",
                value=f"{thang / len(tran_hom_nay) * 100:.0f}%")
    e.add_field(name="K/D/A cộng dồn", value=f"{k}/{d}/{a}")
    if tuong:
        e.add_field(name="Tướng đã chơi", inline=False,
                    value=", ".join(f"{c} ×{n}" for c, n in tuong.most_common()))
    return e


def records_embed(p, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("💥 Kỷ lục cá nhân", p, name)
    e = discord.Embed(title=f"💥 Kỷ lục của {p.name}",
                      colour=discord.Colour.red())
    if p.best_damage:
        e.add_field(name="Sát thương cao nhất 1 trận",
                    value=f"{p.best_damage:,}".replace(",", ".")
                          + (f" ({p.best_damage_champ})" if p.best_damage_champ else ""))
    else:
        e.add_field(name="Sát thương cao nhất 1 trận",
                    value="Chưa có dữ liệu sát thương được track.")
    if p.best_tank:
        e.add_field(name="Chống chịu cao nhất 1 trận",
                    value=f"{p.best_tank:,}".replace(",", ".")
                          + (f" ({p.best_tank_champ})" if p.best_tank_champ else ""))
    else:
        e.add_field(name="Chống chịu cao nhất 1 trận",
                    value="Chưa có dữ liệu chống chịu được track.")
    if p.recent:
        tran_nhieu_mang = max(p.recent, key=lambda r: r["k"])
        e.add_field(name="Nhiều mạng nhất 1 trận",
                    value=f"{tran_nhieu_mang['k']} mạng"
                          + (f" ({tran_nhieu_mang['champ']})"
                             if tran_nhieu_mang["champ"] else ""))
    e.set_footer(text="Kỷ lục tính trên các trận bot đã track, chưa nối Riot API")
    return e


def augments_embed(p, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("🧬 Lõi thường chọn", p, name)
    if not p.augment_counts:
        return _chua_co("🧬 Lõi thường chọn",
                        f"**{p.name}** chưa có dữ liệu lõi nào được track. "
                        "Track thêm trận có ghi lõi rồi quay lại xem nhé.")
    lines = []
    for aug, so_lan in p.augment_counts.most_common(10):
        thang = p.augment_wins.get(aug, 0)
        lines.append(f"**{aug}** — chọn {so_lan} lần · "
                     f"thắng {thang}/{so_lan} ({thang / so_lan * 100:.0f}%)")
    e = discord.Embed(title=f"🧬 Lõi thường chọn — {p.name}",
                      description="\n".join(lines),
                      colour=discord.Colour.purple())
    e.set_footer(text="Xếp theo số lần chọn, tỉ lệ thắng tính trên trận đã track")
    return e


def duo_embed(p, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("🤝 Đồng đội hay chơi cùng", p, name)
    if not p.duo_counts:
        return _chua_co("🤝 Đồng đội hay chơi cùng",
                        f"**{p.name}** chưa có dữ liệu đồng đội cùng trận. "
                        "Bot chưa nối Riot API nên chưa tự biết ai chơi chung với ai.")
    lines = []
    for mate, so_tran in p.duo_counts.most_common(10):
        thang = p.duo_wins.get(mate, 0)
        lines.append(f"**{mate}** — {so_tran} trận chung · "
                     f"thắng {thang}/{so_tran} ({thang / so_tran * 100:.0f}%)")
    e = discord.Embed(title=f"🤝 Đồng đội của {p.name}",
                      description="\n".join(lines),
                      colour=discord.Colour.green())
    e.set_footer(text="Xếp theo số trận chơi chung đã track")
    return e


def _norm_champ(champ):
    return "".join(champ.lower().split()).replace("'", "").replace(".", "")


def champion_embed(p, champ, limit=100, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("🎯 Thống kê tướng", p, name)
    limit = max(1, min(int(limit or 100), 100))
    tran = [r for r in p.recent if _norm_champ(r["champ"]) == _norm_champ(champ)]
    tran = tran[:limit]
    if not tran:
        return _chua_co("🎯 Thống kê tướng",
                        f"**{p.name}** chưa có trận nào với **{champ}** trong "
                        f"{len(p.recent)} trận gần nhất bot đã lưu.")
    ten_tuong = tran[0]["champ"]
    thang = sum(1 for r in tran if r["won"])
    k = sum(r["k"] for r in tran)
    d = sum(r["d"] for r in tran)
    a = sum(r["a"] for r in tran)
    cs = sum(r["cs"] for r in tran)
    n = len(tran)
    e = discord.Embed(title=f"🎯 {ten_tuong} — {p.name}",
                      colour=discord.Colour.blue())
    e.add_field(name="Số trận", value=str(n))
    e.add_field(name="Thắng – Thua", value=f"{thang} – {n - thang}")
    e.add_field(name="Winrate", value=f"{thang / n * 100:.1f}%")
    e.add_field(name="KDA", value=f"{(k + a) / max(d, 1):.2f}")
    e.add_field(name="K/D/A trung bình", value=f"{k/n:.1f} / {d/n:.1f} / {a/n:.1f}")
    e.add_field(name="CS trung bình", value=f"{cs / n:.1f}")
    e.set_thumbnail(url=champ_icon(ten_tuong))
    e.set_footer(text=f"Tính trên tối đa {limit} trận gần nhất với tướng này")
    return e


def compare_embed(p1, p2, name1="", name2=""):
    e = discord.Embed(title="⚖️ So sánh hai người chơi",
                      colour=discord.Colour.blurple())
    for p, name in ((p1, name1), (p2, name2)):
        ten = p.name if p else name
        if p is None:
            gia_tri = "Chưa có hồ sơ, chưa track game nào."
        elif not p.stats_visible:
            gia_tri = _progress_note(p) + f" ({p.games} game)"
        else:
            gia_tri = (f"{p.games} game · thắng {p.wins} – thua {p.losses} · "
                       f"winrate {p.winrate:.1f}%\nKDA {p.kda:.2f} "
                       f"({p.avg_kda()}) · tướng tủ {p.main_champ or '—'}")
        e.add_field(name=ten, value=gia_tri, inline=False)
    if p1 and p2 and p1.stats_visible and p2.stats_visible:
        if p1.winrate == p2.winrate:
            ket = "Winrate đang hòa nhau."
        else:
            hon = p1 if p1.winrate > p2.winrate else p2
            ket = f"**{hon.name}** đang hơn winrate."
        e.add_field(name="Nhận xét nhanh", value=ket, inline=False)
    else:
        e.set_footer(text=f"Chưa đủ {MOC_STATS} game hoặc chưa liên kết Riot ID "
                          "thì phía đó chỉ hiện tiến độ")
    return e


def leaderboard_embed(limit=10, metric="games"):
    limit = max(1, min(int(limit or 10), 25))
    if metric in ("winrate", "kda"):
        du_dieu_kien = [p for p in sorted_profiles() if p.stats_visible]
        if not du_dieu_kien:
            return _chua_co(
                "🏆 Bảng xếp hạng",
                f"Chưa ai đủ {MOC_STATS} game + liên kết Riot ID nên chưa "
                "xếp hạng theo winrate/KDA được. Thử `/leaderboard` xếp "
                "theo số game xem tiến độ cả đội.")
        if metric == "winrate":
            du_dieu_kien.sort(key=lambda p: (-p.winrate, -p.games))
            mo_ta = lambda p: f"winrate {p.winrate:.1f}% · {p.games} game"
        else:
            du_dieu_kien.sort(key=lambda p: (-p.kda, -p.games))
            mo_ta = lambda p: f"KDA {p.kda:.2f} · {p.games} game"
        medals = ["🥇", "🥈", "🥉"]
        lines = [f"{medals[i] if i < 3 else f'{i + 1}.'} **{p.name}** — {mo_ta(p)}"
                 for i, p in enumerate(du_dieu_kien[:limit])]
        e = discord.Embed(title="🏆 Bảng xếp hạng The P-ARAM Mayhem",
                          description="\n".join(lines),
                          colour=discord.Colour.gold())
        e.set_footer(text=f"Chỉ tính người đã đủ {MOC_STATS} game + liên kết Riot ID")
        return e
    return top_embed(limit)


def _match_line(r):
    line = ("🟢 Thắng" if r["won"] else "🔴 Thua")
    if r["champ"]:
        line += f" · {r['champ']}"
    line += f" · {r['k']}/{r['d']}/{r['a']}"
    if r.get("match_id"):
        line += f" · mã `{r['match_id']}`"
    return line


HISTORY_PER_PAGE = 5


def history_pages(p):
    if not p or not p.recent:
        return 0
    return (len(p.recent) + HISTORY_PER_PAGE - 1) // HISTORY_PER_PAGE


def history_embed(p, page=0, name=None):
    if p is None or not p.stats_visible:
        return _locked_embed("📜 Lịch sử đấu", p, name)
    if not p.recent:
        return _chua_co("📜 Lịch sử đấu",
                        f"**{p.name}** chưa có trận nào trong lịch sử đã lưu.")
    tong_trang = history_pages(p)
    page = max(0, min(page, tong_trang - 1))
    dau = page * HISTORY_PER_PAGE
    lines = [f"{dau + i + 1}. {_match_line(r)}"
             for i, r in enumerate(p.recent[dau:dau + HISTORY_PER_PAGE])]
    e = discord.Embed(title=f"📜 Lịch sử đấu — {p.name}",
                      description="\n".join(lines),
                      colour=discord.Colour.blue())
    e.set_footer(text=f"Trang {page + 1}/{tong_trang} · chọn một trận ở menu "
                      "dưới để xem báo cáo, hoặc gõ /detail kèm mã trận")
    return e


def find_match(match_id):
    """Tìm trận theo mã trong lịch sử mọi hồ sơ. Trả (profile, trận) hoặc None."""
    match_id = str(match_id).strip()
    if not match_id:
        return None
    for p in sorted_profiles():
        for r in p.recent:
            if r.get("match_id") == match_id:
                return p, r
    return None


def detail_embed(p, r):
    e = discord.Embed(
        title=f"🧾 Báo cáo sau trận — {p.name}",
        description=("🟢 Thắng" if r["won"] else "🔴 Thua")
                    + (f" · {r['champ']}" if r["champ"] else ""),
        colour=discord.Colour.green() if r["won"] else discord.Colour.red())
    if r.get("match_id"):
        e.add_field(name="Mã trận", value=f"`{r['match_id']}`")
    e.add_field(name="K/D/A", value=f"{r['k']}/{r['d']}/{r['a']}")
    e.add_field(name="CS", value=str(r["cs"]) if r["cs"] else "—")
    if r.get("minutes"):
        e.add_field(name="Thời lượng", value=f"{r['minutes']} phút")
    if r.get("damage"):
        e.add_field(name="Sát thương gây ra",
                    value=f"{r['damage']:,}".replace(",", "."))
    if r.get("tank"):
        e.add_field(name="Sát thương chống chịu",
                    value=f"{r['tank']:,}".replace(",", "."))
    if r["items"]:
        e.add_field(name="Đồ đã lên", inline=False, value=", ".join(r["items"]))
    if r["spells"]:
        e.add_field(name="Phép bổ trợ", inline=False, value=", ".join(r["spells"]))
    if r["augments"]:
        e.add_field(name="Lõi đã chọn", inline=False, value=", ".join(r["augments"]))
    if r.get("teammates"):
        e.add_field(name="Đồng đội", inline=False, value=", ".join(r["teammates"]))
    if r.get("played_at"):
        try:
            luc = datetime.fromisoformat(r["played_at"]).astimezone(TZ_VN)
            e.add_field(name="Thời gian", value=luc.strftime("%H:%M %d/%m/%Y (GMT+7)"))
        except ValueError:
            pass
    if r["champ"]:
        e.set_thumbnail(url=champ_icon(r["champ"]))
    return e


def detail_by_id_embed(match_id):
    tim_thay = find_match(match_id)
    if not tim_thay:
        return _chua_co("🧾 Báo cáo sau trận",
                        f"Không tìm thấy trận nào có mã `{match_id}` trong "
                        "dữ liệu đã track. Bot chưa nối Riot API nên chỉ tra "
                        "được trận đã ghi lại kèm mã.")
    p, r = tim_thay
    if not p.stats_visible:
        return _locked_embed("🧾 Báo cáo sau trận", p)
    return detail_embed(p, r)


def ingame_embed(p=None, name=None):
    """Snapshot trận đang chơi của một người (nếu có dữ liệu live)."""
    snap = None
    if p is not None:
        snap = live_games.get(p.discord_id) or live_games.get(p.name.lower())
    elif name:
        snap = live_games.get(name.strip().lower())
    if not snap:
        ten = p.name if p else (name or "")
        ai = f" của **{ten}**" if ten else ""
        return _chua_co("🎮 Trận đang chơi",
                        f"Chưa có dữ liệu trận đang chơi{ai}. Bot chưa nối "
                        "Riot API nên chưa tự thấy ai đang trong trận, "
                        "không phải là không ai chơi đâu.")
    e = discord.Embed(title=f"🎮 Đang trong trận — {snap.get('name', '')}",
                      colour=discord.Colour.green())
    if snap.get("champ"):
        e.add_field(name="Tướng", value=snap["champ"])
        e.set_thumbnail(url=champ_icon(snap["champ"]))
    if snap.get("minutes") is not None:
        e.add_field(name="Đã chơi", value=f"{snap['minutes']} phút")
    if snap.get("k") is not None:
        e.add_field(name="K/D/A", value=f"{snap['k']}/{snap.get('d', 0)}/{snap.get('a', 0)}")
    if snap.get("room"):
        e.add_field(name="Phòng", value=str(snap["room"]))
    if snap.get("teammates"):
        e.add_field(name="Đồng đội", inline=False,
                    value=", ".join(snap["teammates"]))
    return e


def radar_embed():
    if not live_games:
        return _chua_co("📡 Radar phòng đang chơi",
                        "Chưa có dữ liệu phòng nào đang chơi. Bot chưa nối "
                        "Riot API nên radar chưa quét được trận live.")
    phong = {}
    for snap in live_games.values():
        phong.setdefault(str(snap.get("room") or "Chưa rõ phòng"), []).append(snap)
    e = discord.Embed(title="📡 Radar phòng đang chơi",
                      colour=discord.Colour.green())
    for ten_phong, nguoi in phong.items():
        lines = [f"**{s.get('name', '?')}**"
                 + (f" · {s['champ']}" if s.get("champ") else "")
                 + (f" · {s['minutes']} phút" if s.get("minutes") is not None else "")
                 for s in nguoi]
        e.add_field(name=ten_phong, inline=False, value="\n".join(lines))
    return e


def health_embed(latency_seconds):
    e = discord.Embed(title="🩺 Tình trạng bot The P-ARAM Mayhem",
                      colour=discord.Colour.teal())
    if latency_seconds != latency_seconds:  # nan, chưa nối xong
        e.add_field(name="Kết nối Discord", value="Đang nối, chưa đo được độ trễ")
    else:
        e.add_field(name="Kết nối Discord",
                    value=f"Ổn, độ trễ {round(latency_seconds * 1000)} ms")
    e.add_field(name="Mùa hiện tại",
                value=MUA_HIEN_TAI or "Chưa cấu hình (set ARAM_SEASON trong .env)")
    e.add_field(name="Riot API", value="Chưa nối, stats lấy từ dữ liệu track tay/tự ghi")
    e.add_field(name="Hồ sơ đã track", value=str(len(sorted_profiles())))
    e.add_field(name="Game đã track",
                value=str(sum(p.games for p in sorted_profiles())))
    e.add_field(name="Trận live đang thấy", value=str(len(live_games)))
    e.set_footer(text="Dữ liệu đang giữ trong RAM, khởi động lại bot là mất")
    return e


def help_embed():
    e = discord.Embed(
        title="🏹 Lệnh của bot The P-ARAM Mayhem",
        description="Mọi người xem được hồ sơ của nhau, cứ gõ thẳng trong kênh. "
                    "Lệnh tra stats có thể tag thêm thành viên để xem của người đó.",
        colour=discord.Colour.teal())
    e.add_field(name="Hồ sơ & phong độ", inline=False, value=(
        "`/profile` thẻ hồ sơ đầy đủ · `/card` thẻ gọn + tướng thường dùng\n"
        "`/stats` phong độ mùa · `/streak` chuỗi thắng thua\n"
        "`/today` tổng kết hôm nay (GMT+7) · `/records` kỷ lục sát thương/chống chịu\n"
        "`/tien-do` còn thiếu mấy game tới mốc 5/25"))
    e.add_field(name="Tra theo tướng, lõi, đồng đội", inline=False, value=(
        "`/champion` thống kê một tướng (tối đa 100 trận gần nhất)\n"
        "`/augments` lõi thường chọn + tỉ lệ thắng\n"
        "`/duo` đồng đội hay chơi cùng + tỉ lệ thắng chung\n"
        "`/compare` so sánh hai người chơi"))
    e.add_field(name="Lịch sử & trận đấu", inline=False, value=(
        "`/history` lịch sử đấu, lật trang và chọn trận xem báo cáo\n"
        "`/detail` báo cáo sau trận theo mã trận\n"
        "`/ingame` trận đang chơi · `/radar` phòng đang chơi"))
    e.add_field(name="Cả đội & hệ thống", inline=False, value=(
        "`/leaderboard` bảng xếp hạng (game/winrate/KDA) · `/top` xếp theo số game\n"
        "`/danhba` danh sách thành viên · `/health` tình trạng kết nối/mùa\n"
        "`/ping` kiểm tra bot · `/help` bảng lệnh này"))
    e.set_footer(text=f"Cơ chế: đủ {MOC_THANH_VIEN} game vào danh bạ, bot chào trong kênh · "
                      f"đủ {MOC_STATS} game mở full stats, bot DM riêng báo mốc · "
                      "chưa liên kết Riot ID thì chưa hiện stats · "
                      "chưa có dữ liệu thì bot báo chưa có")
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
        # sync theo từng server bot đang ở cho lệnh hiện ngay,
        # sync global chờ Discord cập nhật lâu lắm
        for guild in bot.guilds:
            bot.tree.copy_global_to(guild=guild)
            try:
                await bot.tree.sync(guild=guild)
            except discord.HTTPException as loi:
                print(f"Sync lệnh cho server {guild.name} bị lỗi: {loi}")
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


class HistoryView(discord.ui.View):
    """Lật trang lịch sử + chọn trận xem báo cáo, hiện công khai trong kênh."""

    def __init__(self, p, page=0):
        super().__init__(timeout=300)
        self.p = p
        self.page = page
        self._refresh()

    def _refresh(self):
        self.clear_items()
        tong_trang = history_pages(self.p)
        dau = self.page * HISTORY_PER_PAGE
        options = []
        for i, r in enumerate(self.p.recent[dau:dau + HISTORY_PER_PAGE]):
            nhan = f"{dau + i + 1}. {'Thắng' if r['won'] else 'Thua'}"
            if r["champ"]:
                nhan += f" · {r['champ']}"
            nhan += f" · {r['k']}/{r['d']}/{r['a']}"
            options.append(discord.SelectOption(label=nhan[:100],
                                                value=str(dau + i)))
        select = discord.ui.Select(placeholder="Chọn một trận để xem báo cáo…",
                                   options=options)
        select.callback = self._chon_tran
        self.add_item(select)
        truoc = discord.ui.Button(label="◀ Trang trước",
                                  disabled=self.page <= 0)
        truoc.callback = self._trang_truoc
        self.add_item(truoc)
        sau = discord.ui.Button(label="Trang sau ▶",
                                disabled=self.page >= tong_trang - 1)
        sau.callback = self._trang_sau
        self.add_item(sau)

    async def _chon_tran(self, interaction):
        idx = int(interaction.data["values"][0])
        await interaction.response.send_message(
            embed=detail_embed(self.p, self.p.recent[idx]))

    async def _trang_truoc(self, interaction):
        self.page = max(0, self.page - 1)
        self._refresh()
        await interaction.response.edit_message(
            embed=history_embed(self.p, self.page), view=self)

    async def _trang_sau(self, interaction):
        self.page = min(history_pages(self.p) - 1, self.page + 1)
        self._refresh()
        await interaction.response.edit_message(
            embed=history_embed(self.p, self.page), view=self)


def _member_arg(interaction, member):
    user = member or interaction.user
    return user, _profile_for(user)


@bot.tree.command(name="card", description="Thẻ người chơi gọn + tướng thường dùng")
@app_commands.describe(member="Xem thẻ của người này (bỏ trống là của mình)")
async def card_slash(interaction: discord.Interaction,
                     member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    avatar = user.display_avatar.url if user.display_avatar else None
    await interaction.response.send_message(
        embed=card_embed(p, avatar, user.display_name))


@bot.tree.command(name="stats", description="Phong độ mùa của một người")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def stats_slash(interaction: discord.Interaction,
                      member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=stats_embed(p, user.display_name))


@bot.tree.command(name="streak", description="Chuỗi thắng thua hiện tại")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def streak_slash(interaction: discord.Interaction,
                       member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=streak_embed(p, user.display_name))


@bot.tree.command(name="today", description="Tổng kết hôm nay theo giờ GMT+7")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def today_slash(interaction: discord.Interaction,
                      member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=today_embed(p, user.display_name))


@bot.tree.command(name="records",
                  description="Kỷ lục sát thương/chống chịu cao nhất một trận")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def records_slash(interaction: discord.Interaction,
                        member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=records_embed(p, user.display_name))


@bot.tree.command(name="augments",
                  description="Lõi thường chọn và tỉ lệ thắng theo lõi")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def augments_slash(interaction: discord.Interaction,
                         member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=augments_embed(p, user.display_name))


@bot.tree.command(name="duo",
                  description="Đồng đội hay chơi cùng và tỉ lệ thắng chung")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def duo_slash(interaction: discord.Interaction,
                    member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(embed=duo_embed(p, user.display_name))


@bot.tree.command(name="champion",
                  description="Thống kê một tướng, tối đa 100 trận gần nhất")
@app_commands.describe(champ="Tên tướng, ví dụ Braum",
                       member="Xem của người này (bỏ trống là của mình)",
                       limit="Số trận gần nhất đem tính, 1-100")
async def champion_slash(interaction: discord.Interaction, champ: str,
                         member: discord.Member = None,
                         limit: app_commands.Range[int, 1, 100] = 100):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(
        embed=champion_embed(p, champ, limit, user.display_name))


@bot.tree.command(name="compare", description="So sánh hai người chơi")
@app_commands.describe(member1="Người thứ nhất", member2="Người thứ hai")
async def compare_slash(interaction: discord.Interaction,
                        member1: discord.Member, member2: discord.Member):
    await interaction.response.send_message(embed=compare_embed(
        _profile_for(member1), _profile_for(member2),
        member1.display_name, member2.display_name))


@bot.tree.command(name="history",
                  description="Lịch sử đấu, lật trang và chọn trận xem báo cáo")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def history_slash(interaction: discord.Interaction,
                        member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    embed = history_embed(p, 0, user.display_name)
    if p and p.stats_visible and p.recent:
        await interaction.response.send_message(embed=embed, view=HistoryView(p))
    else:
        await interaction.response.send_message(embed=embed)


@bot.tree.command(name="detail", description="Báo cáo sau trận theo mã trận")
@app_commands.describe(match_id="Mã trận đã track, xem trong /history")
async def detail_slash(interaction: discord.Interaction, match_id: str):
    await interaction.response.send_message(embed=detail_by_id_embed(match_id))


@bot.tree.command(name="ingame", description="Snapshot trận đang chơi")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def ingame_slash(interaction: discord.Interaction,
                       member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(
        embed=ingame_embed(p, user.display_name))


@bot.tree.command(name="radar", description="Các phòng đang chơi")
async def radar_slash(interaction: discord.Interaction):
    await interaction.response.send_message(embed=radar_embed())


@bot.tree.command(name="leaderboard", description="Bảng xếp hạng cả đội")
@app_commands.describe(limit="Hiện bao nhiêu người, 1-25",
                       metric="Xếp theo số game, winrate hay KDA")
@app_commands.choices(metric=[
    app_commands.Choice(name="Số game", value="games"),
    app_commands.Choice(name="Winrate", value="winrate"),
    app_commands.Choice(name="KDA", value="kda"),
])
async def leaderboard_slash(interaction: discord.Interaction,
                            limit: app_commands.Range[int, 1, 25] = 10,
                            metric: app_commands.Choice[str] = None):
    await interaction.response.send_message(embed=leaderboard_embed(
        limit, metric.value if metric else "games"))


@bot.tree.command(name="health",
                  description="Tình trạng kết nối, mùa và dữ liệu của bot")
async def health_slash(interaction: discord.Interaction):
    await interaction.response.send_message(embed=health_embed(bot.latency))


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
