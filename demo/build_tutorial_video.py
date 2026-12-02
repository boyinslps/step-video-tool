# -*- coding: utf-8 -*-
# 產生「步驟影片工具怎麼用（要請 Agent 操作）」教學影片：demo/教學_如何使用步驟影片工具.mp4
# 這支影片不是用工具本身轉的（工具要在 Windows 跑），而是用 Python（Pillow）畫逐格＋ffmpeg 合成，
# 版型照工具的成品：1280×720 畫面＋下方 140 px 字卡、開頭藍色說明卡只停 1 秒、無聲、右下角署名。
# 用法：python build_tutorial_video.py 輸出.mp4        （需要 Pillow、numpy、ffmpeg 在 PATH）
# made by 資訊老師黃博胤
import subprocess, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, BAND, FPS = 1280, 720, 140, 24
FONT_CANDIDATES = [
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    'C:/Windows/Fonts/msjh.ttc', 'C:/Windows/Fonts/msjhbd.ttc',
]
FONT = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
assert FONT, '找不到中文字型，請在 FONT_CANDIDATES 加上你電腦上的字型路徑'
_fc = {}


def F(sz):
    if sz not in _fc:
        _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]


NAVY = (30, 27, 75); AMBER = (251, 191, 36); INK = (30, 41, 59); GRAY = (100, 116, 139)
INDIGO = (79, 70, 229); TEAL = (14, 116, 144); RED = (225, 29, 72); GREEN = (22, 163, 74); SKY = (14, 165, 233)
BG = (241, 245, 249)


def clamp(x): return max(0.0, min(1.0, x))


def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def tw(d, s, sz): return d.textlength(s, font=F(sz))


def text(d, xy, s, sz=28, fill=INK, bold=False, anchor='la'):
    d.text(xy, s, font=F(sz), fill=fill, anchor=anchor, stroke_width=1 if bold else 0, stroke_fill=fill)


def wrap(d, s, sz, maxw):
    lines = []
    for para in s.split('\n'):
        cur = ''
        for ch in para:
            if tw(d, cur + ch, sz) > maxw:
                lines.append(cur); cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines


def rrect(d, box, r=16, fill=None, outline=None, width=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def window(d, box, title='', dark=False):
    x0, y0, x1, y1 = box
    rrect(d, box, 14, fill=(24, 24, 27) if dark else (255, 255, 255), outline=(148, 163, 184), width=2)
    rrect(d, (x0, y0, x1, y0 + 36), 14, fill=(51, 65, 85) if dark else (226, 232, 240))
    d.rectangle((x0 + 2, y0 + 20, x1 - 2, y0 + 36), fill=(51, 65, 85) if dark else (226, 232, 240))
    for i, c in enumerate([(248, 113, 113), (250, 204, 21), (74, 222, 128)]):
        d.ellipse((x0 + 14 + i * 22, y0 + 11, x0 + 26 + i * 22, y0 + 23), fill=c)
    text(d, ((x0 + x1) // 2, y0 + 18), title, 16, (203, 213, 225) if dark else GRAY, anchor='mm')


def gradient():
    xs = np.linspace(0, 1, W + 0)[None, :]; ys = np.linspace(0, 1, H + BAND)[:, None]
    t = (xs * 0.6 + ys * 0.4)[..., None]
    a = np.array(INDIGO)[None, None, :]; b = np.array(TEAL)[None, None, :]
    return Image.fromarray((a + (b - a) * t).astype('uint8'), 'RGB')


GRAD = gradient()


def band(img, d, num, caption, sub):
    d.rectangle((0, H, W, H + BAND), fill=NAVY)
    d.rectangle((0, H, W, H + 4), fill=AMBER)
    if num:
        d.ellipse((26, H + 38, 78, H + 90), fill=AMBER)
        text(d, (52, H + 64), str(num), 32, NAVY, True, 'mm')
        x = 100
    else:
        x = 36
    text(d, (x, H + 34), caption, 34, (255, 255, 255), True)
    text(d, (x, H + 82), sub, 22, (165, 180, 252))
    text(d, (W - 22, H + BAND - 16), 'made by 資訊老師黃博胤', 15, (148, 163, 184), anchor='rm')


def cursor(d, x, y):
    pts = [(x, y), (x, y + 26), (x + 7, y + 20), (x + 12, y + 31), (x + 17, y + 29), (x + 12, y + 18), (x + 21, y + 18)]
    d.polygon(pts, fill=(15, 23, 42), outline=(255, 255, 255))


def circle(d, cx, cy, rx, ry, p=1.0):
    if p <= 0: return
    n = int(60 * clamp(p))
    pts = [(cx + rx * math.cos(-math.pi / 2 + 2 * math.pi * i / 60), cy + ry * math.sin(-math.pi / 2 + 2 * math.pi * i / 60)) for i in range(n + 1)]
    if len(pts) > 1: d.line(pts, fill=RED, width=5, joint='curve')


def typed(s, p): return s[:int(len(s) * clamp(p))]


# ---------- 場景 ----------
def sc_title(img, d, t, dur):
    img.paste(GRAD, (0, 0)); a = clamp(t / 0.25)
    c = lambda col, k=1.0: tuple(int(v * a * k + g * (1 - a * k)) for v, g in zip(col, (100, 100, 200)))
    text(d, (W // 2, H // 2 - 60), '步驟影片工具，怎麼用？', 60, c((255, 255, 255)), True, 'mm')
    text(d, (W // 2, H // 2 + 25), '請你的 AI 助手（Agent）來操作', 32, c((224, 231, 255)), anchor='mm')
    text(d, (W - 22, H + BAND - 16), 'made by 資訊老師黃博胤', 15, (200, 210, 255), anchor='rm')


def base(img, d):
    d.rectangle((0, 0, W, H), fill=BG)


def sc_what(img, d, t, dur):
    base(img, d); band(img, d, 0, '把操作畫面，做成一步一步的教學影片', '游標動畫、紅圈、按鍵提示、下方字卡，學生照著做')
    # 左：原始畫面；右：做成的步驟影片
    window(d, (60, 70, 600, 560), '原本：只有一張截圖')
    rrect(d, (90, 130, 570, 190), 10, fill=(241, 245, 249)); text(d, (110, 148), '我的查證文件', 26, GRAY)
    rrect(d, (90, 215, 570, 270), 10, fill=(241, 245, 249)); text(d, (110, 230), '標題 1　v', 26, GRAY)
    rrect(d, (90, 295, 570, 350), 10, fill=(241, 245, 249)); text(d, (110, 310), '內文', 26, GRAY)
    text(d, (330, 610), '看不出要按哪裡', 30, GRAY, anchor='mm')
    arrow_p = ease((t - 0.6) / 1.2)
    xa = 620 + 40 * arrow_p
    d.polygon([(xa, 300), (xa + 40, 300), (xa + 40, 280), (xa + 80, 315), (xa + 40, 350), (xa + 40, 330), (xa, 330)], fill=INDIGO)
    window(d, (720, 70, 1230, 560), '做成：步驟影片')
    rrect(d, (750, 130, 1200, 190), 10, fill=(241, 245, 249)); text(d, (770, 148), '我的查證文件', 26, GRAY)
    rrect(d, (750, 215, 1200, 270), 10, fill=(255, 255, 255), outline=GRAY); text(d, (770, 230), '標題 1　v', 26, INK)
    cp = ease((t - 1.5) / 1.2)
    circle(d, 1080, 242, 130, 36, (t - 2.7) / 0.8)
    cx = 900 + (1090 - 900) * cp; cy = 420 + (245 - 420) * cp
    cursor(d, cx, cy)
    rrect(d, (730, 470, 1220, 545), 12, fill=NAVY)
    d.ellipse((745, 485, 785, 525), fill=AMBER); text(d, (765, 505), '2', 24, NAVY, True, 'mm')
    text(d, (800, 480), '按「標題 1」', 28, (255, 255, 255), True); text(d, (800, 515), '字會變大', 18, (165, 180, 252))
    text(d, (910, 610), '紅圈＋字卡，一看就懂', 30, INK, anchor='mm')


def sc_why(img, d, t, dur):
    base(img, d); band(img, d, 0, '工具是一堆腳本，要請 Agent 幫你操作', 'Agent ＝ 裝在你電腦上的 AI 助手（例如 Claude Code）')
    boxes = [(70, '你', '用說的：要做什麼影片', INDIGO), (470, 'Agent', '看資料夾、跑指令、改檔案', GREEN), (870, '工具腳本', '截圖、寫 spec、轉成 mp4', SKY)]
    for i, (x, h, s, col) in enumerate(boxes):
        p = ease((t - i * 0.8) / 0.6)
        if p <= 0: continue
        y = 190 + int((1 - p) * 40)
        rrect(d, (x, y, x + 340, y + 250), 22, fill=(255, 255, 255), outline=col, width=5)
        text(d, (x + 170, y + 80), h, 44, col, True, 'mm')
        for k, ln in enumerate(wrap(d, s, 22, 316)):
            text(d, (x + 170, y + 150 + k * 32), ln, 22, INK, anchor='mm')
    for i, x in enumerate((415, 815)):
        p = ease((t - 0.5 - i * 0.8) / 0.5)
        if p > 0:
            d.line((x, 315, x + 50 * p, 315), fill=GRAY, width=6)
            if p > 0.9: d.polygon([(x + 50, 315), (x + 36, 303), (x + 36, 327)], fill=GRAY)
    if t > 3.2:
        text(d, (W // 2, 560), '自己手寫 spec（.json）又長又容易錯，交給 Agent 最快', 34, RED, True, 'mm')
        text(d, (W // 2, 610), '你只要看成品、說哪裡要改', 28, GRAY, anchor='mm')


def sc_open(img, d, t, dur):
    base(img, d); band(img, d, 1, '在專案資料夾，打開 Agent', '電腦要有：Windows、Chrome、ffmpeg；Agent 開在專案根目錄')
    window(d, (80, 60, 700, 650), '終端機', dark=True)
    lines = ['PS D:\\自動化教案生成工作流> claude', '', '> 我是黃老師，這個專案有「步驟影片工具」。', '  請先讀它的 README，再告訴我你會怎麼幫我做影片。']
    y = 120
    for k, ln in enumerate(lines):
        p = (t - 0.2 - k * 0.7) / 0.9
        text(d, (104, y), typed(ln, p), 22, (134, 239, 172) if k < 1 else (226, 232, 240)); y += 38
    window(d, (740, 60, 1210, 650), '專案資料夾')
    tree = ['📁 工作台', '  📁 步驟影片工具', '    StepVideo.cs', '    render.ps1', '    overlay.ps1', '    cdp.ps1', '    📁 specs', '    📁 shots', '    README.md']
    tree = [s.replace('📁 ', '+ ') for s in tree]
    for k, s in enumerate(tree):
        if t > 1.0 + k * 0.25:
            hl = '步驟影片工具' in s
            if hl: rrect(d, (760, 118 + k * 42 - 4, 1190, 118 + k * 42 + 34), 8, fill=(224, 231, 255))
            text(d, (780, 118 + k * 42), s, 24, INDIGO if hl else INK, hl)


def sc_ask(img, d, t, dur):
    base(img, d); band(img, d, 2, '用說的，告訴 Agent 要做什麼影片', '說清楚三件事：教什麼、幾步、給誰看')
    window(d, (110, 50, 1170, 650), 'Agent')
    rrect(d, (150, 100, 1130, 330), 18, fill=(224, 231, 255))
    msg = '請用「步驟影片工具」做一支給五年級學生看的影片：\n教他們在 Google 文件把標題設成「標題 1」，共 3 步。\n用 cdp.ps1 截圖，寫好 spec，再轉成 mp4。\n開頭的藍色說明卡只停 1 秒。'
    tt = typed(msg, (t - 0.3) / 3.2); y = 120
    for ln in tt.split('\n'):
        text(d, (180, y), ln, 27, INK); y += 48
    for i, (lab, col) in enumerate([('① 教什麼', INDIGO), ('② 幾步', GREEN), ('③ 給誰看', SKY)]):
        p = ease((t - 3.4 - i * 0.5) / 0.4)
        if p > 0:
            rrect(d, (200 + i * 290, 380, 440 + i * 290, 450), 35, fill=col)
            text(d, (320 + i * 290, 415), lab, 30, (255, 255, 255), True, 'mm')
    if t > 5.2:
        text(d, (W // 2, 520), '細節（字卡怎麼寫、停幾秒）可以邊看邊改', 28, GRAY, anchor='mm')
        text(d, (W // 2, 565), '不用自己寫程式', 28, GRAY, anchor='mm')


def sc_spec(img, d, t, dur):
    base(img, d); band(img, d, 3, 'Agent 截圖、寫好 spec（規格檔）', 'spec 是 .json：每一步用哪張圖、紅圈在哪、字卡寫什麼')
    window(d, (50, 60, 520, 650), 'shots／截圖')
    for i in range(3):
        p = ease((t - 0.3 - i * 0.7) / 0.5)
        if p > 0:
            x = 80; y = 110 + i * 175
            rrect(d, (x, y, x + 410, y + 150), 10, fill=(255, 255, 255), outline=GRAY)
            rrect(d, (x + 20, y + 20, x + 390, y + 55), 6, fill=(241, 245, 249))
            rrect(d, (x + 20, y + 75, x + 220, y + 110), 6, fill=(224, 231, 255))
            text(d, (x + 205, y + 132), ['doc0.png', 'doc1.png', 'doc2.png'][i], 15, GRAY, anchor='mm')
    window(d, (560, 60, 1235, 650), 'specs／標題1.json', dark=True)
    code = ['{', '  "w": 1280, "h": 720, "band": 140,', '  "scenes": [', '    { "type": "title", "dur": 1.0,', '      "title": "把標題設成標題 1" },', '    { "dur": 4, "img": "shots/doc1.png",', '      "step": "2",', '      "caption": "按「標題 1」",', '      "sub": "字會變大",', '      "circles": [ … 紅圈位置 … ] }', '  ]', '}']
    for k, ln in enumerate(code):
        p = (t - 1.0 - k * 0.25) / 0.5
        col = (251, 191, 36) if '"caption"' in ln or '"title"' in ln else (226, 232, 240)
        text(d, (590, 115 + k * 42), typed(ln, p), 22, col)


def sc_render(img, d, t, dur):
    base(img, d); band(img, d, 4, 'Agent 執行 render.ps1，轉成 mp4', '有自己錄的影片？改用 overlay.ps1，把字卡、紅圈疊上去')
    window(d, (80, 60, 1200, 420), '終端機', dark=True)
    cmds = [('PS …\\步驟影片工具> powershell -File render.ps1 `', 0.2), ('      -spec specs\\標題1.json -out 標題1.mp4', 1.0)]
    for k, (ln, st) in enumerate(cmds):
        text(d, (110, 115 + k * 40), typed(ln, (t - st) / 1.0), 23, (134, 239, 172))
    pr = ease((t - 2.2) / 2.2)
    if t > 2.0:
        text(d, (110, 220), '畫逐格 PNG …', 23, (226, 232, 240))
        rrect(d, (110, 260, 1170, 292), 10, outline=(148, 163, 184), width=2)
        if pr > 0.02: rrect(d, (112, 262, 112 + int(1056 * pr), 290), 8, fill=GREEN)
        text(d, (1170, 232), '%d%%' % int(pr * 100), 22, (226, 232, 240), anchor='rm')
    if t > 4.6:
        text(d, (110, 335), '用 ffmpeg 合成 H.264 …  完成：標題1.mp4', 23, (251, 191, 36))
    for i, (lab, col) in enumerate([('render.ps1　截圖＋spec → mp4', INDIGO), ('overlay.ps1　自己錄的影片 → 疊字卡', GREEN)]):
        if t > 1.0:
            rrect(d, (120 + i * 520, 470, 600 + i * 520, 570), 18, fill=(255, 255, 255), outline=col, width=4)
            text(d, (360 + i * 520, 520), lab, 25, col, True, 'mm')
    if t > 5.0: text(d, (W // 2, 635), '這一步都是 Agent 在跑，你不用打指令', 26, GRAY, anchor='mm')


def sc_review(img, d, t, dur):
    base(img, d); band(img, d, 5, '看過成品，用說的請 Agent 修改', '不滿意就直接講，Agent 改 spec 再轉一次')
    window(d, (60, 60, 640, 640), '標題1.mp4')
    rrect(d, (90, 110, 610, 480), 8, fill=(255, 255, 255), outline=(203, 213, 225))
    rrect(d, (90, 480, 610, 560), 0, fill=NAVY)
    d.ellipse((104, 494, 140, 530), fill=AMBER); text(d, (122, 512), '2', 22, NAVY, True, 'mm')
    text(d, (155, 492), '按「標題 1」', 26, (255, 255, 255), True); text(d, (155, 526), '字會變大', 16, (165, 180, 252))
    d.polygon([(330, 575), (330, 615), (362, 595)], fill=INDIGO); rrect(d, (380, 592, 600, 600), 4, fill=(203, 213, 225)); rrect(d, (380, 592, 380 + int(220 * ease(t / 5)), 600), 4, fill=INDIGO)
    msgs = [('字卡太長，改短一點', INDIGO), ('開頭藍卡太久，1 秒就好', GREEN), ('紅圈再大一點', SKY)]
    for i, (s, col) in enumerate(msgs):
        p = ease((t - 0.6 - i * 1.3) / 0.5)
        if p > 0:
            y = 120 + i * 110 + int((1 - p) * 20)
            rrect(d, (690, y, 1230, y + 80), 22, fill=col)
            text(d, (960, y + 40), s, 30, (255, 255, 255), True, 'mm')
    if t > 4.6: text(d, (960, 500), '改到你滿意為止', 30, GRAY, anchor='mm')


def sc_embed(img, d, t, dur):
    base(img, d); band(img, d, 6, '把 mp4 放進學習單，學生就看得到', '放進課程的 assets 資料夾，網頁用 <video> 嵌進去')
    window(d, (60, 60, 640, 640), '課程資料夾')
    tree = ['+ L05_Docs查證文件一', '    + assets', '      步_文件3_設標題1_v2.mp4', '      步_文件3_設標題1_封面.jpg', '  五上_L05_….html']
    for k, s in enumerate(tree):
        if t > 0.3 + k * 0.4:
            hl = '.mp4' in s
            if hl: rrect(d, (80, 120 + k * 60 - 6, 620, 120 + k * 60 + 40), 8, fill=(224, 231, 255))
            text(d, (100, 120 + k * 60), s, 26, INDIGO if hl else INK, hl)
    if t > 2.6:
        ar = ease((t - 2.6) / 0.8); xa = 655 + 20 * ar
        d.polygon([(xa, 300), (xa + 20, 300), (xa + 20, 285), (xa + 50, 315), (xa + 20, 345), (xa + 20, 330), (xa, 330)], fill=INDIGO)
    window(d, (730, 60, 1240, 640), '學習單（網頁）')
    text(d, (760, 115), '第 3 步：把標題設成「標題 1」', 24, INK, True)
    if t > 3.0:
        rrect(d, (760, 170, 1210, 440), 10, fill=(255, 255, 255), outline=(203, 213, 225))
        rrect(d, (760, 380, 1210, 440), 0, fill=NAVY); text(d, (790, 395), '按「標題 1」', 24, (255, 255, 255), True)
        d.polygon([(960, 255), (960, 315), (1010, 285)], fill=INDIGO)
    if t > 4.0:
        for k, s in enumerate(['不知道怎麼做？', '先看影片，再動手']):
            text(d, (760, 475 + k * 40), s, 26, GRAY)


def sc_notes(img, d, t, dur):
    base(img, d); band(img, d, 0, '記得這 4 件事', '開始前、交給學生看之前，各檢查一次')
    items = [('只能在 Windows 跑', 'PowerShell、.NET、Chrome', INDIGO), ('ffmpeg 路徑要改成自己的', 'render.ps1、overlay.ps1 裡寫死', GREEN),
             ('畫面不要有真的學生資料', '姓名、帳號、頭像、名單，要遮掉或重錄', RED), ('先自己看過成品再 push', '字卡有沒有錯字、停太久、紅圈對不對', SKY)]
    for i, (h, s, col) in enumerate(items):
        p = ease((t - i * 1.0) / 0.5)
        if p > 0:
            x = 80 + (i % 2) * 570; y = 90 + (i // 2) * 280 + int((1 - p) * 30)
            rrect(d, (x, y, x + 530, y + 230), 22, fill=(255, 255, 255), outline=col, width=5)
            d.ellipse((x + 22, y + 22, x + 76, y + 76), fill=col); text(d, (x + 49, y + 49), str(i + 1), 32, (255, 255, 255), True, 'mm')
            for k, ln in enumerate(wrap(d, h, 32, 430)): text(d, (x + 96, y + 30 + k * 40), ln, 32, INK, True)
            for k, ln in enumerate(wrap(d, s, 24, 460)): text(d, (x + 36, y + 130 + k * 34), ln, 24, GRAY)


def sc_end(img, d, t, dur):
    img.paste(GRAD, (0, 0)); a = clamp(t / 0.4)
    c = lambda col: tuple(int(v * a + g * (1 - a)) for v, g in zip(col, (100, 100, 200)))
    text(d, (W // 2, H // 2 - 70), '不會的地方，就問你的 Agent', 52, c((255, 255, 255)), True, 'mm')
    text(d, (W // 2, H // 2 + 10), '你負責想「要教什麼」，它負責「做出影片」', 30, c((224, 231, 255)), anchor='mm')
    text(d, (W // 2, H // 2 + 80), '先看 demo/ 裡的範例影片，再開始做', 26, c((199, 210, 254)), anchor='mm')
    text(d, (W - 22, H + BAND - 16), 'made by 資訊老師黃博胤', 15, (200, 210, 255), anchor='rm')


SCENES = [(sc_title, 1.0), (sc_what, 6.5), (sc_why, 6.5), (sc_open, 6.0), (sc_ask, 7.0), (sc_spec, 7.5), (sc_render, 7.0), (sc_review, 7.0),
          (sc_embed, 6.5), (sc_notes, 6.5), (sc_end, 3.5)]


def main(out):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H + BAND), '-r', str(FPS), '-i', '-',
                           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    prev = None
    for fn, dur in SCENES:
        n = int(round(dur * FPS))
        for i in range(n):
            t = i / FPS
            img = Image.new('RGB', (W, H + BAND), BG); d = ImageDraw.Draw(img)
            fn(img, d, t, dur)
            if prev is not None and t < 0.3:      # 場景開頭 0.3 秒從上一場景淡入
                img = Image.blend(img, prev, 1 - t / 0.3)
            ff.stdin.write(img.tobytes())
            if i == n - 1: prev = img.copy()
    ff.stdin.close(); ff.wait()
    print('完成', out)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '教學_如何使用步驟影片工具.mp4')
