# Test trận đang chơi (spectator-v5) bằng dữ liệu giả, không cần khóa thật.
# Chạy: python -m unittest bot/test_live_games.py  (từ thư mục gốc repo)

import asyncio
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

os.environ["BOT_DATA_FILE"] = str(Path(tempfile.mkdtemp()) / "profiles.json")
os.environ.pop("RIOT_API_KEY", None)
os.environ.pop("RIOT_LIVE_MAP_IDS", None)
sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord_bot as bot  # noqa: E402

NOW = datetime(2026, 12, 30, 21, 0, tzinfo=bot.TZ_VN)


def tran_live(game_id=9001, queue=450, mode="ARAM", map_id=12,
              phut_truoc=13, nguoi=None):
    """Một trận spectator-v5 rút gọn, đủ trường bot cần bóc."""
    bat_dau = NOW - timedelta(minutes=phut_truoc)
    return {
        "gameId": game_id,
        "gameType": "MATCHED_GAME",
        "gameStartTime": int(bat_dau.timestamp() * 1000),
        "mapId": map_id,
        "gameLength": phut_truoc * 60,
        "platformId": "VN2",
        "gameMode": mode,
        "gameQueueConfigId": queue,
        "participants": nguoi if nguoi is not None else [
            {"puuid": "puuid-minh", "riotId": "Minh#VN2", "teamId": 100,
             "championId": 201, "spell1Id": 4, "spell2Id": 32, "bot": False},
            {"puuid": "puuid-ban", "riotId": "Ban#VN2", "teamId": 100,
             "championId": 99, "spell1Id": 4, "spell2Id": 32, "bot": False},
            {"puuid": "puuid-dich", "riotId": "Dich#VN2", "teamId": 200,
             "championId": 157, "spell1Id": 4, "spell2Id": 14, "bot": False},
            {"puuid": "puuid-la", "riotId": "NguoiLa#VN2", "teamId": 100,
             "championId": 22, "spell1Id": 4, "spell2Id": 7, "bot": False},
        ],
    }


class ClientGia:
    """Đứng thay RiotClient cho spectator: puuid -> payload hoặc mã lỗi."""

    def __init__(self, theo_puuid=None):
        self.theo_puuid = theo_puuid or {}
        self.da_hoi = []

    async def active_game(self, puuid):
        self.da_hoi.append(puuid)
        ket_qua = self.theo_puuid.get(puuid, 404)
        if isinstance(ket_qua, int):
            raise bot.RiotError(ket_qua)
        return ket_qua


def ho_so(ten, discord_id, games, riot_id=None, puuid=None):
    p = bot.Profile(name=ten, discord_id=discord_id, games=games,
                    riot_id=riot_id or f"{ten}#VN2",
                    puuid=puuid or f"puuid-{ten.lower()}")
    bot.profiles[discord_id] = p
    return p


def noi_dung(embed):
    phan = [embed.title or "", embed.description or ""]
    for f in embed.fields:
        phan += [f.name, str(f.value)]
    if embed.footer and embed.footer.text:
        phan.append(embed.footer.text)
    return "\n".join(phan)


class TestLiveGames(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot.champion_names.clear()
        bot.champion_names.update({201: "Braum", 99: "Lux", 157: "Yasuo"})
        bot._champion_names_loaded = True  # khỏi tải Data Dragon khi test
        bot.riot_state.update(last_poll=None, last_error="", blocked_until=0)
        bot.live_state.update(last_poll=None, last_error="")
        self.ly_do_day = []
        self._schedule_cu = bot.schedule_public_export
        bot.schedule_public_export = self.ly_do_day.append

    def tearDown(self):
        bot.schedule_public_export = self._schedule_cu
        bot.profiles.clear()
        bot.live_games.clear()

    def chay(self, coro):
        return asyncio.run(coro)

    def test_poll_hien_nguoi_chua_du_25_va_dong_doi_cung_phong(self):
        ho_so("Minh", 111, games=3)     # chưa đủ 5, càng chưa đủ 25
        ho_so("Ban", 222, games=10)     # thành viên, chưa mở stats
        ho_so("Dich", 333, games=30)    # cùng phòng nhưng đội bên kia
        ho_so("Nghi", 444, games=30)    # không trong trận
        payload = tran_live()
        client = ClientGia({puuid: payload for puuid in
                            ("puuid-minh", "puuid-ban", "puuid-dich")})
        so_live = self.chay(bot.poll_live_once(client, now=NOW))
        self.assertEqual(so_live, 3)
        # cùng một trận chỉ hỏi Riot một lần, hai người còn lại thấy sẵn
        # trong participants; Nghi hỏi riêng và nhận 404
        self.assertEqual(len(client.da_hoi), 2)
        self.assertIn("puuid-nghi", client.da_hoi)

        minh = bot.live_games[111]
        self.assertEqual(minh["champ"], "Braum")
        self.assertEqual(minh["mode"], "ARAM")
        self.assertEqual(minh["minutes"], 13)
        self.assertEqual(minh["teammates"], ["Ban"])
        self.assertEqual(minh["roommates"], ["Ban", "Dich"])
        # mapId 12 dùng chung cho cả ba cầu nên không đoán tên map
        self.assertEqual(minh["map"], "")
        self.assertEqual(minh["map_id"], 12)
        self.assertEqual(bot.live_games[333]["teammates"], [])
        self.assertNotIn(444, bot.live_games)
        self.assertEqual(self.ly_do_day, ["live"])

        # trang công khai: chưa đủ 25 vẫn hiện đang chơi, không stats/puuid
        data = bot.build_public_data(now=NOW)
        self.assertEqual(data["totals"]["live_players"], 3)
        theo_ten = {m["name"]: m for m in data["live_games"]}
        self.assertEqual(set(theo_ten), {"Minh", "Ban", "Dich"})
        self.assertEqual(theo_ten["Minh"]["teammates"], ["Ban"])
        self.assertTrue(theo_ten["Minh"]["started_at"])
        for muc in data["live_games"]:
            for truong in ("k", "d", "a", "stats", "minutes"):
                self.assertNotIn(truong, muc)
        chuoi = json.dumps(data, ensure_ascii=False)
        for bi_mat in ("puuid-minh", "puuid-ban", "NguoiLa", "111", "222"):
            self.assertNotIn(bi_mat, chuoi)

        # /ingame /radar dùng đúng dữ liệu này, không lộ stats
        ingame = noi_dung(bot.ingame_embed(bot.profiles[111]))
        self.assertIn("Braum", ingame)
        self.assertIn("Đồng đội cùng phòng", ingame)
        self.assertIn("Ban", ingame)
        self.assertIn("Dich", ingame)
        radar = noi_dung(bot.radar_embed())
        for ten in ("Minh", "Ban", "Dich"):
            self.assertIn(ten, radar)
        self.assertIn("ARAM", radar)

    def test_het_tran_tu_xoa_live_va_day_lai_trang(self):
        ho_so("Minh", 111, games=3)
        client = ClientGia({"puuid-minh": tran_live()})
        self.chay(bot.poll_live_once(client, now=NOW))
        self.assertIn(111, bot.live_games)
        # quét lại lúc trận vẫn chạy, chỉ phút trôi thêm: không đẩy thừa
        self.chay(bot.poll_live_once(client, now=NOW + timedelta(minutes=2)))
        self.assertEqual(bot.live_games[111]["minutes"], 15)
        self.assertEqual(self.ly_do_day, ["live"])
        # hết trận: spectator trả 404, live tự mất và trang được đẩy lại
        client.theo_puuid = {}
        so_live = self.chay(bot.poll_live_once(
            client, now=NOW + timedelta(minutes=20)))
        self.assertEqual(so_live, 0)
        self.assertEqual(bot.live_games, {})
        self.assertEqual(self.ly_do_day, ["live", "live"])
        self.assertEqual(bot.build_public_data()["live_games"], [])
        self.assertIn("không thấy", noi_dung(bot.ingame_embed(
            bot.profiles[111])))
        self.assertIn("không thấy ai", noi_dung(bot.radar_embed()))

    def test_che_do_khac_khong_hien_live_mayhem_thi_hien(self):
        ho_so("Minh", 111, games=3)
        sr = tran_live(queue=420, mode="CLASSIC", map_id=11)
        client = ClientGia({"puuid-minh": sr})
        self.assertEqual(self.chay(bot.poll_live_once(client, now=NOW)), 0)
        self.assertEqual(bot.live_games, {})
        mayhem = tran_live(queue=2400, mode="KIWI", map_id=14)
        client.theo_puuid = {"puuid-minh": mayhem}
        self.assertEqual(self.chay(bot.poll_live_once(client, now=NOW)), 1)
        snap = bot.live_games[111]
        self.assertEqual(snap["mode"], "ARAM Mayhem")
        self.assertEqual(snap["map"], "Butcher's Bridge")
        self.assertIn("Butcher's Bridge",
                      noi_dung(bot.ingame_embed(bot.profiles[111])))

    def test_loi_tam_thoi_giu_snapshot_cu_429_thi_nghi(self):
        ho_so("Minh", 111, games=3)
        client = ClientGia({"puuid-minh": tran_live()})
        self.chay(bot.poll_live_once(client, now=NOW))
        self.assertIn(111, bot.live_games)
        # Riot lỗi 500 một vòng: giữ nguyên live, không nhấp nháy trên trang
        client.theo_puuid = {"puuid-minh": 500}
        self.chay(bot.poll_live_once(client, now=NOW + timedelta(minutes=2)))
        self.assertIn(111, bot.live_games)
        self.assertIn("500", bot.live_state["last_error"])
        # 429: nghỉ quét, vòng sau không hỏi Riot nữa
        client.theo_puuid = {"puuid-minh": 429}
        self.chay(bot.poll_live_once(client, now=NOW + timedelta(minutes=4)))
        self.assertIn(111, bot.live_games)
        so_lan_hoi = len(client.da_hoi)
        self.chay(bot.poll_live_once(client, now=NOW + timedelta(minutes=6)))
        self.assertEqual(len(client.da_hoi), so_lan_hoi)

    def test_chua_link_thi_ingame_bao_ro_khong_tra(self):
        p = bot.Profile(name="ChuaLink", discord_id=555, games=30)
        bot.profiles[555] = p
        noi = noi_dung(bot.ingame_embed(p))
        self.assertIn("chưa liên kết Riot ID", noi)
        self.assertIn("/link", noi)
        # chưa link thì vòng quét cũng không hỏi spectator cho người này
        client = ClientGia()
        self.assertEqual(self.chay(bot.poll_live_once(client, now=NOW)), 0)
        self.assertEqual(client.da_hoi, [])

    def test_tuong_la_hien_ma_va_map_khai_tay_qua_env(self):
        ho_so("Minh", 111, games=3)
        payload = tran_live(map_id=35, nguoi=[
            {"puuid": "puuid-minh", "riotId": "Minh#VN2", "teamId": 100,
             "championId": 9999, "bot": False}])
        client = ClientGia({"puuid-minh": payload})
        self.chay(bot.poll_live_once(client, now=NOW))
        self.assertEqual(bot.live_games[111]["champ"], "Tướng #9999")
        self.assertEqual(bot.live_games[111]["map"], "")
        # admin khai mã map trong .env thì tên map hiện theo khai báo đó
        os.environ["RIOT_LIVE_MAP_IDS"] = "35=Koeshin's Crossing"
        try:
            self.chay(bot.poll_live_once(client, now=NOW))
            self.assertEqual(bot.live_games[111]["map"],
                             "Koeshin's Crossing")
        finally:
            os.environ.pop("RIOT_LIVE_MAP_IDS", None)

    def test_active_game_goi_dung_spectator_vn2(self):
        goi = []

        class RespGia:
            status = 200
            headers = {}

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            async def json(self):
                return {"gameId": 1}

        class SessionGia:
            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            def get(self, url, params=None, headers=None):
                goi.append((url, headers))
                return RespGia()

        client = bot.RiotClient("khoa-gia",
                                session_factory=lambda: SessionGia())
        ket_qua = self.chay(client.active_game("puuid-minh"))
        self.assertEqual(ket_qua, {"gameId": 1})
        self.assertEqual(
            goi[0][0],
            "https://vn2.api.riotgames.com/lol/spectator/v5/"
            "active-games/by-summoner/puuid-minh")
        self.assertEqual(goi[0][1]["X-Riot-Token"], "khoa-gia")

    def test_trang_chu_hien_live_va_tu_tai_lai(self):
        html = (Path(__file__).resolve().parent.parent
                / "index.html").read_text(encoding="utf-8")
        for doan in ("Đồng đội cùng phòng", "started_at", "roommates",
                     "setInterval(taiDuLieuDoi, 60000)",
                     "chưa rõ cầu nào trong ba map"):
            self.assertIn(doan, html)


if __name__ == "__main__":
    unittest.main()
