# Test thẻ ảnh, cửa sổ trận, phân tích trận, radar/snapshot live và
# thông báo trận mới. Dữ liệu giả hết, không cần Discord/Riot thật.
# Chạy: python -m unittest bot/test_the_anh.py (từ gốc repo)

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ["BOT_DATA_FILE"] = str(Path(tempfile.mkdtemp()) / "profiles.json")
os.environ.pop("RIOT_API_KEY", None)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord_bot as bot  # noqa: E402
import the_anh  # noqa: E402


def nguoi_match(puuid, ten, team, champ="Braum", win=True, **them):
    base = {"puuid": puuid, "riotIdGameName": ten, "riotIdTagline": "VN2",
            "teamId": team, "championName": champ, "championId": 201,
            "win": win, "kills": 5, "deaths": 3, "assists": 12,
            "totalMinionsKilled": 40, "neutralMinionsKilled": 2,
            "champLevel": 18, "goldEarned": 13500,
            "item0": 3031, "item1": 3006, "summoner1Id": 4,
            "summoner2Id": 32, "playerAugment1": 1002,
            "playerAugment2": 1015,
            "totalDamageDealtToChampions": 21000,
            "totalDamageTaken": 18000,
            "challenges": {"poroExplosions": 1, "snowballsHit": 7}}
    base.update(them)
    return base


def tran_10_nguoi(match_id="VN2_999"):
    champs_xanh = ["Braum", "Lux", "Ashe", "Jinx", "Thresh"]
    champs_do = ["Yasuo", "LeeSin", "Ahri", "Vayne", "Leona"]
    ds = []
    for i, champ in enumerate(champs_xanh):
        ds.append(nguoi_match(f"puuid-x{i}", f"Xanh{i}", 100, champ,
                              kills=5 + i, totalDamageDealtToChampions=15000 + i * 3000))
    for i, champ in enumerate(champs_do):
        ds.append(nguoi_match(f"puuid-d{i}", f"Do{i}", 200, champ, win=False,
                              kills=3 + i, deaths=8,
                              totalDamageDealtToChampions=12000 + i * 2000))
    ds[0]["riotIdGameName"] = "Minh"
    return {"metadata": {"matchId": match_id},
            "info": {"queueId": 450, "gameMode": "ARAM",
                     "gameStartTimestamp": 1767225600000,
                     "gameDuration": 1500, "participants": ds}}


def ho_so(ten, discord_id, games=30, recent=None):
    p = bot.Profile(name=ten, discord_id=discord_id,
                    riot_id=f"{ten}#VN2", puuid=f"puuid-{discord_id}",
                    games=games, wins=17, k=150, d=90, a=270, cs=1200)
    p.champ_counts["Braum"] = 20
    p.recent = recent if recent is not None else [
        {"won": i % 2 == 0, "champ": "Braum", "k": 5, "d": 3, "a": 9,
         "cs": 40, "damage": 20000, "tank": 15000, "gold": 12000,
         "poro": 1, "snowball": 4, "match_id": f"VN2_{i}",
         "items": [], "spells": [], "augments": [], "teammates": [],
         "played_at": "2026-01-01T00:00:00+07:00"}
        for i in range(30)]
    bot.profiles[discord_id] = p
    return p


class TestDuLieuTrackMoRong(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot.announced_live_games.clear()

    def test_parse_match_snapshot_10_nguoi_khong_puuid(self):
        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        self.assertEqual(len(tran["participants"]), 10)
        self.assertEqual(tran["gold"], 13500)
        self.assertEqual(tran["level"], 18)
        self.assertEqual(tran["team_id"], 100)
        self.assertEqual(tran["poro"], 1)       # challenges.poroExplosions
        self.assertEqual(tran["snowball"], 7)   # challenges.snowballsHit
        self.assertEqual(tran["item_ids"], [3031, 3006])
        self.assertEqual(tran["augment_ids"], [1002, 1015])
        self.assertNotIn("puuid", json.dumps(tran["participants"]))

    def test_thieu_challenges_thi_chua_co_du_lieu_khong_phai_0(self):
        match = tran_10_nguoi()
        for x in match["info"]["participants"]:
            x.pop("challenges")
        tran = bot.parse_match(match, "puuid-x0")
        self.assertIsNone(tran["poro"])
        self.assertIsNone(tran["snowball"])

    def test_add_game_luu_snapshot_va_ho_so_cu_van_doc_duoc(self):
        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        p, _ = bot.add_game("Minh", discord_id=111, riot_id="Minh#VN2",
                            **tran)
        self.assertEqual(len(p.recent[0]["participants"]), 10)
        # file hồ sơ kiểu cũ: không announced_live_games, trận không
        # snapshot/vàng/poro — vẫn đọc được, phần thiếu là chưa có
        cu = {"version": 1, "profiles": [{
            "name": "Cu", "discord_id": 222, "riot_id": "Cu#VN2",
            "puuid": "puuid-cu", "games": 30, "wins": 15,
            "recent": [{"won": True, "champ": "Lux", "k": 1, "d": 1,
                        "a": 1, "cs": 10, "items": [], "spells": [],
                        "augments": [], "match_id": "VN2_cu",
                        "damage": 1000, "tank": 900}]}]}
        duong = Path(tempfile.mkdtemp()) / "profiles.json"
        duong.write_text(json.dumps(cu), encoding="utf-8")
        bot.profiles.clear()
        self.assertEqual(bot.load_profiles(duong), 1)
        agg = the_anh.aggregate_window(
            bot.get_profile("Cu", 222).recent, 20)
        self.assertIsNone(agg["gold"])
        self.assertIsNone(agg["poro"])
        self.assertEqual(bot.announced_live_games, [])

    def test_public_json_khong_lo_puuid_snapshot_nguoi_la(self):
        p = ho_so("Minh", 111)
        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        p.recent = [dict(tran, played_at="2026-01-01T00:00:00+07:00",
                         minutes=25, queue_id=450, mode="ARAM")]
        data = bot.build_public_data()
        chuoi = json.dumps(data, ensure_ascii=False)
        self.assertNotIn("puuid", chuoi)
        self.assertNotIn("participants", chuoi)
        self.assertNotIn("Xanh1", chuoi)  # Riot ID người lạ không ra web
        player = data["recent_matches"][0]["players"][0]
        self.assertEqual(player["gold"], 13500)
        self.assertEqual(player["augment_ids"], [1002, 1015])


class TestCuaSoVaXepHang(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()

    def test_aggregate_cua_so_va_so_tran_thuc_te(self):
        p = ho_so("Minh", 111)
        agg = the_anh.aggregate_window(p.recent, 20)
        self.assertEqual(agg["games"], 20)
        self.assertEqual(agg["wins"], 10)
        self.assertEqual(agg["damage"], 400000)
        agg100 = the_anh.aggregate_window(p.recent, 100)
        self.assertEqual(agg100["games"], 30)  # ít hơn cửa sổ thì ghi thật

    def test_leaderboard_du_13_bang_va_nguoi_thieu_du_lieu(self):
        self.assertEqual(len(the_anh.LEADERBOARDS), 13)
        minh = ho_so("Minh", 111)
        ban = ho_so("Ban", 222)
        ban.recent = [dict(r, damage=30000, deaths=9) for r in ban.recent]
        for r in ban.recent:
            r["d"] = 9
        people = [{"name": p.name, "recent": p.recent, "champ": "Braum"}
                  for p in (minh, ban)]
        rows, thieu = the_anh.leaderboard_rows(people, "deaths", 20)
        self.assertEqual(rows[0]["name"], "Ban")  # vua lên bảng
        rows, _ = the_anh.leaderboard_rows(people, "best_damage", 20)
        self.assertEqual(rows[0]["value"], 30000)
        # người không có dữ liệu poro không bị xếp bằng số 0 bịa
        ban.recent = [dict(r, poro=None) for r in ban.recent]
        people[1]["recent"] = ban.recent
        rows, thieu = the_anh.leaderboard_rows(people, "poro", 20)
        self.assertEqual([r["name"] for r in rows], ["Minh"])
        self.assertEqual(thieu, 1)


class TestPhanTichTran(unittest.TestCase):
    def test_mvp_ace_va_phan_tram_doi(self):
        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        record = dict(tran, minutes=25)
        analysis = the_anh.analyze_match(record)
        self.assertEqual(analysis["winning_team"], 100)
        self.assertEqual(analysis["mvp"]["team_id"], 100)
        self.assertEqual(analysis["ace"]["team_id"], 200)
        tong = analysis["totals"][100]["damage"]
        self.assertEqual(tong, sum(15000 + i * 3000 for i in range(5)))
        self.assertAlmostEqual(
            the_anh.pct_team(15000, tong), 15000 / tong * 100)

    def test_tran_cu_thieu_snapshot_bao_chua_co(self):
        self.assertIsNone(the_anh.analyze_match({"won": True}))
        p = ho_so("Minh", 111)
        embed = bot._detail_fallback_embed(p, p.recent[0], "mvp")
        self.assertIn("chưa có dữ liệu", embed.description)


@unittest.skipUnless(the_anh.HAS_PIL, "máy test chưa cài Pillow")
class TestVeThe(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()

    def assert_png(self, png):
        self.assertIsNotNone(png)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_ve_du_cac_the(self):
        minh, ban = ho_so("Minh", 111), ho_so("Ban", 222)
        agg = the_anh.aggregate_window(minh.recent, 20)
        self.assert_png(the_anh.render_compare(
            {"name": "Minh", "riot_id": "Minh#VN2", "champ": "Braum",
             "agg": agg},
            {"name": "Ban", "riot_id": "Ban#VN2", "champ": "Lux",
             "agg": agg}, 20))
        rows, missing = the_anh.leaderboard_rows(
            bot._leaderboard_people(), "winrate", 20)
        self.assert_png(the_anh.render_leaderboard(
            rows, "winrate", 20, 0, 1, missing))
        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        record = dict(tran, minutes=25, mode_label="ARAM")
        for section in ("overview", "mvp", "damage", "tank", "gold",
                        "teams", "augments", "player:3"):
            self.assert_png(the_anh.render_detail(
                record, section, augment_names={1002: "Nhà Phát Minh"},
                owner_name="Minh"))
        # trận cũ thiếu snapshot vẫn vẽ được thẻ tổng quan + báo thiếu
        cu = dict(minh.recent[0], participants=[])
        self.assert_png(the_anh.render_detail(cu, "overview",
                                              owner_name="Minh"))
        self.assert_png(the_anh.render_detail(cu, "mvp",
                                              owner_name="Minh"))
        room = {"game_code": "VN2_999", "mode": "ARAM", "map": "",
                "clock": "12:34",
                "linked": [{"name": "Minh", "champ": "Braum"}],
                "participants": [
                    {"riot_id": f"Nguoi{i}#VN2", "champ": "Braum",
                     "team_id": 100 if i < 5 else 200,
                     "spells": ["Tốc biến", "Đánh dấu"], "level": None,
                     "linked_name": "Minh" if i == 0 else ""}
                    for i in range(10)]}
        self.assert_png(the_anh.render_radar([room], 0, 1, total_rooms=1))
        self.assert_png(the_anh.render_radar([], 0, 1, total_rooms=0))
        self.assert_png(the_anh.render_live_snapshot(room))


class InteractionGia:
    """Interaction giả ghi lại defer/edit/followup để test view."""

    def __init__(self, values=None):
        self.data = {"values": values or []}
        self.edits = []
        self.sent = []
        self.response = self
        self.followup = self

    async def defer(self, **kwargs):
        pass

    async def edit_original_response(self, **kwargs):
        self.edits.append(kwargs)

    async def edit_message(self, **kwargs):
        self.edits.append(kwargs)

    async def send_message(self, *args, **kwargs):
        self.sent.append((args, kwargs))

    async def send(self, *args, **kwargs):
        self.sent.append((args, kwargs))


class TestView(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        # không tải ảnh thật trong test view
        self._fetch_goc = bot._fetch_image

        async def khong_anh(url):
            return None
        bot._fetch_image = khong_anh
        self._augment_cu = bot._augment_names_loaded
        bot._augment_names_loaded = True  # khỏi gọi mạng trong test

    def tearDown(self):
        bot._fetch_image = self._fetch_goc
        bot._augment_names_loaded = self._augment_cu

    def nhan_nut(self, view):
        return [x.label for x in view.children
                if isinstance(x, bot.discord.ui.Button)]

    def test_history_truoc_lam_moi_tiep_va_doc_du_lieu_moi(self):
        p = ho_so("Minh", 111)
        view = bot.HistoryView(p, page=1)
        self.assertEqual(self.nhan_nut(view), ["◀ Trước", "Làm mới", "Tiếp ▶"])
        select = view.children[0]
        self.assertEqual(len(select.options), 5)  # 5 trận/trang
        # trận mới track xong, Làm mới phải thấy ngay
        p.recent.insert(0, dict(p.recent[0], match_id="VN2_moi_nhat",
                                champ="Lux"))
        view.page = 0
        asyncio.run(view._lam_moi(InteractionGia()))
        self.assertEqual(view.p.recent[0]["match_id"], "VN2_moi_nhat")
        self.assertIn("Lux", view.children[0].options[0].label)

    def test_compare_leaderboard_detail_radar_view(self):
        minh, ban = ho_so("Minh", 111), ho_so("Ban", 222)
        view = bot.CompareView(minh, ban, "Minh", "Ban", 20)
        self.assertEqual([o.value for o in view.children[0].options],
                         ["20", "50", "100"])
        interaction = InteractionGia(["50"])
        asyncio.run(view._chon_cua_so(interaction))
        self.assertEqual(view.window, 50)
        self.assertTrue(interaction.edits)

        view = bot.LeaderboardView("winrate", 20, 0)
        self.assertEqual(len(view.children[0].options), 13)
        self.assertEqual(self.nhan_nut(view), ["◀ Trước", "Làm mới", "Tiếp ▶"])
        asyncio.run(view._chon_bang(InteractionGia(["poro"])))
        self.assertEqual(view.board, "poro")

        tran = bot.parse_match(tran_10_nguoi(), "puuid-x0")
        record = dict(tran, minutes=25)
        view = bot.DetailView(minh, record)
        nhan = [o.label for o in view.children[0].options]
        for muc in ("Tổng quan", "MVP & ACE", "Sát thương gây ra",
                    "Sát thương gánh chịu", "Vàng kiếm được",
                    "So sánh hai đội", "Lõi nâng cấp"):
            self.assertIn(muc, nhan)
        self.assertEqual(
            len([n for n in nhan if n.startswith("Thẻ người chơi:")]), 10)
        asyncio.run(view._chon_muc(InteractionGia(["mvp"])))
        self.assertEqual(view.section, "mvp")

        bot.live_games[111] = {
            "name": "Minh", "riot_id": "Minh#VN2", "champ": "Braum",
            "mode": "ARAM", "queue_id": 450, "map": "", "game_id": "999",
            "game_code": "VN2_999", "team_id": 100,
            "started_at": bot.datetime.now(bot.TZ_VN).isoformat(),
            "started_verified": True, "minutes": 3,
            "teammates": [], "roommates": [],
            "participants": [{"riot_id": "Minh#VN2", "champ": "Braum",
                              "team_id": 100, "spells": ["Tốc biến"],
                              "level": None, "linked_name": "Minh"}]}
        view = bot.RadarView(0)
        self.assertEqual(self.nhan_nut(view), ["◀ Trước", "Làm mới", "Tiếp ▶"])
        interaction = InteractionGia(["999"])
        asyncio.run(view._chon_tran(interaction))
        self.assertTrue(interaction.sent)  # snapshot gửi công khai


def payload_live(game_id=999, bat_dau_ms=1767225600000):
    ds = []
    for i in range(10):
        ds.append({"puuid": f"puuid-live{i}", "riotId": f"Nguoi{i}#VN2",
                   "championId": 201, "teamId": 100 if i < 5 else 200,
                   "spell1Id": 4, "spell2Id": 32})
    ds[0].update(puuid="puuid-111", riotId="Minh#VN2")
    return {"gameId": game_id, "gameQueueConfigId": 450,
            "gameMode": "ARAM", "mapId": 12,
            "gameStartTime": bat_dau_ms, "gameLength": 600,
            "participants": ds}


class ClientLiveGia:
    def __init__(self, payload):
        self.payload = payload

    async def active_game(self, puuid):
        return self.payload


class TestRadarVaThongBaoLive(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot.announced_live_games.clear()
        self.channel_cu = bot.CHANNEL_ID
        ho_so("Minh", 111)

    def tearDown(self):
        bot.CHANNEL_ID = self.channel_cu

    def test_snapshot_live_cap_tai_khoan_chi_khi_spectator_tra(self):
        p = bot.get_profile("Minh", 111)
        snap = bot.parse_live_game(payload_live(), p)
        self.assertEqual(len(snap["participants"]), 10)
        self.assertEqual(snap["game_code"], "VN2_999")
        self.assertTrue(all(x["level"] is None
                            for x in snap["participants"]))
        self.assertNotIn("puuid", json.dumps(snap["participants"]))
        payload = payload_live()
        payload["participants"][0]["summonerLevel"] = 312
        snap = bot.parse_live_game(payload, p)
        self.assertEqual(snap["participants"][0]["level"], 312)
        # chưa chốt giờ bắt đầu -> Đang xác minh
        snap = bot.parse_live_game(payload_live(bat_dau_ms=0), p)
        self.assertEqual(bot._live_clock_text(snap), "Đang xác minh")

    def test_bao_tran_moi_mot_lan_ke_ca_restart(self):
        bot.CHANNEL_ID = 123456
        bao = []

        async def notify_gia(room, now):
            bao.append(room["game_code"])
            return True

        client = ClientLiveGia(payload_live())
        asyncio.run(bot.poll_live_once(client, notify_live_fn=notify_gia))
        asyncio.run(bot.poll_live_once(client, notify_live_fn=notify_gia))
        self.assertEqual(bao, ["VN2_999"])  # quét lại không báo trùng
        # restart: đọc lại hồ sơ từ file, mã trận đã báo còn nguyên
        bot.live_games.clear()
        bot.announced_live_games.clear()
        bot.load_profiles()
        self.assertIn("999", bot.announced_live_games)
        asyncio.run(bot.poll_live_once(client, notify_live_fn=notify_gia))
        self.assertEqual(bao, ["VN2_999"])

    def test_chua_cau_hinh_kenh_chi_radar_va_health_bao_ro(self):
        bot.CHANNEL_ID = None
        bao = []

        async def notify_gia(room, now):
            bao.append(room)
            return True

        asyncio.run(bot.poll_live_once(
            ClientLiveGia(payload_live()), notify_live_fn=notify_gia))
        self.assertEqual(bao, [])
        self.assertEqual(len(bot._live_rooms()), 1)  # /radar vẫn hiện
        noi_dung = " ".join(f.value for f in bot.health_embed(0.05).fields)
        self.assertIn("Chưa cấu hình DISCORD_CHANNEL_ID", noi_dung)


if __name__ == "__main__":
    unittest.main()
