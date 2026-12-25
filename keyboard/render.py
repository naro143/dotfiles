#!/usr/bin/env python3
"""Kinesis Advantage360 と Orca echo のキーマップ画像を作る。

usage: python3 render.py   (requires rsvg-convert: brew install librsvg)
"""
import subprocess
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
P, K = 70, 64  # key pitch / key size
FONT = "Hiragino Sans, Helvetica Neue, Arial Unicode MS, sans-serif"

# "" = 割り当てなし / "▽" = 下のレイヤーのまま。列は図の左から右の順
FN_L = [["▽", "1", "2", "3", "4", "5"],
        ["▽", "`", "\\", "[", "]", "/"],
        ["▽", "&", "_", "(", ")", "="]]
FN_R = [["6", "7", "8", "9", "0", "▽"],
        ["←", "↓", "↑", "→", "*", "▽"]]
F_L = [["", "F1", "F2", "F3", "F4", "F5"], ["", "F11", "F12", "", "", ""]]
F_R = [["F6", "F7", "F8", "F9", "F10", ""], [""] * 6]
SHOTS = ["", "", "", "⌘⇧4|範囲撮影", "⌘⇧5|撮影メニュー", ""]

ORCA = [
    ("ベース", dict(
        L=[["Esc", *"QWERT"], ["=", *"ASDFG"], ["Fn", *"ZXCVB"],
           ["F層", "⌥", "⇧", "⌘|単押し 英数", "Space"]],
        R=[[*"YUIOP", "`"], [*"HJKL;", "-"], ["N", "M", ",", ".", "'", "Fn"],
           [None, "Enter", "⌘|単押し かな", "⇧", "⌥", "F層"]],
        LI="Ctrl", RI="Ctrl", LT="⌫", W="縦スクロール",
        LP=("縦スクロール",), RP=("上: Ctrl+←", "下: Ctrl+→"),
        # 同時押し: (左右, 段, 左側のキーの列, 働き)
        COMBO=[("L", 1, 2, "tmux"), ("L", 1, 3, "画面一覧"), ("R", 1, 1, "左クリック"), ("R", 1, 2, "右クリック")])),
    ("Fn(左右の端の3段目を押している間)", dict(
        L=[["", *FN_L[0][1:]], ["Tab", "/", "\\", "[", "]", ""],
           ["Fn", *[""] * 5], ["", *["▽"] * 4]],
        R=[[*FN_R[0][:5], ""], ["", "←", "↓", "↑", "→", "Tab"],
           [*[""] * 5, "Fn"], [None, *["▽"] * 4, ""]],
        LI="▽", RI="▽", LT="▽", W="横スクロール")),
    ("F層(左右の下端を押している間・低頻度)", dict(
        L=[*F_L, [*[""] * 5, "電池|残量を表示"], ["F層"] + ["▽"] * 4],
        R=[F_R[0], ["BT1", "BT2", "BT3", "", "", ""], SHOTS,
           [None, "▽", "▽", "▽", "▽", "F層"]],
        LI="▽", RI="▽", LT="▽", W="音量")),
]

E5 = [""] * 6
B, FN, FL = (d for _, d in ORCA)  # 親指とボール以外は Orca echo と同じ
KINESIS = [
    ("ベース", dict(
        L=[E5, *B["L"][:3], ["F層", "⌥", "⇧", "", ""]],
        R=[E5, *B["R"][:3], [None, "", "", "⇧", "⌥", "F層"]],
        LI=["Mod|本体の設定", "", ""], RI=["Mod|本体の設定", "", ""],
        LT=["", "Ctrl", "Space", "⌫", "", "⌘|単押し 英数"],
        RT=["", "Ctrl", "Enter", "", "", "⌘|単押し かな"])),
    (ORCA[1][0], dict(
        L=[E5, *FN["L"]], R=[E5, *FN["R"]],
        LI=["▽", "", ""], RI=["▽", "", ""],
        LT=["▽"] * 6, RT=["▽"] * 6)),
    (ORCA[2][0], dict(
        L=[E5, *FL["L"][:2], E5, FL["L"][3]], R=[E5, *FL["R"]],  # 電池は Mod 層
        LI=["▽", "", ""], RI=["▽", "", ""],
        LT=["▽"] * 6, RT=["▽"] * 6)),
    # 版・ライトは標準のまま（公式 V3.0 の adv360.keymap より。電池残量は実機では RGB_MEFS_CMD 5 の表示）
    ("Mod(左右の上内側を押している間・本体の設定用)", dict(
        L=[E5, E5, ["解除|Studio Unlock", "", "", "", "", "BT消去|ペアリング"],
           ["", "", "", "", "版|番号を入力", ""], ["書込|Bootloader", *[""] * 4]],
        R=[E5, E5, E5, E5, [None, *[""] * 4, "書込|Bootloader"]],
        LI=["Mod", "", ""], RI=["Mod", "", ""],
        LT=["", "", "電池|残量を表示", "LED|状態ランプ", "", ""], RT=["", "", "ライト|点灯/消灯", "", "明るく|バックライト", "暗く|バックライト"])),
]

COLORS = {  # fill, stroke
    "mod": ("#d7e8ff", "#5b8fd0"), "layer": ("#e7dbff", "#8a66cc"),
    "edit": ("#ffe3c2", "#d98a2b"), "mouse": ("#cfeedd", "#3f9b6c"),
    "key": ("#ffffff", "#b9bec7"), "off": ("#eceef1", "#dadde2"),
}


def kind(s):
    s = s.split("|")[0]
    if s in ("", "▽"):
        return "off"
    if s in ("⌘", "⇧", "⌥", "Ctrl"):
        return "mod"
    if s in ("Fn", "F層", "Mod"):
        return "layer"
    if s in ("Space", "Enter", "⌫", "Del", "Esc", "Tab"):
        return "edit"
    return "mouse" if "クリック" in s else "key"


def text(x, y, s, size, color="#1f2430", anchor="middle", weight=600):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')


def key(cx, cy, s, w=K, h=K, rot=0):
    fill, stroke = COLORS[kind(s)]
    main, _, sub = s.partition("|")
    n = sum(2 if ord(c) > 0x2FFF else 1 for c in main)
    size = 24 if n <= 1 else 20 if n <= 3 else 16 if n <= 5 else 12 if n <= 8 else 11
    color = "#a5abb5" if main == "▽" else "#1f2430"
    dy = -3 if sub else 0
    out = [f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot})">',
           f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="8" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>',
           text(0, dy + size * .36, main, 15 if main == "▽" else size, color)]
    if sub:
        out.append(text(0, 23, sub, 9, "#4b5262", weight=400))
    return "".join(out) + "</g>"


def orca(d, oy):
    out, L0, R0 = [], 110, 800
    stag_l, stag_r = [26, 26, 8, 0, 8, 17], [17, 8, 0, 8, 26, 26]
    for r, row in enumerate(d["L"]):
        out += [key(L0 + c * P, oy + r * P + stag_l[c], s) for c, s in enumerate(row)]
    for r, row in enumerate(d["R"]):
        out += [key(R0 + c * P, oy + r * P + stag_r[c], s)
                for c, s in enumerate(row) if s is not None]
    for side, r, c, s in d.get("COMBO", ()):  # 2つのキーにまたがる印
        x0, stag = (L0, stag_l) if side == "L" else (R0, stag_r)
        x, y = x0 + (c + .5) * P, oy + r * P + (stag[c] + stag[c + 1]) / 2 + 22
        out.append(f'<rect x="{x-29}" y="{y-8}" width="58" height="16" rx="8" '
                   f'fill="#cfeedd" stroke="#3f9b6c"/>')
        out.append(text(x, y + 3.5, s, 9.5))
    out.append(key(L0 + 6 * P, oy + 2 * P + 30, d["LI"]))
    out.append(key(R0 - P, oy + 2 * P + 30, d["RI"]))
    out.append(key(L0 + 5 * P + 12, oy + 3 * P + 36, d["LT"], rot=28))
    # scroll pads, wheel, ball
    for x, lab in ((L0 + 6 * P, d.get("LP", ("無効",))), (R0 - P, d.get("RP", ("無効",)))):
        out.append(f'<rect x="{x-32}" y="{oy-20}" width="64" height="140" rx="8" fill="none" '
                   f'stroke="#9aa1ad" stroke-dasharray="4 4"/>')
        out.append(text(x, oy + 40, "パッド", 11, "#5c6370"))
        out += [text(x, oy + 58 + i * 15, t, 10, "#5c6370", weight=400) for i, t in enumerate(lab)]
    wx, wy = L0 + 6 * P + 16, oy + 3 * P + 66
    out.append(f'<rect x="{wx-30}" y="{wy-13}" width="60" height="26" rx="13" fill="#dfe3e8" '
               f'stroke="#9aa1ad" transform="rotate(28 {wx} {wy})"/>')
    out.append(text(wx, wy + 42, "ホイール " + d["W"], 10, "#5c6370", weight=400))
    bx, by = R0 - 22, oy + 3 * P + 46
    out.append(f'<circle cx="{bx}" cy="{by}" r="31" fill="#cfeedd" stroke="#3f9b6c" stroke-width="2"/>')
    out.append(text(bx, by + 5, "ボール", 13))
    return "".join(out)


def kinesis(d, oy):
    out, L0, R0 = [], 70, 890
    stag_l, stag_r = [18, 18, 0, 0, 0, 0], [0, 0, 0, 0, 18, 18]
    for r, row in enumerate(d["L"]):
        out += [key(L0 + c * P, oy + r * P + stag_l[c], s) for c, s in enumerate(row)]
    for r, row in enumerate(d["R"]):
        out += [key(R0 + c * P, oy + r * P + stag_r[c], s)
                for c, s in enumerate(row) if s is not None]
    for r in range(3):
        out.append(key(L0 + 6 * P, oy + r * P, d["LI"][r]))
        out.append(key(R0 - P, oy + r * P, d["RI"][r]))
    # thumb clusters: 上段2つ, 大キー2つ(外, 内), 小キー2つ(上, 下)
    pos = [(481, 348), (549, 366), (387, 432), (453, 450), (531, 433), (513, 501)]
    tall = (2, 3)
    for i, (x, y) in enumerate(pos):
        h = K + P if i in tall else K
        out.append(key(x, oy + y, d["LT"][i], h=h, rot=15))
    rpos = [(481, 348), (549, 366), (453, 450), (387, 432), (531, 433), (513, 501)]
    mid = (L0 + R0 + 5 * P)
    for i, (x, y) in enumerate(rpos):
        h = K + P if i in tall else K
        out.append(key(mid - x, oy + y, d["RT"][i], h=h, rot=-15))
    return "".join(out)


def sheet(name, title, layers, draw, width, layer_h, note):
    body, y = [], 128
    for label, d in layers:
        body.append(text(38, y, label, 19, anchor="start", weight=700))
        body.append(draw(d, y + 62))
        y += layer_h
    height = y + 24
    legend, x = [], 38
    for k, lab in (("mod", "修飾キー"), ("layer", "レイヤー"), ("edit", "編集・移動"),
                   ("mouse", "マウス"), ("off", "空き / ▽ 下の層のまま")):
        f, s = COLORS[k]
        legend.append(f'<rect x="{x}" y="66" width="18" height="18" rx="4" fill="{f}" stroke="{s}"/>')
        legend.append(text(x + 25, 80, lab, 13, "#4b5262", "start", 400))
        x += 45 + 14 * len(lab)
    legend.append(text(x + 5, 80, note, 13, "#4b5262", "start", 400))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'font-family="{FONT}"><rect width="100%" height="100%" fill="#f7f8fa"/>'
           + text(38, 44, title, 26, anchor="start", weight=700) + "".join(legend + body) + "</svg>")
    subprocess.run(["rsvg-convert", "-z", "1.5", "-o", str(OUT / f"{name}.png")],
                   input=svg.encode(), check=True)


def check():
    """2台で同じ位置のキーが同じ働きをするか確かめ、違いを表示する。"""
    for (label, o), (_, k) in zip(ORCA, KINESIS):
        for side in "LR":
            for r in range(4):
                for c, (a, b) in enumerate(zip(o[side][r], k[side][r + 1])):
                    if a != b:
                        print(f"差: {label} {side} 段{r+1} 列{c+1}  Orca={a!r} Kinesis={b!r}")


if __name__ == "__main__":
    n_orca = sum(s is not None for row in ORCA[0][1]["L"] + ORCA[0][1]["R"] for s in row) + 3
    assert n_orca == 49, n_orca
    check()
    sheet("orca-echo", "Keychron Orca echo", ORCA, orca, 1220, 375, "2つのキーにまたがる緑の印 = 同時押し")
    sheet("kinesis-advantage360", "Kinesis Advantage360 Pro", KINESIS, kinesis, 1310, 625, "")
