# Bot Discord của The P-ARAM Mayhem
# Lệnh slash (gõ /help trong server để xem hết): /link gắn Riot ID,
# /profile /card thẻ hồ sơ,
# /stats /streak /today /records phong độ, /champion /augments /duo tra theo
# tướng/lõi/đồng đội, /history /detail lịch sử với báo cáo sau trận,
# /compare so hai người, /leaderboard /top /danhba xếp hạng với danh bạ,
# /ingame /radar trận đang chơi, /health /ping /tien-do kiểm tra tình trạng.
# Mấy lệnh xem thông tin/lịch sử/stats đều hiện công khai trong kênh cho cả
# đội cùng xem, không ephemeral, và đều tag thêm thành viên được để xem của
# người khác (bỏ trống là xem của mình; /compare bỏ trống người thứ hai thì
# so với chính mình, /detail bỏ trống mã trận thì lấy trận mới nhất).
# Chỉ /link là trả riêng cho người gõ lệnh.
# Lệnh nào chưa có dữ liệu (chưa link Riot ID, chưa track trận nào...) thì
# bot báo chưa có, không tự chế số.
# Đủ 5 game vào danh bạ, bot chào trong kênh. Đủ 25 game mở full stats,
# mốc này chỉ DM riêng cho người đó, không nhắn kênh chung.
# Ai gõ /link gắn Riot ID xong, bot tự quét trận ARAM/Mayhem mới của người
# đó vài phút một lần qua Riot API (khu vực asia) rồi ghi vào hồ sơ.
# Ngoài ra bot tra spectator-v5 ở khu vực vn2 mỗi 90 giây (chỉnh bằng
# RIOT_LIVE_POLL_SECONDS, 60-120) cho người đã link: ai đang trong trận
# ARAM/Mayhem thì hiện ở /ingame, /radar và phần Đang giao tranh trên trang
# chủ, hết trận tự mất. Chưa đủ 25 game vẫn hiện đang chơi (tướng, map nếu
# xác định được, thời gian, đồng đội cùng phòng) nhưng không lộ stats nào;
# spectator cũng không trả KDA nên bot không bịa số đó.
# Lưu ý: trận ARAM thường (queue 450) lấy được, còn ARAM Mayhem (queue 2400)
# Riot chưa mở cho match-v5 công khai, thường trả 403 — bot vẫn hỏi cả hai,
# Riot mở lúc nào là track được lúc đó, gặp 403 thì bỏ qua trận đó.
# Hồ sơ + link + mã trận đã ghi lưu ở bot/data/profiles.json (đã gitignore),
# khởi động lại không mất, cũng không ghi trùng trận cũ.
# /compare, /leaderboard, /detail, /radar trả thẻ ảnh (bot/the_anh.py,
# cần Pillow — xem requirements.txt ở gốc repo) kèm menu chọn cửa sổ
# 20/50/100 trận, chọn bảng xếp hạng, phân tích trận, chọn phòng live.
# Thiếu Pillow hoặc tải ảnh tướng/đồ không được thì bot gửi embed chữ
# thay thế, không chết. Trận mới track lưu snapshot đủ 10 người (vàng,
# cấp, đội, trang bị/lõi theo mã, mũ poro, cầu tuyết) để phân tích;
# trận cũ thiếu snapshot thì thẻ ghi rõ phần chưa có dữ liệu.
# Thấy trận live mới của người đã link mà DISCORD_CHANNEL_ID đã cấu hình
# thì bot báo một lần vào kênh đó kèm snapshot hai đội, chống trùng theo
# mã trận và nhớ qua restart (lưu cùng profiles.json); chưa cấu hình
# kênh thì chỉ /radar hiện, /health báo rõ.
# Dự đoán vui CHỈ mở ở trận custom ARAM (spectator-v5 trả
# gameType=CUSTOM_GAME), tuyệt đối không mở cho ARAM thường/Mayhem
# matchmaking: nút chọn đội thắng + menu chọn MVP trong snapshot, mỗi
# người một phiếu, đổi được trước khi khóa (2 phút từ lúc mở hoặc đồng
# hồ trận qua 5 phút, mốc nào tới trước). Match-v5 với khóa thường
# không trả kết quả custom (lịch sử custom cần người chơi đồng ý qua
# RSO/tournament code) nên bot không tự bịa kết quả: trận xong, người
# đã link có mặt trong trận custom đó hoặc quản trị chốt đội thắng +
# MVP bằng nút xác nhận trong /du-doan-mo, chống chốt trùng qua
# restart. Đúng đội +10 điểm vui, đúng MVP +20, đúng cả hai cộng thêm
# chuỗi dự đoán. Custom không tính vào mốc 5/25, không vào stats và
# không xuất ra trang công khai. /du-doan xem bảng điểm tuần/toàn thời
# gian, /du-doan-mo xem trận custom đang mở dự đoán.
# Chạy: pip install -r requirements.txt rồi set DISCORD_TOKEN,
# python bot/discord_bot.py
# Không set biến môi trường thì bot tự đọc file .env ở thư mục gốc hoặc thư mục bot/
# (DISCORD_TOKEN=..., DISCORD_CHANNEL_ID=..., RIOT_API_KEY=...).
# File .env đã có trong .gitignore, token/khóa tuyệt đối không ghi vào code/repo.
# Chưa set RIOT_API_KEY thì bot vẫn chạy bình thường, chỉ là /link với quét
# trận tự động tạm tắt, /health sẽ báo chưa có khóa.
# Có GITHUB_TOKEN trong .env thì sau mỗi lần ghi trận/link/chạm mốc, bot xuất
# dữ liệu đã lọc cho trang công khai rồi đẩy data/public.json lên repo
# emtisnguyen/the-p-aram-mayhem qua GitHub API. Không có token thì bỏ qua êm,
# /health báo chưa bật. Token chỉ để trong .env trên máy chạy bot, không ghi
# vào code/repo, file public.json cũng không chứa puuid hay token.
# Danh bạ trên trang là lưới thẻ thành viên: bot ghi lại tên hiển thị,
# @username, avatar, banner + màu nhấn hồ sơ Discord (nếu tài khoản thật sự
# có) mỗi khi thấy người đó trong server/lệnh, lúc khởi động thì quét lại
# thành viên đã track và fetch hồ sơ Discord một lượt để banner/màu nhấn
# hiện ra. Người cũ chưa được bot thấy lại thì thẻ dùng nền tướng tủ thật
# từ Riot hoặc nền cầu băng, không bịa ảnh. Dưới 25 game thẻ chỉ hiện
# tiến độ + tướng tủ, tuyệt đối không winrate/KDA.
# Bật Message Content Intent + Server Members Intent trong Developer Portal
# (lệnh !track của admin cần đọc nội dung tin nhắn).

import asyncio
import base64
import io
import json
import os
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import aiohttp  # discord.py kéo theo sẵn, dùng luôn cho Riot API
import discord
from discord import app_commands
from discord.ext import commands, tasks

try:
    import the_anh  # thẻ ảnh + tính cửa sổ trận, cùng thư mục bot/
except ImportError:  # chạy kiểu module từ gốc repo
    from bot import the_anh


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

# khóa Riot API, lấy ở developer.riotgames.com, để trong .env cùng token.
# Khóa dev hết hạn sau 24 giờ, hết hạn thì /link báo lỗi, tạo khóa mới dán lại.
RIOT_API_KEY = os.environ.get("RIOT_API_KEY", "").strip()
# bao lâu quét trận mới một lần, set RIOT_POLL_MINUTES trong .env nếu muốn
try:
    RIOT_POLL_MINUTES = max(1, min(30, int(os.environ.get("RIOT_POLL_MINUTES", "3"))))
except ValueError:
    RIOT_POLL_MINUTES = 3
# bao lâu tra trận đang chơi một lần qua spectator-v5, mặc định 90 giây,
# kẹp trong 60-120 giây cho đúng nhịp 1-2 phút mà không spam Riot API
try:
    RIOT_LIVE_POLL_SECONDS = max(60, min(120, int(
        os.environ.get("RIOT_LIVE_POLL_SECONDS", "90"))))
except ValueError:
    RIOT_LIVE_POLL_SECONDS = 90
# spectator đi theo platform (máy chủ game), đội chơi ở VN nên mặc định vn2;
# ai chơi server khác thì set RIOT_PLATFORM trong .env
RIOT_PLATFORM = os.environ.get("RIOT_PLATFORM", "vn2").strip().lower()
if not RIOT_PLATFORM.isalnum():
    RIOT_PLATFORM = "vn2"

MOC_THANH_VIEN = 5
MOC_STATS = 25

TZ_VN = timezone(timedelta(hours=7))  # giờ Việt Nam, /today tính theo giờ này
# tên mùa đang chạy, set ARAM_SEASON trong .env nếu muốn /health hiện ra,
# không set thì bot báo chưa cấu hình chứ không tự đoán mùa
MUA_HIEN_TAI = os.environ.get("ARAM_SEASON", "").strip()

DDRAGON = "16.24.1"  # version Data Dragon lấy icon tướng/đồ, khớp trang web


def champ_icon(champ):
    return f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON}/img/champion/{champ}.png"


@dataclass
class Profile:
    name: str
    discord_id: int = None
    riot_id: str = ""
    puuid: str = ""              # gắn lúc /link, không hiện ra kênh bao giờ
    seen_match_ids: list = field(default_factory=list)  # mã trận đã ghi/bỏ qua
    needs_baseline: bool = False  # mới link mà chưa chốt được danh sách trận cũ
    games: int = 0
    progress_only_games: int = 0  # Mayhem chỉ biết đã chơi, không biết thắng/thua
    counted_live_game_ids: list = field(default_factory=list)
    wins: int = 0
    k: int = 0
    d: int = 0
    a: int = 0
    cs: int = 0
    playtime_minutes: int = 0
    joined_at: str = ""          # ngày đủ 5 game, chính thức vào đội
    # thông tin Discord công khai cho thẻ danh bạ trên trang, bot ghi lại
    # mỗi khi thấy người này; hồ sơ cũ chưa có thì để trống, trang tự dùng
    # nền tướng tủ/nền cầu băng thay banner, không bịa ảnh người.
    discord_username: str = ""        # @username (user.name)
    discord_display_name: str = ""    # tên hiển thị trong server
    avatar_url: str = ""              # CDN Discord, display_avatar
    banner_url: str = ""              # chỉ có khi tài khoản thật sự có banner
    accent_color: str = ""            # màu nhấn hồ sơ dạng #rrggbb, nếu có
    discord_joined_at: str = ""       # ngày vào server Discord (ISO), nếu thấy
    first_seen_at: str = ""           # lần đầu bot ghi hồ sơ này (ISO)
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
        return max(0, self.games - self.progress_only_games - self.wins)

    @property
    def winrate(self):
        known = self.games - self.progress_only_games
        return self.wins / known * 100 if known else 0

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


# danh bạ, key là discord_id nếu có, không thì tên viết thường.
# Lưu xuống file JSON local cho khỏi mất khi restart, file nằm trong data/
# đã có sẵn trong .gitignore nên không lọt lên repo.
profiles = {}

DATA_FILE = Path(os.environ.get(
    "BOT_DATA_FILE",
    Path(__file__).resolve().parent / "data" / "profiles.json"))


def _profile_to_dict(p):
    return {
        "name": p.name, "discord_id": p.discord_id, "riot_id": p.riot_id,
        "puuid": p.puuid, "seen_match_ids": p.seen_match_ids[-500:],
        "needs_baseline": p.needs_baseline,
        "games": p.games, "progress_only_games": p.progress_only_games,
        "counted_live_game_ids": p.counted_live_game_ids[-500:], "wins": p.wins, "k": p.k, "d": p.d, "a": p.a,
        "cs": p.cs, "playtime_minutes": p.playtime_minutes,
        "joined_at": p.joined_at, "badges": p.badges,
        "discord_username": p.discord_username,
        "discord_display_name": p.discord_display_name,
        "avatar_url": p.avatar_url, "banner_url": p.banner_url,
        "accent_color": p.accent_color,
        "discord_joined_at": p.discord_joined_at,
        "first_seen_at": p.first_seen_at,
        "champ_counts": dict(p.champ_counts), "champ_wins": dict(p.champ_wins),
        "item_counts": dict(p.item_counts),
        "augment_counts": dict(p.augment_counts),
        "augment_wins": dict(p.augment_wins),
        "duo_counts": dict(p.duo_counts), "duo_wins": dict(p.duo_wins),
        "best_damage": p.best_damage, "best_damage_champ": p.best_damage_champ,
        "best_tank": p.best_tank, "best_tank_champ": p.best_tank_champ,
        "recent": p.recent,
    }


def _profile_from_dict(data):
    p = Profile(name=data.get("name", "?"), discord_id=data.get("discord_id"))
    for truong in ("riot_id", "puuid", "seen_match_ids", "needs_baseline",
                   "games", "progress_only_games", "counted_live_game_ids",
                   "wins", "k", "d", "a", "cs", "playtime_minutes",
                   "joined_at", "badges", "best_damage", "best_damage_champ",
                   "best_tank", "best_tank_champ", "recent",
                   "discord_username", "discord_display_name", "avatar_url",
                   "banner_url", "accent_color", "discord_joined_at",
                   "first_seen_at"):
        if truong in data:
            setattr(p, truong, data[truong])
    for truong in ("champ_counts", "champ_wins", "item_counts",
                   "augment_counts", "augment_wins", "duo_counts", "duo_wins"):
        setattr(p, truong, Counter(data.get(truong) or {}))
    return p


# mã trận live đã báo vào kênh thông báo, lưu cùng profiles.json để
# restart giữa trận không báo lại. File cũ chưa có trường này vẫn đọc
# bình thường (mặc định rỗng).
announced_live_games = []

# Dự đoán vui của trận custom, key là mã trận kiểu VN2_123456789, lưu
# cùng profiles.json: snapshot 10 người (Riot ID/tướng/đội, không
# puuid), phiếu của từng người Discord, kết quả chốt tay + điểm đã
# trả. File cũ chưa có trường này vẫn đọc bình thường (mặc định rỗng).
predictions = {}


def save_profiles(path=None):
    path = Path(path) if path else DATA_FILE
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tam = path.with_suffix(".json.tmp")
        tam.write_text(json.dumps(
            {"version": 1,
             "announced_live_games": announced_live_games[-200:],
             "predictions": predictions,
             "profiles": [_profile_to_dict(p) for p in sorted_profiles()]},
            ensure_ascii=False), encoding="utf-8")
        tam.replace(path)  # ghi file tạm rồi đổi tên, tắt ngang không hỏng file
    except OSError as loi:
        print(f"Lưu hồ sơ không được ({loi}), dữ liệu vẫn còn trong RAM.")


def load_profiles(path=None):
    path = Path(path) if path else DATA_FILE
    if not path.is_file():
        return 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        announced_live_games[:] = [
            str(x) for x in data.get("announced_live_games") or []][-200:]
        predictions.clear()
        du_doan_cu = data.get("predictions")
        if isinstance(du_doan_cu, dict):
            for ma, muc in du_doan_cu.items():
                if isinstance(muc, dict):
                    predictions[str(ma)] = muc
        for muc in data.get("profiles", []):
            p = _profile_from_dict(muc)
            profiles[_key(p.name, p.discord_id)] = p
    except (OSError, ValueError) as loi:
        print(f"Đọc file hồ sơ cũ không được ({loi}), bắt đầu từ danh bạ trống.")
        return 0
    return len(profiles)



# snapshot trận đang chơi, key là discord_id của người đã link.
# poll_live_once() tra spectator-v5 rồi ghi đè nguyên dict này mỗi vòng:
# đang trong trận ARAM/Mayhem thì có mặt, hết trận (Riot trả 404) là tự mất.
# Mỗi snapshot: {"name", "riot_id", "champ", "champion_id", "mode",
# "queue_id", "map", "map_id", "game_id", "team_id", "started_at",
# "minutes", "teammates", "roommates"} — teammates/roommates là tên thành
# viên đội đã link cùng đội/cùng phòng, không phải Riot ID người lạ.
live_games = {}

# tình trạng vòng tra trận live để /health với /ingame báo lại cho đúng,
# không chứa khóa hay puuid
live_state = {"last_poll": None, "last_error": ""}


def _key(name, discord_id=None):
    return discord_id if discord_id else name.strip().lower()


load_profiles()


def get_profile(name, discord_id=None):
    if discord_id and discord_id in profiles:
        return profiles[discord_id]
    return profiles.get(name.strip().lower())


def _asset_url(asset, size):
    """URL CDN của avatar/banner Discord, asset rỗng thì trả chuỗi trống."""
    if not asset:
        return ""
    try:
        return asset.with_size(size).url
    except Exception:
        return getattr(asset, "url", "") or ""


def ghi_nhan_discord(user, day_du=False):
    """Ghi lại thông tin Discord công khai của một người đã có hồ sơ.

    Gọi mỗi khi bot thấy người đó: gõ lệnh, bấm nút, vào server, đổi tên/
    avatar, hoặc vòng quét lúc khởi động. Chưa có hồ sơ thì bỏ qua, không
    tự tạo hồ sơ chỉ vì thấy người ta trong server — danh bạ vẫn theo luật
    link + chơi cùng đội.

    day_du=True nghĩa là user vừa fetch thẳng từ Discord (fetch_user) nên
    banner/màu nhấn trong đó là thật kể cả khi trống (người ta gỡ banner
    thì thẻ cũng mất banner). day_du=False (member trong cache server)
    thường không kèm banner/màu nhấn, nên chỉ ghi đè khi thật sự có,
    tránh xóa mất banner đã fetch trước đó.
    Trả hồ sơ nếu có thay đổi, không đổi gì thì None.
    """
    discord_id = getattr(user, "id", None)
    if not discord_id or getattr(user, "bot", False):
        return None
    p = profiles.get(discord_id)
    if p is None:
        p = get_profile(getattr(user, "display_name", "") or "",
                        discord_id)
    if p is None:
        return None
    if not p.discord_id:
        profiles.pop(p.name.strip().lower(), None)
        p.discord_id = discord_id
        profiles[discord_id] = p

    moi = {
        "discord_username": getattr(user, "name", "") or "",
        "discord_display_name": getattr(user, "display_name", "") or "",
        "avatar_url": _asset_url(getattr(user, "display_avatar", None), 256),
    }
    banner = _asset_url(getattr(user, "banner", None), 1024)
    accent = getattr(user, "accent_color", None)
    accent_hex = (f"#{accent.value:06x}"
                  if accent is not None and getattr(accent, "value", None)
                  is not None else "")
    if day_du or banner:
        moi["banner_url"] = banner
    if day_du or accent_hex:
        moi["accent_color"] = accent_hex
    joined = getattr(user, "joined_at", None)  # chỉ Member mới có
    if joined is not None:
        try:
            moi["discord_joined_at"] = joined.astimezone(TZ_VN).isoformat()
        except Exception:
            pass

    doi = False
    for truong, gia_tri in moi.items():
        if gia_tri or truong in ("banner_url", "accent_color"):
            if getattr(p, truong) != gia_tri:
                setattr(p, truong, gia_tri)
                doi = True
    if not doi:
        return None
    save_profiles()
    schedule_public_export("discord-profile")
    return p


def add_game(name, won, k=0, d=0, a=0, champ="", cs=0, minutes=0,
             items=None, spells=None, augments=None,
             discord_id=None, riot_id="", match_id="", played_at=None,
             teammates=None, damage=0, tank=0, queue_id=0, mode="",
             gold=None, level=None, team_id=None, poro=None, snowball=None,
             participants=None, item_ids=None, augment_ids=None,
             spell_ids=None):
    # played_at: datetime lúc chơi, bỏ trống thì lấy giờ track (GMT+7),
    # /today dựa vào mốc này. damage/tank = sát thương gây ra/chống chịu.
    """Track thêm 1 game. Trả (profile, mốc vừa chạm hoặc None)."""
    p = get_profile(name, discord_id)
    if p is None:
        p = Profile(name=name.strip(), discord_id=discord_id,
                    first_seen_at=datetime.now(TZ_VN).isoformat())
        profiles[_key(name, discord_id)] = p
    if discord_id and not p.discord_id:
        # trước track bằng tên, giờ biết discord_id thì chuyển key qua id
        profiles.pop(name.strip().lower(), None)
        p.discord_id = discord_id
        profiles[discord_id] = p
    if riot_id:
        p.riot_id = riot_id
    if match_id and str(match_id) in p.seen_match_ids:
        return p, None  # trận này ghi rồi, quét lại cũng không tính đôi
    if match_id:
        p.seen_match_ids = (p.seen_match_ids + [str(match_id)])[-500:]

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
        "queue_id": queue_id, "mode": mode,
        "damage": damage, "tank": tank,
        "teammates": list(teammates or []),
        "played_at": luc_choi.astimezone(TZ_VN).isoformat(),
        # trường mở rộng cho thẻ ảnh/phân tích: trận cũ không có mấy
        # trường này, chỗ đọc phải hiểu thiếu = chưa có dữ liệu.
        # gold/level/team_id/poro/snowball để None khi Riot không trả,
        # participants là snapshot đủ 10 người (không chứa puuid).
        "gold": gold, "level": level, "team_id": team_id,
        "poro": poro, "snowball": snowball,
        "item_ids": list(item_ids or []),
        "augment_ids": list(augment_ids or []),
        "spell_ids": list(spell_ids or []),
        "participants": list(participants or []),
    }] + p.recent)[:200]

    moc = None
    if p.games == MOC_THANH_VIEN:
        p.joined_at = date.today().strftime("%d/%m/%Y")
        moc = "member"
    elif p.games == MOC_STATS:
        moc = "stats"
    save_profiles()
    schedule_public_export("milestone" if moc else "match")
    return p, moc


# ---------------------------------------------------------------- Riot API
# account-v1 tra Riot ID -> puuid, match-v5 lấy lịch sử đấu, cả hai đều đi
# qua cụm asia (VN nằm trong cụm này). Khóa để ở RIOT_API_KEY trong .env,
# gửi kèm header X-Riot-Token, không ghi khóa vào log hay tin nhắn nào.

RIOT_BASE = "https://asia.api.riotgames.com"
QUEUE_ARAM = 450      # ARAM thường
QUEUE_MAYHEM = 2400   # ARAM Mayhem, Riot chưa mở cho match-v5 công khai
QUEUES_TRACK = (QUEUE_ARAM, QUEUE_MAYHEM)

# tình trạng quét trận để /health báo lại, không chứa khóa hay puuid
riot_state = {"last_poll": None, "last_error": "", "blocked_until": 0.0}

# tên đồ tra từ Data Dragon, tải một lần rồi giữ trong RAM.
# Tải không được thì hiện tạm "Đồ #3031" chứ không bịa tên.
item_names = {}
_item_names_loaded = False

# spectator chỉ trả championId dạng số, tra tên tướng từ Data Dragon một
# lần rồi giữ trong RAM. Tải không được thì hiện tạm "Tướng #201".
champion_names = {}
_champion_names_loaded = False

# tên lõi tiếng Việt từ dữ liệu game bản Việt qua CommunityDragon, cùng
# nguồn trang web đang dùng (cherry-augments.json, trường nameTRA).
# Tải một lần, giữ trong RAM, lỗi thì thử lại ở vòng sau; lõi nào nguồn
# chưa có tên thì hiện "Lõi #id" chứ không tự dịch/bịa tên.
AUGMENT_SOURCE = ("https://raw.communitydragon.org/16.24/plugins/"
                  "rcp-be-lol-game-data/global/vi_vn/v1/cherry-augments.json")
augment_names = {}
augment_icon_urls = {}  # mã lõi -> URL icon thật từ dữ liệu game
_augment_names_loaded = False


async def ensure_augment_names():
    """Tải bảng mã lõi -> tên tiếng Việt một lần (cache trong RAM)."""
    global _augment_names_loaded
    if _augment_names_loaded:
        return augment_names
    try:
        async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.get(AUGMENT_SOURCE) as r:
                if r.status != 200:
                    raise RuntimeError(f"CommunityDragon trả {r.status}")
                data = await r.json(content_type=None)
        for muc in data if isinstance(data, list) else []:
            ma, ten = muc.get("id"), str(muc.get("nameTRA") or "").strip()
            if isinstance(ma, int) and ten:
                augment_names[ma] = ten
            duong_icon = str(muc.get("augmentSmallIconPath") or "")
            if isinstance(ma, int) and duong_icon.startswith(
                    "/lol-game-data/assets/"):
                # /lol-game-data/assets/ASSETS/UX/... -> file thật trên
                # CommunityDragon (đường dẫn viết thường)
                augment_icon_urls[ma] = (
                    "https://raw.communitydragon.org/16.24/plugins/"
                    "rcp-be-lol-game-data/global/default/assets/"
                    + duong_icon[len("/lol-game-data/assets/"):].lower()
                    .removeprefix("assets/"))
        _augment_names_loaded = bool(augment_names)
    except Exception as loi:  # mạng lỗi thì vòng sau thử lại, tạm hiện mã lõi
        print(f"Tải tên lõi từ CommunityDragon không được: {loi}")
    return augment_names


def _augment_label(augment_id):
    return augment_names.get(augment_id) or f"Lõi #{augment_id}"


# phép bổ trợ ít khi đổi mã, ghi thẳng cho đỡ tải thêm file
SPELL_NAMES = {
    1: "Thanh tẩy", 3: "Kiệt sức", 4: "Tốc biến", 6: "Tăng tốc",
    7: "Hồi máu", 11: "Trừng phạt", 12: "Dịch chuyển", 13: "Minh mẫn",
    14: "Thiêu đốt", 21: "Lá chắn", 30: "Bay tới Vua Poro",
    31: "Ném Poro", 32: "Đánh dấu", 39: "Đánh dấu",
}


class RiotError(Exception):
    def __init__(self, status, retry_after=0):
        super().__init__(f"Riot API trả {status}")
        self.status = status
        self.retry_after = retry_after


class RiotClient:
    """Gọi Riot API bằng aiohttp. session_factory để test bơm session giả."""

    def __init__(self, api_key, session_factory=None):
        self.api_key = api_key
        self._session_factory = session_factory or (
            lambda: aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=15)))

    async def get_json(self, path, params=None, base=None):
        headers = {"X-Riot-Token": self.api_key}
        async with self._session_factory() as session:
            async with session.get((base or RIOT_BASE) + path, params=params,
                                   headers=headers) as resp:
                if resp.status != 200:
                    retry = resp.headers.get("Retry-After", "")
                    raise RiotError(resp.status,
                                    int(retry) if str(retry).isdigit() else 0)
                return await resp.json()

    async def account_by_riot_id(self, game_name, tag_line):
        path = ("/riot/account/v1/accounts/by-riot-id/"
                f"{quote(game_name, safe='')}/{quote(tag_line, safe='')}")
        return await self.get_json(path)

    async def match_ids(self, puuid, queue, count=10):
        path = f"/lol/match/v5/matches/by-puuid/{quote(puuid, safe='')}/ids"
        return await self.get_json(path, {"queue": queue, "start": 0,
                                          "count": count})

    async def match_detail(self, match_id):
        return await self.get_json(
            f"/lol/match/v5/matches/{quote(str(match_id), safe='')}")

    async def active_game(self, puuid):
        """Trận đang chơi qua spectator-v5 ở platform của đội (vn2).

        Khác match-v5 đi qua cụm asia, spectator đi theo máy chủ game.
        Không ở trong trận nào thì Riot trả 404, người gọi tự hiểu là
        đang không chơi. Trong trận chế độ khác vẫn trả dữ liệu, lọc
        ARAM/Mayhem ở parse_live_game.
        """
        path = ("/lol/spectator/v5/active-games/by-summoner/"
                f"{quote(str(puuid), safe='')}")
        return await self.get_json(
            path, base=f"https://{RIOT_PLATFORM}.api.riotgames.com")


_riot_client = None


def get_riot_client():
    global _riot_client
    if not RIOT_API_KEY:
        return None
    if _riot_client is None:
        _riot_client = RiotClient(RIOT_API_KEY)
    return _riot_client


def parse_riot_id(text):
    """'Tên#TAG' -> (Tên, TAG). Sai định dạng trả None."""
    text = (text or "").strip()
    if "#" not in text:
        return None
    ten, _, tag = text.rpartition("#")
    ten, tag = ten.strip(), tag.strip()
    if not ten or not tag or len(tag) > 5 or " " in tag:
        return None
    return ten, tag


async def ensure_item_names():
    """Tải bảng tên đồ tiếng Việt từ Data Dragon một lần."""
    global _item_names_loaded
    if _item_names_loaded:
        return item_names
    _item_names_loaded = True  # lỗi cũng thôi, khỏi thử lại mỗi vòng quét
    try:
        async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.get(
                    "https://ddragon.leagueoflegends.com/api/versions.json") as r:
                version = (await r.json())[0]
            url = (f"https://ddragon.leagueoflegends.com/cdn/{version}"
                   "/data/vi_VN/item.json")
            async with session.get(url) as r:
                data = (await r.json()).get("data", {})
        item_names.update({int(ma): muc.get("name", "")
                           for ma, muc in data.items() if ma.isdigit()})
    except Exception as loi:  # mạng lỗi thì để trống, hiện mã đồ tạm
        print(f"Tải tên đồ từ Data Dragon không được: {loi}")
    return item_names


def _item_label(item_id):
    return item_names.get(item_id) or f"Đồ #{item_id}"


async def ensure_champion_names():
    """Tải bảng mã tướng -> tên (slug Data Dragon) một lần."""
    global _champion_names_loaded
    if _champion_names_loaded:
        return champion_names
    try:
        async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.get(
                    "https://ddragon.leagueoflegends.com/api/versions.json") as r:
                version = (await r.json())[0]
            url = (f"https://ddragon.leagueoflegends.com/cdn/{version}"
                   "/data/en_US/champion.json")
            async with session.get(url) as r:
                data = (await r.json()).get("data", {})
        champion_names.update({
            int(muc["key"]): muc["id"] for muc in data.values()
            if str(muc.get("key", "")).isdigit() and muc.get("id")})
        _champion_names_loaded = bool(champion_names)
    except Exception as loi:  # mạng lỗi thì vòng sau thử lại, tạm hiện mã tướng
        print(f"Tải tên tướng từ Data Dragon không được: {loi}")
    return champion_names


def _champion_label(champion_id):
    return champion_names.get(champion_id) or f"Tướng #{champion_id}"


def _participant_snapshot(x):
    """Snapshot một người trong trận match-v5, đủ số cho phân tích.

    Chỉ giữ tên Riot ID/tướng/chỉ số, tuyệt đối không giữ puuid.
    Mũ poro/poro nổ lấy từ challenges.poroExplosions, cầu tuyết trúng
    từ challenges.snowballsHit — hai trường thật Riot trả trong
    participant.challenges. Trận nào Riot không trả challenges (hoặc
    thiếu trường) thì để None = chưa có dữ liệu, không coi là 0.
    """
    def ten_nguoi(y):
        ten = y.get("riotIdGameName") or y.get("summonerName") or ""
        tag = y.get("riotIdTagline") or ""
        return f"{ten}#{tag}" if ten and tag else ten

    challenges = x.get("challenges")
    challenges = challenges if isinstance(challenges, dict) else {}

    def challenge(khoa):
        v = challenges.get(khoa)
        return v if isinstance(v, (int, float)) else None

    item_ids = [x[f"item{i}"] for i in range(7) if x.get(f"item{i}")]
    augment_ids = [x[f"playerAugment{i}"] for i in range(1, 7)
                   if x.get(f"playerAugment{i}")]
    spell_ids = [x.get(f"summoner{i}Id") for i in (1, 2)
                 if x.get(f"summoner{i}Id")]
    return {
        "name": ten_nguoi(x),
        "champ": x.get("championName") or "",
        "champion_id": x.get("championId") or 0,
        "team_id": x.get("teamId") or 0,
        "won": bool(x.get("win")),
        "k": x.get("kills") or 0, "d": x.get("deaths") or 0,
        "a": x.get("assists") or 0,
        "cs": (x.get("totalMinionsKilled") or 0)
              + (x.get("neutralMinionsKilled") or 0),
        "level": x.get("champLevel"),
        "gold": x.get("goldEarned"),
        "damage": x.get("totalDamageDealtToChampions") or 0,
        "tank": x.get("totalDamageTaken") or 0,
        "damage_mitigated": x.get("damageSelfMitigated"),
        "heal_teammates": x.get("totalHealsOnTeammates"),
        "shield_teammates": x.get("totalDamageShieldedOnTeammates"),
        "cc_seconds": x.get("timeCCingOthers"),
        "vision": x.get("visionScore"),
        "poro": challenge("poroExplosions"),
        "snowball": challenge("snowballsHit"),
        "penta": x.get("pentaKills") or 0,
        "quadra": x.get("quadraKills") or 0,
        "triple": x.get("tripleKills") or 0,
        "double": x.get("doubleKills") or 0,
        "largest_spree": x.get("largestKillingSpree") or 0,
        "first_blood": bool(x.get("firstBloodKill")),
        "item_ids": item_ids,
        "items": [_item_label(i) for i in item_ids],
        "augment_ids": augment_ids,
        "augments": [f"Lõi #{i}" for i in augment_ids],
        "spell_ids": spell_ids,
        "spells": [SPELL_NAMES.get(i, f"Phép #{i}") for i in spell_ids],
    }


def parse_match(match, puuid):
    """Bóc 1 trận match-v5 thành dict đưa thẳng vào add_game.

    Không phải ARAM/Mayhem, hoặc người này không có trong trận, trả None.
    Ngoài số của chính người đó còn kèm snapshot đủ 10 người để thẻ
    báo cáo/phân tích hiện hai đội, MVP/ACE, % tổng đội. Lõi ghi mã
    "Lõi #id" trong danh sách cũ cho trang web tra icon, tên tiếng Việt
    tra lúc hiện thẻ từ augment_ids.
    """
    info = (match or {}).get("info") or {}
    queue_id = info.get("queueId") or 0
    mode = info.get("gameMode") or ""
    # trận custom (gameType=CUSTOM_GAME, queueId 0) không tính vào mốc
    # 5/25 hay stats, kể cả khi match-v5 có trả về qua đường nào khác
    if str(info.get("gameType") or "").upper() == "CUSTOM_GAME" \
            or info.get("queueId") == 0:
        return None
    if queue_id not in QUEUES_TRACK and mode not in ("ARAM", "KIWI"):
        return None
    nguoi = info.get("participants") or []
    toi = next((x for x in nguoi if x.get("puuid") == puuid), None)
    if toi is None:
        return None

    snapshot = [_participant_snapshot(x) for x in nguoi]
    cua_toi = next((x for x, goc in zip(snapshot, nguoi)
                    if goc.get("puuid") == puuid), {})
    dong_doi = [x["name"] for x, goc in zip(snapshot, nguoi)
                if x["team_id"] == cua_toi.get("team_id")
                and goc.get("puuid") != puuid and x["name"]]
    bat_dau = info.get("gameStartTimestamp") or info.get("gameCreation") or 0
    gio_choi = (datetime.fromtimestamp(bat_dau / 1000, tz=timezone.utc)
                if bat_dau else None)
    thoi_luong = info.get("gameDuration") or 0
    if thoi_luong > 100000:  # trận cũ Riot trả mili giây
        thoi_luong //= 1000
    return {
        "won": bool(toi.get("win")),
        "champ": toi.get("championName") or "",
        "k": cua_toi.get("k", 0), "d": cua_toi.get("d", 0),
        "a": cua_toi.get("a", 0),
        "cs": cua_toi.get("cs", 0),
        "minutes": round(thoi_luong / 60),
        "items": cua_toi.get("items", []), "spells": cua_toi.get("spells", []),
        "augments": cua_toi.get("augments", []),
        "damage": cua_toi.get("damage", 0),
        "tank": cua_toi.get("tank", 0),
        "gold": cua_toi.get("gold"), "level": cua_toi.get("level"),
        "team_id": cua_toi.get("team_id"),
        "poro": cua_toi.get("poro"), "snowball": cua_toi.get("snowball"),
        "item_ids": cua_toi.get("item_ids", []),
        "augment_ids": cua_toi.get("augment_ids", []),
        "spell_ids": cua_toi.get("spell_ids", []),
        "participants": snapshot,
        "teammates": dong_doi,
        "match_id": (match.get("metadata") or {}).get("matchId") or "",
        "played_at": gio_choi, "queue_id": queue_id, "mode": mode,
    }


async def _recent_match_ids(client, puuid, count=10):
    """Mã trận ARAM + Mayhem gần nhất, mới trước, không trùng."""
    ma_tran = []
    for queue in QUEUES_TRACK:
        try:
            ma_tran += await client.match_ids(puuid, queue, count)
        except RiotError as loi:
            if loi.status == 403 and queue == QUEUE_MAYHEM:
                continue  # Mayhem Riot chưa mở, im lặng bỏ qua queue này
            raise
    return list(dict.fromkeys(ma_tran))


async def _chot_tran_cu(client, p):
    """Ghi nhớ trận đã chơi trước lúc link để không tính vào mốc 5/25."""
    ma_tran = await _recent_match_ids(client, p.puuid, count=20)
    for ma in ma_tran:
        if ma not in p.seen_match_ids:
            p.seen_match_ids.append(ma)
    p.seen_match_ids = p.seen_match_ids[-500:]
    p.needs_baseline = False
    save_profiles()


async def link_riot(discord_id, display_name, riot_id_text, client=None):
    """Gắn Riot ID cho một người. Trả (xong_chưa, câu_trả_lời)."""
    client = client or get_riot_client()
    if client is None:
        return False, ("Bot chưa có khóa Riot API nên chưa link được. "
                       "Admin set RIOT_API_KEY trong .env rồi khởi động lại bot nhé.")
    parsed = parse_riot_id(riot_id_text)
    if not parsed:
        return False, ("Riot ID phải dạng **Tên#TAG**, ví dụ `TênCủaBạn#VN2`. "
                       "Gõ lại giúp mình nhé.")
    ten, tag = parsed
    try:
        account = await client.account_by_riot_id(ten, tag)
    except RiotError as loi:
        if loi.status == 404:
            return False, (f"Không tìm thấy Riot ID **{ten}#{tag}**. "
                           "Kiểm tra lại tên với tag rồi gõ lại nhé.")
        if loi.status in (401, 403):
            return False, ("Khóa Riot API của bot hết hạn hoặc không dùng được nữa "
                           "(khóa dev chỉ sống 24 giờ). Admin tạo khóa mới "
                           "dán vào .env giúp nhé.")
        if loi.status == 429:
            return False, "Riot API đang giới hạn lượt gọi, chờ ít phút rồi link lại nhé."
        return False, f"Riot API đang lỗi ({loi.status}), thử lại sau ít phút nhé."
    except Exception:
        return False, "Không gọi được Riot API lúc này, thử lại sau ít phút nhé."

    puuid = account.get("puuid") or ""
    if not puuid:
        return False, "Riot API không trả về tài khoản, thử lại sau nhé."
    riot_id = f"{account.get('gameName') or ten}#{account.get('tagLine') or tag}"

    for khac in sorted_profiles():
        if khac.puuid == puuid and khac.discord_id != discord_id:
            return False, (f"Riot ID **{riot_id}** đã gắn với một tài khoản "
                           "Discord khác trong đội rồi.")

    p = get_profile(display_name, discord_id)
    if p is None:
        p = Profile(name=display_name, discord_id=discord_id,
                    first_seen_at=datetime.now(TZ_VN).isoformat())
        profiles[discord_id] = p
    elif not p.discord_id:
        profiles.pop(display_name.strip().lower(), None)
        p.discord_id = discord_id
        profiles[discord_id] = p
    doi_tai_khoan = bool(p.puuid) and p.puuid != puuid
    p.riot_id, p.puuid = riot_id, puuid
    if doi_tai_khoan:
        p.seen_match_ids = []  # tài khoản mới, chốt lại trận cũ từ đầu
    p.needs_baseline = True
    save_profiles()
    try:
        await _chot_tran_cu(client, p)
        ghi_chu = ("Từ giờ bot tự quét trận ARAM/Mayhem mới của bạn, "
                   "trận chơi trước lúc link không tính vào mốc 5/25.")
    except Exception:
        ghi_chu = ("Bot sẽ chốt danh sách trận cũ ở vòng quét đầu tiên, "
                   "trận chơi trước lúc link không tính vào mốc 5/25.")
    schedule_public_export("link")
    return True, f"Đã gắn **{riot_id}** với tài khoản Discord của bạn. {ghi_chu}"


async def poll_riot_once(client=None, notify_fn=None):
    """Quét một vòng cho mọi người đã link. Trả số trận mới ghi được."""
    client = client or get_riot_client()
    if client is None or time.time() < riot_state["blocked_until"]:
        return 0
    notify_fn = notify_fn or notify
    da_link = [p for p in sorted_profiles() if p.puuid and p.discord_id]
    if not da_link:
        return 0
    await ensure_item_names()
    ghi_duoc = 0
    for p in da_link:
        try:
            if p.needs_baseline:
                await _chot_tran_cu(client, p)
                continue
            ma_moi = [ma for ma in await _recent_match_ids(client, p.puuid)
                      if ma not in p.seen_match_ids]
        except RiotError as loi:
            if loi.status == 429:
                riot_state["blocked_until"] = time.time() + max(loi.retry_after, 120)
                riot_state["last_error"] = "Riot API giới hạn lượt gọi (429), tạm nghỉ quét"
                break
            riot_state["last_error"] = f"Lỗi Riot API {loi.status} khi quét {p.name}"
            print(riot_state["last_error"])
            continue
        except Exception as loi:
            riot_state["last_error"] = f"Không gọi được Riot API: {loi}"
            print(riot_state["last_error"])
            continue

        for ma in reversed(ma_moi):  # ghi trận cũ trước cho đúng thứ tự mốc
            try:
                chi_tiet = await client.match_detail(ma)
            except RiotError as loi:
                if loi.status == 429:
                    riot_state["blocked_until"] = time.time() + max(loi.retry_after, 120)
                    riot_state["last_error"] = "Riot API giới hạn lượt gọi (429), tạm nghỉ quét"
                    break
                # 403 là trận Mayhem Riot chưa mở, 404 là trận không còn:
                # đánh dấu đã thấy để khỏi hỏi lại mỗi vòng
                p.seen_match_ids = (p.seen_match_ids + [ma])[-500:]
                save_profiles()
                continue
            except Exception as loi:
                print(f"Lấy chi tiết trận {ma} không được: {loi}")
                continue
            tran = parse_match(chi_tiet, p.puuid)
            if tran is None:
                p.seen_match_ids = (p.seen_match_ids + [ma])[-500:]
                save_profiles()
                continue
            tran["match_id"] = tran["match_id"] or ma
            truoc = p.games
            p, moc = add_game(p.name, discord_id=p.discord_id,
                              riot_id=p.riot_id, **tran)
            if p.games > truoc:
                ghi_duoc += 1
            if moc:
                await notify_fn(None, p, moc)
            await asyncio.sleep(0.2)  # nương tay với giới hạn lượt gọi
    riot_state["last_poll"] = datetime.now(TZ_VN)
    return ghi_duoc


# ------------------------------------------------------- trận đang chơi
# spectator-v5 chỉ cho mapId dạng số. Cả ba cầu ARAM hiện tại (Howling
# Abyss, Butcher's Bridge, Koeshin's Crossing) đều mang mapId 12 trong dữ
# liệu Riot công khai, nên mapId 12 không phân biệt được đang ở cầu nào —
# bot để trống tên map chứ không đoán bừa Howling Abyss. Map nào có mã
# riêng xác định được thì ghi tên (14 là Butcher's Bridge theo dữ liệu cũ),
# sau này Riot tách mã cho từng cầu thì bổ sung ở đây, hoặc admin tự khai
# trong .env dạng RIOT_LIVE_MAP_IDS=35=Koeshin's Crossing;12=Howling Abyss
MAP_NAMES_KNOWN = {14: "Butcher's Bridge"}


def _map_names_from_env():
    names = {}
    for muc in os.environ.get("RIOT_LIVE_MAP_IDS", "").split(";"):
        ma, sep, ten = muc.partition("=")
        if sep and ma.strip().isdigit() and ten.strip():
            names[int(ma.strip())] = ten.strip()
    return names


def _map_name(map_id):
    """Tên map nếu xác định chắc chắn từ mapId, không thì chuỗi rỗng."""
    return _map_names_from_env().get(map_id) or MAP_NAMES_KNOWN.get(map_id, "")


def _live_participant(payload, p):
    """Tìm dòng của một hồ sơ trong participants của trận live.

    Đối chiếu puuid trước, puuid bị Riot ẩn (null) thì đối chiếu Riot ID.
    """
    for x in (payload or {}).get("participants") or []:
        if x.get("puuid") and x["puuid"] == p.puuid:
            return x
        riot_id = str(x.get("riotId") or "")
        if riot_id and p.riot_id and riot_id.lower() == p.riot_id.lower():
            return x
    return None


def _is_aram_live(payload):
    queue_id = (payload or {}).get("gameQueueConfigId") or 0
    mode = (payload or {}).get("gameMode") or ""
    return queue_id in QUEUES_TRACK or mode in ("ARAM", "KIWI")


def _is_custom_aram_live(payload):
    """Trận custom ARAM theo spectator-v5: gameType=CUSTOM_GAME.

    Spectator trả gameType là CUSTOM_GAME / MATCHED_GAME /
    TUTORIAL_GAME, custom có gameQueueConfigId 0. Chỉ nhận custom khi
    gameType nói rõ là custom và gameMode là ARAM/KIWI (cầu băng);
    thiếu gameType thì coi như không phải custom — Dự đoán vui thà
    không mở còn hơn mở nhầm trận matchmaking.
    """
    if str((payload or {}).get("gameType") or "").upper() != "CUSTOM_GAME":
        return False
    mode = (payload or {}).get("gameMode") or ""
    return mode in ("ARAM", "KIWI")


def parse_live_game(payload, p, now=None):
    """Bóc một trận spectator-v5 thành snapshot live của hồ sơ p.

    Không phải ARAM/Mayhem, hoặc p không có trong trận, trả None.
    Spectator không trả KDA/đồ nên snapshot không có mấy số đó.
    """
    if not _is_aram_live(payload):
        return None
    toi = _live_participant(payload, p)
    if toi is None:
        return None
    now = now or datetime.now(TZ_VN)
    if now.tzinfo is None:
        now = now.replace(tzinfo=TZ_VN)
    bat_dau_ms = payload.get("gameStartTime") or 0
    if bat_dau_ms:
        bat_dau = datetime.fromtimestamp(bat_dau_ms / 1000, tz=timezone.utc)
    else:  # đang tải trận Riot chưa chốt giờ bắt đầu, lùi từ gameLength
        bat_dau = now - timedelta(seconds=max(payload.get("gameLength") or 0, 0))
    champion_id = toi.get("championId") or 0
    queue_id = payload.get("gameQueueConfigId") or 0
    map_id = payload.get("mapId") or 0
    # snapshot hai đội cho thẻ /radar: Riot ID, tướng, đội, phép bổ trợ.
    # Spectator-v5 thường không trả cấp tài khoản; chỉ ghi level khi
    # payload thật sự có trường đó, không thì None và thẻ không hiện.
    participants = []
    for x in payload.get("participants") or []:
        cid = x.get("championId") or 0
        spell_ids = [x.get(f"spell{i}Id") for i in (1, 2)
                     if x.get(f"spell{i}Id")]
        level = x.get("summonerLevel")
        if not isinstance(level, int):
            level = x.get("accountLevel")
        participants.append({
            "riot_id": str(x.get("riotId") or x.get("summonerName") or ""),
            "champ": _champion_label(cid) if cid else "",
            "champion_id": cid,
            "team_id": x.get("teamId") or 0,
            "spell_ids": spell_ids,
            "spells": [SPELL_NAMES.get(i, f"Phép #{i}") for i in spell_ids],
            "level": level if isinstance(level, int) else None,
            "linked_name": "",
        })
    game_id = str(payload.get("gameId") or "")
    la_custom = _is_custom_aram_live(payload)
    nhan_mode = _mode_label(queue_id, payload.get("gameMode") or "")
    if la_custom:
        nhan_mode = f"Custom {nhan_mode or 'ARAM'}"
    return {
        "name": p.name,
        "discord_id": p.discord_id,
        "riot_id": p.riot_id,
        "champ": _champion_label(champion_id) if champion_id else "",
        "champion_id": champion_id,
        "mode": nhan_mode,
        "queue_id": queue_id,
        "game_type": str(payload.get("gameType") or ""),
        "is_custom": la_custom,
        "map": _map_name(map_id),
        "map_id": map_id,
        "game_id": game_id,
        # mã trận kiểu match-v5 của máy chủ VN, vd VN2_123456789
        "game_code": f"{RIOT_PLATFORM.upper()}_{game_id}" if game_id else "",
        "team_id": toi.get("teamId") or 0,
        "started_at": bat_dau.astimezone(TZ_VN).isoformat(),
        # gameStartTime = 0 nghĩa là trận còn đang tải, đồng hồ chưa
        # chắc chắn nên thẻ ghi "Đang xác minh" thay vì đoán phút
        "started_verified": bool(bat_dau_ms),
        "minutes": max(0, int((now - bat_dau).total_seconds()) // 60),
        "teammates": [],
        "roommates": [],
        "participants": participants,
    }


def _live_minutes(snap, now=None):
    """Số phút đã chơi tính tới lúc xem, từ started_at của snapshot."""
    started = snap.get("started_at") or ""
    if started:
        try:
            bat_dau = datetime.fromisoformat(started)
        except ValueError:
            bat_dau = None
        if bat_dau is not None:
            now = now or datetime.now(TZ_VN)
            if now.tzinfo is None:
                now = now.replace(tzinfo=TZ_VN)
            if bat_dau.tzinfo is None:
                bat_dau = bat_dau.replace(tzinfo=TZ_VN)
            return max(0, int((now - bat_dau).total_seconds()) // 60)
    return snap.get("minutes")


def _live_signature(snaps):
    """Dấu vân tay của danh sách live, bỏ qua số phút trôi theo thời gian.

    Nhờ vậy trang công khai chỉ nhận commit khi có người vào/ra trận,
    không phải mỗi vòng quét chỉ vì đồng hồ trận nhảy thêm một phút.
    """
    return sorted(
        (s.get("name", ""), s.get("game_id", ""), s.get("champ", ""),
         s.get("mode", ""), s.get("map", ""), s.get("started_at", ""),
         tuple(s.get("teammates") or []))
        for s in snaps.values())



def _count_finished_mayhem(old_live, new_live, now):
    """Mayhem không có lịch sử qua Riot API: trận live biến mất sau ít
    nhất 5 phút thì tính 1 trận tiến độ, không đoán thắng/thua/KDA."""
    counted = 0
    for discord_id, snap in (old_live or {}).items():
        current = (new_live or {}).get(discord_id)
        if current and current.get("game_id") == snap.get("game_id"):
            continue
        if snap.get("queue_id") != QUEUE_MAYHEM or not snap.get("game_id"):
            continue
        try:
            started = datetime.fromisoformat(snap.get("started_at") or "")
        except ValueError:
            continue
        if (now - started).total_seconds() < 300:
            continue
        profile = profiles.get(discord_id)
        if profile is None or str(snap["game_id"]) in profile.counted_live_game_ids:
            continue
        profile.counted_live_game_ids = (profile.counted_live_game_ids + [str(snap["game_id"])])[-500:]
        profile.games += 1
        profile.progress_only_games += 1
        if snap.get("champ"):
            profile.champ_counts[snap["champ"]] += 1
        if profile.games == MOC_THANH_VIEN:
            profile.joined_at = date.today().strftime("%d/%m/%Y")
        counted += 1
    if counted:
        save_profiles()
        schedule_public_export("mayhem-progress")
    return counted


async def poll_live_once(client=None, now=None, notify_live_fn=None):
    """Tra spectator-v5 một vòng cho mọi người đã link.

    Ai đang trong trận ARAM/Mayhem thì ghi vào live_games, ai không còn
    trong trận (404) hoặc đang chơi chế độ khác thì tự mất khỏi danh sách.
    Lỗi tạm thời (mạng, Riot 5xx) thì giữ snapshot cũ của người đó cho
    khỏi nhấp nháy, vòng sau tra lại. Gặp 429 thì nghỉ theo Retry-After
    như vòng quét trận. Danh sách live đổi thì hẹn đẩy data/public.json.
    Trả số người đang live.
    """
    client = client or get_riot_client()
    if client is None or time.time() < riot_state["blocked_until"]:
        return len(live_games)
    da_link = [p for p in sorted_profiles() if p.puuid and p.discord_id]
    now = now or datetime.now(TZ_VN)
    if not da_link:
        if live_games:
            live_games.clear()
            schedule_public_export("live")
        live_state["last_poll"] = now
        return 0
    await ensure_champion_names()

    # mấy người cùng một trận thì chỉ cần hỏi Riot một lần: ai đã thấy
    # trong participants của trận vừa tra thì dùng lại dữ liệu trận đó
    tran_theo_puuid = {}
    tran_theo_riot_id = {}
    moi = {}
    for vi_tri, p in enumerate(da_link):
        payload = (tran_theo_puuid.get(p.puuid)
                   or tran_theo_riot_id.get(p.riot_id.lower()))
        if payload is not None and _is_aram_live(payload) \
                and _live_participant(payload, p) is None:
            payload = None  # participants bị ẩn danh, hỏi thẳng cho chắc
        if payload is None:
            try:
                payload = await client.active_game(p.puuid)
            except RiotError as loi:
                if loi.status == 404:
                    continue  # không trong trận nào, hết trận là tự mất
                if loi.status == 429:
                    riot_state["blocked_until"] = time.time() + max(
                        loi.retry_after, 120)
                    live_state["last_error"] = (
                        "Riot API giới hạn lượt gọi (429), tạm nghỉ tra live")
                    # người chưa kịp tra vòng này giữ nguyên trạng thái cũ
                    for con_lai in da_link[vi_tri:]:
                        cu = live_games.get(con_lai.discord_id)
                        if cu:
                            moi[con_lai.discord_id] = cu
                    break
                live_state["last_error"] = (
                    f"Lỗi Riot API {loi.status} khi tra live {p.name}")
                print(live_state["last_error"])
                cu = live_games.get(p.discord_id)
                if cu:
                    moi[p.discord_id] = cu
                continue
            except Exception as loi:
                live_state["last_error"] = f"Không gọi được Riot API: {loi}"
                print(live_state["last_error"])
                cu = live_games.get(p.discord_id)
                if cu:
                    moi[p.discord_id] = cu
                continue
            for x in payload.get("participants") or []:
                if x.get("puuid"):
                    tran_theo_puuid[x["puuid"]] = payload
                if x.get("riotId"):
                    tran_theo_riot_id[str(x["riotId"]).lower()] = payload
        snap = parse_live_game(payload, p, now)
        if snap:
            moi[p.discord_id] = snap
        await asyncio.sleep(0.1)  # nương tay với giới hạn lượt gọi

    # đồng đội cùng phòng: thành viên đội đã link trong cùng một trận,
    # teammates là cùng đội, roommates là cả phòng kể cả đội bên kia
    for snap in moi.values():
        cung_phong = [s for s in moi.values()
                      if s is not snap and snap["game_id"]
                      and s["game_id"] == snap["game_id"]]
        snap["teammates"] = sorted(
            s["name"] for s in cung_phong
            if s["team_id"] == snap["team_id"])
        snap["roommates"] = sorted(s["name"] for s in cung_phong)

    # đánh dấu người của đội mình trong snapshot hai đội theo Riot ID
    # đã link (không lưu puuid của bất kỳ ai vào snapshot)
    theo_riot_id = {p.riot_id.lower(): p.name for p in da_link if p.riot_id}
    for snap in moi.values():
        for nguoi in snap.get("participants") or []:
            nguoi["linked_name"] = theo_riot_id.get(
                str(nguoi.get("riot_id") or "").lower(), "")

    doi = _live_signature(moi) != _live_signature(live_games)
    _count_finished_mayhem(dict(live_games), moi, now)
    live_games.clear()
    live_games.update(moi)
    live_state["last_poll"] = now
    if doi:
        schedule_public_export("live")
    # Không tự gửi snapshot vào kênh; chỉ hiện khi người dùng gọi lệnh xem.
    return len(live_games)


def _live_clock_text(snap, now=None):
    """Đồng hồ trận dạng mm:ss, chưa chắc giờ bắt đầu thì Đang xác minh."""
    if not snap.get("started_verified", True):
        return "Đang xác minh"
    started = snap.get("started_at") or ""
    try:
        bat_dau = datetime.fromisoformat(started)
    except ValueError:
        return "Đang xác minh"
    now = now or datetime.now(TZ_VN)
    if now.tzinfo is None:
        now = now.replace(tzinfo=TZ_VN)
    if bat_dau.tzinfo is None:
        bat_dau = bat_dau.replace(tzinfo=TZ_VN)
    giay = max(0, int((now - bat_dau).total_seconds()))
    gio, du = divmod(giay, 3600)
    phut, giay = divmod(du, 60)
    return f"{gio}:{phut:02d}:{giay:02d}" if gio else f"{phut}:{giay:02d}"


def _live_rooms(now=None):
    """Gom snapshot live theo phòng (mã trận) cho /radar + thông báo.

    Mỗi phòng: game_id/game_code/mode/map/clock, linked = người của đội
    đã link trong phòng kèm tướng, participants = snapshot hai đội.
    """
    phong = {}
    for snap in live_games.values():
        khoa = snap.get("game_id") or snap.get("name") or ""
        room = phong.setdefault(khoa, {
            "game_id": snap.get("game_id") or "",
            "game_code": snap.get("game_code")
                         or snap.get("game_id") or "",
            "mode": snap.get("mode") or "ARAM",
            "queue_id": snap.get("queue_id") or 0,
            "game_type": snap.get("game_type") or "",
            "is_custom": bool(snap.get("is_custom")),
            "map": snap.get("map") or "",
            "clock": _live_clock_text(snap, now),
            "started_at": snap.get("started_at") or "",
            "started_verified": snap.get("started_verified", True),
            "linked": [], "participants": [],
        })
        if snap.get("name") and not any(
                x["name"] == snap["name"] for x in room["linked"]):
            room["linked"].append({"name": snap["name"],
                                   "champ": snap.get("champ") or "",
                                   "riot_id": snap.get("riot_id") or "",
                                   "discord_id": snap.get("discord_id")})
        if len(snap.get("participants") or []) > len(room["participants"]):
            room["participants"] = snap["participants"]
    return sorted(phong.values(),
                  key=lambda r: (r["started_at"], r["game_code"]))


async def _announce_new_live_rooms(now=None, notify_live_fn=None):
    """Báo một lần khi thấy trận live mới của người đã link.

    Chỉ báo khi DISCORD_CHANNEL_ID đã cấu hình; chưa cấu hình thì im
    lặng (chỉ /radar hiện, /health báo rõ) và không đánh dấu đã báo.
    Đã báo phòng nào thì ghi mã trận vào announced_live_games, lưu
    cùng profiles.json nên restart giữa trận không báo lại. Gửi lỗi
    thì chưa đánh dấu, vòng quét sau thử lại. Trả số phòng đã báo.
    """
    if not CHANNEL_ID:
        return 0
    now = now or datetime.now(TZ_VN)
    da_bao = 0
    for room in _live_rooms(now):
        game_id = room["game_id"]
        if not game_id or game_id in announced_live_games:
            continue
        gui = notify_live_fn or _send_live_announcement
        try:
            xong = await gui(room, now)
        except Exception as loi:
            print(f"Báo trận live {room['game_code']} không được: {loi}")
            continue
        if xong:
            announced_live_games.append(game_id)
            del announced_live_games[:-200]
            save_profiles()
            da_bao += 1
    return da_bao


async def _send_live_announcement(room, now=None):
    """Gửi thông báo trận mới + snapshot vào kênh đã cấu hình."""
    channel = bot.get_channel(CHANNEL_ID) if CHANNEL_ID else None
    if not isinstance(channel, discord.abc.Messageable):
        return False
    now = now or datetime.now(TZ_VN)
    nguoi = ", ".join(
        f"{x['name']} ({x['champ']})" if x.get("champ") else x["name"]
        for x in room.get("linked") or [])
    text = (f"Đã track game đấu **{room['game_code']}** lúc "
            f"{now.astimezone(TZ_VN).strftime('%H:%M')} (GMT+7)"
            + (f" · {nguoi}" if nguoi else ""))
    # Dự đoán vui chỉ mở ở trận custom, trận matchmaking chỉ snapshot
    pred = ensure_prediction(room, now) if room.get("is_custom") else None
    if pred is not None:
        text += ("\n🔮 **Dự đoán vui trận custom** đã mở: chọn đội thắng "
                 "và MVP bằng nút/menu bên dưới, đổi phiếu được tới "
                 f"{_prediction_lock_text(pred)} (GMT+7).")
    view = LiveSnapshotView(room["game_id"],
                            is_custom=bool(room.get("is_custom")))
    png = await _live_snapshot_png(room)
    if png:
        await channel.send(text, file=_card_file(png, "snapshot-live.png"),
                           view=view)
    else:
        await channel.send(text, embed=_live_snapshot_embed(room),
                           view=view)
    return True


# ------------------------------------------------------- Dự đoán vui
# Chỉ trận custom ARAM mới mở dự đoán. Match-v5 với khóa thường không
# trả kết quả custom nên kết quả do người đã link trong trận hoặc quản
# trị chốt tay sau khi trận kết thúc; bot ghi rõ người chốt và chỉ
# chốt một lần cho mỗi mã trận.

DU_DOAN_DIEM_DOI = 10
DU_DOAN_DIEM_MVP = 20
DU_DOAN_KHOA_SAU_GIAY = 120       # khóa 2 phút sau khi mở dự đoán
DU_DOAN_KHOA_DONG_HO_GIAY = 300   # hoặc khi đồng hồ trận qua 5 phút


def _parse_iso(text):
    try:
        luc = datetime.fromisoformat(str(text or ""))
    except ValueError:
        return None
    if luc.tzinfo is None:
        luc = luc.replace(tzinfo=TZ_VN)
    return luc


def _now_vn(now=None):
    now = now or datetime.now(TZ_VN)
    if now.tzinfo is None:
        now = now.replace(tzinfo=TZ_VN)
    return now.astimezone(TZ_VN)


def prediction_lock_at(opened_at, started_at=None, started_verified=True):
    """Mốc khóa phiếu: 2 phút từ lúc mở hoặc đồng hồ trận 5 phút."""
    khoa = opened_at + timedelta(seconds=DU_DOAN_KHOA_SAU_GIAY)
    bat_dau = _parse_iso(started_at) if started_verified else None
    if bat_dau is not None:
        khoa = min(khoa, bat_dau + timedelta(
            seconds=DU_DOAN_KHOA_DONG_HO_GIAY))
    return khoa


def _prediction_team_ids(participants):
    """(đội Xanh, đội Đỏ) theo teamId của Riot: 100 xanh, 200 đỏ."""
    ds = sorted({x.get("team_id") or 0 for x in participants
                 if x.get("team_id")})
    if 100 in ds and 200 in ds:
        return 100, 200
    if len(ds) >= 2:
        return ds[0], ds[1]
    return (ds[0], None) if ds else (None, None)


def _team_label(pred, team_id):
    if team_id is not None and team_id == pred.get("blue_team_id"):
        return "Đội Xanh"
    if team_id is not None and team_id == pred.get("red_team_id"):
        return "Đội Đỏ"
    return "Đội chưa rõ"


def ensure_prediction(room, now=None):
    """Mở Dự đoán vui cho một phòng custom, đã mở rồi thì trả bản cũ.

    Phòng không phải custom ARAM thì trả None — trận matchmaking
    tuyệt đối không mở dự đoán.
    """
    if not room or not room.get("is_custom"):
        return None
    game_code = str(room.get("game_code") or "")
    game_id = str(room.get("game_id") or "")
    if not game_code or not game_id:
        return None
    cu = predictions.get(game_code)
    if cu is not None:
        # người của đội vào trận sau vẫn được ghi nhận để chốt kết quả,
        # mốc khóa và phiếu đã bỏ giữ nguyên
        doi = False
        for x in room.get("linked") or []:
            if x.get("discord_id") and x["discord_id"] not in (
                    cu.get("linked_discord_ids") or []):
                cu.setdefault("linked_discord_ids", []).append(
                    x["discord_id"])
                doi = True
            if x.get("name") and x["name"] not in (
                    cu.get("linked_names") or []):
                cu.setdefault("linked_names", []).append(x["name"])
                doi = True
        if doi:
            save_profiles()
        return cu
    participants = []
    for x in room.get("participants") or []:
        participants.append({
            "riot_id": str(x.get("riot_id") or ""),
            "champ": str(x.get("champ") or ""),
            "team_id": x.get("team_id") or 0,
            "linked_name": str(x.get("linked_name") or ""),
        })
    xanh, do = _prediction_team_ids(participants)
    if xanh is None or do is None:
        return None  # snapshot thiếu một đội thì chưa mở được
    now = _now_vn(now)
    khoa = prediction_lock_at(now, room.get("started_at"),
                              room.get("started_verified", True))
    pred = {
        "game_id": game_id,
        "game_code": game_code,
        "mode": room.get("mode") or "Custom ARAM",
        "map": room.get("map") or "",
        "started_at": room.get("started_at") or "",
        "opened_at": now.isoformat(),
        "lock_at": khoa.isoformat(),
        "blue_team_id": xanh,
        "red_team_id": do,
        "participants": participants,
        "linked_names": [x.get("name") or ""
                         for x in room.get("linked") or []],
        "linked_discord_ids": [x.get("discord_id")
                               for x in room.get("linked") or []
                               if x.get("discord_id")],
        "votes": {},
        "settled_at": "",
        "voided_at": "",
        "winning_team_id": None,
        "mvp": None,
        "awards": {},
        "confirmed_by_id": None,
        "confirmed_by_name": "",
        "result_announced": False,
    }
    predictions[game_code] = pred
    save_profiles()
    return pred


def prediction_by_game_id(game_id):
    game_id = str(game_id or "")
    for pred in predictions.values():
        if str(pred.get("game_id") or "") == game_id:
            return pred
    return predictions.get(game_id)


def _live_game_ids():
    return {str(s.get("game_id") or "") for s in live_games.values()
            if s.get("game_id")}


def prediction_status(pred, now=None, live_ids=None):
    """voided / settled / voting / locked_live / awaiting_confirm."""
    if pred.get("voided_at"):
        return "voided"
    if pred.get("settled_at"):
        return "settled"
    now = _now_vn(now)
    khoa = _parse_iso(pred.get("lock_at"))
    if khoa is not None and now < khoa:
        return "voting"
    if live_ids is None:
        live_ids = _live_game_ids() if live_state["last_poll"] else None
    if live_ids is not None and str(pred.get("game_id")) not in live_ids:
        return "awaiting_confirm"
    return "locked_live"


def prediction_vote_counts(pred):
    xanh = do = mvp = 0
    for phieu in (pred.get("votes") or {}).values():
        if phieu.get("team_id") == pred.get("blue_team_id"):
            xanh += 1
        elif phieu.get("team_id") == pred.get("red_team_id"):
            do += 1
        if phieu.get("mvp_riot_id") or phieu.get("mvp_champ"):
            mvp += 1
    return xanh, do, mvp


def _prediction_lock_text(pred):
    khoa = _parse_iso(pred.get("lock_at"))
    return khoa.strftime("%H:%M:%S") if khoa else "—"


def cast_prediction_vote(game_id, discord_id, display_name, team_id=None,
                         mvp_index=None, now=None, live_ids=None):
    """Ghi/đổi một phiếu. Trả (được_chưa, câu_trả_lời)."""
    pred = prediction_by_game_id(game_id)
    if pred is None:
        return False, ("Trận custom này chưa mở Dự đoán vui. "
                       "Chọn snapshot trong /radar để mở nhé.")
    now = _now_vn(now)
    trang_thai = prediction_status(pred, now, live_ids)
    if trang_thai == "settled":
        return False, "Dự đoán vui của trận này đã chốt kết quả rồi."
    if trang_thai == "voided":
        return False, "Dự đoán vui của trận này đã hủy (trận remake)."
    if trang_thai == "awaiting_confirm":
        return False, ("Trận custom đã kết thúc, dự đoán đã khóa và "
                       "đang chờ chốt kết quả.")
    if trang_thai != "voting":
        return False, (f"Dự đoán vui đã khóa lúc "
                       f"{_prediction_lock_text(pred)} (GMT+7), "
                       "không đổi phiếu được nữa.")
    votes = pred.setdefault("votes", {})
    phieu = dict(votes.get(str(discord_id)) or {})
    phieu["name"] = display_name
    if team_id is not None:
        if team_id not in (pred.get("blue_team_id"),
                           pred.get("red_team_id")):
            return False, "Đội chọn không nằm trong trận custom này."
        phieu["team_id"] = team_id
    if mvp_index is not None:
        ds = pred.get("participants") or []
        if not (0 <= mvp_index < len(ds)):
            return False, "Người chọn làm MVP không nằm trong snapshot."
        nguoi = ds[mvp_index]
        phieu["mvp_riot_id"] = nguoi.get("riot_id") or ""
        phieu["mvp_champ"] = nguoi.get("champ") or ""
        phieu["mvp_team_id"] = nguoi.get("team_id") or 0
    phieu["updated_at"] = now.isoformat()
    votes[str(discord_id)] = phieu
    save_profiles()
    phan = []
    if phieu.get("team_id") is not None:
        phan.append(f"đội thắng: **{_team_label(pred, phieu['team_id'])}**")
    if phieu.get("mvp_riot_id") or phieu.get("mvp_champ"):
        ten = phieu.get("mvp_riot_id") or "Chưa rõ Riot ID"
        phan.append(f"MVP: **{ten}** ({phieu.get('mvp_champ') or '?'})")
    return True, ("Đã ghi phiếu Dự đoán vui của bạn — "
                  + (" · ".join(phan) if phan else "chưa chọn gì")
                  + f". Đổi phiếu được tới {_prediction_lock_text(pred)} "
                    "(GMT+7).")


def open_predictions(now=None):
    """Dự đoán chưa chốt/hủy, mới mở trước."""
    ds = [p for p in predictions.values()
          if not p.get("settled_at") and not p.get("voided_at")]
    return sorted(ds, key=lambda p: p.get("opened_at") or "",
                  reverse=True)


def can_confirm_prediction(pred, discord_id, manage=False):
    """Quản trị, hoặc người đã link có mặt trong trận custom đó.

    Spectator không cho biết ai tạo phòng custom nên bot lấy người đã
    link trong trận làm người chốt được, ngoài quản trị server.
    """
    if manage:
        return True
    return discord_id in (pred.get("linked_discord_ids") or [])


def _prediction_streak_before(discord_id, truoc_iso):
    chuoi = 0
    ds = [p for p in predictions.values() if p.get("settled_at")
          and p["settled_at"] < truoc_iso]
    for pred in sorted(ds, key=lambda p: p["settled_at"]):
        thuong = (pred.get("awards") or {}).get(str(discord_id))
        if thuong is None:
            continue  # không tham gia trận này thì chuỗi giữ nguyên
        chuoi = chuoi + 1 if thuong.get("both") else 0
    return chuoi


def settle_prediction(game_id, winning_team_id, mvp_index,
                      confirmed_by_id, confirmed_by_name, now=None,
                      live_ids=None, manage=False):
    """Chốt kết quả custom một lần duy nhất. Trả (pred|None, câu)."""
    pred = prediction_by_game_id(game_id)
    if pred is None:
        return None, "Không thấy Dự đoán vui của trận custom này."
    if pred.get("settled_at"):
        return None, ("Dự đoán vui này đã chốt rồi, không chốt lại "
                      "để tránh trả điểm trùng.")
    if pred.get("voided_at"):
        return None, "Dự đoán vui này đã hủy (trận remake)."
    if not can_confirm_prediction(pred, confirmed_by_id, manage):
        return None, ("Chỉ người đã link có mặt trong trận custom này "
                      "hoặc quản trị mới chốt kết quả được.")
    now = _now_vn(now)
    trang_thai = prediction_status(pred, now, live_ids)
    if trang_thai == "voting":
        return None, (f"Dự đoán còn đang mở tới "
                      f"{_prediction_lock_text(pred)} (GMT+7), "
                      "chưa chốt kết quả được.")
    if trang_thai == "locked_live":
        return None, ("Radar vẫn thấy trận custom đang chạy, chờ trận "
                      "kết thúc rồi chốt kết quả nhé.")
    if winning_team_id not in (pred.get("blue_team_id"),
                               pred.get("red_team_id")):
        return None, "Đội thắng chọn không nằm trong trận custom này."
    ds = pred.get("participants") or []
    if not (0 <= mvp_index < len(ds)):
        return None, "MVP chọn không nằm trong snapshot trận custom."
    mvp = ds[mvp_index]
    settled_at = now.isoformat()
    awards = {}
    for discord_id, phieu in (pred.get("votes") or {}).items():
        dung_doi = phieu.get("team_id") == winning_team_id
        dung_mvp = bool(
            (phieu.get("mvp_riot_id")
             and phieu["mvp_riot_id"].lower()
             == str(mvp.get("riot_id") or "").lower())
            or (not phieu.get("mvp_riot_id") and phieu.get("mvp_champ")
                and phieu["mvp_champ"] == mvp.get("champ")
                and phieu.get("mvp_team_id") == mvp.get("team_id")))
        ca_hai = bool(dung_doi and dung_mvp)
        chuoi_truoc = _prediction_streak_before(discord_id, settled_at)
        awards[str(discord_id)] = {
            "name": phieu.get("name") or "",
            "team_points": DU_DOAN_DIEM_DOI if dung_doi else 0,
            "mvp_points": DU_DOAN_DIEM_MVP if dung_mvp else 0,
            "total": (DU_DOAN_DIEM_DOI if dung_doi else 0)
                     + (DU_DOAN_DIEM_MVP if dung_mvp else 0),
            "both": ca_hai,
            "streak_after": chuoi_truoc + 1 if ca_hai else 0,
        }
    pred["winning_team_id"] = winning_team_id
    pred["mvp"] = {"riot_id": mvp.get("riot_id") or "",
                   "champ": mvp.get("champ") or "",
                   "team_id": mvp.get("team_id") or 0}
    pred["awards"] = awards
    pred["settled_at"] = settled_at
    pred["confirmed_by_id"] = confirmed_by_id
    pred["confirmed_by_name"] = confirmed_by_name
    save_profiles()
    return pred, "Đã chốt kết quả Dự đoán vui."


def void_prediction(game_id, confirmed_by_id, confirmed_by_name,
                    now=None, manage=False):
    """Hủy dự đoán khi trận custom remake, không trả điểm."""
    pred = prediction_by_game_id(game_id)
    if pred is None:
        return None, "Không thấy Dự đoán vui của trận custom này."
    if pred.get("settled_at"):
        return None, "Dự đoán vui này đã chốt kết quả rồi, không hủy được."
    if pred.get("voided_at"):
        return None, "Dự đoán vui này đã hủy rồi."
    if not can_confirm_prediction(pred, confirmed_by_id, manage):
        return None, ("Chỉ người đã link có mặt trong trận custom này "
                      "hoặc quản trị mới hủy dự đoán được.")
    pred["voided_at"] = _now_vn(now).isoformat()
    pred["confirmed_by_id"] = confirmed_by_id
    pred["confirmed_by_name"] = confirmed_by_name
    save_profiles()
    return pred, "Đã hủy Dự đoán vui của trận custom này (remake)."


def prediction_leaderboard(now=None, weekly=False):
    """Bảng điểm vui: tuần này (thứ Hai–Chủ nhật GMT+7) hoặc toàn thời gian."""
    now = _now_vn(now)
    dau_tuan = (now - timedelta(days=now.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0)
    bang = {}
    ds = [p for p in predictions.values() if p.get("settled_at")]
    for pred in sorted(ds, key=lambda p: p["settled_at"]):
        luc = _parse_iso(pred["settled_at"])
        trong_tuan = luc is not None and dau_tuan <= luc < dau_tuan + timedelta(days=7)
        for discord_id, thuong in (pred.get("awards") or {}).items():
            muc = bang.setdefault(str(discord_id), {
                "discord_id": str(discord_id), "name": "",
                "points": 0, "team_correct": 0, "mvp_correct": 0,
                "both": 0, "played": 0, "streak": 0})
            muc["name"] = thuong.get("name") or muc["name"]
            muc["streak"] = thuong.get("streak_after") or 0
            if weekly and not trong_tuan:
                continue
            muc["points"] += thuong.get("total") or 0
            muc["team_correct"] += bool(thuong.get("team_points"))
            muc["mvp_correct"] += bool(thuong.get("mvp_points"))
            muc["both"] += bool(thuong.get("both"))
            muc["played"] += 1
    rows = [m for m in bang.values() if m["played"]]
    return sorted(rows, key=lambda m: (-m["points"], -m["both"],
                                       m["name"].lower()))


def prediction_summary(discord_id, now=None):
    """Điểm/chuỗi/danh hiệu Dự đoán vui của một người, None nếu chưa chơi."""
    if not discord_id:
        return None
    rows = prediction_leaderboard(now)
    for hang, muc in enumerate(rows, 1):
        if muc["discord_id"] == str(discord_id):
            danh_hieu = ""
            if hang == 1 and muc["points"] >= DU_DOAN_DIEM_DOI + DU_DOAN_DIEM_MVP:
                danh_hieu = "Nhà tiên tri cầu băng"
            return dict(muc, rank=hang, title=danh_hieu)
    return None


def prediction_result_embed(pred):
    e = discord.Embed(
        title=f"🔮 Dự đoán vui đã chốt · {pred.get('game_code') or ''}",
        description=(f"{pred.get('mode') or 'Custom ARAM'} · "
                     f"**{_team_label(pred, pred.get('winning_team_id'))} thắng**"),
        colour=discord.Colour.teal())
    mvp = pred.get("mvp") or {}
    e.add_field(name="MVP của trận custom", inline=False, value=(
        f"**{mvp.get('riot_id') or 'Chưa rõ Riot ID'}**"
        f" ({mvp.get('champ') or '?'}) · {_team_label(pred, mvp.get('team_id'))}"))
    awards = pred.get("awards") or {}
    dung_doi = [f"<@{i}> +{a['team_points']}" for i, a in awards.items()
                if a.get("team_points")]
    dung_mvp = [f"<@{i}> +{a['mvp_points']}" for i, a in awards.items()
                if a.get("mvp_points")]
    ca_hai = [f"<@{i}> đúng cả hai · chuỗi {a.get('streak_after') or 0}"
              for i, a in awards.items() if a.get("both")]
    e.add_field(name=f"Đoán đúng đội thắng (+{DU_DOAN_DIEM_DOI} điểm vui)",
                inline=False,
                value=", ".join(dung_doi) or "Không ai đoán đúng đội thắng.")
    e.add_field(name=f"Đoán đúng MVP (+{DU_DOAN_DIEM_MVP} điểm vui)",
                inline=False,
                value=", ".join(dung_mvp) or "Không ai đoán đúng MVP.")
    if ca_hai:
        e.add_field(name="Đúng cả hai, cộng thêm chuỗi dự đoán",
                    inline=False, value=", ".join(ca_hai))
    nguoi_chot = pred.get("confirmed_by_name") or "quản trị"
    e.set_footer(text=(f"Kết quả do {nguoi_chot} chốt tay sau trận custom "
                       "(Riot API không trả kết quả custom) · "
                       "The P-ARAM Mayhem"))
    return e


async def announce_prediction_result(pred, notify_fn=None):
    """Đăng kết quả vào kênh đã cấu hình một lần, lỗi thì để vòng sau."""
    if pred.get("result_announced") or not pred.get("settled_at"):
        return False
    if notify_fn is not None:
        xong = await notify_fn(pred)
    elif CHANNEL_ID:
        channel = bot.get_channel(CHANNEL_ID)
        if not isinstance(channel, discord.abc.Messageable):
            return False
        await channel.send(embed=prediction_result_embed(pred))
        xong = True
    else:
        return False  # chưa cấu hình kênh, kết quả xem ở /du-doan
    if xong:
        pred["result_announced"] = True
        save_profiles()
    return bool(xong)


async def retry_pending_prediction_results(notify_fn=None):
    da_dang = 0
    for pred in list(predictions.values()):
        if pred.get("settled_at") and not pred.get("result_announced"):
            try:
                if await announce_prediction_result(pred, notify_fn):
                    da_dang += 1
            except Exception as loi:
                print(f"Đăng kết quả Dự đoán vui "
                      f"{pred.get('game_code')} không được: {loi}")
    return da_dang


def du_doan_embed(now=None, viewer_id=None):
    """Bảng điểm Dự đoán vui tuần này + toàn thời gian, hiện công khai."""
    e = discord.Embed(
        title="🔮 Bảng điểm Dự đoán vui · The P-ARAM Mayhem",
        description=("Chỉ tính trận custom ARAM. Đúng đội thắng "
                     f"+{DU_DOAN_DIEM_DOI} điểm vui, đúng MVP "
                     f"+{DU_DOAN_DIEM_MVP}, đúng cả hai cộng thêm "
                     "chuỗi dự đoán."),
        colour=discord.Colour.teal())

    def dong_bang(rows):
        if not rows:
            return "Chưa có trận custom nào chốt kết quả."
        lines = []
        for hang, muc in enumerate(rows[:10], 1):
            dong = (f"{hang}. <@{muc['discord_id']}> · "
                    f"**{muc['points']} điểm** · đúng đội "
                    f"{muc['team_correct']}, đúng MVP {muc['mvp_correct']}"
                    f" · chuỗi {muc['streak']}")
            if hang == 1 and muc["points"] >= DU_DOAN_DIEM_DOI + DU_DOAN_DIEM_MVP:
                dong += " · 🏆 Nhà tiên tri cầu băng"
            lines.append(dong)
        return "\n".join(lines)

    e.add_field(name="Tuần này (thứ Hai–Chủ nhật, GMT+7)", inline=False,
                value=dong_bang(prediction_leaderboard(now, weekly=True)))
    toan_thoi_gian = prediction_leaderboard(now)
    e.add_field(name="Toàn thời gian", inline=False,
                value=dong_bang(toan_thoi_gian))
    if viewer_id:
        cua_minh = prediction_summary(viewer_id, now)
        if cua_minh:
            e.set_footer(text=(
                f"Bạn đang hạng {cua_minh['rank']} toàn thời gian · "
                f"{cua_minh['points']} điểm vui · "
                f"chuỗi {cua_minh['streak']}"
                + (f" · {cua_minh['title']}" if cua_minh["title"] else "")))
    return e


def du_doan_mo_embed(now=None):
    """Trận custom đang mở/chờ chốt Dự đoán vui kèm số phiếu hai đội."""
    now = _now_vn(now)
    ds = open_predictions(now)
    if not ds:
        return _chua_co(
            "🔮 Dự đoán vui trận custom",
            "Hiện chưa có trận custom ARAM nào đang mở dự đoán. "
            "Khi đội tạo custom, bot báo trận kèm nút dự đoán trong kênh "
            "thông báo, hoặc chọn snapshot trận custom trong /radar.")
    e = discord.Embed(title="🔮 Dự đoán vui trận custom đang mở",
                      colour=discord.Colour.teal())
    nhan_trang_thai = {
        "voting": "đang nhận phiếu",
        "locked_live": "đã khóa phiếu, trận đang chạy",
        "awaiting_confirm": "đã khóa, chờ chốt kết quả",
    }
    for pred in ds[:10]:
        xanh, do, mvp = prediction_vote_counts(pred)
        trang_thai = prediction_status(pred, now)
        nguoi = ", ".join(n for n in pred.get("linked_names") or [] if n)
        gia_tri = (f"{nhan_trang_thai.get(trang_thai, trang_thai)} · "
                   f"khóa lúc {_prediction_lock_text(pred)} (GMT+7)\n"
                   f"Đội Xanh: **{xanh} phiếu** · Đội Đỏ: **{do} phiếu**"
                   f" · phiếu MVP: {mvp}")
        if nguoi:
            gia_tri += f"\nNgười của đội trong trận: {nguoi}"
        if trang_thai == "awaiting_confirm":
            gia_tri += ("\nNgười đã link trong trận hoặc quản trị "
                        "chốt đội thắng + MVP bằng menu bên dưới.")
        e.add_field(name=f"{pred.get('mode') or 'Custom ARAM'} · "
                         f"{pred.get('game_code') or ''}",
                    inline=False, value=gia_tri)
    e.set_footer(text="Dự đoán vui chỉ mở ở trận custom, "
                      "không mở cho ARAM thường/Mayhem matchmaking")
    return e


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
    # Dự đoán vui là hoạt động cộng đồng của trận custom, hiện cả khi
    # chưa đủ 25 game; chỉ điểm/chuỗi của chính người đó, không lộ stats
    du_doan = prediction_summary(p.discord_id)
    if du_doan:
        gia_tri = (f"{du_doan['points']} điểm vui · hạng "
                   f"{du_doan['rank']} · chuỗi {du_doan['streak']}")
        if du_doan["title"]:
            gia_tri += f" · 🏆 {du_doan['title']}"
        e.add_field(name="Dự đoán vui trận custom", value=gia_tri)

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


# ------------------------------------------------------- dữ liệu trang web
# Bot là nơi giữ hồ sơ gốc ở máy chạy bot. Trang tĩnh trên GitHub Pages
# không đọc được file local đó nên bot xuất một bản rút gọn đã lọc quyền
# riêng tư thành data/public.json rồi đẩy lên repo qua GitHub API.
# Chỉ người đủ 25 game VÀ đã link Riot ID (có puuid) mới có stats/lịch sử
# trong file này. Người chưa đủ mốc chỉ có tên + tiến độ, riêng trận đang
# chơi thì ai đã link cũng hiện (tướng/map/thời gian/đồng đội, không stats).
# Tuyệt đối không đưa puuid, discord_id, danh sách mã trận đã thấy hay bất
# kỳ token nào vào.

PUBLIC_DATA_PATH = "data/public.json"
PUBLIC_EXPORT_DEBOUNCE_SECONDS = 1.5  # gộp mấy trận ghi sát nhau thành 1 commit
public_state = {
    "status": "disabled",       # disabled | waiting | exported | unchanged | failed
    "last_export": None,        # datetime lần đẩy thành công gần nhất
    "last_checked": None,       # datetime lần kiểm tra gần nhất
    "last_error": "",
    "last_commit_sha": "",
    "last_reason": "",
}
_public_export_enabled = False   # chỉ bật khi bot online thật, test không đẩy nhầm
_public_export_dirty = False
_public_export_task = None


def _github_token():
    return os.environ.get("GITHUB_TOKEN", "").strip()


def _github_repo():
    repo = os.environ.get(
        "GITHUB_REPO", "emtisnguyen/the-p-aram-mayhem").strip().strip("/")
    return repo if repo.count("/") == 1 else "emtisnguyen/the-p-aram-mayhem"


def _github_branch():
    return os.environ.get("GITHUB_BRANCH", "main").strip() or "main"


def _public_stats_visible(p):
    """Trang công khai chặt hơn thẻ Discord một chút: phải link thật."""
    return bool(p.stats_open and p.riot_id and p.puuid)


def _top_counter(counter, wins=None, limit=5):
    rows = []
    for name, games in counter.most_common(limit):
        row = {"name": name, "games": games}
        if wins is not None:
            row["wins"] = wins.get(name, 0)
            row["winrate"] = round(row["wins"] / games * 100, 1) if games else 0
        rows.append(row)
    return rows


def _url_cdn_discord(url):
    """Chỉ xuất URL ảnh đúng CDN Discord, link lạ thì bỏ trống."""
    url = (url or "").strip()
    if url.startswith(("https://cdn.discordapp.com/",
                       "https://media.discordapp.net/")):
        return url
    return ""


def _ngay_vao_doi_iso(joined_at):
    """joined_at lưu dạng dd/mm/yyyy từ xưa, xuất thêm bản ISO để web xếp."""
    try:
        return datetime.strptime(
            (joined_at or "").strip(), "%d/%m/%Y").date().isoformat()
    except ValueError:
        return ""


def _public_progress(p):
    """Dữ liệu thẻ danh bạ cho một người, kể cả đang cày 0-4 game.

    Có tên hiển thị/@username/avatar/banner/màu nhấn Discord (thiếu thì
    trống, web dùng nền tướng tủ hoặc nền cầu băng), Riot ID khi đã link
    thật, tướng tủ, ngày vào danh bạ/tiến độ và trạng thái mốc 5/25.
    Dưới 25 game (hoặc chưa link) tuyệt đối không kèm winrate/KDA —
    phần đó chỉ nằm trong stats của _public_member khi đã mở.
    Không xuất discord_id/puuid/token; URL avatar/banner là link CDN
    công khai của Discord như mọi trang danh bạ vẫn hiện.
    """
    if p.games < MOC_THANH_VIEN:
        next_milestone, remaining = MOC_THANH_VIEN, MOC_THANH_VIEN - p.games
        trang_thai = "dang_cay"
    elif p.games < MOC_STATS:
        next_milestone, remaining = MOC_STATS, MOC_STATS - p.games
        trang_thai = "thanh_vien"
    else:
        next_milestone, remaining = None, 0
        trang_thai = "full_stats" if _public_stats_visible(p) else "thanh_vien"
    linked = bool(p.riot_id and p.puuid)
    accent = (p.accent_color or "").strip().lower()
    if not (len(accent) == 7 and accent.startswith("#")
            and all(c in "0123456789abcdef" for c in accent[1:])):
        accent = ""
    return {
        "name": p.name,
        "display_name": p.discord_display_name or p.name,
        "username": p.discord_username,
        "avatar_url": _url_cdn_discord(p.avatar_url),
        "banner_url": _url_cdn_discord(p.banner_url),
        "accent_color": accent,
        "riot_id": p.riot_id if linked else "",
        "main_champ": p.main_champ,
        "games": p.games,
        "is_member": p.is_member,
        "linked": linked,
        "stats_visible": _public_stats_visible(p),
        "status": trang_thai,
        "is_live": False,  # build_public_data điền theo trận đang chạy
        "live_champ": "",
        "live_mode": "",
        "joined_at": p.joined_at,
        "joined_date": _ngay_vao_doi_iso(p.joined_at),
        "discord_joined_at": p.discord_joined_at,
        "first_seen_at": p.first_seen_at,
        "badges": [b.strip() for b in p.badge_text().split("·")
                   if b.strip() and b.strip() != "—"
                   and (b.strip() != "Mở full stats"
                        or _public_stats_visible(p))],
        "next_milestone": next_milestone,
        "remaining_games": remaining,
        "progress_percent": round(min(p.games, MOC_STATS) / MOC_STATS * 100),
        "member_progress_percent": round(
            min(p.games, MOC_THANH_VIEN) / MOC_THANH_VIEN * 100),
    }


def _public_member(p):
    member = _public_progress(p)
    member["stats"] = None
    if not _public_stats_visible(p):
        return member
    streak = _streaks(p) if p.recent else None
    member["stats"] = {
        "wins": p.wins,
        "losses": p.losses,
        "winrate": round(p.winrate, 1),
        "kda": round(p.kda, 2),
        "avg_k": round(p.k / p.games, 1) if p.games else 0,
        "avg_d": round(p.d / p.games, 1) if p.games else 0,
        "avg_a": round(p.a / p.games, 1) if p.games else 0,
        "avg_cs": round(p.cs / p.games, 1) if p.games else 0,
        "main_champ": p.main_champ,
        "top_champs": _top_counter(p.champ_counts, p.champ_wins, 5),
        "top_items": _top_counter(p.item_counts, limit=5),
        "top_augments": _top_counter(p.augment_counts, p.augment_wins, 5),
        "playtime_minutes": p.playtime_minutes,
        "best_damage": p.best_damage,
        "best_damage_champ": p.best_damage_champ,
        "best_tank": p.best_tank,
        "best_tank_champ": p.best_tank_champ,
        "current_streak": (
            {"type": "win" if streak[0] else "loss", "games": streak[1]}
            if streak else None),
    }
    return member


def _mode_label(queue_id, mode):
    if queue_id == QUEUE_MAYHEM or mode == "KIWI":
        return "ARAM Mayhem"
    if queue_id == QUEUE_ARAM or mode == "ARAM":
        return "ARAM"
    return mode or ""


def _public_recent_matches(limit=20):
    """Lịch sử gần nhất, chỉ của người đã mở stats + link.

    Mấy người cùng đội trong một trận được gộp vào một mục theo mã trận.
    Không đưa danh sách đồng đội thô từ Riot vào, tránh lộ Riot ID của
    người chưa đủ mốc/chưa link.
    """
    grouped = {}
    for p in sorted_profiles():
        if not _public_stats_visible(p):
            continue
        for r in p.recent[:50]:
            match_id = str(r.get("match_id") or "")
            key = match_id or "|".join([
                p.name.lower(), str(r.get("played_at") or ""),
                str(r.get("champ") or ""), str(r.get("k", 0)),
                str(r.get("d", 0)), str(r.get("a", 0))])
            entry = grouped.setdefault(key, {
                "match_id": match_id,
                "played_at": r.get("played_at") or "",
                "mode": _mode_label(r.get("queue_id") or 0, r.get("mode") or ""),
                "queue_id": r.get("queue_id") or 0,
                "minutes": r.get("minutes") or 0,
                "players": [],
            })
            if (r.get("played_at") or "") > entry["played_at"]:
                entry["played_at"] = r.get("played_at") or ""
            if not entry["minutes"]:
                entry["minutes"] = r.get("minutes") or 0
            entry["players"].append({
                "name": p.name,
                "riot_id": p.riot_id,
                "won": bool(r.get("won")),
                "champ": r.get("champ") or "",
                "k": r.get("k") or 0,
                "d": r.get("d") or 0,
                "a": r.get("a") or 0,
                "cs": r.get("cs") or 0,
                "items": list(r.get("items") or []),
                "spells": list(r.get("spells") or []),
                "augments": list(r.get("augments") or []),
                "damage": r.get("damage") or 0,
                "tank": r.get("tank") or 0,
                "gold": r.get("gold"),
                "level": r.get("level"),
                "poro": r.get("poro"),
                "snowball": r.get("snowball"),
                "item_ids": list(r.get("item_ids") or []),
                "augment_ids": list(r.get("augment_ids") or []),
            })
    matches = sorted(
        grouped.values(),
        key=lambda m: (m["played_at"], m["match_id"]), reverse=True)
    return matches[:limit]


def _public_live_games():
    """Trận đang chơi cho trang công khai.

    Người đã link Riot ID thì hiện đang chơi kể cả chưa đủ 25 game, nhưng
    chỉ có tên/Riot ID/tướng/chế độ/map/thời gian bắt đầu/đồng đội cùng
    phòng — không stats, không puuid, không discord_id. Ghi started_at
    thay vì số phút để trang tự tính thời gian đã chơi, file không phải
    commit lại mỗi phút chỉ vì đồng hồ trận trôi.
    """
    by_key = {}
    for p in sorted_profiles():
        if p.discord_id:
            by_key[p.discord_id] = p
        by_key[p.name.strip().lower()] = p
    live, seen = [], set()
    for key, snap in live_games.items():
        if snap.get("is_custom"):
            continue  # custom chỉ hiện trong Discord, không ra trang công khai
        p = by_key.get(key)
        if p is None and snap.get("name"):
            p = by_key.get(str(snap["name"]).strip().lower())
        if p is None or id(p) in seen or not (p.riot_id and p.puuid):
            continue
        seen.add(id(p))
        muc = {
            "name": p.name,
            "riot_id": p.riot_id,
            "champ": snap.get("champ") or "",
            "mode": snap.get("mode") or "",
            "queue_id": snap.get("queue_id") or 0,
            "map": snap.get("map") or "",
            "map_id": snap.get("map_id") or 0,
            "game_id": snap.get("game_id") or "",
            "team_id": snap.get("team_id") or 0,
            "started_at": snap.get("started_at") or "",
            "teammates": list(snap.get("teammates") or []),
            "roommates": list(snap.get("roommates")
                              or snap.get("teammates") or []),
        }
        if not muc["started_at"] and snap.get("minutes") is not None:
            muc["minutes"] = snap["minutes"]
        live.append(muc)
    return sorted(live, key=lambda x: (x["game_id"], x["team_id"],
                                       x["name"].lower()))


def build_public_data(now=None):
    """Dựng dict cho data/public.json từ hồ sơ hiện tại, đã lọc riêng tư."""
    everyone = sorted_profiles()
    members = [p for p in everyone if p.is_member]
    live = _public_live_games()
    recent = _public_recent_matches()
    updated_at = now or datetime.now(TZ_VN)
    if updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=TZ_VN)
    progress = [_public_progress(p) for p in everyone]
    member_rows = [_public_member(p) for p in members]
    # đánh dấu Đang trên cầu lên thẻ danh bạ, khớp theo Riot ID đã link
    # (duy nhất trong đội) — custom đã bị lọc khỏi live ở trên nên thẻ
    # không lộ trận custom ra trang công khai.
    live_theo_riot = {m["riot_id"]: m for m in live if m.get("riot_id")}
    for row in progress + member_rows:
        tran = live_theo_riot.get(row.get("riot_id") or "")
        if tran:
            row["is_live"] = True
            row["live_champ"] = tran.get("champ") or ""
            row["live_mode"] = tran.get("mode") or ""
    return {
        "version": 2,
        "updated_at": updated_at.astimezone(TZ_VN).isoformat(),
        "totals": {
            "profiles_tracked": len(everyone),
            "members": len(members),
            "waiting": len(everyone) - len(members),
            "linked": sum(1 for p in everyone if p.riot_id and p.puuid),
            "stats_visible": sum(1 for p in everyone
                                 if _public_stats_visible(p)),
            "games_tracked": sum(p.games for p in everyone),
            "live_players": len(live),
            "recent_matches": len(recent),
        },
        "progress": progress,
        "members": member_rows,
        "live_games": live,
        "recent_matches": recent,
    }


def _public_data_without_timestamp(data):
    if not isinstance(data, dict):
        return None
    return {k: v for k, v in data.items() if k != "updated_at"}


class GitHubExportError(Exception):
    def __init__(self, status):
        super().__init__(f"GitHub API trả {status}")
        self.status = status


class GitHubPublicClient:
    """Đọc/ghi đúng một file data/public.json qua GitHub Contents API."""

    def __init__(self, token, repo=None, branch=None, session_factory=None):
        self.token = token
        self.repo = repo or _github_repo()
        self.branch = branch or _github_branch()
        self._session_factory = session_factory or (
            lambda: aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=20)))

    @property
    def _url(self):
        path = "/".join(quote(part, safe="")
                        for part in PUBLIC_DATA_PATH.split("/"))
        return f"https://api.github.com/repos/{self.repo}/contents/{path}"

    @property
    def _headers(self):
        return {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    async def get_public_file(self):
        """Trả (sha, dict|None). File chưa có thì (None, None)."""
        async with self._session_factory() as session:
            async with session.get(
                    self._url, params={"ref": self.branch},
                    headers=self._headers) as resp:
                if resp.status == 404:
                    return None, None
                if resp.status != 200:
                    raise GitHubExportError(resp.status)
                payload = await resp.json()
        raw = base64.b64decode(payload.get("content") or "")
        try:
            data = json.loads(raw.decode("utf-8")) if raw else None
        except (UnicodeDecodeError, ValueError):
            data = None  # file cũ hỏng thì ghi đè bằng bản mới
        return payload.get("sha"), data

    async def put_public_file(self, content, sha=None):
        body = {
            "message": "Cập nhật dữ liệu đội cho trang công khai",
            "content": base64.b64encode(content).decode("ascii"),
            "branch": self.branch,
        }
        if sha:
            body["sha"] = sha
        async with self._session_factory() as session:
            async with session.put(
                    self._url, json=body, headers=self._headers) as resp:
                if resp.status not in (200, 201):
                    raise GitHubExportError(resp.status)
                return await resp.json()


async def export_public_data(client=None, data=None):
    """Đẩy data/public.json lên GitHub. Không token thì bỏ qua êm.

    Trả dict trạng thái, không ném lỗi ra ngoài để một lần GitHub trục
    trặc không làm sập bot hay vòng quét trận. Nội dung không đổi (trừ
    mốc thời gian) thì không tạo commit thừa.
    """
    token = client.token if client is not None else _github_token()
    if not token:
        public_state.update(status="disabled", last_error="")
        return {"status": "skipped_no_token"}
    client = client or GitHubPublicClient(token)
    data = data if data is not None else build_public_data()
    content = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    public_state["last_checked"] = datetime.now(TZ_VN)
    try:
        sha, existing = await client.get_public_file()
        if (_public_data_without_timestamp(existing)
                == _public_data_without_timestamp(data)):
            public_state.update(status="unchanged", last_error="")
            return {"status": "unchanged"}
        try:
            result = await client.put_public_file(content, sha)
        except GitHubExportError as loi:
            if loi.status not in (409, 422):
                raise
            # ai đó vừa ghi file này trước: đọc sha mới rồi thử lại một lần
            sha, existing = await client.get_public_file()
            if (_public_data_without_timestamp(existing)
                    == _public_data_without_timestamp(data)):
                public_state.update(status="unchanged", last_error="")
                return {"status": "unchanged"}
            result = await client.put_public_file(content, sha)
    except GitHubExportError as loi:
        public_state.update(
            status="failed",
            last_error=f"GitHub API trả {loi.status} khi đẩy {PUBLIC_DATA_PATH}")
        print(public_state["last_error"])
        return {"status": "failed", "error": public_state["last_error"]}
    except Exception:
        public_state.update(
            status="failed",
            last_error=f"Không gọi được GitHub API để đẩy {PUBLIC_DATA_PATH}")
        print(public_state["last_error"])
        return {"status": "failed", "error": public_state["last_error"]}

    commit_sha = ((result or {}).get("commit") or {}).get("sha") or ""
    public_state.update(
        status="exported", last_error="",
        last_export=datetime.now(TZ_VN), last_commit_sha=commit_sha)
    return {"status": "exported", "commit_sha": commit_sha}


async def _public_export_worker():
    global _public_export_dirty, _public_export_task
    try:
        while _public_export_dirty:
            await asyncio.sleep(PUBLIC_EXPORT_DEBOUNCE_SECONDS)
            _public_export_dirty = False
            await export_public_data()
    finally:
        # thay đổi đến đúng lúc worker sắp nghỉ thì hẹn một vòng mới
        if _public_export_dirty and _public_export_enabled and _github_token():
            try:
                _public_export_task = asyncio.get_running_loop().create_task(
                    _public_export_worker())
            except RuntimeError:
                pass


def schedule_public_export(reason=""):
    """Hẹn đẩy dữ liệu công khai sau ghi trận/link/mốc, không chặn lệnh.

    Chưa có GITHUB_TOKEN hoặc bot chưa online thật thì bỏ qua êm. Nhiều
    thay đổi sát nhau được gộp thành một lần đẩy để đỡ spam commit.
    """
    global _public_export_dirty, _public_export_task
    if not _github_token():
        public_state.update(status="disabled", last_error="")
        return False
    if not _public_export_enabled:
        public_state["status"] = "waiting"
        return False
    public_state["last_reason"] = reason
    _public_export_dirty = True
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return False
    if _public_export_task is None or _public_export_task.done():
        _public_export_task = loop.create_task(_public_export_worker())
    return True


def public_export_health_text():
    if not _github_token():
        return ("Chưa bật (set GITHUB_TOKEN trong .env trên máy chạy bot), "
                f"trang công khai chưa nhận {PUBLIC_DATA_PATH} mới")
    text = f"Đã bật, đẩy {PUBLIC_DATA_PATH} lên {_github_repo()} ({_github_branch()})"
    if public_state["last_export"]:
        text += ("\nĐẩy gần nhất: "
                 + public_state["last_export"].strftime("%H:%M %d/%m"))
        if public_state["last_commit_sha"]:
            text += f" · commit {public_state['last_commit_sha'][:7]}"
    elif public_state["status"] == "unchanged":
        text += "\nDữ liệu trên repo đã khớp, không cần commit mới"
    elif public_state["status"] == "waiting":
        text += "\nĐang chờ bot online để đẩy lần đầu"
    if public_state["last_error"]:
        text += f"\nLỗi gần nhất: {public_state['last_error']}"
    return text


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
    e.set_footer(text="Kỷ lục tính trên các trận bot đã track")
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
        ma = aug[5:] if aug.startswith("Lõi #") else ""
        ten_loi = _augment_label(int(ma)) if ma.isdigit() else aug
        lines.append(f"**{ten_loi}** — chọn {so_lan} lần · "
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
                        "Chơi thêm trận sau khi /link là bot tự ghi đồng đội vào đây.")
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


def detail_embed(p, r, focus=None):
    """Báo cáo sau trận bản chữ (dự phòng khi thiếu thẻ ảnh).

    focus là một người trong snapshot để xem thẻ riêng của người đó;
    bỏ trống thì xem chủ hồ sơ. Trường trận cũ chưa lưu ghi rõ chưa
    có dữ liệu thay vì hiện số 0 bịa.
    """
    x = focus or {}
    ten = x.get("name") or p.name
    champ = x.get("champ") or r.get("champ") or ""
    won = x.get("won") if x.get("won") is not None else r.get("won")
    e = discord.Embed(
        title=f"🧾 Báo cáo sau trận — {ten}",
        description=("🟢 Thắng" if won else "🔴 Thua")
                    + (f" · {champ}" if champ else ""),
        colour=discord.Colour.green() if won else discord.Colour.red())
    if r.get("match_id"):
        e.add_field(name="Mã trận", value=f"`{r['match_id']}`")
    if r.get("queue_id") == QUEUE_MAYHEM or r.get("mode") == "KIWI":
        e.add_field(name="Chế độ", value="ARAM Mayhem")
    elif r.get("queue_id") == QUEUE_ARAM or r.get("mode") == "ARAM":
        e.add_field(name="Chế độ", value="ARAM")
    def lay(khoa, mac_dinh=None):
        return x.get(khoa) if x.get(khoa) is not None else r.get(khoa, mac_dinh)

    e.add_field(name="K/D/A",
                value=f"{lay('k', 0)}/{lay('d', 0)}/{lay('a', 0)}")
    e.add_field(name="CS", value=the_anh.fmt_so(lay("cs")))
    if lay("level") is not None:
        e.add_field(name="Cấp tướng", value=str(lay("level")))
    if r.get("minutes"):
        e.add_field(name="Thời lượng", value=f"{r['minutes']} phút")
    analysis = the_anh.analyze_match(r)
    tong_doi = {}
    if analysis:
        tong_doi = analysis["totals"].get(
            (x.get("team_id") if x else r.get("team_id")) or 0, {})
    for khoa, nhan in (("damage", "Sát thương gây ra"),
                       ("tank", "Sát thương chống chịu"),
                       ("gold", "Vàng kiếm được")):
        v = lay(khoa)
        pct = the_anh.pct_team(v, tong_doi.get(khoa)) if tong_doi else None
        e.add_field(name=nhan, value=the_anh.fmt_so(v)
                    + (f" ({pct:.1f}% tổng đội)" if pct is not None else ""))
    e.add_field(name="Mũ poro / poro nổ", value=the_anh.fmt_so(lay("poro")))
    e.add_field(name="Cầu tuyết trúng",
                value=the_anh.fmt_so(lay("snowball")))
    items = x.get("items") or r.get("items") or []
    if items:
        e.add_field(name="Đồ đã lên", inline=False, value=", ".join(items))
    spells = x.get("spells") or r.get("spells") or []
    if spells:
        e.add_field(name="Phép bổ trợ", inline=False, value=", ".join(spells))
    augment_ids = x.get("augment_ids") or r.get("augment_ids") or []
    augments = [_augment_label(a) for a in augment_ids] \
        or list(x.get("augments") or r.get("augments") or [])
    if augments:
        e.add_field(name="Lõi đã chọn", inline=False,
                    value=", ".join(augments))
    if not the_anh.participants_of(r):
        e.add_field(name="Snapshot hai đội", inline=False,
                    value="Trận cũ chưa lưu snapshot 10 người nên phần "
                          "đội hình/MVP/ACE/% tổng đội chưa có dữ liệu.")
    if r.get("teammates"):
        e.add_field(name="Đồng đội", inline=False, value=", ".join(r["teammates"]))
    if r.get("played_at"):
        try:
            luc = datetime.fromisoformat(r["played_at"]).astimezone(TZ_VN)
            e.add_field(name="Thời gian", value=luc.strftime("%H:%M %d/%m/%Y (GMT+7)"))
        except ValueError:
            pass
    if champ:
        e.set_thumbnail(url=champ_icon(_champ_slug(champ)))
    return e


def detail_by_id_embed(match_id):
    tim_thay = find_match(match_id)
    if not tim_thay:
        return _chua_co("🧾 Báo cáo sau trận",
                        f"Không tìm thấy trận nào có mã `{match_id}` trong "
                        "dữ liệu đã track. Bot chỉ tra được trận đã ghi lại "
                        "kèm mã, trận trước lúc /link thì không có ở đây.")
    p, r = tim_thay
    if not p.stats_visible:
        return _locked_embed("🧾 Báo cáo sau trận", p)
    return detail_embed(p, r)


def detail_for_embed(p, name=None, match_id=""):
    """Báo cáo trận của một người cụ thể, để /detail tag thành viên được.

    Có mã trận thì tra đúng trận đó trong lịch sử của người này, bỏ trống
    thì lấy trận mới nhất. Chưa đủ 25 game (hoặc chưa link Riot ID) thì
    chỉ hiện tiến độ như mọi lệnh stats khác.
    """
    if p is None or not p.stats_visible:
        return _locked_embed("🧾 Báo cáo sau trận", p, name)
    match_id = str(match_id or "").strip()
    if match_id:
        tran = next((r for r in p.recent
                     if r.get("match_id") == match_id), None)
        if tran is None:
            return _chua_co(
                "🧾 Báo cáo sau trận",
                f"Không thấy trận nào có mã `{match_id}` trong lịch sử "
                f"đã track của **{p.name}**. Gõ `/history` kèm tag "
                "thành viên để xem mã các trận gần nhất nhé.")
        return detail_embed(p, tran)
    if not p.recent:
        return _chua_co("🧾 Báo cáo sau trận",
                        f"**{p.name}** chưa có trận nào trong lịch sử đã lưu.")
    return detail_embed(p, p.recent[0])


def _live_map_text(snap):
    """Tên map để hiện, không xác định được thì nói thẳng là chưa rõ cầu."""
    return snap.get("map") or "Đang chơi"


def _live_snapshot_for(p):
    if p is None:
        return None
    return live_games.get(p.discord_id) or live_games.get(p.name.lower())


def ingame_embed(p=None, name=None):
    """Trận đang chơi của một người, từ dữ liệu spectator-v5 thật.

    Ai đã link Riot ID cũng hiện đang chơi, kể cả chưa đủ 25 game —
    phần này chỉ có tướng/chế độ/map/thời gian/đồng đội cùng phòng,
    không kèm stats nào. Chưa link thì bot không tra được, báo rõ.
    """
    ten = p.name if p else (name or "")
    if p is None or not (p.riot_id and p.puuid):
        return _chua_co(
            "🎮 Trận đang chơi",
            f"**{ten or 'Người này'}** chưa liên kết Riot ID nên bot chưa "
            "tra được trận đang chơi. Gõ `/link Tên#TAG` một lần là từ đó "
            "bot tự thấy khi bạn lên cầu.")
    snap = _live_snapshot_for(p)
    if not snap:
        if live_state["last_poll"]:
            ly_do = ("Lần tra gần nhất lúc "
                     + live_state["last_poll"].strftime("%H:%M")
                     + f" không thấy **{ten}** trong trận ARAM/Mayhem nào. "
                     f"Bot tra lại mỗi {RIOT_LIVE_POLL_SECONDS} giây, "
                     "vừa vào trận thì chờ một nhịp là hiện.")
        elif not RIOT_API_KEY:
            ly_do = ("Bot chưa có khóa Riot API nên chưa tra được trận live, "
                     "admin set RIOT_API_KEY trong .env nhé.")
        else:
            ly_do = ("Bot chưa tra vòng live nào, chờ một nhịp "
                     f"({RIOT_LIVE_POLL_SECONDS} giây) rồi gõ lại nhé.")
        return _chua_co("🎮 Trận đang chơi", ly_do)
    e = discord.Embed(title=f"🎮 Đang trên cầu — {snap.get('name', ten)}",
                      colour=discord.Colour.green())
    if snap.get("champ"):
        e.add_field(name="Tướng", value=snap["champ"])
        if snap["champ"].isalnum():
            e.set_thumbnail(url=champ_icon(snap["champ"]))
    if snap.get("mode"):
        e.add_field(name="Chế độ", value=snap["mode"])
    e.add_field(name="Map", value=_live_map_text(snap))
    phut = _live_minutes(snap)
    if phut is not None:
        e.add_field(name="Đã chơi", value=f"{phut} phút")
    if snap.get("riot_id"):
        e.add_field(name="Riot ID", value=snap["riot_id"])
    if snap.get("teammates"):
        e.add_field(name="Đồng đội cùng phòng", inline=False,
                    value=", ".join(snap["teammates"]))
    doi_ben = [n for n in snap.get("roommates") or []
               if n not in (snap.get("teammates") or [])]
    if doi_ben:
        e.add_field(name="Cùng phòng, đội bên kia", inline=False,
                    value=", ".join(doi_ben))
    e.set_footer(text="Dữ liệu spectator-v5 (vn2), hết trận tự mất khỏi radar")
    return e


def radar_embed():
    """Mọi phòng ARAM/Mayhem đang chạy có thành viên đội đã link.

    Chưa đủ 25 game vẫn hiện đang chơi, chỉ không kèm stats.
    """
    tra_ho_so = {}
    for p in sorted_profiles():
        if p.discord_id:
            tra_ho_so[p.discord_id] = p
        tra_ho_so[p.name.strip().lower()] = p
    phong = {}
    da_hien = set()
    for khoa, snap in live_games.items():
        p = tra_ho_so.get(khoa)
        if p is None and snap.get("name"):
            p = tra_ho_so.get(str(snap["name"]).strip().lower())
        if p is None or not (p.riot_id and p.puuid) or id(p) in da_hien:
            continue
        da_hien.add(id(p))
        khoa_phong = snap.get("game_id") or snap.get("room") or p.name
        phong.setdefault(khoa_phong, []).append(snap)
    if not phong:
        if not RIOT_API_KEY and not live_state["last_poll"]:
            return _chua_co(
                "📡 Radar phòng đang chơi",
                "Bot chưa có khóa Riot API nên radar chưa tra được trận "
                "live, admin set RIOT_API_KEY trong .env nhé.")
        luc = (live_state["last_poll"].strftime("%H:%M")
               if live_state["last_poll"] else None)
        return _chua_co(
            "📡 Radar phòng đang chơi",
            "Hiện không thấy ai đã link Riot ID đang trong trận "
            "ARAM/Mayhem" + (f" (tra gần nhất {luc})" if luc else "")
            + f". Bot tra lại mỗi {RIOT_LIVE_POLL_SECONDS} giây, "
            "ai lên cầu là radar tự hiện.")
    e = discord.Embed(title="📡 Radar phòng đang chơi",
                      colour=discord.Colour.green())
    for nguoi in phong.values():
        dau = nguoi[0]
        phut = _live_minutes(dau)
        ten_phong = " · ".join(x for x in (
            dau.get("mode") or "ARAM", _live_map_text(dau),
            f"{phut} phút" if phut is not None else "") if x)
        lines = []
        for s in sorted(nguoi, key=lambda x: (x.get("team_id") or 0,
                                              x.get("name", "").lower())):
            dong = f"**{s.get('name', '?')}**"
            if s.get("champ"):
                dong += f" · {s['champ']}"
            phut_nguoi = _live_minutes(s)
            if phut_nguoi is not None:
                dong += f" · {phut_nguoi} phút"
            lines.append(dong)
        e.add_field(name=ten_phong, inline=False, value="\n".join(lines))
    if live_state["last_poll"]:
        e.set_footer(text="Tra gần nhất "
                     + live_state["last_poll"].strftime("%H:%M")
                     + f", tra lại mỗi {RIOT_LIVE_POLL_SECONDS} giây")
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
    if not RIOT_API_KEY:
        riot_text = ("Chưa có khóa (set RIOT_API_KEY trong .env), "
                     "/link với quét trận tự động đang tắt")
    else:
        da_link = sum(1 for p in sorted_profiles() if p.puuid)
        riot_text = (f"Đã có khóa, {da_link} người đã link, "
                     f"quét trận mới mỗi {RIOT_POLL_MINUTES} phút (asia), "
                     f"tra trận đang chơi mỗi {RIOT_LIVE_POLL_SECONDS} giây "
                     f"(spectator-v5, {RIOT_PLATFORM})")
        if riot_state["last_poll"]:
            riot_text += ("\nQuét gần nhất: "
                          + riot_state["last_poll"].strftime("%H:%M %d/%m"))
        if riot_state["last_error"]:
            riot_text += f"\nLỗi gần nhất: {riot_state['last_error']}"
    e.add_field(name="Riot API", value=riot_text)
    e.add_field(name="Hồ sơ đã track", value=str(len(sorted_profiles())))
    e.add_field(name="Game đã track",
                value=str(sum(p.games for p in sorted_profiles())))
    live_text = f"{len(live_games)} người đang trên cầu"
    if live_state["last_poll"]:
        live_text += ("\nTra gần nhất: "
                      + live_state["last_poll"].strftime("%H:%M %d/%m"))
    if live_state["last_error"]:
        live_text += f"\nLỗi gần nhất: {live_state['last_error']}"
    e.add_field(name="Trận live đang thấy", value=live_text)
    e.add_field(name="Trang công khai", value=public_export_health_text(),
                inline=False)
    e.add_field(name="Thẻ ảnh", value=(
        "Đã bật (Pillow), /compare /leaderboard /detail /radar gửi thẻ ảnh"
        if the_anh.HAS_PIL else
        "Chưa có Pillow trên máy chạy bot nên các lệnh thẻ đang gửi bản "
        "chữ; cài theo requirements.txt ở gốc repo rồi khởi động lại"))
    e.add_field(name="Thông báo trận live mới", value=(
        "Đã cấu hình DISCORD_CHANNEL_ID, thấy trận mới của người đã link "
        "là bot báo một lần kèm snapshot vào kênh đó"
        if CHANNEL_ID else
        "Chưa cấu hình DISCORD_CHANNEL_ID nên bot không báo trận mới vào "
        "kênh, chỉ hiện ở /radar; set biến này trong .env để bật"))
    dang_mo = open_predictions()
    cho_chot = sum(1 for p in dang_mo
                   if prediction_status(p) == "awaiting_confirm")
    e.add_field(name="Dự đoán vui trận custom", value=(
        f"{len(dang_mo)} trận custom đang mở dự đoán/chờ chốt"
        + (f", {cho_chot} trận chờ chốt kết quả trong /du-doan-mo"
           if cho_chot else "")
        + ". Chỉ mở ở trận custom ARAM, kết quả chốt tay sau trận "
          "vì Riot API không trả kết quả custom"))
    e.set_footer(text="Hồ sơ lưu ở bot/data/profiles.json trên máy chạy bot")
    return e


def help_embed():
    e = discord.Embed(
        title="🏹 Lệnh của bot The P-ARAM Mayhem",
        description="Mọi lệnh xem thông tin/lịch sử/stats đều hiện công khai "
                    "trong kênh, tag thêm thành viên để xem của người đó, "
                    "bỏ trống là xem của mình. Chỉ `/link` trả riêng.",
        colour=discord.Colour.teal())
    e.add_field(name="Hồ sơ & phong độ", inline=False, value=(
        "`/link Tên#TAG` gắn Riot ID, bot tự track trận ARAM/Mayhem mới\n"
        "`/profile` thẻ hồ sơ đầy đủ · `/card` thẻ gọn + tướng thường dùng\n"
        "`/stats` phong độ mùa · `/streak` chuỗi thắng thua\n"
        "`/today` tổng kết hôm nay (GMT+7) · `/records` kỷ lục sát thương/chống chịu\n"
        "`/tien-do` còn thiếu mấy game tới mốc 5/25"))
    e.add_field(name="Tra theo tướng, lõi, đồng đội", inline=False, value=(
        "`/champion` thống kê một tướng (tối đa 100 trận gần nhất)\n"
        "`/augments` lõi thường chọn + tỉ lệ thắng\n"
        "`/duo` đồng đội hay chơi cùng + tỉ lệ thắng chung\n"
        "`/compare` thẻ đối đầu hai người theo 20/50/100 trận gần nhất "
        "(bỏ trống người thứ hai là so với mình)"))
    e.add_field(name="Lịch sử & trận đấu", inline=False, value=(
        "`/history` lịch sử đấu 5 trận/trang, Trước/Làm mới/Tiếp, "
        "chọn trận xem thẻ báo cáo\n"
        "`/detail` thẻ báo cáo sau trận + menu Phân tích trận đấu "
        "(MVP & ACE, sát thương, vàng, hai đội, lõi, thẻ từng người)\n"
        "`/ingame` trận đang chơi · `/radar` thẻ phòng live, chọn trận "
        "chụp snapshot hai đội"))
    e.add_field(name="Dự đoán vui trận custom", inline=False, value=(
        "Chỉ mở ở trận custom ARAM, không mở cho ARAM thường/Mayhem "
        "matchmaking: chọn đội thắng + MVP ở thông báo trận custom "
        "hoặc snapshot trong `/radar`, đổi phiếu được trước khi khóa\n"
        "`/du-doan-mo` trận custom đang mở dự đoán + số phiếu hai đội, "
        "người trong trận/quản trị chốt kết quả tại đây sau trận\n"
        "`/du-doan` bảng điểm vui tuần này và toàn thời gian"))
    e.add_field(name="Cả đội & hệ thống", inline=False, value=(
        "`/leaderboard` thẻ xếp hạng top 5, chọn bảng phong độ/chỉ số/"
        "sát thương và cửa sổ 20/50/100 trận · `/top` xếp theo số game\n"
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


# ---------------------------------------------------------- thẻ ảnh
# Ảnh tướng/đồ lấy thật từ Data Dragon của Riot, icon lõi từ cùng nguồn
# trang web đang dùng (mayhemmeta). Tải lỗi/thiếu Pillow thì hàm dựng
# thẻ trả None và lệnh gửi embed chữ thay thế, bot không chết.

_image_cache = {}


def _champ_slug(champ):
    slug = "".join(c for c in str(champ or "") if c.isalnum())
    return slug


def champ_splash_url(champ):
    return ("https://ddragon.leagueoflegends.com/cdn/img/champion/"
            f"splash/{_champ_slug(champ)}_0.jpg")


def item_icon_url(item_id):
    return (f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON}"
            f"/img/item/{int(item_id)}.png")


def augment_icon_url(augment_id):
    """Icon lõi thật: ưu tiên file game qua CommunityDragon (đã tải
    bảng lõi), chưa có thì nguồn icon trang web đang dùng."""
    return (augment_icon_urls.get(int(augment_id))
            or f"https://mayhemmeta.com/icons/augments/{int(augment_id)}.png")


async def _fetch_image(url):
    """Tải một ảnh thật về PIL Image, cache trong RAM, lỗi trả None."""
    if not the_anh.HAS_PIL or not url:
        return None
    if url in _image_cache:
        return _image_cache[url]
    anh = None
    try:
        async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=10)) as session:
            async with session.get(url, headers={
                    "User-Agent": "Mozilla/5.0 (The P-ARAM Mayhem bot)"}
                    ) as resp:
                if resp.status == 200:
                    data = await resp.read()
                    anh = the_anh.Image.open(io.BytesIO(data))
                    anh.load()
    except Exception:
        anh = None
    if len(_image_cache) > 300:
        _image_cache.clear()
    _image_cache[url] = anh
    return anh


async def _champ_icons(champs):
    icons = {}
    for champ in dict.fromkeys(c for c in champs if c):
        icons[champ] = await _fetch_image(champ_icon(_champ_slug(champ)))
    return icons


def _card_file(png, filename):
    return discord.File(io.BytesIO(png), filename=filename)


def _window_options(current):
    return [discord.SelectOption(
        label=f"{w} trận gần nhất", value=str(w), default=(w == current))
        for w in the_anh.WINDOWS]


# --- /compare: thẻ đối đầu theo cửa sổ 20/50/100 ---
def _compare_side(p, name, window):
    return {"name": p.name if p else name,
            "riot_id": p.riot_id if p else "",
            "champ": p.main_champ if p else "",
            "agg": the_anh.aggregate_window(p.recent if p else [], window)}


async def _compare_png(p1, p2, name1, name2, window):
    if not the_anh.HAS_PIL:
        return None
    trai = _compare_side(p1, name1, window)
    phai = _compare_side(p2, name2, window)
    icons = await _champ_icons([trai["champ"], phai["champ"]])
    try:
        return the_anh.render_compare(trai, phai, window, icons)
    except Exception as loi:
        print(f"Vẽ thẻ đối đầu không được: {loi}")
        return None


def compare_window_embed(p1, p2, name1, name2, window):
    """Bản chữ của thẻ đối đầu, dùng khi thiếu Pillow/ảnh."""
    e = discord.Embed(title=f"⚖️ Đối đầu {window} trận gần nhất",
                      colour=discord.Colour.blurple())
    for p, name in ((p1, name1), (p2, name2)):
        agg = the_anh.aggregate_window(p.recent if p else [], window)
        wr = f"{agg['winrate']:.1f}%" if agg["winrate"] is not None else "—"
        kda = f"{agg['kda']:.2f}" if agg["kda"] is not None else "—"
        e.add_field(name=p.name if p else name, inline=False, value=(
            f"{agg['games']} trận thực tế · thắng {agg['wins']}–{agg['losses']}"
            f" · tỉ lệ thắng {wr} · KDA {kda}\n"
            f"Sát thương {the_anh.fmt_so(agg['damage'])} · chống chịu "
            f"{the_anh.fmt_so(agg['tank'])} · vàng {the_anh.fmt_so(agg['gold'])}"
            f" · hạ gục {the_anh.fmt_so(agg['k'])} · hỗ trợ "
            f"{the_anh.fmt_so(agg['a'])} · CS {the_anh.fmt_so(agg['cs'])}\n"
            f"Mũ poro/poro nổ {the_anh.fmt_so(agg['poro'])} · cầu tuyết trúng "
            f"{the_anh.fmt_so(agg['snowball'])}"))
    e.set_footer(text="Trường Riot chưa trả thì ghi chưa có dữ liệu")
    return e


# --- /leaderboard: top 5, chọn bảng + cửa sổ, lật trang ---
LEADERBOARD_PER_PAGE = 5


def _leaderboard_people():
    return [{"name": p.name, "recent": p.recent, "champ": p.main_champ}
            for p in sorted_profiles() if p.stats_visible]


def _leaderboard_page(board, window, page):
    rows, missing = the_anh.leaderboard_rows(
        _leaderboard_people(), board, window)
    total_pages = max(1, (len(rows) + LEADERBOARD_PER_PAGE - 1)
                      // LEADERBOARD_PER_PAGE)
    page = max(0, min(page, total_pages - 1))
    dau = page * LEADERBOARD_PER_PAGE
    return rows[dau:dau + LEADERBOARD_PER_PAGE], missing, page, total_pages


async def _leaderboard_png(board, window, page):
    rows, missing, page, total_pages = _leaderboard_page(board, window, page)
    if not the_anh.HAS_PIL:
        return None, page, total_pages
    icons = await _champ_icons([r["champ"] for r in rows])
    try:
        png = the_anh.render_leaderboard(rows, board, window, page,
                                         total_pages, missing, icons)
    except Exception as loi:
        print(f"Vẽ thẻ xếp hạng không được: {loi}")
        png = None
    return png, page, total_pages


def leaderboard_window_embed(board, window, page):
    rows, missing, page, total_pages = _leaderboard_page(board, window, page)
    nhan = the_anh.BOARD_LABELS.get(board, "Bảng xếp hạng")
    if not rows:
        return _chua_co(f"🏆 {nhan}",
                        f"Chưa ai mở stats có dữ liệu cho bảng này trong "
                        f"{window} trận gần nhất. Bot không tự chế số.")
    medals = ["🥇", "🥈", "🥉"]
    lines = [f"{medals[r['rank'] - 1] if r['rank'] <= 3 else str(r['rank']) + '.'} "
             f"**{r['name']}** — {r['value_text']} · {r['sub']}"
             for r in rows]
    e = discord.Embed(title=f"🏆 {nhan}", description="\n".join(lines),
                      colour=discord.Colour.gold())
    ghi = (f"Tính trên {window} trận gần nhất của từng người · "
           f"trang {page + 1}/{total_pages} · chỉ người đủ {MOC_STATS} "
           "game + liên kết Riot ID")
    if missing:
        ghi += f" · {missing} người chưa có dữ liệu cho bảng/cửa sổ này"
    e.set_footer(text=ghi)
    return e


# --- /detail: thẻ post-game + menu phân tích ---
def _record_mode_label(r):
    return _mode_label(r.get("queue_id") or 0, r.get("mode") or "") or "ARAM"


def _focus_participant(p, record):
    """Dòng snapshot của chủ hồ sơ trong trận, None nếu không tìm thấy."""
    ds = the_anh.participants_of(record)
    if not ds:
        return None
    if p and p.riot_id:
        for x in ds:
            if str(x.get("name") or "").lower() == p.riot_id.lower():
                return x
    if p:
        for x in ds:
            if str(x.get("name") or "").lower() == p.name.lower():
                return x
    return None


async def _detail_png(p, record, section="overview", focus=None):
    if not the_anh.HAS_PIL:
        return None
    await ensure_augment_names()
    rec = dict(record)
    rec["mode_label"] = _record_mode_label(record)
    analysis = the_anh.analyze_match(rec)
    nguoi = focus or _focus_participant(p, rec)
    champs = [x.get("champ") for x in the_anh.participants_of(rec)]
    if nguoi:
        champs.append(nguoi.get("champ"))
    champs.append(rec.get("champ"))
    icons = await _champ_icons(champs)
    splash_champ = (nguoi or {}).get("champ") or rec.get("champ") or ""
    splash = await _fetch_image(champ_splash_url(splash_champ)) \
        if splash_champ else None
    item_ids = list((nguoi or {}).get("item_ids")
                    or rec.get("item_ids") or [])
    augment_ids = list((nguoi or {}).get("augment_ids")
                       or rec.get("augment_ids") or [])
    # mục Lõi nâng cấp cần icon lõi của cả 10 người
    if section == "augments" and analysis:
        augment_ids = [a for x in analysis["participants"]
                       for a in x.get("augment_ids") or []]
    images = {
        "icons": icons, "splash": splash,
        "items": {i: await _fetch_image(item_icon_url(i))
                  for i in dict.fromkeys(item_ids)},
        "augments": {a: await _fetch_image(augment_icon_url(a))
                     for a in dict.fromkeys(augment_ids)},
    }
    try:
        return the_anh.render_detail(rec, section, nguoi, images,
                                     augment_names,
                                     p.name if p else "")
    except Exception as loi:
        print(f"Vẽ thẻ báo cáo trận không được: {loi}")
        return None


def _detail_fallback_embed(p, record, section="overview", focus=None):
    """Bản chữ khi thiếu Pillow: tổng quan dùng detail_embed, các mục
    phân tích tóm tắt bằng chữ, thiếu snapshot thì báo rõ chưa có."""
    if section == "overview" or section.startswith("player:"):
        return detail_embed(p, record, focus)
    analysis = the_anh.analyze_match(record)
    nhan = the_anh.SECTION_LABELS.get(section, "Phân tích trận đấu")
    if analysis is None:
        return _chua_co(f"🧾 {nhan}",
                        "Trận này được track trước khi bot lưu snapshot đủ "
                        "10 người nên phần này chưa có dữ liệu. Trận mới "
                        "track từ nay sẽ có đủ.")
    e = discord.Embed(title=f"🧾 {nhan} — {p.name if p else ''}",
                      colour=discord.Colour.teal())
    if section == "mvp":
        for ten, x in (("MVP (đội thắng)", analysis["mvp"]),
                       ("ACE (đội thua)", analysis["ace"])):
            if x:
                e.add_field(name=ten, inline=False, value=(
                    f"**{x.get('name')}** · {x.get('champ')} · "
                    f"{x.get('k')}/{x.get('d')}/{x.get('a')} · "
                    f"điểm {x['score']:.2f} (KDA "
                    f"{x['score_detail']['kda']:.2f} + % sát thương đội/10 "
                    f"+ % chống chịu đội/10)"))
    elif section in ("damage", "tank", "gold"):
        ds = sorted(analysis["participants"],
                    key=lambda x: -(x.get(section) or 0))
        e.description = "\n".join(
            f"**{x.get('name')}** ({x.get('champ')}) — "
            f"{the_anh.fmt_so(x.get(section))}" for x in ds)
    elif section == "teams":
        for tid, ds_doi in sorted(
                analysis["teams"].items(),
                key=lambda kv: kv[0] != analysis["winning_team"]):
            tong = analysis["totals"].get(tid, {})
            e.add_field(
                name="Đội thắng" if tid == analysis["winning_team"]
                     else "Đội thua", inline=False,
                value=(f"Hạ gục {tong.get('k', 0)} · nằm xuống "
                       f"{tong.get('d', 0)} · hỗ trợ {tong.get('a', 0)} · "
                       f"sát thương {the_anh.fmt_so(tong.get('damage'))} · "
                       f"chống chịu {the_anh.fmt_so(tong.get('tank'))} · "
                       f"vàng {the_anh.fmt_so(tong.get('gold'))} · "
                       f"CS {the_anh.fmt_so(tong.get('cs'))}"))
    elif section == "augments":
        lines = []
        for x in analysis["participants"]:
            ten_loi = [_augment_label(a)
                       for a in x.get("augment_ids") or []] \
                or list(x.get("augments") or [])
            lines.append(f"**{x.get('name')}** ({x.get('champ')}): "
                         + (" · ".join(ten_loi)
                            if ten_loi else "chưa có dữ liệu lõi"))
        e.description = "\n".join(lines)
    return e


# --- /radar: thẻ phòng live + snapshot hai đội ---
RADAR_PER_PAGE = 4


def _radar_page(page, now=None):
    rooms = _live_rooms(now)
    total_pages = max(1, (len(rooms) + RADAR_PER_PAGE - 1)
                      // RADAR_PER_PAGE)
    page = max(0, min(page, total_pages - 1))
    dau = page * RADAR_PER_PAGE
    return rooms, rooms[dau:dau + RADAR_PER_PAGE], page, total_pages


async def _radar_png(page):
    rooms, trang, page, total_pages = _radar_page(page)
    if not the_anh.HAS_PIL:
        return None, page, total_pages
    try:
        png = the_anh.render_radar(trang, page, total_pages,
                                   total_rooms=len(rooms))
    except Exception as loi:
        print(f"Vẽ thẻ radar không được: {loi}")
        png = None
    return png, page, total_pages


def _room_by_game_id(game_id, now=None):
    for room in _live_rooms(now):
        if room["game_id"] == str(game_id):
            return room
    return None


async def _live_snapshot_png(room):
    if not the_anh.HAS_PIL:
        return None
    champs = [x.get("champ") for x in room.get("participants") or []]
    icons = await _champ_icons(champs)
    splash = {}
    for champ in dict.fromkeys(c for c in champs if c):
        splash[champ] = await _fetch_image(champ_splash_url(champ))
    try:
        return the_anh.render_live_snapshot(
            room, {"icons": icons, "splash": splash})
    except Exception as loi:
        print(f"Vẽ snapshot live không được: {loi}")
        return None


def _live_snapshot_embed(room):
    """Bản chữ của snapshot hai đội khi thiếu Pillow/ảnh."""
    e = discord.Embed(
        title=f"🎮 Snapshot trận đấu · {room.get('game_code') or ''}",
        description=(f"{room.get('mode') or 'ARAM'} · "
                     f"{room.get('map') or 'Đang chơi'}"
                     f" · đồng hồ trận {room.get('clock') or 'Đang xác minh'}"),
        colour=discord.Colour.green())
    teams = {}
    for x in room.get("participants") or []:
        teams.setdefault(x.get("team_id") or 0, []).append(x)
    if not teams:
        e.add_field(name="Hai đội", inline=False,
                    value="Spectator chưa trả danh sách người chơi.")
    for i, tid in enumerate(sorted(teams)):
        lines = []
        for x in teams[tid]:
            dong = f"**{x.get('riot_id') or 'Chưa rõ Riot ID'}**"
            if x.get("linked_name"):
                dong += " ★ đội mình"
            dong += f" · {x.get('champ') or 'Chưa rõ tướng'}"
            if x.get("level") is not None:
                dong += f" · cấp tài khoản {x['level']}"
            if x.get("spells"):
                dong += " · " + " / ".join(x["spells"])
            lines.append(dong)
        e.add_field(name=f"Đội {'Xanh' if i == 0 else 'Đỏ'}",
                    inline=False, value="\n".join(lines))
    e.set_footer(text="★ người của đội mình đã liên kết · dữ liệu spectator-v5")
    return e


# --- các view: menu + nút, đều hiện công khai trong kênh ---
class CompareView(discord.ui.View):
    """Chọn cửa sổ 20/50/100 trận cho thẻ đối đầu."""

    def __init__(self, p1, p2, name1, name2, window=20):
        super().__init__(timeout=600)
        self.p1, self.p2 = p1, p2
        self.name1, self.name2 = name1, name2
        self.window = window
        self._refresh()

    def _refresh(self):
        self.clear_items()
        select = discord.ui.Select(placeholder="Chọn cửa sổ trận…",
                                   options=_window_options(self.window))
        select.callback = self._chon_cua_so
        self.add_item(select)
        lam_moi = discord.ui.Button(label="Làm mới")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)

    async def _ve_lai(self, interaction):
        await interaction.response.defer()
        png = await _compare_png(self.p1, self.p2, self.name1, self.name2,
                                 self.window)
        self._refresh()
        if png:
            await interaction.edit_original_response(
                attachments=[_card_file(png, "doi-dau.png")], embed=None,
                view=self)
        else:
            await interaction.edit_original_response(
                attachments=[], view=self,
                embed=compare_window_embed(self.p1, self.p2, self.name1,
                                           self.name2, self.window))

    async def _chon_cua_so(self, interaction):
        self.window = int(interaction.data["values"][0])
        await self._ve_lai(interaction)

    async def _lam_moi(self, interaction):
        await self._ve_lai(interaction)


class LeaderboardView(discord.ui.View):
    """Chọn bảng, chọn cửa sổ, lật trang top 5."""

    def __init__(self, board="winrate", window=20, page=0):
        super().__init__(timeout=600)
        self.board, self.window, self.page = board, window, page
        self.total_pages = 1
        self._refresh()

    def _refresh(self):
        self.clear_items()
        chon_bang = discord.ui.Select(
            placeholder="Chọn bảng xếp hạng…",
            options=[discord.SelectOption(label=nhan, value=ma,
                                          default=(ma == self.board))
                      for ma, nhan in the_anh.LEADERBOARDS])
        chon_bang.callback = self._chon_bang
        self.add_item(chon_bang)
        chon_cua_so = discord.ui.Select(
            placeholder="Chọn cửa sổ trận…",
            options=_window_options(self.window))
        chon_cua_so.callback = self._chon_cua_so
        self.add_item(chon_cua_so)
        truoc = discord.ui.Button(label="◀ Trước", disabled=self.page <= 0)
        truoc.callback = self._truoc
        self.add_item(truoc)
        lam_moi = discord.ui.Button(label="Làm mới")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)
        sau = discord.ui.Button(
            label="Tiếp ▶", disabled=self.page >= self.total_pages - 1)
        sau.callback = self._sau
        self.add_item(sau)

    async def _ve_lai(self, interaction):
        await interaction.response.defer()
        png, self.page, self.total_pages = await _leaderboard_png(
            self.board, self.window, self.page)
        self._refresh()
        if png:
            await interaction.edit_original_response(
                attachments=[_card_file(png, "xep-hang.png")], embed=None,
                view=self)
        else:
            await interaction.edit_original_response(
                attachments=[], view=self,
                embed=leaderboard_window_embed(self.board, self.window,
                                               self.page))

    async def _chon_bang(self, interaction):
        self.board = interaction.data["values"][0]
        self.page = 0
        await self._ve_lai(interaction)

    async def _chon_cua_so(self, interaction):
        self.window = int(interaction.data["values"][0])
        self.page = 0
        await self._ve_lai(interaction)

    async def _truoc(self, interaction):
        self.page = max(0, self.page - 1)
        await self._ve_lai(interaction)

    async def _sau(self, interaction):
        self.page += 1
        await self._ve_lai(interaction)

    async def _lam_moi(self, interaction):
        await self._ve_lai(interaction)


class DetailView(discord.ui.View):
    """Menu Phân tích trận đấu: các mục chung + thẻ riêng từng người."""

    def __init__(self, p, record, section="overview", focus=None):
        super().__init__(timeout=600)
        self.p = p
        self.record = record
        self.section = section
        self.focus = focus
        self._refresh()

    def _refresh(self):
        self.clear_items()
        options = [discord.SelectOption(
            label=nhan, value=ma, default=(ma == self.section))
            for ma, nhan in the_anh.DETAIL_SECTIONS]
        for i, x in enumerate(the_anh.participants_of(self.record)[:10]):
            nhan = f"Thẻ người chơi: {x.get('name') or '?'}"
            if x.get("champ"):
                nhan += f" ({x['champ']})"
            options.append(discord.SelectOption(
                label=nhan[:100], value=f"player:{i}",
                default=(self.section == f"player:{i}")))
        select = discord.ui.Select(placeholder="Phân tích trận đấu…",
                                   options=options[:25])
        select.callback = self._chon_muc
        self.add_item(select)
        lam_moi = discord.ui.Button(label="Làm mới")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)

    def _doc_lai_tran(self):
        """Đọc lại bản ghi mới nhất của trận này từ hồ sơ hiện tại."""
        if self.p is not None:
            moi = get_profile(self.p.name, self.p.discord_id) or self.p
            self.p = moi
            ma = str(self.record.get("match_id") or "")
            if ma:
                for r in moi.recent:
                    if str(r.get("match_id") or "") == ma:
                        self.record = r
                        break

    async def _ve_lai(self, interaction):
        await interaction.response.defer()
        self._doc_lai_tran()
        focus = self.focus
        if self.section.startswith("player:"):
            ds = the_anh.participants_of(self.record)
            idx = int(self.section.split(":", 1)[1])
            focus = ds[idx] if 0 <= idx < len(ds) else focus
        png = await _detail_png(self.p, self.record, self.section, focus)
        self._refresh()
        if png:
            await interaction.edit_original_response(
                attachments=[_card_file(png, "bao-cao-tran.png")],
                embed=None, view=self)
        else:
            await interaction.edit_original_response(
                attachments=[], view=self,
                embed=_detail_fallback_embed(self.p, self.record,
                                             self.section, focus))

    async def _chon_muc(self, interaction):
        self.section = interaction.data["values"][0]
        await self._ve_lai(interaction)

    async def _lam_moi(self, interaction):
        await self._ve_lai(interaction)


class RadarView(discord.ui.View):
    """Chọn trận để chụp snapshot, Trước/Tiếp lật trang phòng live."""

    def __init__(self, page=0):
        super().__init__(timeout=600)
        self.page = page
        self.total_pages = 1
        self._refresh()

    def _refresh(self):
        self.clear_items()
        rooms, trang, self.page, self.total_pages = _radar_page(self.page)
        if trang:
            options = []
            for room in trang:
                nguoi = ", ".join(x["name"] for x in room["linked"])
                nhan = f"{room['mode']} · {room['game_code']}"
                if nguoi:
                    nhan += f" · {nguoi}"
                options.append(discord.SelectOption(
                    label=nhan[:100], value=room["game_id"] or room["game_code"],
                    description=f"Đồng hồ trận {room['clock']}"[:100]))
            select = discord.ui.Select(
                placeholder="Chọn một trận để chụp snapshot…",
                options=options)
            select.callback = self._chon_tran
            self.add_item(select)
        truoc = discord.ui.Button(label="◀ Trước", disabled=self.page <= 0)
        truoc.callback = self._truoc
        self.add_item(truoc)
        lam_moi = discord.ui.Button(label="Làm mới")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)
        sau = discord.ui.Button(
            label="Tiếp ▶", disabled=self.page >= self.total_pages - 1)
        sau.callback = self._sau
        self.add_item(sau)

    async def _ve_lai(self, interaction):
        await interaction.response.defer()
        png, self.page, self.total_pages = await _radar_png(self.page)
        self._refresh()
        if png:
            await interaction.edit_original_response(
                attachments=[_card_file(png, "radar.png")], embed=None,
                view=self)
        else:
            await interaction.edit_original_response(
                attachments=[], embed=radar_embed(), view=self)

    async def _chon_tran(self, interaction):
        game_id = interaction.data["values"][0]
        room = _room_by_game_id(game_id)
        if room is None:
            await interaction.response.send_message(
                "Trận này vừa kết thúc hoặc radar chưa thấy nữa, "
                "bấm Làm mới để xem danh sách phòng mới nhất nhé.")
            return
        await interaction.response.defer()
        # chưa cấu hình kênh thông báo thì chọn snapshot trận custom
        # trong /radar cũng mở Dự đoán vui tương ứng
        pred = ensure_prediction(room) if room.get("is_custom") else None
        text = None
        if pred is not None:
            text = ("🔮 **Dự đoán vui trận custom** đã mở: chọn đội thắng "
                    "và MVP bằng nút/menu bên dưới, đổi phiếu được tới "
                    f"{_prediction_lock_text(pred)} (GMT+7).")
        png = await _live_snapshot_png(room)
        view = LiveSnapshotView(room["game_id"],
                                is_custom=bool(room.get("is_custom")))
        if png:
            await interaction.followup.send(
                text, file=_card_file(png, "snapshot-live.png"), view=view)
        else:
            await interaction.followup.send(
                text, embed=_live_snapshot_embed(room), view=view)

    async def _truoc(self, interaction):
        self.page = max(0, self.page - 1)
        await self._ve_lai(interaction)

    async def _sau(self, interaction):
        self.page += 1
        await self._ve_lai(interaction)

    async def _lam_moi(self, interaction):
        await self._ve_lai(interaction)


class _PredictionVoteMixin:
    """Nút chọn đội thắng + menu chọn MVP của Dự đoán vui trận custom."""

    def _add_vote_controls(self, game_id):
        pred = prediction_by_game_id(game_id)
        if pred is None:
            return
        for nhan, team_id, style, ma in (
                ("Đội Xanh thắng", pred.get("blue_team_id"),
                 discord.ButtonStyle.primary, "xanh"),
                ("Đội Đỏ thắng", pred.get("red_team_id"),
                 discord.ButtonStyle.danger, "do")):
            nut = discord.ui.Button(
                label=nhan, style=style, row=0,
                custom_id=f"du-doan:{ma}:{game_id}")

            async def _chon_doi(interaction, team_id=team_id):
                await self._vote(interaction, team_id=team_id)

            nut.callback = _chon_doi
            self.add_item(nut)
        ds = pred.get("participants") or []
        if ds:
            options = []
            for i, x in enumerate(ds[:10]):
                nhan = f"{x.get('riot_id') or 'Chưa rõ Riot ID'}"
                if x.get("champ"):
                    nhan += f" · {x['champ']}"
                nhan += f" ({_team_label(pred, x.get('team_id'))})"
                options.append(discord.SelectOption(
                    label=nhan[:100], value=str(i)))
            chon_mvp = discord.ui.Select(
                placeholder="Dự đoán MVP của trận custom…",
                options=options, row=1,
                custom_id=f"du-doan:mvp:{game_id}")

            async def _chon_mvp(interaction):
                await self._vote(
                    interaction,
                    mvp_index=int(interaction.data["values"][0]))

            chon_mvp.callback = _chon_mvp
            self.add_item(chon_mvp)

    async def _vote(self, interaction, team_id=None, mvp_index=None):
        _ok, cau = cast_prediction_vote(
            self.game_id, interaction.user.id,
            interaction.user.display_name,
            team_id=team_id, mvp_index=mvp_index)
        await interaction.response.send_message(cau, ephemeral=True)


class LiveSnapshotView(_PredictionVoteMixin, discord.ui.View):
    """Snapshot một trận live; trận custom kèm nút Dự đoán vui.

    Trận matchmaking chỉ có nút làm mới, không có dự đoán. View không
    hết hạn và có custom_id để nút còn bấm được sau khi bot restart
    (on_ready đăng ký lại các dự đoán đang mở).
    """

    def __init__(self, game_id, is_custom=False):
        super().__init__(timeout=None)
        self.game_id = str(game_id or "")
        self.is_custom = bool(is_custom)
        if self.is_custom:
            self._add_vote_controls(self.game_id)
        lam_moi = discord.ui.Button(
            label="Làm mới snapshot", row=2 if self.is_custom else 0,
            custom_id=f"snapshot:lam-moi:{self.game_id}")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)

    async def _lam_moi(self, interaction):
        room = _room_by_game_id(self.game_id)
        if room is None:
            if self.is_custom:
                await interaction.response.send_message(
                    "Trận custom đã kết thúc, radar không còn thấy nữa. "
                    "Gõ /du-doan-mo để xem/chốt kết quả Dự đoán vui nhé.",
                    ephemeral=True)
            else:
                await interaction.response.send_message(
                    "Trận này đã kết thúc, radar không còn thấy nữa. "
                    "Gõ /history sau ít phút để xem báo cáo sau trận nhé.",
                    ephemeral=True)
            return
        await interaction.response.defer()
        png = await _live_snapshot_png(room)
        if png:
            await interaction.edit_original_response(
                attachments=[_card_file(png, "snapshot-live.png")],
                embed=None, view=self)
        else:
            await interaction.edit_original_response(
                attachments=[], embed=_live_snapshot_embed(room), view=self)


def _manage(interaction):
    quyen = getattr(interaction.user, "guild_permissions", None)
    return bool(quyen and (quyen.manage_messages or quyen.administrator))


class ConfirmPredictionView(discord.ui.View):
    """Chốt đội thắng + MVP cho trận custom đã kết thúc.

    Chỉ người đã link trong trận hoặc quản trị bấm được; chốt một lần
    duy nhất theo mã trận, kết quả đăng vào kênh đã cấu hình.
    """

    def __init__(self, game_id):
        super().__init__(timeout=600)
        self.game_id = str(game_id or "")
        self.winning_team_id = None
        self.mvp_index = None
        pred = prediction_by_game_id(self.game_id)
        if pred is None:
            return
        chon_doi = discord.ui.Select(
            placeholder="Đội thắng trận custom…", row=0,
            options=[
                discord.SelectOption(
                    label="Đội Xanh thắng",
                    value=str(pred.get("blue_team_id"))),
                discord.SelectOption(
                    label="Đội Đỏ thắng",
                    value=str(pred.get("red_team_id"))),
            ])
        chon_doi.callback = self._chon_doi
        self.add_item(chon_doi)
        options = []
        for i, x in enumerate((pred.get("participants") or [])[:10]):
            nhan = f"{x.get('riot_id') or 'Chưa rõ Riot ID'}"
            if x.get("champ"):
                nhan += f" · {x['champ']}"
            nhan += f" ({_team_label(pred, x.get('team_id'))})"
            options.append(discord.SelectOption(
                label=nhan[:100], value=str(i)))
        if options:
            chon_mvp = discord.ui.Select(
                placeholder="MVP của trận custom (theo bảng cuối trận)…",
                options=options, row=1)
            chon_mvp.callback = self._chon_mvp
            self.add_item(chon_mvp)
        chot = discord.ui.Button(label="Chốt kết quả Dự đoán vui",
                                 style=discord.ButtonStyle.success, row=2)
        chot.callback = self._chot
        self.add_item(chot)
        huy = discord.ui.Button(label="Hủy dự đoán (trận remake)", row=2)
        huy.callback = self._huy
        self.add_item(huy)

    async def _ghi_nhan_chon(self, interaction):
        await interaction.response.defer(ephemeral=True)
        await interaction.delete_original_response()

    async def _chon_doi(self, interaction):
        self.winning_team_id = int(interaction.data["values"][0])
        await self._ghi_nhan_chon(interaction)

    async def _chon_mvp(self, interaction):
        self.mvp_index = int(interaction.data["values"][0])
        await self._ghi_nhan_chon(interaction)

    async def _chot(self, interaction):
        if self.winning_team_id is None or self.mvp_index is None:
            await interaction.response.send_message(
                "Chọn đủ đội thắng và MVP rồi bấm chốt nhé.",
                ephemeral=True)
            return
        pred, cau = settle_prediction(
            self.game_id, self.winning_team_id, self.mvp_index,
            interaction.user.id, interaction.user.display_name,
            manage=_manage(interaction))
        if pred is None:
            await interaction.response.send_message(cau, ephemeral=True)
            return
        await interaction.response.defer()
        try:
            if CHANNEL_ID and interaction.channel_id == CHANNEL_ID:
                # đang chốt ngay trong kênh thông báo, bản sửa tin nhắn
                # bên dưới đã là lần đăng kết quả duy nhất
                pred["result_announced"] = True
                save_profiles()
            else:
                await announce_prediction_result(pred)
        except Exception as loi:
            print(f"Đăng kết quả Dự đoán vui "
                  f"{pred.get('game_code')} không được: {loi}")
        await interaction.edit_original_response(
            content=None, embed=prediction_result_embed(pred), view=None)

    async def _huy(self, interaction):
        pred, cau = void_prediction(
            self.game_id, interaction.user.id,
            interaction.user.display_name, manage=_manage(interaction))
        if pred is None:
            await interaction.response.send_message(cau, ephemeral=True)
            return
        await interaction.response.edit_message(
            content=cau, embed=None, view=None)


class DuDoanMoView(_PredictionVoteMixin, discord.ui.View):
    """Chọn trận custom đang mở rồi bỏ/đổi phiếu ngay trong /du-doan-mo."""

    def __init__(self, game_id=None):
        super().__init__(timeout=600)
        ds = open_predictions()
        self.game_id = str(game_id or (ds[0]["game_id"] if ds else ""))
        if len(ds) > 1:
            options = []
            for pred in ds[:25]:
                xanh, do, _mvp = prediction_vote_counts(pred)
                options.append(discord.SelectOption(
                    label=(f"{pred.get('mode') or 'Custom ARAM'} · "
                           f"{pred.get('game_code') or ''}")[:100],
                    value=str(pred["game_id"]),
                    description=f"Xanh {xanh} phiếu · Đỏ {do} phiếu"[:100],
                    default=str(pred["game_id"]) == self.game_id))
            chon_tran = discord.ui.Select(
                placeholder="Chọn trận custom…", options=options, row=2)
            chon_tran.callback = self._chon_tran
            self.add_item(chon_tran)
        if self.game_id:
            self._add_vote_controls(self.game_id)

    async def _chon_tran(self, interaction):
        self.game_id = interaction.data["values"][0]
        await interaction.response.edit_message(
            embed=du_doan_mo_embed(), view=DuDoanMoView(self.game_id))


intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
_synced = False


async def lam_moi_the_discord():
    """Quét lại thẻ Discord của người đã track, chạy nền lúc khởi động.

    Member trong cache server cho tên/@username/avatar/ngày vào server;
    banner + màu nhấn hồ sơ Discord không nằm trong cache đó nên fetch
    thẳng từng người đã có hồ sơ một lượt. Ai lỗi thì bỏ qua người đó,
    vòng sau (restart/lệnh/member update) ghi bù. Cộng đồng nhỏ nên
    fetch tuần tự là đủ, không spam API.
    """
    try:
        for guild in bot.guilds:
            for member in guild.members:
                ghi_nhan_discord(member)
        for p in sorted_profiles():
            if not p.discord_id:
                continue
            try:
                user = await bot.fetch_user(p.discord_id)
            except Exception:
                continue
            ghi_nhan_discord(user, day_du=True)
        schedule_public_export("discord-profile")
    except Exception as loi:
        print(f"Quét thẻ Discord lúc khởi động bị lỗi: {loi}")


@bot.event
async def on_member_join(member):
    ghi_nhan_discord(member)


@bot.event
async def on_member_update(before, after):
    ghi_nhan_discord(after)


@bot.event
async def on_user_update(before, after):
    ghi_nhan_discord(after)


@bot.event
async def on_interaction(interaction):
    # ai gõ lệnh/bấm nút là bot thấy người đó, ghi lại thẻ Discord luôn
    ghi_nhan_discord(interaction.user)


@bot.event
async def on_ready():
    global _synced, _public_export_enabled
    _public_export_enabled = True
    schedule_public_export("startup")
    # quét avatar/banner/@username cho thẻ danh bạ, chạy nền khỏi chặn sync
    asyncio.get_running_loop().create_task(lam_moi_the_discord())
    if not _synced:
        # nút Dự đoán vui trên tin nhắn cũ còn bấm được sau restart,
        # kết quả đã chốt mà chưa đăng được thì đăng bù một lần
        for pred in open_predictions():
            bot.add_view(LiveSnapshotView(pred["game_id"], is_custom=True))
        await retry_pending_prediction_results()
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
    if RIOT_API_KEY and not riot_poll_loop.is_running():
        riot_poll_loop.start()
    if RIOT_API_KEY and not live_poll_loop.is_running():
        live_poll_loop.start()
    elif not RIOT_API_KEY:
        print("Chưa có RIOT_API_KEY, bot chạy bình thường nhưng tắt /link "
              "với quét trận tự động.")
    print(f"Bot online: {bot.user}")


def _profile_for(user):
    ghi_nhan_discord(user)  # xem hồ sơ ai là ghi lại thẻ Discord của người đó
    p = get_profile(user.display_name, user.id)
    return p or get_profile(user.name)


@tasks.loop(minutes=RIOT_POLL_MINUTES)
async def riot_poll_loop():
    try:
        await poll_riot_once()
    except Exception as loi:  # vòng quét lỗi thì vòng sau quét tiếp, đừng sập bot
        print(f"Vòng quét trận Riot bị lỗi: {loi}")


@tasks.loop(seconds=RIOT_LIVE_POLL_SECONDS)
async def live_poll_loop():
    try:
        await poll_live_once()
    except Exception as loi:  # vòng tra live lỗi thì vòng sau tra tiếp
        print(f"Vòng tra trận đang chơi bị lỗi: {loi}")


@bot.tree.command(name="link", description="Gắn Riot ID để bot tự track trận của bạn")
@app_commands.describe(riot_id="Riot ID dạng Tên#TAG, ví dụ TênCủaBạn#VN2")
async def link_slash(interaction: discord.Interaction, riot_id: str):
    # trả riêng cho người gõ lệnh, đỡ loãng kênh
    await interaction.response.defer(ephemeral=True, thinking=True)
    xong, cau_tra_loi = await link_riot(
        interaction.user.id, interaction.user.display_name, riot_id)
    ghi_nhan_discord(interaction.user)
    await interaction.followup.send(cau_tra_loi, ephemeral=True)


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
    """Lịch sử 5 trận/trang: chọn trận xem thẻ báo cáo, Trước/Làm mới/Tiếp.

    Làm mới đọc lại hồ sơ mới nhất (trận vừa track xong hiện ngay),
    giữ nguyên trang đang xem nếu trang đó còn tồn tại.
    """

    def __init__(self, p, page=0):
        super().__init__(timeout=600)
        self.p = p
        self.page = page
        self._refresh()

    def _doc_lai_ho_so(self):
        moi = get_profile(self.p.name, self.p.discord_id)
        if moi is not None:
            self.p = moi
        tong_trang = history_pages(self.p)
        self.page = max(0, min(self.page, tong_trang - 1)) if tong_trang else 0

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
        if options:
            select = discord.ui.Select(
                placeholder="Chọn một trận để xem thẻ báo cáo…",
                options=options)
            select.callback = self._chon_tran
            self.add_item(select)
        truoc = discord.ui.Button(label="◀ Trước", disabled=self.page <= 0)
        truoc.callback = self._trang_truoc
        self.add_item(truoc)
        lam_moi = discord.ui.Button(label="Làm mới")
        lam_moi.callback = self._lam_moi
        self.add_item(lam_moi)
        sau = discord.ui.Button(label="Tiếp ▶",
                                disabled=self.page >= tong_trang - 1)
        sau.callback = self._trang_sau
        self.add_item(sau)

    async def _chon_tran(self, interaction):
        self._doc_lai_ho_so()
        idx = int(interaction.data["values"][0])
        if not (0 <= idx < len(self.p.recent)):
            await interaction.response.send_message(
                "Trận này không còn trong lịch sử đã lưu, bấm Làm mới "
                "ở thẻ lịch sử để xem danh sách mới nhất nhé.")
            return
        record = self.p.recent[idx]
        await interaction.response.defer()
        png = await _detail_png(self.p, record)
        view = DetailView(self.p, record)
        if png:
            await interaction.followup.send(
                file=_card_file(png, "bao-cao-tran.png"), view=view)
        else:
            await interaction.followup.send(
                embed=_detail_fallback_embed(self.p, record), view=view)

    async def _ve_lai(self, interaction):
        self._doc_lai_ho_so()
        self._refresh()
        await interaction.response.edit_message(
            embed=history_embed(self.p, self.page), view=self)

    async def _trang_truoc(self, interaction):
        self.page = max(0, self.page - 1)
        await self._ve_lai(interaction)

    async def _lam_moi(self, interaction):
        await self._ve_lai(interaction)

    async def _trang_sau(self, interaction):
        self.page += 1
        await self._ve_lai(interaction)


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


@bot.tree.command(name="compare",
                  description="Thẻ đối đầu hai người theo 20/50/100 trận")
@app_commands.describe(
    member1="Người thứ nhất",
    member2="Người thứ hai (bỏ trống là so với chính mình)",
    window="Cửa sổ trận gần nhất của mỗi người")
@app_commands.choices(window=[
    app_commands.Choice(name="20 trận gần nhất", value=20),
    app_commands.Choice(name="50 trận gần nhất", value=50),
    app_commands.Choice(name="100 trận gần nhất", value=100),
])
async def compare_slash(interaction: discord.Interaction,
                        member1: discord.Member,
                        member2: discord.Member = None,
                        window: app_commands.Choice[int] = None):
    member2 = member2 or interaction.user
    p1, p2 = _profile_for(member1), _profile_for(member2)
    if not (p1 and p1.stats_visible and p2 and p2.stats_visible):
        await interaction.response.send_message(embed=compare_embed(
            p1, p2, member1.display_name, member2.display_name))
        return
    cua_so = window.value if window else 20
    await interaction.response.defer()
    png = await _compare_png(p1, p2, member1.display_name,
                             member2.display_name, cua_so)
    view = CompareView(p1, p2, member1.display_name,
                       member2.display_name, cua_so)
    if png:
        await interaction.followup.send(
            file=_card_file(png, "doi-dau.png"), view=view)
    else:
        await interaction.followup.send(
            embed=compare_window_embed(p1, p2, member1.display_name,
                                       member2.display_name, cua_so),
            view=view)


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


@bot.tree.command(
    name="detail",
    description="Thẻ báo cáo sau trận + phân tích trận đấu")
@app_commands.describe(
    member="Xem báo cáo của người này (bỏ trống là của mình)",
    match_id="Mã trận đã track, xem trong /history "
             "(bỏ trống là trận mới nhất của người đó)")
async def detail_slash(interaction: discord.Interaction,
                       member: discord.Member = None,
                       match_id: str = None):
    if member is None and match_id:
        # chỉ kèm mã trận thì tra theo mã, trận của ai cũng xem được
        # công khai, miễn người đó đã mở stats
        tim_thay = find_match(match_id)
        if not tim_thay:
            await interaction.response.send_message(
                embed=detail_by_id_embed(match_id))
            return
        p, record = tim_thay
        if not p.stats_visible:
            await interaction.response.send_message(
                embed=_locked_embed("🧾 Báo cáo sau trận", p))
            return
    else:
        user, p = _member_arg(interaction, member)
        if p is None or not p.stats_visible:
            await interaction.response.send_message(
                embed=_locked_embed("🧾 Báo cáo sau trận", p,
                                    user.display_name))
            return
        ma = str(match_id or "").strip()
        record = next((r for r in p.recent
                       if str(r.get("match_id") or "") == ma), None) \
            if ma else (p.recent[0] if p.recent else None)
        if record is None:
            await interaction.response.send_message(
                embed=detail_for_embed(p, user.display_name, ma))
            return
    await interaction.response.defer()
    png = await _detail_png(p, record)
    view = DetailView(p, record)
    if png:
        await interaction.followup.send(
            file=_card_file(png, "bao-cao-tran.png"), view=view)
    else:
        await interaction.followup.send(
            embed=_detail_fallback_embed(p, record), view=view)


@bot.tree.command(name="ingame", description="Snapshot trận đang chơi")
@app_commands.describe(member="Xem của người này (bỏ trống là của mình)")
async def ingame_slash(interaction: discord.Interaction,
                       member: discord.Member = None):
    user, p = _member_arg(interaction, member)
    await interaction.response.send_message(
        embed=ingame_embed(p, user.display_name))


@bot.tree.command(name="radar",
                  description="Thẻ phòng đang chơi, chọn trận chụp snapshot")
async def radar_slash(interaction: discord.Interaction):
    await interaction.response.defer()
    png, page, _ = await _radar_png(0)
    view = RadarView(page)
    if png:
        await interaction.followup.send(
            file=_card_file(png, "radar.png"), view=view)
    else:
        await interaction.followup.send(embed=radar_embed(), view=view)


@bot.tree.command(name="du-doan",
                  description="Bảng điểm Dự đoán vui trận custom: "
                              "tuần này và toàn thời gian")
async def du_doan_slash(interaction: discord.Interaction):
    await interaction.response.send_message(
        embed=du_doan_embed(viewer_id=interaction.user.id))


@bot.tree.command(name="du-doan-mo",
                  description="Trận custom đang mở Dự đoán vui, "
                              "số phiếu hai đội và chốt kết quả")
async def du_doan_mo_slash(interaction: discord.Interaction):
    await retry_pending_prediction_results()
    ds = open_predictions()
    if ds:
        await interaction.response.send_message(
            embed=du_doan_mo_embed(), view=DuDoanMoView())
    else:
        await interaction.response.send_message(embed=du_doan_mo_embed())
        return
    # trận đã kết thúc chờ chốt: người trong trận/quản trị nhận thêm
    # menu chốt đội thắng + MVP ngay dưới, hiện công khai cho cả đội thấy
    for pred in ds:
        if prediction_status(pred) != "awaiting_confirm":
            continue
        if not can_confirm_prediction(pred, interaction.user.id,
                                      manage=_manage(interaction)):
            continue
        await interaction.followup.send(
            f"Chốt kết quả Dự đoán vui **{pred.get('game_code') or ''}**: "
            "chọn đội thắng và MVP theo bảng cuối trận custom rồi bấm chốt.",
            view=ConfirmPredictionView(pred["game_id"]))


@bot.tree.command(name="leaderboard",
                  description="Thẻ xếp hạng top 5, chọn bảng và cửa sổ trận")
@app_commands.describe(
    board="Bảng xếp hạng muốn xem trước (đổi tiếp ở menu dưới thẻ)",
    window="Cửa sổ trận gần nhất của từng người")
@app_commands.choices(
    board=[app_commands.Choice(name=nhan, value=ma)
           for ma, nhan in the_anh.LEADERBOARDS],
    window=[
        app_commands.Choice(name="20 trận gần nhất", value=20),
        app_commands.Choice(name="50 trận gần nhất", value=50),
        app_commands.Choice(name="100 trận gần nhất", value=100),
    ])
async def leaderboard_slash(interaction: discord.Interaction,
                            board: app_commands.Choice[str] = None,
                            window: app_commands.Choice[int] = None):
    bang = board.value if board else "winrate"
    cua_so = window.value if window else 20
    await interaction.response.defer()
    png, page, _ = await _leaderboard_png(bang, cua_so, 0)
    view = LeaderboardView(bang, cua_so, page)
    if png:
        await interaction.followup.send(
            file=_card_file(png, "xep-hang.png"), view=view)
    else:
        await interaction.followup.send(
            embed=leaderboard_window_embed(bang, cua_so, page), view=view)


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


# lệnh track tay để test mốc 5/25, bình thường bot tự track qua Riot API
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
    schedule_public_export("milestone")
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
    elif ctx is not None:
        await ctx.send(embed=embed)
    else:
        # quét tự động chạm mốc 5 mà chưa set kênh thông báo thì đành ghi log,
        # admin set DISCORD_CHANNEL_ID là lần sau bot chào trong kênh
        print(f"{p.name} đủ {MOC_THANH_VIEN} game, chưa set DISCORD_CHANNEL_ID "
              "nên chưa chào trong kênh được.")


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Chưa có DISCORD_TOKEN. Set biến môi trường, hoặc tạo file .env "
                         "ở thư mục gốc/thư mục bot với dòng DISCORD_TOKEN=... rồi chạy lại.")
    bot.run(TOKEN)
