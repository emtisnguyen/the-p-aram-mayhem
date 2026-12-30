# Test phần nối Riot API bằng dữ liệu giả, không cần khóa thật hay mạng.
# Chạy: python -m unittest bot/test_riot_track.py  (từ thư mục gốc repo)
# hoặc: cd bot && python -m unittest test_riot_track

import asyncio
import inspect
import os
import sys
import tempfile
import unittest
from pathlib import Path

# để import không đọc/ghi hồ sơ thật của bot
os.environ["BOT_DATA_FILE"] = str(Path(tempfile.mkdtemp()) / "profiles.json")
os.environ.pop("RIOT_API_KEY", None)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord_bot as bot  # noqa: E402


def tran_gia(match_id="VN2_1", queue=450, mode="ARAM", win=True,
             puuid="puuid-minh"):
    """Một trận match-v5 rút gọn, đủ trường bot cần bóc."""
    def nguoi(puuid_x, ten, team, champ="Braum", **them):
        base = {"puuid": puuid_x, "riotIdGameName": ten,
                "riotIdTagline": "VN2", "teamId": team,
                "championName": champ, "win": win, "kills": 5,
                "deaths": 3, "assists": 12, "totalMinionsKilled": 40,
                "neutralMinionsKilled": 2, "item0": 3031, "item1": 0,
                "summoner1Id": 4, "summoner2Id": 32,
                "playerAugment1": 101, "playerAugment2": 0,
                "totalDamageDealtToChampions": 21000,
                "totalDamageTaken": 18000}
        base.update(them)
        return base

    return {
        "metadata": {"matchId": match_id},
        "info": {
            "queueId": queue, "gameMode": mode,
            "gameStartTimestamp": 1767225600000,  # 01/01/2026 00:00 UTC
            "gameDuration": 1500,
            "participants": [
                nguoi(puuid, "Minh", 100),
                nguoi("puuid-ban", "Bạn", 100, champ="Lux"),
                nguoi("puuid-dich", "Địch", 200, champ="Yasuo"),
            ],
        },
    }


class ClientGia:
    """Đứng thay RiotClient, trả dữ liệu dựng sẵn."""

    def __init__(self, ids_theo_queue=None, chi_tiet=None, loi_detail=None):
        self.ids_theo_queue = ids_theo_queue or {}
        self.chi_tiet = chi_tiet or {}
        self.loi_detail = loi_detail or {}

    async def account_by_riot_id(self, ten, tag):
        if ten == "KhongCo":
            raise bot.RiotError(404)
        return {"puuid": "puuid-minh", "gameName": ten, "tagLine": tag}

    async def match_ids(self, puuid, queue, count=10):
        return list(self.ids_theo_queue.get(queue, []))[:count]

    async def match_detail(self, match_id):
        if match_id in self.loi_detail:
            raise bot.RiotError(self.loi_detail[match_id])
        return self.chi_tiet[match_id]


class TestRiotTrack(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.item_names.clear()
        bot.item_names[3031] = "Vô Cực Kiếm"
        bot._item_names_loaded = True  # khỏi tải Data Dragon khi test
        bot.riot_state.update(last_poll=None, last_error="", blocked_until=0)

    def chay(self, coro):
        return asyncio.run(coro)

    def test_parse_riot_id(self):
        self.assertEqual(bot.parse_riot_id("Tên Của Tôi#VN2"),
                         ("Tên Của Tôi", "VN2"))
        self.assertIsNone(bot.parse_riot_id("khong-co-tag"))
        self.assertIsNone(bot.parse_riot_id("#VN2"))
        self.assertIsNone(bot.parse_riot_id("Tên#"))

    def test_parse_match_aram(self):
        tran = bot.parse_match(tran_gia(), "puuid-minh")
        self.assertTrue(tran["won"])
        self.assertEqual(tran["champ"], "Braum")
        self.assertEqual((tran["k"], tran["d"], tran["a"]), (5, 3, 12))
        self.assertEqual(tran["cs"], 42)
        self.assertEqual(tran["items"], ["Vô Cực Kiếm"])
        self.assertEqual(tran["spells"], ["Tốc biến", "Đánh dấu"])
        self.assertEqual(tran["augments"], ["Lõi #101"])
        self.assertEqual(tran["damage"], 21000)
        self.assertEqual(tran["tank"], 18000)
        self.assertEqual(tran["teammates"], ["Bạn#VN2"])
        self.assertEqual(tran["match_id"], "VN2_1")
        self.assertEqual(tran["minutes"], 25)
        self.assertEqual(tran["played_at"].strftime("%d/%m/%Y"), "01/01/2026")

    def test_parse_match_bo_qua_che_do_khac(self):
        self.assertIsNone(bot.parse_match(
            tran_gia(queue=420, mode="CLASSIC"), "puuid-minh"))
        mayhem = bot.parse_match(tran_gia(queue=2400, mode="KIWI"), "puuid-minh")
        self.assertEqual(mayhem["queue_id"], 2400)
        self.assertIsNone(bot.parse_match(tran_gia(), "puuid-nguoi-la"))

    def test_link_va_chot_tran_cu(self):
        client = ClientGia(ids_theo_queue={450: ["VN2_cu1", "VN2_cu2"]})
        xong, cau = self.chay(bot.link_riot(111, "Minh", "Minh#VN2", client))
        self.assertTrue(xong, cau)
        p = bot.get_profile("Minh", 111)
        self.assertEqual(p.puuid, "puuid-minh")
        self.assertEqual(p.riot_id, "Minh#VN2")
        self.assertEqual(p.games, 0)  # trận cũ chỉ chốt, không tính mốc
        self.assertEqual(set(p.seen_match_ids), {"VN2_cu1", "VN2_cu2"})

    def test_link_loi(self):
        xong, cau = self.chay(bot.link_riot(111, "Minh", "sai-dinh-dang",
                                             ClientGia()))
        self.assertFalse(xong)
        xong, cau = self.chay(bot.link_riot(111, "Minh", "KhongCo#VN2",
                                             ClientGia()))
        self.assertFalse(xong)
        self.assertIn("Không tìm thấy", cau)
        # chưa có khóa thì báo rõ, bot vẫn chạy
        xong, cau = self.chay(bot.link_riot(111, "Minh", "Minh#VN2", None))
        self.assertFalse(xong)
        self.assertIn("chưa có khóa", cau)

    def test_poll_ghi_tran_moi_va_khong_trung(self):
        client = ClientGia(ids_theo_queue={450: ["VN2_cu"]})
        self.chay(bot.link_riot(111, "Minh", "Minh#VN2", client))
        client.ids_theo_queue = {450: ["VN2_moi", "VN2_cu"]}
        client.chi_tiet = {"VN2_moi": tran_gia("VN2_moi")}
        ghi = self.chay(bot.poll_riot_once(client))
        self.assertEqual(ghi, 1)
        p = bot.get_profile("Minh", 111)
        self.assertEqual(p.games, 1)
        self.assertEqual(p.recent[0]["match_id"], "VN2_moi")
        # quét lại vòng nữa không ghi trùng
        self.assertEqual(self.chay(bot.poll_riot_once(client)), 0)
        self.assertEqual(p.games, 1)

    def test_poll_moc_5_va_25(self):
        client = ClientGia(ids_theo_queue={450: []})
        self.chay(bot.link_riot(111, "Minh", "Minh#VN2", client))
        p = bot.get_profile("Minh", 111)
        bao = []

        async def notify_gia(ctx, profile, moc, member=None):
            bao.append(moc)

        for so_game, moc_mong_doi in ((4, "member"), (24, "stats")):
            p.games = so_game
            ma = f"VN2_moc{so_game}"
            client.ids_theo_queue = {450: [ma]}
            client.chi_tiet = {ma: tran_gia(ma)}
            self.chay(bot.poll_riot_once(client, notify_gia))
            self.assertEqual(p.games, so_game + 1)
        self.assertEqual(bao, ["member", "stats"])
        # đủ 25 + đã link mới lộ stats, trước đó chỉ hiện tiến độ
        self.assertTrue(p.stats_visible)

    def test_poll_tran_mayhem_403_bo_qua(self):
        client = ClientGia(ids_theo_queue={450: []})
        self.chay(bot.link_riot(111, "Minh", "Minh#VN2", client))
        client.ids_theo_queue = {2400: ["VN2_mayhem"]}
        client.loi_detail = {"VN2_mayhem": 403}
        self.assertEqual(self.chay(bot.poll_riot_once(client)), 0)
        p = bot.get_profile("Minh", 111)
        self.assertEqual(p.games, 0)
        self.assertIn("VN2_mayhem", p.seen_match_ids)  # khỏi hỏi lại mỗi vòng

    def test_health_bao_chua_co_khoa(self):
        embed = bot.health_embed(0.05)
        noi_dung = " ".join(f.value for f in embed.fields)
        self.assertIn("Chưa có khóa", noi_dung)

    def test_luu_va_doc_lai_ho_so(self):
        client = ClientGia(ids_theo_queue={450: ["VN2_cu"]})
        self.chay(bot.link_riot(111, "Minh", "Minh#VN2", client))
        bot.add_game("Minh", True, 5, 3, 12, "Braum", discord_id=111,
                     match_id="VN2_moi")
        bot.profiles.clear()
        self.assertEqual(bot.load_profiles(), 1)
        p = bot.get_profile("Minh", 111)
        self.assertEqual(p.puuid, "puuid-minh")
        self.assertEqual(p.games, 1)
        self.assertIn("VN2_moi", p.seen_match_ids)
        self.assertEqual(p.champ_counts["Braum"], 1)



def _noi_dung_embed(embed):
    phan = [embed.title or "", embed.description or ""]
    for f in embed.fields:
        phan += [f.name, str(f.value)]
    if embed.footer and embed.footer.text:
        phan.append(embed.footer.text)
    return "\n".join(phan)


def _ho_so(games, riot_id="Ban#VN2", discord_id=222, ten="Ban"):
    """Hồ sơ dựng tay với số liệu dễ nhận ra nếu bị lộ trước mốc 25."""
    p = bot.Profile(name=ten, discord_id=discord_id, riot_id=riot_id,
                    puuid="puuid-ban" if riot_id else "",
                    games=games, wins=17, k=370, d=90, a=410, cs=1234,
                    playtime_minutes=600, best_damage=54321,
                    best_damage_champ="Braum", best_tank=65432,
                    best_tank_champ="Braum")
    p.champ_counts["Braum"] = 20
    p.champ_wins["Braum"] = 15
    p.item_counts["Vô Cực Kiếm"] = 9
    p.augment_counts["Lõi #101"] = 7
    p.augment_wins["Lõi #101"] = 5
    p.duo_counts["DongDoi#VN2"] = 11
    p.duo_wins["DongDoi#VN2"] = 8
    p.recent = [{
        "won": True, "champ": "Braum", "k": 37, "d": 2, "a": 41, "cs": 99,
        "items": ["Vô Cực Kiếm"], "spells": ["Tốc biến"],
        "augments": ["Lõi #101"], "match_id": "VN2_ban1", "minutes": 25,
        "queue_id": 450, "mode": "ARAM", "damage": 54321, "tank": 65432,
        "teammates": ["DongDoi#VN2"],
        "played_at": bot.datetime.now(bot.TZ_VN).isoformat(),
    }]
    bot.profiles[discord_id] = p
    return p


class TestCongKhaiVaMoc25(unittest.TestCase):
    """Lệnh xem thì công khai + tag người khác được, /link với mốc 25 riêng."""

    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()

    def tearDown(self):
        bot.profiles.clear()
        bot.live_games.clear()

    def test_moi_lenh_xem_deu_co_tham_so_thanh_vien_tuy_chon(self):
        lenh_xem = ["profile", "card", "stats", "streak", "today",
                    "records", "augments", "duo", "champion", "history",
                    "detail", "ingame", "tien-do"]
        for ten in lenh_xem:
            lenh = bot.bot.tree.get_command(ten)
            self.assertIsNotNone(lenh, ten)
            tham_so = {x.name: x for x in lenh.parameters}
            self.assertIn("member", tham_so, ten)
            self.assertFalse(tham_so["member"].required, ten)
        # /detail bỏ trống cả mã trận được (lấy trận mới nhất của người đó)
        detail = {x.name: x
                  for x in bot.bot.tree.get_command("detail").parameters}
        self.assertFalse(detail["match_id"].required)
        # /compare bỏ trống người thứ hai là so với chính mình
        compare = {x.name: x
                   for x in bot.bot.tree.get_command("compare").parameters}
        self.assertTrue(compare["member1"].required)
        self.assertFalse(compare["member2"].required)

    def test_chi_link_ephemeral_con_lai_cong_khai(self):
        for lenh in bot.bot.tree.get_commands():
            nguon = inspect.getsource(lenh.callback)
            if lenh.name == "link":
                self.assertIn("ephemeral=True", nguon)
            else:
                self.assertNotIn("ephemeral", nguon, lenh.name)
        # lật trang/chọn trận trong /history cũng không trả riêng
        self.assertNotIn("ephemeral", inspect.getsource(bot.HistoryView))

    def test_chua_du_25_chi_hien_tien_do(self):
        p = _ho_so(games=24)
        bot.live_games[222] = {"name": "Ban", "champ": "Braum",
                               "minutes": 13, "k": 37, "d": 2, "a": 41,
                               "room": "Phong 1"}
        embeds = [
            bot.profile_embed(p), bot.card_embed(p), bot.stats_embed(p),
            bot.streak_embed(p), bot.today_embed(p), bot.records_embed(p),
            bot.augments_embed(p), bot.duo_embed(p),
            bot.champion_embed(p, "Braum"), bot.history_embed(p),
            bot.detail_for_embed(p), bot.detail_by_id_embed("VN2_ban1"),
            bot.compare_embed(p, p), bot.leaderboard_embed(10, "winrate"),
            bot.leaderboard_embed(10, "kda"), bot.top_embed(),
            bot.danhba_embed(), bot.tiendo_embed(p),
        ]
        for embed in embeds:
            noi_dung = _noi_dung_embed(embed)
            for bi_mat in ("Braum", "37", "54.321", "65.432", "70.8",
                           "Vô Cực Kiếm", "Lõi #101", "DongDoi"):
                self.assertNotIn(bi_mat, noi_dung,
                                 f"{embed.title} lộ {bi_mat}")
        # riêng trận đang chơi: chưa đủ 25 vẫn hiện tướng/thời gian,
        # nhưng tuyệt đối không kèm KDA hay stats nào
        for embed in (bot.ingame_embed(p), bot.radar_embed()):
            noi_dung = _noi_dung_embed(embed)
            self.assertIn("Braum", noi_dung)
            self.assertIn("13 phút", noi_dung)
            for bi_mat in ("37", "54.321", "70.8", "Vô Cực Kiếm"):
                self.assertNotIn(bi_mat, noi_dung)
        # vẫn thấy tiến độ để biết còn thiếu mấy game
        self.assertIn("24/25", _noi_dung_embed(bot.profile_embed(p)))
        self.assertIn("còn **1 game**", _noi_dung_embed(bot.tiendo_embed(p)))

    def test_du_25_chua_link_van_chi_tien_do(self):
        p = _ho_so(games=30, riot_id="")
        noi_dung = _noi_dung_embed(bot.stats_embed(p))
        self.assertIn("chưa liên kết", noi_dung)
        self.assertNotIn("70.8", noi_dung)
        self.assertNotIn("Braum",
                         _noi_dung_embed(bot.detail_for_embed(p)))

    def test_du_25_xem_duoc_cua_nguoi_khac(self):
        p = _ho_so(games=25)
        bot.live_games[222] = {"name": "Ban", "champ": "Braum",
                               "minutes": 13, "k": 37, "d": 2, "a": 41,
                               "room": "Phong 1"}
        # /detail tag người khác: bỏ trống mã lấy trận mới nhất,
        # kèm mã thì tra đúng trận của người đó
        self.assertIn("37/2/41",
                      _noi_dung_embed(bot.detail_for_embed(p, "Ban")))
        self.assertIn("VN2_ban1", _noi_dung_embed(
            bot.detail_for_embed(p, "Ban", "VN2_ban1")))
        self.assertIn("Không thấy trận", _noi_dung_embed(
            bot.detail_for_embed(p, "Ban", "VN2_cua_nguoi_khac")))
        self.assertIn("Braum", _noi_dung_embed(bot.ingame_embed(p)))
        self.assertIn("Braum", _noi_dung_embed(bot.radar_embed()))
        self.assertIn("68.0%", _noi_dung_embed(bot.stats_embed(p)))

    def test_moc_25_chi_dm_rieng_khong_nhan_kenh(self):
        p = _ho_so(games=25)
        dm, kenh = [], []

        class UserGia:
            display_avatar = None

            async def send(self, embeds=None):
                dm.append(embeds)

        class CtxGia:
            async def send(self, *args, **kwargs):
                kenh.append((args, kwargs))

        asyncio.run(bot.notify(CtxGia(), p, "stats", UserGia()))
        self.assertEqual(len(dm), 1)
        self.assertEqual(kenh, [])

        # DM lỗi cũng không tự đăng lên kênh chung thay thế
        class UserKhoaDM:
            display_avatar = None

            async def send(self, embeds=None):
                from unittest.mock import Mock
                raise bot.discord.HTTPException(
                    Mock(status=403, reason="Forbidden"), "tắt DM")

        asyncio.run(bot.notify(CtxGia(), p, "stats", UserKhoaDM()))
        self.assertEqual(kenh, [])

        # mốc 5 thì ngược lại: chào công khai trong kênh
        cu = bot.CHANNEL_ID
        bot.CHANNEL_ID = None
        try:
            asyncio.run(bot.notify(CtxGia(), p, "member", UserGia()))
        finally:
            bot.CHANNEL_ID = cu
        self.assertEqual(len(kenh), 1)


if __name__ == "__main__":
    unittest.main()
