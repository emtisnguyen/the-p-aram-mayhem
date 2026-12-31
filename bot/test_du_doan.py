# Test Dự đoán vui trận custom: chỉ mở ở custom ARAM, phiếu/khóa,
# chốt tay đội thắng + MVP, chống trùng sau restart, bảng điểm tuần.
# Dữ liệu giả hết, không cần Discord/Riot thật.
# Chạy: python -m unittest bot/test_du_doan.py (từ gốc repo)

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
sys.path.insert(0, str(Path(__file__).resolve().parent))

import discord_bot as bot  # noqa: E402

TZ = bot.TZ_VN
# thứ Sáu 01/01/2027, tuần tính từ thứ Hai 28/12/2026
NOW = datetime(2027, 1, 1, 20, 0, tzinfo=TZ)


def participants():
    ds = []
    for i in range(5):
        ds.append({"riot_id": f"Xanh{i}#VN2", "champ": "Braum",
                   "team_id": 100, "spell_ids": [], "spells": [],
                   "level": None, "linked_name": "Minh" if i == 0 else ""})
    for i in range(5):
        ds.append({"riot_id": f"Do{i}#VN2", "champ": "Yasuo",
                   "team_id": 200, "spell_ids": [], "spells": [],
                   "level": None, "linked_name": ""})
    return ds


def room(game_id="555", custom=True, started=None, mode=None):
    started = started or (NOW - timedelta(minutes=1))
    return {
        "game_id": game_id, "game_code": f"VN2_{game_id}",
        "mode": mode or ("Custom ARAM" if custom else "ARAM"),
        "queue_id": 0 if custom else 450,
        "game_type": "CUSTOM_GAME" if custom else "MATCHED_GAME",
        "is_custom": custom, "map": "", "clock": "1:00",
        "started_at": started.isoformat(), "started_verified": True,
        "linked": [{"name": "Minh", "champ": "Braum",
                    "riot_id": "Xanh0#VN2", "discord_id": 111}],
        "participants": participants(),
    }


def payload_custom(game_type="CUSTOM_GAME", mode="ARAM", queue=0):
    return {
        "gameId": 555, "gameType": game_type, "gameMode": mode,
        "gameQueueConfigId": queue, "mapId": 12,
        "gameStartTime": int((NOW - timedelta(minutes=1)).timestamp() * 1000),
        "gameLength": 60,
        "participants": [
            {"puuid": "puuid-111", "riotId": "Xanh0#VN2",
             "championId": 201, "teamId": 100,
             "spell1Id": 4, "spell2Id": 32},
        ],
    }


class TestDuDoan(unittest.TestCase):
    def setUp(self):
        bot.profiles.clear()
        bot.live_games.clear()
        bot.announced_live_games.clear()
        bot.predictions.clear()
        bot.live_state["last_poll"] = NOW
        bot.champion_names[201] = "Braum"

    def chay(self, coro):
        return asyncio.run(coro)

    def test_nhan_dien_custom_va_khong_mo_cho_matchmaking(self):
        p = bot.Profile(name="Minh", discord_id=111,
                        riot_id="Xanh0#VN2", puuid="puuid-111")
        snap = bot.parse_live_game(payload_custom(), p, NOW)
        self.assertTrue(snap["is_custom"])
        self.assertEqual(snap["mode"], "Custom ARAM")
        # ARAM thường/Mayhem matchmaking: không custom, không dự đoán
        for game_type, mode, queue in (("MATCHED_GAME", "ARAM", 450),
                                       ("MATCHED_GAME", "KIWI", 2400),
                                       ("", "ARAM", 450)):
            snap = bot.parse_live_game(
                payload_custom(game_type, mode, queue), p, NOW)
            self.assertFalse(snap["is_custom"])
        # custom nhưng không phải cầu băng thì cũng không mở
        self.assertFalse(bot._is_custom_aram_live(
            payload_custom(mode="CLASSIC")))
        self.assertIsNone(bot.ensure_prediction(room(custom=False), NOW))
        self.assertEqual(bot.predictions, {})
        view = bot.LiveSnapshotView("999", is_custom=False)
        self.assertEqual(len(view.children), 1)  # chỉ nút làm mới

    def test_mo_phieu_doi_phieu_va_khoa(self):
        pred = bot.ensure_prediction(room(), NOW)
        self.assertIsNotNone(pred)
        # mở lại cùng trận không tạo bản mới, không dời mốc khóa
        self.assertIs(bot.ensure_prediction(room(), NOW), pred)
        ok, _ = bot.cast_prediction_vote("555", 222, "An", team_id=200,
                                         mvp_index=7, now=NOW)
        self.assertTrue(ok)
        ok, cau = bot.cast_prediction_vote(
            "555", 222, "An", team_id=100,
            now=NOW + timedelta(seconds=60))
        self.assertTrue(ok)
        self.assertIn("Đội Xanh", cau)
        self.assertEqual(bot.prediction_vote_counts(pred), (1, 0, 1))
        # khóa sau 2 phút từ lúc mở (đồng hồ trận lúc đó mới 3 phút)
        ok, cau = bot.cast_prediction_vote(
            "555", 333, "Bình", team_id=100,
            now=NOW + timedelta(seconds=121), live_ids={"555"})
        self.assertFalse(ok)
        self.assertIn("đã khóa", cau)

    def test_khoa_theo_dong_ho_tran_5_phut(self):
        # bot thấy trận lúc đồng hồ đã 4 phút: chỉ còn 1 phút bỏ phiếu
        pred = bot.ensure_prediction(
            room(started=NOW - timedelta(minutes=4)), NOW)
        khoa = bot._parse_iso(pred["lock_at"])
        self.assertEqual(khoa, NOW + timedelta(minutes=1))
        ok, _ = bot.cast_prediction_vote(
            "555", 222, "An", team_id=100,
            now=NOW + timedelta(seconds=61), live_ids={"555"})
        self.assertFalse(ok)

    def test_khong_du_doan_tran_da_ket_thuc(self):
        bot.ensure_prediction(room(), NOW)
        ok, cau = bot.cast_prediction_vote(
            "555", 222, "An", team_id=100,
            now=NOW + timedelta(minutes=10), live_ids=set())
        self.assertFalse(ok)
        self.assertIn("đã kết thúc", cau)

    def _mo_va_bo_phieu(self, game_id, luc_mo):
        bot.ensure_prediction(
            room(game_id, started=luc_mo - timedelta(minutes=1)), luc_mo)
        bot.cast_prediction_vote(game_id, 222, "An", team_id=100,
                                 mvp_index=0, now=luc_mo)
        bot.cast_prediction_vote(game_id, 333, "Bình", team_id=200,
                                 mvp_index=0, now=luc_mo)
        bot.cast_prediction_vote(game_id, 444, "Chi", team_id=200,
                                 mvp_index=5, now=luc_mo)

    def test_chot_tay_diem_chuoi_va_chong_trung(self):
        self._mo_va_bo_phieu("555", NOW)
        luc_chot = NOW + timedelta(minutes=30)
        # trận còn chạy thì chưa chốt được, người ngoài cũng không chốt
        pred, cau = bot.settle_prediction(
            "555", 100, 0, 111, "Minh", now=luc_chot, live_ids={"555"})
        self.assertIsNone(pred)
        self.assertIn("đang chạy", cau)
        pred, cau = bot.settle_prediction(
            "555", 100, 0, 999, "Người lạ", now=luc_chot, live_ids=set())
        self.assertIsNone(pred)
        # người đã link trong trận chốt: Xanh thắng, MVP Xanh0
        pred, _ = bot.settle_prediction(
            "555", 100, 0, 111, "Minh", now=luc_chot, live_ids=set())
        self.assertIsNotNone(pred)
        self.assertEqual(pred["awards"]["222"]["total"], 30)
        self.assertTrue(pred["awards"]["222"]["both"])
        self.assertEqual(pred["awards"]["222"]["streak_after"], 1)
        self.assertEqual(pred["awards"]["333"]["total"], 20)  # đúng MVP
        self.assertEqual(pred["awards"]["444"]["total"], 0)
        # chốt lại không trả điểm trùng
        pred2, cau = bot.settle_prediction(
            "555", 200, 5, 111, "Minh", now=luc_chot, live_ids=set())
        self.assertIsNone(pred2)
        self.assertIn("đã chốt", cau)
        self.assertEqual(bot.prediction_summary(222)["points"], 30)

    def test_chuoi_tang_khi_dung_ca_hai_lien_tiep(self):
        self._mo_va_bo_phieu("555", NOW - timedelta(days=1))
        bot.settle_prediction("555", 100, 0, 111, "Minh",
                              now=NOW - timedelta(days=1, minutes=-30),
                              live_ids=set())
        self._mo_va_bo_phieu("556", NOW)
        pred, _ = bot.settle_prediction(
            "556", 100, 0, 111, "Minh",
            now=NOW + timedelta(minutes=30), live_ids=set())
        self.assertEqual(pred["awards"]["222"]["streak_after"], 2)
        self.assertEqual(bot.prediction_summary(222)["points"], 60)
        self.assertEqual(bot.prediction_summary(222)["title"],
                         "Nhà tiên tri cầu băng")

    def test_bang_tuan_va_toan_thoi_gian(self):
        # trận tuần trước (Chủ nhật 27/12) và trận tuần này (01/01)
        self._mo_va_bo_phieu("554", datetime(2026, 12, 27, 20, 0, tzinfo=TZ))
        bot.settle_prediction(
            "554", 100, 0, 111, "Minh",
            now=datetime(2026, 12, 27, 20, 30, tzinfo=TZ), live_ids=set())
        self._mo_va_bo_phieu("555", NOW)
        bot.settle_prediction("555", 100, 0, 111, "Minh",
                              now=NOW + timedelta(minutes=30),
                              live_ids=set())
        tuan = bot.prediction_leaderboard(NOW, weekly=True)
        toan = bot.prediction_leaderboard(NOW)
        self.assertEqual(tuan[0]["points"], 30)
        self.assertEqual(toan[0]["points"], 60)
        embed = bot.du_doan_embed(NOW, viewer_id=222)
        noi_dung = embed.title + str([f.value for f in embed.fields])
        self.assertIn("Tuần này", str([f.name for f in embed.fields]))
        self.assertNotIn("kèo", noi_dung.lower())

    def test_luu_qua_restart_va_dang_ket_qua_mot_lan(self):
        self._mo_va_bo_phieu("555", NOW)
        bot.settle_prediction("555", 100, 0, 111, "Minh",
                              now=NOW + timedelta(minutes=30),
                              live_ids=set())
        duong = Path(tempfile.mkdtemp()) / "profiles.json"
        bot.save_profiles(duong)
        chuoi = duong.read_text(encoding="utf-8")
        self.assertNotIn("puuid-111", chuoi)
        bot.predictions.clear()
        bot.profiles.clear()
        bot.load_profiles(duong)
        pred = bot.prediction_by_game_id("555")
        self.assertIsNotNone(pred["settled_at"])
        self.assertEqual(pred["awards"]["222"]["total"], 30)
        # restart xong chốt lại vẫn bị chặn, kết quả đăng đúng một lần
        pred2, _ = bot.settle_prediction(
            "555", 100, 0, 111, "Minh",
            now=NOW + timedelta(hours=1), live_ids=set())
        self.assertIsNone(pred2)
        da_dang = []

        async def dang(p):
            da_dang.append(p["game_code"])
            return True

        self.assertEqual(
            self.chay(bot.retry_pending_prediction_results(dang)), 1)
        self.assertEqual(
            self.chay(bot.retry_pending_prediction_results(dang)), 0)
        self.assertEqual(da_dang, ["VN2_555"])

    def test_ho_so_cu_khong_co_du_doan_van_doc_duoc(self):
        cu = {"version": 1, "profiles": [{
            "name": "Cu", "discord_id": 222, "riot_id": "Cu#VN2",
            "puuid": "puuid-cu", "games": 3, "recent": []}]}
        duong = Path(tempfile.mkdtemp()) / "profiles.json"
        duong.write_text(json.dumps(cu), encoding="utf-8")
        self.assertEqual(bot.load_profiles(duong), 1)
        self.assertEqual(bot.predictions, {})

    def test_custom_khong_tinh_stats_va_khong_ra_trang_cong_khai(self):
        match = {"metadata": {"matchId": "VN2_555"},
                 "info": {"queueId": 0, "gameMode": "ARAM",
                          "gameType": "CUSTOM_GAME",
                          "participants": [
                              {"puuid": "puuid-111", "teamId": 100,
                               "win": True, "championName": "Braum"}]}}
        self.assertIsNone(bot.parse_match(match, "puuid-111"))
        p = bot.Profile(name="Minh", discord_id=111,
                        riot_id="Xanh0#VN2", puuid="puuid-111", games=30)
        bot.profiles[111] = p
        bot.live_games[111] = {
            "name": "Minh", "riot_id": "Xanh0#VN2", "champ": "Braum",
            "mode": "Custom ARAM", "queue_id": 0, "is_custom": True,
            "game_id": "555", "team_id": 100,
            "started_at": NOW.isoformat(), "teammates": [],
            "roommates": []}
        self._mo_va_bo_phieu("555", NOW)
        data = bot.build_public_data(NOW)
        self.assertEqual(data["live_games"], [])
        self.assertNotIn("predictions", json.dumps(data))
        self.assertNotIn("VN2_555", json.dumps(data))

    def test_profile_hien_diem_du_doan_du_chua_du_25_game(self):
        self._mo_va_bo_phieu("555", NOW)
        bot.settle_prediction("555", 100, 0, 111, "Minh",
                              now=NOW + timedelta(minutes=30),
                              live_ids=set())
        p = bot.Profile(name="An", discord_id=222, games=2)
        embed = bot.profile_embed(p)
        gia_tri = " ".join(f.value for f in embed.fields)
        self.assertIn("30 điểm vui", gia_tri)
        self.assertIn("Nhà tiên tri cầu băng", gia_tri)

    def test_lenh_va_giao_dien_khong_dung_chu_cam(self):
        ten_lenh = {c.name for c in bot.bot.tree.get_commands()}
        self.assertIn("du-doan", ten_lenh)
        self.assertIn("du-doan-mo", ten_lenh)
        self._mo_va_bo_phieu("555", NOW)
        embeds = [bot.help_embed(), bot.du_doan_embed(NOW),
                  bot.du_doan_mo_embed(NOW), bot.health_embed(0.05)]
        pred, _ = bot.settle_prediction(
            "555", 100, 0, 111, "Minh",
            now=NOW + timedelta(minutes=30), live_ids=set())
        embeds.append(bot.prediction_result_embed(pred))
        for e in embeds:
            chuoi = (e.title or "") + (e.description or "") + " ".join(
                f.name + f.value for f in e.fields)
            for chu_cam in ("kèo", "cược", "tiền thưởng"):
                self.assertNotIn(chu_cam, chuoi.lower())


if __name__ == "__main__":
    unittest.main()
