# Thẻ ảnh + tính số liệu cửa sổ trận cho bot The P-ARAM Mayhem.
#
# Phần tính số (aggregate_window, leaderboard_rows, analyze_match) là hàm
# thuần trên dict trận đã lưu trong hồ sơ, không cần Discord/Riot, test
# được bằng dữ liệu giả. Phần vẽ dùng Pillow nếu máy chạy bot có cài;
# thiếu Pillow thì mọi hàm render_* trả None để bot gửi embed chữ thay
# thế, bot không chết vì thiếu thư viện ảnh.
#
# Bản sắc thẻ: nền cầu băng xanh teal đậm, viền vàng, chấm tuyết — nhận
# diện riêng của The P-ARAM Mayhem. Ảnh tướng/đồ/lõi là ảnh thật do bot
# tải từ Data Dragon / nguồn icon lõi rồi truyền vào, module này không
# tự bịa ảnh; thiếu ảnh thì vẽ ô trống ghi chữ cái đầu.

import io
import os
import random

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    HAS_PIL = True
except Exception:  # thiếu Pillow: bot vẫn chạy, chỉ mất thẻ ảnh
    Image = ImageDraw = ImageFont = ImageFilter = None
    HAS_PIL = False

WINDOWS = (20, 50, 100)

# ---------------------------------------------------------------- số liệu
# Mỗi trận trong hồ sơ là dict "recent" (mới nhất trước). Trường nào trận
# cũ chưa lưu (vàng, poro, cầu tuyết...) thì để None = chưa có dữ liệu,
# tuyệt đối không coi là 0.


def _so(r, khoa):
    """Số của một trường trong trận, None nếu trận cũ chưa lưu trường đó."""
    v = r.get(khoa)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def aggregate_window(recent, window):
    """Cộng dồn tối đa `window` trận gần nhất của một người.

    Trả dict gồm số trận thực tế, thắng, tỉ lệ thắng, K/D/A, KDA và tổng
    sát thương/chống chịu/vàng/hạ gục/hỗ trợ/CS/mũ poro/cầu tuyết.
    Trường nào không trận nào trong cửa sổ có dữ liệu thì tổng là None
    (chưa có dữ liệu); có một phần thì kèm *_known = số trận có dữ liệu
    để thẻ ghi rõ tính trên bao nhiêu trận.
    """
    tran = list(recent or [])[:window]
    agg = {"window": window, "games": len(tran),
           "wins": sum(1 for r in tran if r.get("won"))}
    agg["losses"] = agg["games"] - agg["wins"]
    agg["winrate"] = agg["wins"] / agg["games"] * 100 if agg["games"] else None
    for khoa, truong in (("k", "k"), ("d", "d"), ("a", "a"), ("cs", "cs"),
                         ("damage", "damage"), ("tank", "tank"),
                         ("gold", "gold"), ("poro", "poro"),
                         ("snowball", "snowball")):
        gia_tri = [_so(r, truong) for r in tran]
        co = [v for v in gia_tri if v is not None]
        agg[khoa] = sum(co) if co else None
        agg[khoa + "_known"] = len(co)
    if agg["k"] is not None and agg["a"] is not None and agg["d"] is not None:
        agg["kda"] = (agg["k"] + agg["a"]) / max(agg["d"], 1)
    else:
        agg["kda"] = None
    # kỷ lục 1 trận trong cửa sổ (cho bảng Sát thương)
    for khoa, truong in (("best_damage", "damage"), ("best_tank", "tank")):
        gia_tri = [(_so(r, truong), r.get("champ") or "") for r in tran]
        gia_tri = [(v, c) for v, c in gia_tri if v is not None]
        if gia_tri:
            agg[khoa], agg[khoa + "_champ"] = max(gia_tri)
        else:
            agg[khoa], agg[khoa + "_champ"] = None, ""
    return agg


# Các bảng xếp hạng của /leaderboard: (mã, nhãn menu, cách lấy giá trị).
# Giá trị None = người đó chưa có dữ liệu cho bảng này trong cửa sổ.
def _gia_tri_bang(board, agg):
    if board == "winrate":
        return agg["winrate"]
    if board == "kda":
        return agg["kda"]
    if board == "kills":
        return agg["k"]
    if board == "deaths":      # vua lên bảng = nằm xuống nhiều nhất
        return agg["d"]
    if board == "assists":
        return agg["a"]
    if board == "cs":
        return agg["cs"]
    if board == "gold":
        return agg["gold"]
    if board == "poro":
        return agg["poro"]
    if board == "snowball":
        return agg["snowball"]
    if board == "best_damage":
        return agg["best_damage"]
    if board == "best_tank":
        return agg["best_tank"]
    if board == "total_damage":
        return agg["damage"]
    if board == "total_tank":
        return agg["tank"]
    return None


LEADERBOARDS = [
    ("winrate", "Phong độ · Tỉ lệ thắng"),
    ("kda", "Phong độ · KDA cao nhất"),
    ("kills", "Chỉ số · Tổng hạ gục"),
    ("deaths", "Chỉ số · Vua lên bảng"),
    ("assists", "Chỉ số · Tổng hỗ trợ"),
    ("cs", "Chỉ số · Tổng CS"),
    ("gold", "Chỉ số · Tổng vàng"),
    ("poro", "Chỉ số · Mũ poro / poro nổ"),
    ("snowball", "Chỉ số · Cầu tuyết trúng"),
    ("best_damage", "Sát thương · Kỷ lục gây sát thương"),
    ("best_tank", "Sát thương · Kỷ lục chống chịu"),
    ("total_damage", "Sát thương · Tổng sát thương"),
    ("total_tank", "Sát thương · Tổng chống chịu"),
]
BOARD_LABELS = dict(LEADERBOARDS)


def fmt_so(v):
    """1234567 -> '1.234.567', None -> 'Chưa có dữ liệu'."""
    if v is None:
        return "Chưa có dữ liệu"
    return f"{round(v):,}".replace(",", ".")


def fmt_gia_tri(board, v):
    if v is None:
        return "Chưa có dữ liệu"
    if board == "winrate":
        return f"{v:.1f}%"
    if board == "kda":
        return f"{v:.2f}"
    return fmt_so(v)


def leaderboard_rows(people, board, window):
    """Xếp hạng từ cửa sổ trận gần nhất của từng người.

    people: list dict {"name", "recent", "champ"} — bot đã lọc sẵn chỉ
    người mở stats. Trả (rows, so_nguoi_chua_co_du_lieu); rows đã xếp
    giảm dần, mỗi row có name/value/value_text/sub/champ/games.
    Người chưa có dữ liệu cho bảng này không bị xếp hạng bằng số 0 bịa,
    mà đếm riêng để thẻ ghi rõ.
    """
    rows, thieu = [], 0
    for nguoi in people or []:
        agg = aggregate_window(nguoi.get("recent"), window)
        if not agg["games"]:
            thieu += 1
            continue
        v = _gia_tri_bang(board, agg)
        if v is None:
            thieu += 1
            continue
        sub = f"{agg['games']} trận · thắng {agg['wins']}–{agg['losses']}"
        if board in ("best_damage", "best_tank"):
            tuong = agg.get(board + "_champ") or ""
            if tuong:
                sub += f" · kỷ lục bằng {tuong}"
        elif board == "winrate":
            sub += f" · KDA {agg['kda']:.2f}" if agg["kda"] is not None else ""
        elif board == "kda":
            sub += (f" · {agg['k']}/{agg['d']}/{agg['a']}"
                    if agg["k"] is not None else "")
        rows.append({"name": nguoi.get("name") or "?", "value": v,
                     "value_text": fmt_gia_tri(board, v), "sub": sub,
                     "champ": nguoi.get("champ") or "",
                     "games": agg["games"], "agg": agg})
    rows.sort(key=lambda r: (-r["value"], -r["games"], r["name"].lower()))
    for i, r in enumerate(rows):
        r["rank"] = i + 1
    return rows, thieu


# ------------------------------------------------------- phân tích 1 trận
def participants_of(record):
    """Snapshot 10 người của trận, [] nếu trận cũ chưa lưu snapshot."""
    ds = (record or {}).get("participants")
    if not isinstance(ds, list):
        return []
    return [x for x in ds if isinstance(x, dict)]


def team_totals(participants):
    """Tổng theo đội: {team_id: {damage, tank, gold, k, d, a, cs}}."""
    tong = {}
    for x in participants:
        t = tong.setdefault(x.get("team_id") or 0,
                            {"damage": 0, "tank": 0, "gold": 0,
                             "k": 0, "d": 0, "a": 0, "cs": 0})
        for khoa in t:
            v = _so(x, khoa)
            if v is not None:
                t[khoa] += v
    return tong


def pct_team(value, total):
    """% đóng góp cho đội, None nếu thiếu số liệu để tính."""
    if value is None or not total:
        return None
    return value / total * 100


def player_score(x, totals):
    """Điểm MVP/ACE minh bạch: KDA + % sát thương đội + % chống chịu đội.

    KDA tính (hạ gục + hỗ trợ) / max(nằm xuống, 1), hai phần trăm lấy
    theo tổng đội của chính người đó. Trả (điểm, chi_tiết) để thẻ hiện
    cách tính, không phải con số bí ẩn.
    """
    k, d, a = _so(x, "k") or 0, _so(x, "d") or 0, _so(x, "a") or 0
    kda = (k + a) / max(d, 1)
    tong_doi = totals.get(x.get("team_id") or 0) or {}
    pct_dmg = pct_team(_so(x, "damage"), tong_doi.get("damage")) or 0
    pct_tank = pct_team(_so(x, "tank"), tong_doi.get("tank")) or 0
    diem = kda + pct_dmg / 10 + pct_tank / 10
    return diem, {"kda": kda, "pct_damage": pct_dmg, "pct_tank": pct_tank}


def analyze_match(record):
    """Bóc snapshot trận thành dữ liệu cho menu Phân tích trận đấu.

    Trả None nếu trận cũ chưa có snapshot participants (bot sẽ báo rõ
    phần chưa có thay vì bịa đội hình). Có snapshot thì trả dict:
    participants (kèm score), teams {team_id: [người]}, totals,
    winning_team, mvp (người điểm cao nhất đội thắng), ace (đội thua).
    """
    ds = participants_of(record)
    if not ds:
        return None
    totals = team_totals(ds)
    nguoi = []
    for x in ds:
        y = dict(x)
        y["score"], y["score_detail"] = player_score(x, totals)
        nguoi.append(y)
    teams = {}
    for y in nguoi:
        teams.setdefault(y.get("team_id") or 0, []).append(y)
    thang = next((tid for tid, ds_doi in teams.items()
                  if any(y.get("won") for y in ds_doi)), None)
    mvp = ace = None
    for tid, ds_doi in teams.items():
        nhat = max(ds_doi, key=lambda y: y["score"])
        if tid == thang:
            mvp = nhat
        elif ace is None or nhat["score"] > ace["score"]:
            ace = nhat
    return {"participants": nguoi, "teams": teams, "totals": totals,
            "winning_team": thang, "mvp": mvp, "ace": ace}


# ------------------------------------------------------------------- vẽ thẻ
# Nhận diện riêng: nền cầu băng xanh teal sẫm chuyển dần, chấm tuyết,
# viền vàng mảnh, panel bo góc. Mọi thẻ 1200px ngang cho Discord hiện rõ.

BG_TOP = (7, 24, 38)
BG_BOTTOM = (11, 47, 58)
PANEL = (13, 42, 61)
PANEL_2 = (17, 54, 74)
LINE = (45, 212, 191)
GOLD = (245, 196, 81)
TEXT = (232, 244, 248)
MUTED = (157, 184, 196)
TEAM_BLUE = (56, 189, 248)
TEAM_RED = (251, 113, 133)
WIN = (52, 211, 153)
LOSE = (248, 113, 113)

_FONT_PATHS = [
    os.environ.get("BOT_CARD_FONT", ""),
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
_font_cache = {}


def _font(size, bold=True):
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]
    paths = [p for p in _FONT_PATHS if p]
    if not bold:  # ưu tiên bản thường khi không cần đậm
        paths = sorted(paths, key=lambda p: "Bold" in p or "bd" in p)
    font = None
    for path in paths:
        try:
            font = ImageFont.truetype(path, size)
            break
        except Exception:
            continue
    if font is None:
        try:
            font = ImageFont.load_default(size=size)
        except Exception:
            font = ImageFont.load_default()
    _font_cache[key] = font
    return font


def _canvas(w, h):
    img = Image.new("RGB", (w, h), BG_TOP)
    draw = ImageDraw.Draw(img, "RGBA")
    for y in range(h):  # chuyển màu dọc kiểu mặt cầu băng
        t = y / max(h - 1, 1)
        draw.line([(0, y), (w, y)], fill=tuple(
            round(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t)
            for i in range(3)))
    rng = random.Random(1402)  # tuyết rơi cố định, thẻ nào cũng một kiểu
    for _ in range(w * h // 9000):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(1, 3)
        draw.ellipse([x, y, x + r, y + r], fill=(255, 255, 255, 46))
    draw.rectangle([0, 0, w - 1, 5], fill=GOLD)
    return img, draw


def _panel(draw, box, fill=PANEL, outline=None, radius=18):
    draw.rounded_rectangle(box, radius=radius, fill=fill + (235,),
                           outline=outline, width=2 if outline else 1)


def _text(draw, xy, s, size=28, color=TEXT, bold=True, anchor="la",
          max_w=None):
    s = str(s if s is not None else "")
    font = _font(size, bold)
    if max_w:
        while s and draw.textlength(s, font=font) > max_w:
            s = s[:-2].rstrip() + "…" if len(s) > 2 else ""
            if s.endswith("……"):
                s = s[:-1]
    if "\n" in s:  # vẽ từng dòng, anchor ngang giữ nguyên
        x, y = xy
        buoc = round(size * 1.35)
        rong = 0
        for dong in s.split("\n"):
            draw.text((x, y), dong, font=font, fill=color, anchor=anchor)
            rong = max(rong, draw.textlength(dong, font=font))
            y += buoc
        return rong
    draw.text(xy, s, font=font, fill=color, anchor=anchor)
    return draw.textlength(s, font=font)


def _header(draw, w, title, subtitle=""):
    _text(draw, (44, 30), "THE P-ARAM MAYHEM", 26, GOLD)
    _text(draw, (44, 64), title, 44, TEXT, max_w=w - 88)
    if subtitle:
        _text(draw, (44, 118), subtitle, 25, MUTED, bold=False,
              max_w=w - 88)


def _footer(draw, w, h, s):
    _text(draw, (44, h - 42), s, 20, MUTED, bold=False, max_w=w - 88)


def _paste_cover(img, art, box):
    """Dán ảnh thật phủ kín khung (cắt giữa), art None thì để trống."""
    if art is None:
        return False
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    art = art.convert("RGB")
    scale = max(tw / art.width, th / art.height)
    art = art.resize((max(1, round(art.width * scale)),
                      max(1, round(art.height * scale))))
    left = (art.width - tw) // 2
    top = (art.height - th) // 2
    img.paste(art.crop((left, top, left + tw, top + th)), (x0, y0))
    return True


def _icon(img, draw, art, box, label="", outline=LINE):
    """Icon vuông bo góc; thiếu ảnh thật thì ô chữ cái đầu, không bịa ảnh."""
    x0, y0, x1, y1 = box
    if art is not None:
        _paste_cover(img, art, box)
    else:
        draw.rounded_rectangle(box, radius=10, fill=PANEL_2 + (255,))
        chu = (label or "?").strip()[:1].upper() or "?"
        _text(draw, ((x0 + x1) // 2, (y0 + y1) // 2), chu,
              max(16, (y1 - y0) // 2), MUTED, anchor="mm")
    draw.rounded_rectangle(box, radius=10, outline=outline, width=2)


def _bar(draw, box, frac, color):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=(y1 - y0) // 2, fill=(255, 255, 255, 28))
    if frac and frac > 0:
        draw.rounded_rectangle(
            [x0, y0, x0 + max(y1 - y0, (x1 - x0) * min(frac, 1)), y1],
            radius=(y1 - y0) // 2, fill=color + (255,))


def _png(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def _kda_text(agg):
    if agg.get("k") is None:
        return "Chưa có dữ liệu"
    return f"{agg['k']}/{agg['d']}/{agg['a']}"


# ------------------------------------------------------------ thẻ đối đầu
COMPARE_ROWS = [
    ("damage", "Tổng sát thương"), ("tank", "Tổng chống chịu"),
    ("gold", "Tổng vàng"), ("k", "Hạ gục"), ("a", "Hỗ trợ"),
    ("cs", "CS"), ("poro", "Mũ poro / poro nổ"),
    ("snowball", "Cầu tuyết trúng"),
]


def render_compare(left, right, window, images=None):
    """Thẻ đối đầu hai người theo cửa sổ trận. left/right: dict có
    name, riot_id, champ, agg (từ aggregate_window). images: {champ: PIL}."""
    if not HAS_PIL:
        return None
    images = images or {}
    w, h = 1200, 970
    img, draw = _canvas(w, h)
    _header(draw, w, "Đối đầu trên cầu băng",
            f"Tính trên {window} trận gần nhất của mỗi người")
    cot = [(44, left, TEAM_BLUE), (616, right, TEAM_RED)]
    for x, nguoi, mau in cot:
        agg = nguoi["agg"]
        _panel(draw, [x, 168, x + 540, 404], outline=mau)
        _icon(img, draw, images.get(nguoi.get("champ")),
              [x + 28, 196, x + 132, 300], nguoi.get("champ") or "?", mau)
        _text(draw, (x + 156, 196), nguoi.get("name") or "?", 38,
              max_w=356)
        _text(draw, (x + 156, 244), nguoi.get("riot_id") or "Chưa liên kết",
              24, MUTED, bold=False, max_w=356)
        _text(draw, (x + 156, 280),
              f"{agg['games']} trận thực tế · thắng {agg['wins']}–{agg['losses']}",
              24, MUTED, bold=False, max_w=356)
        wr = f"{agg['winrate']:.1f}%" if agg["winrate"] is not None else "—"
        kda = f"{agg['kda']:.2f}" if agg["kda"] is not None else "—"
        _text(draw, (x + 28, 322), f"Tỉ lệ thắng {wr}", 30, mau)
        _text(draw, (x + 290, 322), f"KDA {kda}", 30, mau)
        _text(draw, (x + 28, 362), f"K/D/A {_kda_text(agg)}", 24, MUTED,
              bold=False)
    _text(draw, (w // 2, 286), "VS", 44, GOLD, anchor="mm")
    y = 424
    for khoa, nhan in COMPARE_ROWS:
        v1, v2 = left["agg"].get(khoa), right["agg"].get(khoa)
        _text(draw, (w // 2, y), nhan, 23, MUTED, anchor="ma")
        tong = (v1 or 0) + (v2 or 0)
        _text(draw, (44, y + 28), fmt_so(v1), 26, TEAM_BLUE)
        _text(draw, (w - 44, y + 28), fmt_so(v2), 26, TEAM_RED, anchor="ra")
        if v1 is None or v2 is None or not tong:
            _bar(draw, [300, y + 32, 900, y + 52], 0, MUTED)
        else:
            _bar(draw, [300, y + 32, 900, y + 52], 1, TEAM_RED)
            _bar(draw, [300, y + 32, 900, y + 52], v1 / tong, TEAM_BLUE)
        y += 60
    _footer(draw, w, h, "Số liệu từ các trận bot đã track · trường Riot "
                        "chưa trả thì ghi chưa có dữ liệu")
    return _png(img)


# --------------------------------------------------------- thẻ xếp hạng
def render_leaderboard(rows, board, window, page, total_pages, missing=0,
                       images=None):
    """Thẻ top 5 một trang của một bảng xếp hạng."""
    if not HAS_PIL:
        return None
    images = images or {}
    w, h = 1200, 800
    img, draw = _canvas(w, h)
    _header(draw, w, BOARD_LABELS.get(board, "Bảng xếp hạng"),
            f"Tính trên {window} trận gần nhất của từng người · "
            f"trang {page + 1}/{max(total_pages, 1)}")
    if not rows:
        _panel(draw, [44, 190, w - 44, 420])
        _text(draw, (w // 2, 260), "Chưa có dữ liệu cho bảng này", 36,
              anchor="ma")
        _text(draw, (w // 2, 320),
              "Chưa ai mở stats có số liệu trong cửa sổ đã chọn, "
              "bot không tự chế số.", 25, MUTED, bold=False, anchor="ma")
    y = 190
    for r in rows[:5]:
        mau = GOLD if r["rank"] == 1 else LINE
        _panel(draw, [44, y, w - 44, y + 104],
               outline=mau if r["rank"] <= 3 else None)
        _text(draw, (84, y + 52), str(r["rank"]), 44,
              GOLD if r["rank"] == 1 else TEXT, anchor="mm")
        _icon(img, draw, images.get(r.get("champ")),
              [140, y + 14, 216, y + 90], r.get("champ") or "?", mau)
        _text(draw, (240, y + 16), r["name"], 34, max_w=560)
        _text(draw, (240, y + 60), r["sub"], 23, MUTED, bold=False,
              max_w=640)
        _text(draw, (w - 76, y + 30), r["value_text"], 40, mau, anchor="ra")
        y += 118
    ghi = "Chỉ xếp người đã đủ 25 game + liên kết Riot ID"
    if missing:
        ghi += f" · {missing} người chưa có dữ liệu cho bảng/cửa sổ này"
    _footer(draw, w, h, ghi)
    return _png(img)


# ------------------------------------------------- thẻ báo cáo sau trận
DETAIL_SECTIONS = [
    ("overview", "Tổng quan"), ("mvp", "MVP & ACE"),
    ("damage", "Sát thương gây ra"), ("tank", "Sát thương gánh chịu"),
    ("gold", "Vàng kiếm được"), ("teams", "So sánh hai đội"),
    ("augments", "Lõi nâng cấp"),
]
SECTION_LABELS = dict(DETAIL_SECTIONS)


def _focus_of(record, analysis, focus):
    """Người được soi trên thẻ: focus là dict participant hoặc None
    (mặc định người chủ hồ sơ — bot truyền sẵn nếu tìm thấy)."""
    if focus:
        return focus
    if analysis:
        return analysis["mvp"] or analysis["participants"][0]
    return {
        "name": record.get("_owner") or "", "champ": record.get("champ") or "",
        "won": record.get("won"), "k": record.get("k"), "d": record.get("d"),
        "a": record.get("a"), "cs": record.get("cs"),
        "level": record.get("level"), "gold": record.get("gold"),
        "damage": record.get("damage"), "tank": record.get("tank"),
        "item_ids": record.get("item_ids") or [],
        "augment_ids": record.get("augment_ids") or [],
        "augments": record.get("augments") or [],
        "team_id": record.get("team_id"),
    }


def _team_name(team_id, winning_team):
    if winning_team is not None and team_id == winning_team:
        return "Đội thắng"
    if winning_team is not None:
        return "Đội thua"
    return f"Đội {team_id}"


def _player_row(img, draw, x, y, wdt, nguoi, images, mau, focus=False):
    _panel(draw, [x, y, x + wdt, y + 62],
           fill=PANEL_2 if focus else PANEL, outline=GOLD if focus else None,
           radius=12)
    _icon(img, draw, (images.get("icons") or {}).get(nguoi.get("champ")),
          [x + 10, y + 7, x + 58, y + 55], nguoi.get("champ") or "?", mau)
    ten = nguoi.get("name") or "?"
    if nguoi.get("linked_name"):
        ten += f"  • {nguoi['linked_name']}"
    _text(draw, (x + 70, y + 6), ten, 23, max_w=wdt - 210)
    _text(draw, (x + 70, y + 34),
          f"{nguoi.get('champ') or '—'}"
          + (f" · cấp {nguoi['level']}" if nguoi.get("level") else ""),
          20, MUTED, bold=False, max_w=wdt - 210)
    _text(draw, (x + wdt - 16, y + 8),
          f"{nguoi.get('k') if nguoi.get('k') is not None else '—'}/"
          f"{nguoi.get('d') if nguoi.get('d') is not None else '—'}/"
          f"{nguoi.get('a') if nguoi.get('a') is not None else '—'}",
          26, anchor="ra")
    _text(draw, (x + wdt - 16, y + 38), f"{fmt_so(nguoi.get('cs'))} CS",
          19, MUTED, bold=False, anchor="ra")


def _items_augments(img, draw, x, y, nguoi, images, augment_names):
    """Hàng icon trang bị thật + lõi (tên tiếng Việt, icon nếu có)."""
    _text(draw, (x, y), "Trang bị", 22, MUTED)
    ix = x
    item_ids = nguoi.get("item_ids") or []
    if not item_ids:
        _text(draw, (ix, y + 34), "Chưa có dữ liệu trang bị", 22, MUTED,
              bold=False)
    for iid in item_ids[:7]:
        _icon(img, draw, (images.get("items") or {}).get(iid),
              [ix, y + 32, ix + 54, y + 86], "#", GOLD)
        ix += 62
    ay = y + 104
    _text(draw, (x, ay), "Lõi nâng cấp", 22, MUTED)
    aug_ids = nguoi.get("augment_ids") or []
    ten_loi = nguoi.get("augments") or []
    if not aug_ids and not ten_loi:
        _text(draw, (x, ay + 34), "Chưa có dữ liệu lõi (trận ARAM thường "
              "hoặc Riot chưa trả)", 22, MUTED, bold=False, max_w=520)
        return
    dong = []
    if aug_ids:
        for aid in aug_ids:
            dong.append((aid, (augment_names or {}).get(aid)
                         or f"Lõi #{aid}"))
    else:
        dong = [(None, t) for t in ten_loi]
    for i, (aid, ten) in enumerate(dong[:6]):
        yy = ay + 32 + i * 40
        _icon(img, draw, (images.get("augments") or {}).get(aid),
              [x, yy, x + 34, yy + 34], "L", LINE)
        _text(draw, (x + 46, yy + 4), ten, 23, max_w=470)


def render_detail(record, section="overview", focus=None, images=None,
                  augment_names=None, owner_name=""):
    """Thẻ post-game / phân tích trận. Trận cũ thiếu snapshot thì thẻ
    tổng quan chỉ hiện số của chủ hồ sơ và ghi rõ phần chưa có."""
    if not HAS_PIL:
        return None
    images = images or {}
    record = dict(record or {})
    record["_owner"] = owner_name
    analysis = analyze_match(record)
    nguoi = _focus_of(record, analysis, focus)
    w, h = 1200, 1130 if section in ("overview",) or \
        section.startswith("player:") else 900
    img, draw = _canvas(w, h)
    mode = record.get("mode_label") or "ARAM"
    thang = bool(nguoi.get("won")) if nguoi.get("won") is not None \
        else bool(record.get("won"))
    tieu_de = SECTION_LABELS.get(section, "Tổng quan")
    if section.startswith("player:"):
        tieu_de = f"Thẻ người chơi · {nguoi.get('name') or '?'}"
        section = "overview"
    _header(draw, w, f"Báo cáo sau trận · {tieu_de}",
            f"{mode} · mã trận {record.get('match_id') or 'chưa có'} · "
            f"{record.get('minutes') or '—'} phút · "
            f"{'Thắng' if thang else 'Thua'}")
    if analysis is None and section != "overview":
        _panel(draw, [44, 200, w - 44, 460])
        _text(draw, (w // 2, 260), "Phần này chưa có dữ liệu", 38, anchor="ma")
        _text(draw, (w // 2, 330),
              "Trận này được track trước khi bot lưu snapshot đủ 10 người,\n"
              "nên chưa phân tích đội/MVP được. Trận mới track từ nay sẽ có đủ.",
              26, MUTED, bold=False, anchor="ma")
        _footer(draw, w, h, "Bot chỉ hiện số Riot đã trả, không tự chế")
        return _png(img)

    if section == "overview":
        # cột trái: splash tướng thật của người được soi + chỉ số chính
        _panel(draw, [44, 168, 560, h - 48], outline=WIN if thang else LOSE)
        co_splash = _paste_cover(img, images.get("splash"),
                                 [60, 184, 544, 460])
        if not co_splash:
            _icon(img, draw, (images.get("icons") or {}).get(
                nguoi.get("champ")), [196, 220, 408, 432],
                nguoi.get("champ") or "?", GOLD)
        _text(draw, (72, 476), nguoi.get("name") or owner_name or "?", 36,
              max_w=460)
        _text(draw, (72, 522),
              f"{nguoi.get('champ') or '—'}"
              + (f" · cấp {nguoi['level']}" if nguoi.get("level") else "")
              + f" · {'Đội thắng' if thang else 'Đội thua'}",
              25, MUTED, bold=False, max_w=460)
        totals = (analysis or {}).get("totals", {}).get(
            nguoi.get("team_id") or 0, {}) if analysis else {}
        dong_so = [
            ("K/D/A", f"{nguoi.get('k') if nguoi.get('k') is not None else '—'}"
                      f"/{nguoi.get('d') if nguoi.get('d') is not None else '—'}"
                      f"/{nguoi.get('a') if nguoi.get('a') is not None else '—'}"),
            ("CS", fmt_so(nguoi.get("cs"))),
        ]
        for khoa, nhan in (("damage", "Sát thương"), ("tank", "Chống chịu"),
                           ("gold", "Vàng")):
            v = nguoi.get(khoa)
            pct = pct_team(v, totals.get(khoa)) if totals else None
            dong_so.append((nhan, fmt_so(v) + (f" ({pct:.1f}% đội)"
                                               if pct is not None else "")))
        y = 566
        for nhan, gia in dong_so:
            _text(draw, (72, y), nhan, 24, MUTED, bold=False)
            _text(draw, (532, y), gia, 26, anchor="ra")
            y += 38
        poro, tuyet = nguoi.get("poro"), nguoi.get("snowball")
        _text(draw, (72, y + 2),
              f"Mũ poro/poro nổ: {fmt_so(poro)} · Cầu tuyết trúng: "
              f"{fmt_so(tuyet)}", 22, MUTED, bold=False, max_w=460)
        # trang bị icon thật + lõi tên tiếng Việt kèm icon của người soi
        _items_augments(img, draw, 72, y + 40, nguoi, images,
                        augment_names)
        # cột phải: hai đội, hoặc trang bị/lõi nếu trận cũ thiếu snapshot
        if analysis:
            y = 168
            for tid in sorted(analysis["teams"],
                              key=lambda t: t != analysis["winning_team"]):
                mau = TEAM_BLUE if tid == analysis["winning_team"] \
                    else TEAM_RED
                _text(draw, (596, y),
                      _team_name(tid, analysis["winning_team"]), 28, mau)
                y += 42
                for x in analysis["teams"][tid][:5]:
                    _player_row(img, draw, 596, y, 560, x, images, mau,
                                focus=(x is nguoi or
                                       (x.get("name") == nguoi.get("name")
                                        and x.get("champ")
                                        == nguoi.get("champ"))))
                    y += 70
                y += 14
        else:
            _panel(draw, [596, 168, w - 44, h - 48])
            _text(draw, (624, 192),
                  "Trận cũ chưa lưu snapshot 10 người — phần đội hình, "
                  "MVP/ACE và % tổng đội chưa có dữ liệu.", 24, GOLD,
                  bold=False, max_w=500)
            _items_augments(img, draw, 624, 300, nguoi, images,
                            augment_names)
        _footer(draw, w, h, "Ảnh tướng: Data Dragon (Riot) · chọn mục "
                            "Phân tích trận đấu ở menu dưới")
        return _png(img)

    if section == "mvp":
        for x, nhan, nguoi_x, mau in (
                (44, "MVP · đội thắng", analysis["mvp"], GOLD),
                (616, "ACE · đội thua", analysis["ace"], TEAM_RED)):
            _panel(draw, [x, 190, x + 540, 760], outline=mau)
            if nguoi_x is None:
                _text(draw, (x + 28, 230), f"{nhan}: chưa có dữ liệu", 28)
                continue
            _text(draw, (x + 28, 218), nhan, 30, mau)
            _icon(img, draw, (images.get("icons") or {}).get(
                nguoi_x.get("champ")), [x + 28, 268, x + 156, 396],
                nguoi_x.get("champ") or "?", mau)
            _text(draw, (x + 180, 268), nguoi_x.get("name") or "?", 34,
                  max_w=330)
            _text(draw, (x + 180, 314),
                  f"{nguoi_x.get('champ') or '—'} · "
                  f"{nguoi_x.get('k')}/{nguoi_x.get('d')}/{nguoi_x.get('a')}",
                  25, MUTED, bold=False, max_w=330)
            chi = nguoi_x["score_detail"]
            dong = [("Điểm", f"{nguoi_x['score']:.2f}"),
                    ("KDA", f"{chi['kda']:.2f}"),
                    ("% sát thương đội", f"{chi['pct_damage']:.1f}%"),
                    ("% chống chịu đội", f"{chi['pct_tank']:.1f}%"),
                    ("Vàng", fmt_so(nguoi_x.get("gold"))),
                    ("CS", fmt_so(nguoi_x.get("cs")))]
            y = 440
            for nhan_d, gia in dong:
                _text(draw, (x + 28, y), nhan_d, 25, MUTED, bold=False)
                _text(draw, (x + 512, y), gia, 27, anchor="ra")
                y += 46
        _footer(draw, w, h, "Điểm = KDA + % sát thương đội/10 + "
                            "% chống chịu đội/10, tính từ số Riot trả")
        return _png(img)

    if section in ("damage", "tank", "gold"):
        ds = sorted(analysis["participants"],
                    key=lambda x: -(_so(x, section) or 0))
        lon_nhat = max((_so(x, section) or 0) for x in ds) or 1
        y = 190
        for x in ds[:10]:
            mau = TEAM_BLUE if x.get("team_id") == analysis["winning_team"] \
                else TEAM_RED
            tong_doi = analysis["totals"].get(x.get("team_id") or 0, {})
            pct = pct_team(_so(x, section), tong_doi.get(section))
            _icon(img, draw, (images.get("icons") or {}).get(x.get("champ")),
                  [44, y, 100, y + 56], x.get("champ") or "?", mau)
            _text(draw, (116, y + 2), x.get("name") or "?", 25, max_w=330)
            _text(draw, (116, y + 32),
                  f"{x.get('champ') or '—'} · {x.get('k')}/{x.get('d')}/"
                  f"{x.get('a')}", 20, MUTED, bold=False, max_w=330)
            _bar(draw, [470, y + 12, 920, y + 40],
                 (_so(x, section) or 0) / lon_nhat, mau)
            _text(draw, (w - 44, y + 8),
                  fmt_so(_so(x, section))
                  + (f" · {pct:.1f}% đội" if pct is not None else ""),
                  25, anchor="ra")
            y += 66
        _footer(draw, w, h, "Xanh: đội thắng · Đỏ: đội thua · "
                            "% tính trên tổng đội của người đó")
        return _png(img)

    if section == "teams":
        tids = sorted(analysis["teams"],
                      key=lambda t: t != analysis["winning_team"])
        y = 220
        for khoa, nhan in (("k", "Hạ gục"), ("d", "Nằm xuống"),
                           ("a", "Hỗ trợ"), ("damage", "Sát thương"),
                           ("tank", "Chống chịu"), ("gold", "Vàng"),
                           ("cs", "CS")):
            gia = [analysis["totals"].get(t, {}).get(khoa, 0) for t in tids]
            _text(draw, (w // 2, y), nhan, 26, MUTED, anchor="ma")
            _text(draw, (44, y), fmt_so(gia[0]), 30, TEAM_BLUE)
            if len(gia) > 1:
                _text(draw, (w - 44, y), fmt_so(gia[1]), 30, TEAM_RED,
                      anchor="ra")
            tong = sum(gia)
            _bar(draw, [320, y + 6, 880, y + 32], 1, TEAM_RED)
            if tong:
                _bar(draw, [320, y + 6, 880, y + 32], gia[0] / tong,
                     TEAM_BLUE)
            y += 74
        _text(draw, (44, 176), "Đội thắng", 28, TEAM_BLUE)
        _text(draw, (w - 44, 176), "Đội thua", 28, TEAM_RED, anchor="ra")
        _footer(draw, w, h, "Tổng cộng từ snapshot 10 người của trận")
        return _png(img)

    if section == "augments":
        y = 190
        co_loi = False
        for tid in sorted(analysis["teams"],
                          key=lambda t: t != analysis["winning_team"]):
            mau = TEAM_BLUE if tid == analysis["winning_team"] else TEAM_RED
            _text(draw, (44, y), _team_name(tid, analysis["winning_team"]),
                  28, mau)
            y += 44
            for x in analysis["teams"][tid][:5]:
                _icon(img, draw, (images.get("icons") or {}).get(
                    x.get("champ")), [44, y, 96, y + 52],
                    x.get("champ") or "?", mau)
                _text(draw, (112, y + 8), x.get("name") or "?", 25,
                      max_w=300)
                aug_ids = x.get("augment_ids") or []
                ten = [((augment_names or {}).get(a) or f"Lõi #{a}")
                       for a in aug_ids] or list(x.get("augments") or [])
                if ten:
                    co_loi = True
                _text(draw, (440, y + 8),
                      " · ".join(ten) if ten else "Chưa có dữ liệu lõi",
                      24, TEXT if ten else MUTED, bold=bool(ten),
                      max_w=w - 484)
                y += 62
            y += 16
        if not co_loi:
            _text(draw, (44, y + 10),
                  "Trận này Riot không trả lõi (ARAM thường) hoặc chưa "
                  "track được lõi Mayhem.", 25, GOLD, bold=False)
        _footer(draw, w, h, "Tên lõi tiếng Việt từ dữ liệu game "
                            "(CommunityDragon), thiếu thì hiện Lõi #id")
        return _png(img)

    return None


# ------------------------------------------------------ thẻ radar / live
def render_radar(rooms, page, total_pages, images=None,
                 total_rooms=None):
    """Thẻ danh sách phòng live. rooms: list dict game_code/mode/map/
    clock/linked[{name,champ}]/players."""
    if not HAS_PIL:
        return None
    images = images or {}
    w, h = 1200, 860
    img, draw = _canvas(w, h)
    _header(draw, w, "Radar phòng đang chơi",
            f"{total_rooms if total_rooms is not None else len(rooms)} "
            f"phòng đang có người của đội · "
            f"trang {page + 1}/{max(total_pages, 1)}")
    if not rooms:
        _panel(draw, [44, 200, w - 44, 440])
        _text(draw, (w // 2, 270), "Chưa thấy phòng nào đang chơi", 36,
              anchor="ma")
        _text(draw, (w // 2, 340),
              "Ai đã liên kết Riot ID lên cầu là radar tự hiện ở đây.",
              25, MUTED, bold=False, anchor="ma")
    y = 190
    for phong in rooms[:4]:
        _panel(draw, [44, y, w - 44, y + 150], outline=LINE)
        _text(draw, (76, y + 18),
              f"{phong.get('mode') or 'ARAM'} · {phong.get('game_code') or ''}",
              32, max_w=700)
        _text(draw, (w - 76, y + 18), phong.get("clock") or "Đang xác minh",
              30, GOLD, anchor="ra")
        _text(draw, (76, y + 62),
              phong.get("map") or "Chưa rõ cầu nào trong ba map ARAM",
              23, MUTED, bold=False, max_w=700)
        linked = phong.get("linked") or []
        dong = " · ".join(
            f"• {x.get('name') or '?'} ({x.get('champ') or '—'})"
            for x in linked) or "Chưa xác định người đã liên kết"
        _text(draw, (76, y + 100), dong, 25, max_w=w - 152)
        y += 166
    _footer(draw, w, h, "Chọn một trận ở menu dưới để chụp snapshot hai đội")
    return _png(img)


def render_live_snapshot(room, images=None):
    """Snapshot hai đội 5v5 của trận đang chơi từ spectator-v5.
    room: game_code/mode/map/clock/participants[{riot_id,champ,team_id,
    spells,level,linked_name}]. Cấp tài khoản chỉ hiện nếu spectator
    thật sự trả trường đó (level khác None)."""
    if not HAS_PIL:
        return None
    images = images or {}
    w, h = 1200, 940
    img, draw = _canvas(w, h)
    _header(draw, w, f"Snapshot trận đấu · {room.get('game_code') or ''}",
            f"{room.get('mode') or 'ARAM'} · "
            f"{room.get('map') or 'Chưa rõ cầu nào'} · "
            f"đồng hồ trận {room.get('clock') or 'Đang xác minh'}")
    ds = room.get("participants") or []
    teams = {}
    for x in ds:
        teams.setdefault(x.get("team_id") or 0, []).append(x)
    tids = sorted(teams)
    for cot, tid in enumerate(tids[:2]):
        x0 = 44 + cot * 572
        mau = TEAM_BLUE if cot == 0 else TEAM_RED
        _text(draw, (x0, 168), f"Đội {'Xanh' if cot == 0 else 'Đỏ'}",
              30, mau)
        y = 214
        for nguoi in teams[tid][:5]:
            linked = bool(nguoi.get("linked_name"))
            _panel(draw, [x0, y, x0 + 540, y + 124],
                   outline=GOLD if linked else mau)
            splash = (images.get("splash") or {}).get(nguoi.get("champ"))
            if splash is not None:
                _paste_cover(img, splash, [x0 + 12, y + 12, x0 + 172, y + 112])
                draw.rounded_rectangle([x0 + 12, y + 12, x0 + 172, y + 112],
                                       radius=12, outline=mau, width=2)
            else:
                _icon(img, draw, (images.get("icons") or {}).get(
                    nguoi.get("champ")), [x0 + 12, y + 12, x0 + 112, y + 112],
                    nguoi.get("champ") or "?", mau)
            tx = x0 + 188
            ten = nguoi.get("riot_id") or "Chưa rõ Riot ID"
            if linked:
                ten += "  • đội mình"
            _text(draw, (tx, y + 14), ten, 27,
                  GOLD if linked else TEXT, max_w=330)
            dong2 = nguoi.get("champ") or "Chưa rõ tướng"
            if nguoi.get("level") is not None:
                dong2 += f" · cấp tài khoản {nguoi['level']}"
            _text(draw, (tx, y + 52), dong2, 23, MUTED, bold=False,
                  max_w=330)
            phep = " · ".join(nguoi.get("spells") or []) \
                or "Chưa có dữ liệu phép bổ trợ"
            _text(draw, (tx, y + 84), phep, 22, MUTED, bold=False, max_w=330)
            y += 138
    if not ds:
        _panel(draw, [44, 220, w - 44, 460])
        _text(draw, (w // 2, 300), "Chưa có dữ liệu hai đội", 36, anchor="ma")
        _text(draw, (w // 2, 370),
              "Spectator chưa trả danh sách người chơi của trận này.",
              25, MUTED, bold=False, anchor="ma")
    _footer(draw, w, h, "• người của đội mình đã liên kết · ảnh tướng: "
                        "Data Dragon (Riot) · dữ liệu spectator-v5")
    return _png(img)
