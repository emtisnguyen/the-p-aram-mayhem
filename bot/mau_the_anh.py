# Tạo ảnh mẫu các thẻ của bot bằng dữ liệu giả (mock) để kiểm tra bố cục.
# Tên người chơi trong mẫu đều ghi "(mẫu)", không phải số liệu thật.
# Ảnh tướng/đồ/lõi tải thật từ Data Dragon / nguồn icon lõi như bot;
# không có mạng thì thẻ hiện ô chữ cái đầu thay ảnh.
#
# Chạy: python bot/mau_the_anh.py [thư-mục-xuất]   (mặc định ./mau-the-anh)

import io
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import the_anh  # noqa: E402

DDRAGON = "16.24.1"


def tai_anh(url):
    if not the_anh.HAS_PIL:
        return None
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (The P-ARAM Mayhem)"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            anh = the_anh.Image.open(io.BytesIO(resp.read()))
            anh.load()
            return anh
    except Exception as loi:
        print(f"Không tải được {url}: {loi}")
        return None


def icon_tuong(champ):
    return tai_anh("https://ddragon.leagueoflegends.com/cdn/"
                   f"{DDRAGON}/img/champion/{champ}.png")


def splash_tuong(champ):
    return tai_anh("https://ddragon.leagueoflegends.com/cdn/img/champion/"
                   f"splash/{champ}_0.jpg")


def lich_su_gia(so_tran, seed=0):
    ds = []
    for i in range(so_tran):
        ds.append({
            "won": (i + seed) % 5 in (0, 1, 3), "champ": "Braum",
            "k": 4 + (i * 7 + seed) % 11, "d": 3 + (i * 3) % 8,
            "a": 8 + (i * 5 + seed) % 17, "cs": 32 + (i * 9) % 55,
            "damage": 16000 + (i * 1379 + seed * 3000) % 26000,
            "tank": 13000 + (i * 1187) % 22000,
            "gold": 10500 + (i * 613) % 6500,
            "poro": 1 if i % 6 == 0 else 0,
            "snowball": (i * 3 + seed) % 13,
            "match_id": f"VN2_mau{i}", "minutes": 22,
            "items": [], "spells": [], "augments": [], "teammates": [],
        })
    return ds


def tran_gia():
    xanh = [("Minh (mẫu)", "Braum", 8, 4, 21, 28400, 31200),
            ("Bạn A (mẫu)", "Lux", 11, 5, 14, 35600, 14200),
            ("Bạn B (mẫu)", "Ashe", 9, 6, 12, 33100, 12800),
            ("Bạn C (mẫu)", "Jinx", 13, 7, 9, 40200, 11900),
            ("Bạn D (mẫu)", "Thresh", 3, 6, 24, 15800, 22600)]
    do = [("Đối thủ 1 (mẫu)", "Yasuo", 10, 9, 6, 29800, 17400),
          ("Đối thủ 2 (mẫu)", "LeeSin", 7, 10, 11, 22100, 19800),
          ("Đối thủ 3 (mẫu)", "Ahri", 12, 8, 8, 31500, 13100),
          ("Đối thủ 4 (mẫu)", "Vayne", 8, 11, 5, 27600, 11200),
          ("Đối thủ 5 (mẫu)", "Leona", 2, 12, 19, 12400, 28900)]
    ds = []
    for team, doi, won in ((100, xanh, True), (200, do, False)):
        for ten, champ, k, d, a, dmg, tank in doi:
            ds.append({
                "name": ten, "champ": champ, "team_id": team, "won": won,
                "k": k, "d": d, "a": a, "cs": 45 + k * 3, "level": 18,
                "gold": 11800 + k * 420, "damage": dmg, "tank": tank,
                "poro": 1 if champ == "Braum" else 0,
                "snowball": 9 if champ == "Braum" else 3,
                "item_ids": [3031, 3006, 3072, 3036, 3046, 3026],
                "items": [], "augment_ids": [1002, 1015, 1027],
                "augments": ["Lõi #1002", "Lõi #1015", "Lõi #1027"],
                "spell_ids": [4, 32], "spells": ["Tốc biến", "Đánh dấu"],
            })
    dau = ds[0]
    return {"won": True, "champ": "Braum", "k": dau["k"], "d": dau["d"],
            "a": dau["a"], "cs": dau["cs"], "level": 18,
            "gold": dau["gold"], "damage": dau["damage"],
            "tank": dau["tank"], "poro": 1, "snowball": 9,
            "team_id": 100, "match_id": "VN2_mau", "minutes": 24,
            "mode_label": "ARAM", "item_ids": dau["item_ids"],
            "augment_ids": dau["augment_ids"], "participants": ds,
            "items": [], "spells": dau["spells"],
            "augments": dau["augments"], "teammates": []}


def main():
    if not the_anh.HAS_PIL:
        raise SystemExit("Chưa có Pillow: pip install -r requirements.txt")
    ra = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("mau-the-anh")
    ra.mkdir(parents=True, exist_ok=True)

    minh = lich_su_gia(60, seed=1)
    ban = lich_su_gia(45, seed=4)
    icons = {c: icon_tuong(c) for c in
             ("Braum", "Lux", "Ashe", "Jinx", "Thresh", "Yasuo", "LeeSin",
              "Ahri", "Vayne", "Leona")}
    the = {}

    the["01-doi-dau.png"] = the_anh.render_compare(
        {"name": "Minh (mẫu)", "riot_id": "Mau1#VN2", "champ": "Braum",
         "agg": the_anh.aggregate_window(minh, 20)},
        {"name": "Bạn (mẫu)", "riot_id": "Mau2#VN2", "champ": "Lux",
         "agg": the_anh.aggregate_window(ban, 20)}, 20, icons)

    people = [{"name": f"Người mẫu {i + 1}", "recent": lich_su_gia(50, i),
               "champ": champ}
              for i, champ in enumerate(
                  ("Braum", "Lux", "Ashe", "Jinx", "Thresh", "Yasuo"))]
    rows, missing = the_anh.leaderboard_rows(people, "winrate", 20)
    the["02-xep-hang.png"] = the_anh.render_leaderboard(
        rows[:5], "winrate", 20, 0, 2, missing, icons)

    record = tran_gia()
    images = {
        "icons": icons, "splash": splash_tuong("Braum"),
        "items": {i: tai_anh("https://ddragon.leagueoflegends.com/cdn/"
                             f"{DDRAGON}/img/item/{i}.png")
                  for i in record["item_ids"]},
        "augments": {a: tai_anh(f"https://mayhemmeta.com/icons/augments/"
                                f"{a}.png")
                     for a in record["augment_ids"]},
    }
    ten_loi = {1002: "Nhà Phát Minh Đỉnh Chóp", 1015: "Vòng Tròn Tử Thần",
               1027: "Chấn Động"}
    for ten_file, section in (("03-bao-cao-tran.png", "overview"),
                              ("04-mvp-ace.png", "mvp"),
                              ("05-sat-thuong.png", "damage"),
                              ("06-so-sanh-hai-doi.png", "teams"),
                              ("07-loi-nang-cap.png", "augments"),
                              ("08-the-nguoi-choi.png", "player:1")):
        the[ten_file] = the_anh.render_detail(
            record, section, images=images, augment_names=ten_loi,
            owner_name="Minh (mẫu)")

    participants = []
    for i, (ten, champ) in enumerate((
            ("Mau1#VN2", "Braum"), ("Mau2#VN2", "Lux"),
            ("Mau3#VN2", "Ashe"), ("Mau4#VN2", "Jinx"),
            ("Mau5#VN2", "Thresh"), ("Mau6#VN2", "Yasuo"),
            ("Mau7#VN2", "LeeSin"), ("Mau8#VN2", "Ahri"),
            ("Mau9#VN2", "Vayne"), ("Mau10#VN2", "Leona"))):
        participants.append({
            "riot_id": ten, "champ": champ,
            "team_id": 100 if i < 5 else 200,
            "spells": ["Tốc biến", "Đánh dấu"], "level": None,
            "linked_name": "Minh (mẫu)" if i == 0 else ""})
    room = {"game_code": "VN2_mau", "mode": "ARAM", "map": "",
            "clock": "12:34",
            "linked": [{"name": "Minh (mẫu)", "champ": "Braum"},
                       {"name": "Bạn (mẫu)", "champ": "Lux"}],
            "participants": participants}
    the["09-radar.png"] = the_anh.render_radar([room], 0, 1, total_rooms=1)
    splash = {c: splash_tuong(c) for c in icons}
    the["10-snapshot-live.png"] = the_anh.render_live_snapshot(
        room, {"icons": icons, "splash": splash})

    for ten_file, png in the.items():
        (ra / ten_file).write_bytes(png)
        print(ra / ten_file, len(png), "bytes")


if __name__ == "__main__":
    main()
