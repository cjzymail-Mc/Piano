# -*- coding: utf-8 -*-
"""
D♭ 大调三和弦柱式练习册（单册版，无目录，直接打印）。
沿用紧凑合集的柱式 4 合 1 条带版式，另按新手需求加两类标记：
  1) 调号 5 个降号（B♭ E♭ A♭ D♭ G♭，两行谱表各一组，见 staff_lib.FLAT_YS）；
  2) 每个降音音符的符头左侧再单独标一个提示 ♭（staff_lib.COURTESY_FLAT），
     音名行同样带 ♭ 拼写；F / C 是本位音，不标。
因调号与提示 ♭ 占宽，首列右移（x_first=16.8）；条带标题改放谱表上方左侧
（同琶音页惯例），给中列高音的提示 ♭ 让出垂直空间。共 2 页（4+3 和弦）。

用法（仓库根运行）：
  python -X utf8 src/make_db_triad_book.py sample   # 首页样张 PNG
  python -X utf8 src/make_db_triad_book.py full     # Db大调三和弦柱式练习.pdf（仓库根）
"""
import os
import sys
import tempfile

from PIL import ImageDraw, ImageFont

from make_chord_inversions import build_triads
from make_compact_collection import (compact_chart, stack_n,
                                     PAGE_H, CJK_TTF)

DB = dict(
    key_name="D♭ 大调", sharps=0, flats=5,
    note_flats=frozenset("BEADG"),       # 调号内音名：符头前逐音再标提示 ♭
    disp={"B": "B♭", "E": "E♭", "A": "A♭", "D": "D♭", "G": "G♭"},
    title_left=4.0,                       # 标题靠左（同琶音页），给提示 ♭ 让位
    x_first=16.8,                         # 5 个调号降号 + 首列提示 ♭，首列右移
    chords=[
        dict(key="db",   name="D♭",  roman="I 级",   quality="大三和弦",
             tones=["D♭", "F", "A♭"], sym=["D♭", "D♭/F", "D♭/A♭"]),
        dict(key="ebm",  name="E♭m", roman="ii 级",  quality="小三和弦",
             tones=["E♭", "G♭", "B♭"], sym=["E♭m", "E♭m/G♭", "E♭m/B♭"]),
        dict(key="fm",   name="Fm",  roman="iii 级", quality="小三和弦",
             tones=["F", "A♭", "C"], sym=["Fm", "Fm/A♭", "Fm/C"]),
        dict(key="gbm",  name="G♭m", roman="IV 级",  quality="小三和弦",
             tones=["G♭", "B♭", "D♭"], sym=["G♭m", "G♭m/B♭", "G♭m/D♭"]),
        dict(key="ab",   name="A♭",  roman="V 级",   quality="大三和弦",
             tones=["A♭", "C", "E♭"], sym=["A♭", "A♭/C", "A♭/E♭"]),
        dict(key="bbm",  name="B♭m", roman="vi 级",  quality="小三和弦",
             tones=["B♭", "D♭", "F"], sym=["B♭m", "B♭m/D♭", "B♭m/F"]),
        dict(key="cdim", name="Cdim", roman="vii° 级", quality="减三和弦",
             tones=["C", "E♭", "G♭"], sym=["Cdim", "Cdim/E♭", "Cdim/G♭"]),
    ],
)


def _stamp_left(im, page_no, total):
    """左下角页码（同合集灰色 34pt）。不放右下角：末条带末列的音名行
    （如 G♭5 B♭5 D♭6）右缘到 x≈2393px，右下角 34pt 页码左缘 x≈2334px，
    同一纵向带必然贴连；左下区域距首列标签尚有 ~230px 净空。"""
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(CJK_TTF, 34)
    txt = "%d / %d" % (page_no, total)
    tb = d.textbbox((0, 0), txt, font=font)
    d.text((36, PAGE_H - 26 - (tb[3] - tb[1])), txt,
           font=font, fill=(170, 170, 170))


def _page_image(grp, page_no, total):
    im = stack_n([compact_chart(spec, c, bf) for spec, c, bf in grp])
    _stamp_left(im, page_no, total)
    return im


def sample():
    im = _page_image([(DB, c, build_triads) for c in DB["chords"][:4]], 1, 2)
    im.save("样张_Db大调柱式4合1.png")
    print("saved: 样张_Db大调柱式4合1.png")


def full():
    items = [(DB, c, build_triads) for c in DB["chords"]]
    chunks = [items[i:i + 4] for i in range(0, len(items), 4)]
    paths = []
    with tempfile.TemporaryDirectory() as tmp:
        for gi, grp in enumerate(chunks):
            print("柱式 %d-%d / %d" % (gi * 4 + 1, gi * 4 + len(grp), len(items)))
            im = _page_image(grp, gi + 1, len(chunks))
            p = os.path.join(tmp, "p%d.png" % (gi + 1))
            im.save(p)
            paths.append(p)
        import img2pdf
        out = "Db大调三和弦柱式练习.pdf"
        with open(out, "wb") as f:
            f.write(img2pdf.convert(paths,
                                    layout_fun=img2pdf.get_fixed_dpi_layout_fun((200, 200))))
    print("saved: %s（%d 页，仓库根）" % (out, len(chunks)))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "sample"
    if mode == "sample":
        sample()
    elif mode == "full":
        full()
    else:
        raise SystemExit("用法: %s [sample|full]" % sys.argv[0])
