# Test xuất dữ liệu công khai cho trang web bằng dữ liệu giả.
# Không gọi GitHub thật: session giả ghi lại request để kiểm tra payload.
# Chạy: python -m unittest bot/test_public_export.py

import asyncio
import base64
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

os.environ["BOT_DATA_FILE"] = str(Path(tempfile.mkdtemp()) / "profiles.json")
os.environ.pop("GITHUB_TOKEN", None)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord_bot as bot  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


def ho_so(ten, games, discord_id, riot_id="", puuid="", wins=0):
    p = bot.Profile(name=ten, discord_id=discord_id, riot_id=riot_id,
                    puuid=puuid, games=games, wins=wins,
                    k=games * 5, d=games * 2, a=games * 7, cs=games * 40,
                    playtime_minutes=games * 25,
                    joined_at="01/01/2026" if games >= 5 else "")
    if games:
        p.champ_counts["Braum"] = games
        p.champ_wins["Braum"] = wins
        p.item_counts["Vô Cực Kiếm"] = 3
        p.augment_counts["Lõi #101"] = 2
        p.augment_wins["Lõi #101"] = 1
        p.recent = [{
            "won": True, "champ": "Braum", "k": 5, "d": 2, "a": 7,
            "cs": 42, "items": ["Vô Cực Kiếm"], "spells": ["Tốc biến"],
            "augments": ["Lõi #101"], "match_id": "VN2_chung",
            "minutes": 25, "queue_id": 450, "mode": "ARAM",
            "damage": 21000, "tank": 18000,
            "teammates": ["NguoiChuaDuMoc#VN2"],
            "played_at": "2026-01-01T20:00:00+07:00",
        }]
    bot.profiles[discord_id] = p
    return p


class RespGia:
    def __init__(self, status, payload=None):
        self.status = status
        self.payload = payload or {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def json(self):
        return self.payload


class SessionGia:
    """Đứng thay aiohttp session, trả response dựng sẵn theo thứ tự."""

    def __init__(self, gets=(), puts=()):
        self.gets = list(gets)
        self.puts = list(puts)
        self.calls = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def get(self, url, params=None, headers=None):
        self.calls.append(("GET", url, params, headers, None))
        return self.gets.pop(0)

    def put(self, url, json=None, headers=None):
        self.calls.append(("PUT", url, None, headers, json))
        return self.puts.pop(0)


def resp_file(data, sha="sha-cu"):
    content = base64.b64encode(
        json.dumps(data, ensure_ascii=False).encode()).decode()
    return RespGia(200, {"sha": sha, "content": content})


class TestDuLieuCongKhai(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot.public_state.update(status="disabled", last_export=None,
                                last_checked=None, last_error="",
                                last_commit_sha="", last_reason="")
        bot._public_export_enabled = False
        bot._public_export_dirty = False
        bot._public_export_task = None
        os.environ.pop("GITHUB_TOKEN", None)

    def tearDown(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot._public_export_enabled = False
        os.environ.pop("GITHUB_TOKEN", None)

    def test_chi_du_25_da_link_moi_co_stats_va_lich_su(self):
        ho_so("DangCay", 4, 987101)
        ho_so("ThanhVien", 10, 987102, "ThanhVien#VN2", "puuid-thanh-vien", 6)
        ho_so("Du25ChuaLink", 25, 987103, wins=15)
        ho_so("Du25RiotChuaPuuid", 25, 987104, "ChuaLinkThat#VN2", "", 15)
        ho_so("MoStats", 25, 987105, "MoStats#VN2", "puuid-mo-stats", 15)
        ho_so("MoStatsHai", 30, 987106, "MoStatsHai#VN2", "puuid-hai", 18)
        bot.live_games[987102] = {"name": "ThanhVien", "champ": "Lux",
                               "minutes": 9, "k": 1, "d": 2, "a": 3}
        bot.live_games[987105] = {"name": "MoStats", "champ": "Braum",
                               "minutes": 12, "k": 3, "d": 1, "a": 8}

        data = bot.build_public_data()
        self.assertEqual(data["totals"], {
            "profiles_tracked": 6, "members": 5, "waiting": 1,
            "linked": 3, "stats_visible": 2, "games_tracked": 119,
            "live_players": 2, "recent_matches": 1,
        })
        theo_ten = {m["name"]: m for m in data["members"]}
        self.assertNotIn("DangCay", theo_ten)
        self.assertIsNone(theo_ten["ThanhVien"]["stats"])
        # thẻ danh bạ hiện Riot ID đã link + tướng tủ, nhưng dưới 25
        # tuyệt đối không winrate/KDA
        self.assertEqual(theo_ten["ThanhVien"]["riot_id"], "ThanhVien#VN2")
        self.assertEqual(theo_ten["ThanhVien"]["main_champ"], "Braum")
        self.assertEqual(theo_ten["ThanhVien"]["status"], "thanh_vien")
        self.assertTrue(theo_ten["ThanhVien"]["is_live"])
        self.assertEqual(theo_ten["ThanhVien"]["live_champ"], "Lux")
        for truong in ("winrate", "kda", "wins", "losses"):
            self.assertNotIn(truong, theo_ten["ThanhVien"])
        self.assertEqual(theo_ten["Du25ChuaLink"]["riot_id"], "")
        self.assertEqual(theo_ten["Du25ChuaLink"]["status"], "thanh_vien")
        self.assertEqual(theo_ten["MoStats"]["status"], "full_stats")
        self.assertIsNone(theo_ten["Du25ChuaLink"]["stats"])
        self.assertIsNone(theo_ten["Du25RiotChuaPuuid"]["stats"])
        self.assertEqual(theo_ten["MoStats"]["stats"]["winrate"], 60.0)
        self.assertEqual(theo_ten["MoStats"]["stats"]["main_champ"], "Braum")

        tien_do = {p["name"]: p for p in data["progress"]}
        self.assertEqual(tien_do["DangCay"]["remaining_games"], 1)
        self.assertEqual(tien_do["ThanhVien"]["remaining_games"], 15)
        self.assertFalse(tien_do["Du25ChuaLink"]["stats_visible"])

        # hai người mở stats cùng một mã trận thì gộp một mục, hai dòng
        self.assertEqual(len(data["recent_matches"]), 1)
        nguoi_trong_tran = data["recent_matches"][0]["players"]
        self.assertEqual({p["name"] for p in nguoi_trong_tran},
                         {"MoStats", "MoStatsHai"})
        # chưa đủ 25 mà đã link vẫn hiện đang chơi, nhưng không kèm KDA/stats
        self.assertEqual({p["name"] for p in data["live_games"]},
                         {"ThanhVien", "MoStats"})
        for muc in data["live_games"]:
            for truong in ("k", "d", "a", "stats", "puuid", "discord_id"):
                self.assertNotIn(truong, muc)

        chuoi = json.dumps(data, ensure_ascii=False)
        for bi_mat in ("puuid-thanh-vien", "puuid-mo-stats", "puuid-hai",
                       "discord_id", "seen_match_ids", "NguoiChuaDuMoc",
                       "987101", "987105"):
            self.assertNotIn(bi_mat, chuoi)

    def test_khong_token_thi_bo_qua_em_va_health_bao(self):
        ket_qua = asyncio.run(bot.export_public_data())
        self.assertEqual(ket_qua, {"status": "skipped_no_token"})
        self.assertFalse(bot.schedule_public_export("match"))
        embed = bot.health_embed(0.05)
        noi_dung = "\n".join(str(f.value) for f in embed.fields)
        self.assertIn("Trang công khai", [f.name for f in embed.fields])
        self.assertIn("Chưa bật", noi_dung)
        self.assertIn("GITHUB_TOKEN", noi_dung)

    def test_day_file_moi_qua_github_api(self):
        ho_so("MoStats", 25, 987105, "MoStats#VN2", "puuid-bi-mat", 15)
        session = SessionGia(
            gets=[RespGia(404)],
            puts=[RespGia(201, {"commit": {"sha": "abc123456789"}})])
        client = bot.GitHubPublicClient(
            "token-gia", session_factory=lambda: session)
        ket_qua = asyncio.run(bot.export_public_data(client))
        self.assertEqual(ket_qua["status"], "exported")
        self.assertEqual(ket_qua["commit_sha"], "abc123456789")

        get_call, put_call = session.calls
        self.assertIn("/repos/emtisnguyen/the-p-aram-mayhem/contents/"
                      "data/public.json", get_call[1])
        self.assertEqual(get_call[2], {"ref": "main"})
        self.assertEqual(get_call[3]["Authorization"], "Bearer token-gia")
        body = put_call[4]
        self.assertEqual(body["branch"], "main")
        self.assertNotIn("sha", body)
        data = json.loads(base64.b64decode(body["content"]).decode())
        self.assertEqual(data["totals"]["members"], 1)
        self.assertNotIn("puuid-bi-mat", json.dumps(data))
        self.assertNotIn("token-gia", json.dumps(data))

        os.environ["GITHUB_TOKEN"] = "token-gia"
        noi_dung = bot.public_export_health_text()
        self.assertIn("Đã bật", noi_dung)
        self.assertIn("abc1234", noi_dung)
        self.assertNotIn("token-gia", noi_dung)

    def test_du_lieu_khong_doi_thi_khong_commit_thua(self):
        ho_so("ThanhVien", 5, 987102)
        data = bot.build_public_data()
        cu = dict(data, updated_at="2025-01-01T00:00:00+07:00")
        session = SessionGia(gets=[resp_file(cu)], puts=[])
        client = bot.GitHubPublicClient(
            "token-gia", session_factory=lambda: session)
        ket_qua = asyncio.run(bot.export_public_data(client, data))
        self.assertEqual(ket_qua, {"status": "unchanged"})
        self.assertEqual([c[0] for c in session.calls], ["GET"])

    def test_xung_dot_sha_thi_doc_lai_va_thu_lai(self):
        ho_so("ThanhVien", 5, 987102)
        session = SessionGia(
            gets=[RespGia(404), resp_file({"version": 1}, "sha-moi")],
            puts=[RespGia(422), RespGia(200, {"commit": {"sha": "def456"}})])
        client = bot.GitHubPublicClient(
            "token-gia", session_factory=lambda: session)
        ket_qua = asyncio.run(bot.export_public_data(client))
        self.assertEqual(ket_qua["status"], "exported")
        self.assertEqual(session.calls[-1][4]["sha"], "sha-moi")

    def test_github_loi_thi_khong_sap_va_health_bao(self):
        session = SessionGia(gets=[RespGia(403)])
        client = bot.GitHubPublicClient(
            "token-gia", session_factory=lambda: session)
        ket_qua = asyncio.run(bot.export_public_data(client))
        self.assertEqual(ket_qua["status"], "failed")
        self.assertIn("403", ket_qua["error"])
        self.assertNotIn("token-gia", ket_qua["error"])

    def test_ghi_tran_sat_nhau_gop_mot_lan_day(self):
        os.environ["GITHUB_TOKEN"] = "token-gia"
        bot._public_export_enabled = True
        cu_debounce = bot.PUBLIC_EXPORT_DEBOUNCE_SECONDS
        cu_export = bot.export_public_data
        so_lan = []

        async def export_gia(client=None, data=None):
            so_lan.append(bot.build_public_data()["totals"]["games_tracked"])
            return {"status": "exported"}

        bot.PUBLIC_EXPORT_DEBOUNCE_SECONDS = 0
        bot.export_public_data = export_gia
        try:
            async def chay():
                bot.add_game("Ban", True, discord_id=201)
                bot.add_game("Ban", False, discord_id=201)
                await bot._public_export_task
            asyncio.run(chay())
        finally:
            bot.PUBLIC_EXPORT_DEBOUNCE_SECONDS = cu_debounce
            bot.export_public_data = cu_export
        self.assertEqual(so_lan, [2])

    def test_link_xong_co_hen_day_du_lieu(self):
        ly_do = []
        cu_schedule = bot.schedule_public_export
        bot.schedule_public_export = ly_do.append

        class ClientGia:
            async def account_by_riot_id(self, ten, tag):
                return {"puuid": "puuid-minh", "gameName": ten,
                        "tagLine": tag}

            async def match_ids(self, puuid, queue, count=10):
                return []

        try:
            xong, _ = asyncio.run(
                bot.link_riot(301, "Minh", "Minh#VN2", ClientGia()))
        finally:
            bot.schedule_public_export = cu_schedule
        self.assertTrue(xong)
        self.assertEqual(ly_do, ["link"])


class AssetGia:
    def __init__(self, url):
        self.url = url

    def with_size(self, size):
        return AssetGia(f"{self.url}?size={size}")


class MauGia:
    def __init__(self, value):
        self.value = value


class UserGia:
    def __init__(self, discord_id, name, display_name, avatar=None,
                 banner=None, accent=None, joined_at=None):
        self.id = discord_id
        self.name = name
        self.display_name = display_name
        self.bot = False
        self.display_avatar = AssetGia(avatar) if avatar else None
        self.banner = AssetGia(banner) if banner else None
        self.accent_color = MauGia(accent) if accent is not None else None
        self.joined_at = joined_at


class TestTheDanhBaDiscord(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        os.environ.pop("GITHUB_TOKEN", None)

    def tearDown(self):
        bot.profiles.clear()
        bot.live_games.clear()

    def test_ghi_nhan_avatar_banner_mau_va_xuat_the(self):
        from datetime import datetime, timezone
        p = ho_so("Minh", 7, 555001, "Minh#VN2", "puuid-minh", 4)
        user = UserGia(
            555001, "minh.aram", "Minh Cầu Băng",
            avatar="https://cdn.discordapp.com/avatars/555001/abc.png",
            banner="https://cdn.discordapp.com/banners/555001/def.png",
            accent=0x19E3C2,
            joined_at=datetime(2026, 12, 30, tzinfo=timezone.utc))
        self.assertIs(bot.ghi_nhan_discord(user, day_du=True), p)
        # ghi lại y hệt thì không đổi gì nữa
        self.assertIsNone(bot.ghi_nhan_discord(user, day_du=True))
        # member trong cache không kèm banner thì không xóa banner cũ
        cache = UserGia(555001, "minh.aram", "Minh Cầu Băng",
                        avatar="https://cdn.discordapp.com/avatars/"
                               "555001/abc.png")
        self.assertIsNone(bot.ghi_nhan_discord(cache))
        self.assertIn("banners/555001", p.banner_url)

        data = bot.build_public_data()
        self.assertEqual(data["version"], 2)
        the = data["members"][0]
        self.assertEqual(the["display_name"], "Minh Cầu Băng")
        self.assertEqual(the["username"], "minh.aram")
        self.assertIn("avatars/555001", the["avatar_url"])
        self.assertIn("banners/555001", the["banner_url"])
        self.assertEqual(the["accent_color"], "#19e3c2")
        self.assertEqual(the["joined_date"], "2026-01-01")
        self.assertTrue(the["discord_joined_at"].startswith("2026-12-30"))
        self.assertIsNone(the["stats"])  # 7 game: chỉ tiến độ
        chuoi = json.dumps(data, ensure_ascii=False)
        for bi_mat in ("puuid-minh", "discord_id", "seen_match_ids"):
            self.assertNotIn(bi_mat, chuoi)

    def test_nguoi_chua_co_ho_so_thi_khong_tu_tao(self):
        la = UserGia(555099, "nguoi.la", "Người Lạ",
                     avatar="https://cdn.discordapp.com/avatars/1/x.png")
        self.assertIsNone(bot.ghi_nhan_discord(la, day_du=True))
        self.assertEqual(bot.profiles, {})

    def test_ho_so_cu_thieu_truong_discord_van_doc_va_xuat(self):
        cu = {"name": "Cu", "discord_id": 555002, "games": 3,
              "riot_id": "Cu#VN2", "puuid": "puuid-cu"}
        p = bot._profile_from_dict(cu)
        bot.profiles[555002] = p
        data = bot.build_public_data()
        the = data["progress"][0]
        self.assertEqual(the["status"], "dang_cay")
        self.assertEqual(the["avatar_url"], "")
        self.assertEqual(the["banner_url"], "")
        self.assertEqual(the["username"], "")
        self.assertEqual(the["riot_id"], "Cu#VN2")
        # lưu/đọc lại giữ nguyên trường thẻ mới
        p.discord_username = "cu.aram"
        doc_lai = bot._profile_from_dict(bot._profile_to_dict(p))
        self.assertEqual(doc_lai.discord_username, "cu.aram")

    def test_url_anh_la_va_mau_sai_thi_khong_xuat(self):
        p = ho_so("La", 6, 555003, "La#VN2", "puuid-la", 3)
        p.avatar_url = "https://example.com/anh-gia.png"
        p.banner_url = "javascript:alert(1)"
        p.accent_color = "do-choi"
        the = bot.build_public_data()["members"][0]
        self.assertEqual(the["avatar_url"], "")
        self.assertEqual(the["banner_url"], "")
        self.assertEqual(the["accent_color"], "")


class TestTrangCongKhai(unittest.TestCase):
    def test_trang_doc_public_json_va_giu_menu(self):
        html = (REPO / "index.html").read_text(encoding="utf-8")
        self.assertIn("fetch('data/public.json'", html)
        for ma in ("statMembers", "statLive", "statGames", "liveBox",
                   "phongDoBody", "danhBaBox", "tinBox", "publicUpdated",
                   "danhBaTong", "danhBaTim", "danhBaLoc", "danhBaSap",
                   "danhBaLuoi", "danhBaDanhSach", "danhBaDem",
                   "danhBaTrang", "danhBaModal", "danhBaPanel"):
            self.assertIn(f'id="{ma}"', html)
        # danh bạ lưới thẻ: lọc/sắp xếp/phân trang 12 người, nhãn mốc 5/25
        for chu in ("Tất cả", "Đã link", "Thành viên", "Full stats",
                    "Mới gia nhập", "Tiến độ", "Xem hồ sơ",
                    "Đang cày vào đội", "Đang trên cầu",
                    "const DB_MOI_TRANG = 12"):
            self.assertIn(chu, html)
        self.assertIn('data-go="home" class="on">Trang chủ<', html)
        self.assertIn('data-go="custom">Custom<', html)
        self.assertIsNone(re.search(r"(?<![A-Za-z])AI(?![A-Za-z])", html))

    def test_file_public_mau_trong_trung_thuc(self):
        data = json.loads(
            (REPO / "data" / "public.json").read_text(encoding="utf-8"))
        self.assertIsNone(data["updated_at"])
        self.assertEqual(data["totals"]["members"], 0)
        self.assertEqual(data["members"], [])
        self.assertEqual(data["recent_matches"], [])


if __name__ == "__main__":
    unittest.main()
