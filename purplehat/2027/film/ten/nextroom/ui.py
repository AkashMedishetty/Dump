"""The two telephones' pictures, 1080 x 2340: yours, with the message typed and not yet sent, and Ma's, whose letters are as large as a telephone allows."""
import os, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
from ten.nextroom.moves import BUTTON
CACHE = os.environ.get('NR_CACHE', '/opt/phe/cache/nextroom/')
W, H = 1080, 2340; F = lambda k, s: ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % k, int(s)); BLUE, INK, GREY = '#2563EB', '#0F1530', '#7C86A6'
def bar(d, at, ink): d.text((96, 74), at, fill=ink, font=F('SemiBold', 50), anchor='lm'); d.rounded_rectangle((890, 56, 968, 92), 11, outline=ink, width=4); d.rounded_rectangle((897, 63, 940, 85), 6, fill=ink); d.rounded_rectangle((971, 67, 977, 81), 3, fill=ink); [d.rounded_rectangle((800+i*17, 92-10-i*8, 811+i*17, 92), 3, fill=ink) for i in range(4)]
def head(d, name, dark):
    ink = '#EAF0FF' if dark else INK; d.line((70, 196, 48, 218, 70, 240), fill=BLUE if not dark else '#7FA9FF', width=8, joint='curve'); d.ellipse((108, 172, 200, 264), fill='#27407F' if dark else '#D9E4FF'); d.text((154, 220), name[0], fill='#CFE0FF' if dark else BLUE, font=F('ExpandedSemiBold', 50), anchor='mm'); d.text((232, 220), name, fill=ink, font=F('ExpandedSemiBold', 54), anchor='lm')
STROKES = ((2, 'e'), (5, 'a'), (7, 'r'), (10, ','), (12, ' '), (16, 'M'), (18, 'a'))                      # frame of the film, key: the last seven letters of the message
def state(t):
    """What your telephone shows at frame t of the film: the text so far, the key that is down, the time, whether Send is down."""
    return 'Happy new y'+''.join(c for f, c in STROKES if f <= t), next((c for f, c in STROKES if f <= t <= f+1), None), '11:59' if t < 24 else '12:00', 30 <= t < 34
def shot(t): x, k, at, dn = state(t); return 'yours-%02d%s%s%s' % (len(x), '-key' if k else '', '-new' if at == '12:00' else '', '-down' if dn else '')
def keyboard(d, key, words):
    ink = '#F1F5FF'; f = F('Medium', 62); d.rectangle((0, 1548, W, H), fill='#0E1638'); d.line((0, 1548, W, 1548), fill='#1D2857', width=2)
    for i, (x, w_) in enumerate(zip((180, 540, 900), words)): d.text((x, 1596), w_, fill='#B9C6EE' if i else ink, font=F('Medium', 46), anchor='mm'); (d.line((x+180, 1572, x+180, 1620), fill='#2A3667', width=3) if i < 2 else None)
    KW, KH, GX, Y0, PY = 95, 134, 11, 1648, 156; pop = None
    def k_(x, y, w, s, fn=False, fo=f):
        d.rounded_rectangle((x, y+4, x+w, y+KH+5), 17, fill='#060A1C'); d.rounded_rectangle((x, y, x+w, y+KH), 17, fill='#1B2654' if fn else '#33407A'); d.text((x+w/2, y+KH/2+2), s, fill=ink, font=fo, anchor='mm')
    for r, (row, x0) in enumerate((('qwertyuiop', 14), ('asdfghjkl', 67), ('zxcvbnm', 173))):
        for i, c in enumerate(row):
            x, y = x0+i*(KW+GX), Y0+r*PY; k_(x, y, KW, c)
            if key and key.lower() == c: pop = (x, y, key)
    y = Y0+2*PY; k_(14, y, 142, '', True); d.line([(61, y+72), (85, y+46), (109, y+72)], fill=ink, width=7, joint='curve'); d.line((85, y+50, 85, y+92), fill=ink, width=7); k_(924, y, 142, '', True); d.polygon([(968, y+67), (990, y+45), (1028, y+45), (1028, y+89), (990, y+89)], outline=ink, width=5); y = Y0+3*PY; k_(14, y, 142, '123', True, F('Medium', 48)); k_(167, y, KW, ',', True); k_(273, y, 534, 'English', False, F('Medium', 42)); k_(818, y, KW, '.', True); k_(924, y, 142, '', True); d.line([(1024, y+48), (1024, y+74), (966, y+74)], fill=ink, width=7, joint='curve'); d.line([(984, y+56), (966, y+74), (984, y+92)], fill=ink, width=7, joint='curve')
    if key == ' ': d.rounded_rectangle((273, y, 807, y+KH), 17, fill='#7F95DA')
    if key == ',': pop = (167, y, ',')
    if pop: x, y, c = pop; d.rounded_rectangle((x-26, y-172, x+KW+26, y+4), 30, fill='#E9EFFF'); d.polygon([(x-10, y-14), (x+KW+10, y-14), (x+KW, y+34), (x, y+34)], fill='#E9EFFF'); d.rounded_rectangle((x, y, x+KW, y+KH), 17, fill='#E9EFFF'); d.text((x+KW/2, y-84), c, fill='#0F1A44', font=F('Medium', 118), anchor='mm')
    d.rounded_rectangle((400, 2302, 680, 2311), 4, fill=ink)
def yours(t=20):
    """The chat as you see it in bed: dark, the message in the field, the blue button, the keyboard."""
    text, key, at, down = state(t); im = Image.new('RGB', (W, H), '#0A1024'); d = ImageDraw.Draw(im); bar(d, at, '#EAF0FF'); head(d, 'Ma', True); d.line((0, 296, W, 296), fill='#1B2650', width=3)
    def said(y, s, mine, t): f = F('Medium', 58); w = d.textlength(s, font=f)+84; x0 = W-48-w if mine else 48; d.rounded_rectangle((x0, y, x0+w, y+122), 46, fill='#1E46B4' if mine else '#1C274E'); d.text((x0+42, y+62), s, fill='#EEF3FF', font=f, anchor='lm'); d.text((W-60 if mine else 60, y+152), t, fill='#6B7AA8', font=F('Medium', 36), anchor='rm' if mine else 'lm')
    said(432, 'Sleep early today', False, '10:02 pm'); said(646, 'Haan Ma', True, '10:15 pm'); said(860, 'Did you eat?', False, '10:15 pm'); said(1074, 'Yes yes', True, '10:41 pm'); f = F('SemiBold', 66)
    y = BUTTON[1]-66; d.rounded_rectangle((44, y, 880, y+132), 66, fill='#18234F', outline='#33448C', width=3); d.text((94, y+68), text, fill='#FFFFFF', font=f, anchor='lm'); x = 94+d.textlength(text, font=f)+8; d.rounded_rectangle((x, y+30, x+6, y+102), 3, fill='#7FA9FF'); keyboard(d, key, ('Ma', 'Mummy', 'everyone') if ',' in text else ('year', 'yes', 'you'))
    r = 59 if down else 66; cx, cy = BUTTON; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill='#1D4FD6' if down else '#2F6BFF'); k = r/66; d.polygon([(cx-26*k, cy-30*k), (cx+38*k, cy), (cx-26*k, cy+30*k), (cx-14*k, cy)], fill='#FFFFFF'); return im
def hers(words=('Happy', 'new', 'year,', 'Ma'), at='12:00', reply=None, typing=None):
    im = Image.new('RGB', (W, H), '#F4F6FC'); d = ImageDraw.Draw(im); bar(d, at, INK); head(d, 'Chintu', False); d.line((0, 296, W, 296), fill='#DCE3F5', width=3); z = 268; f = F('ExpandedExtraBold', z)
    while words and max(d.textlength(w, font=f) for w in words) > 850: z -= 4; f = F('ExpandedExtraBold', z)
    if words: d.rounded_rectangle((40, 350, 1010, 350+len(words)*272+110), 90, fill='#FFFFFF', outline='#DCE3F5', width=4); [d.text((100, 350+185+i*272), w, fill=INK, font=f, anchor='lm') for i, w in enumerate(words)]
    d.rounded_rectangle((44, 2060, 880, 2192), 66, fill='#FFFFFF', outline='#D3DCF3', width=4); d.text((96, 2128), 'Message', fill='#A3ACC8', font=F('Medium', 70), anchor='lm'); d.ellipse((900, 2060, 1032, 2192), fill=BLUE); d.polygon([(940, 2096), (1004, 2126), (940, 2156), (952, 2126)], fill='#FFFFFF'); return im
def heard():
    """Your telephone when her answer is there."""
    im = Image.new('RGB', (W, H), '#0A1024'); d = ImageDraw.Draw(im); bar(d, '12:01', '#EAF0FF'); head(d, 'Ma', True); d.line((0, 296, W, 296), fill='#1B2650', width=3)
    for y, s, mine in ((1290, 'Yes yes', True), (1500, 'Happy new year, Ma', True), (1710, 'I can hear you typing.', False)): f = F('SemiBold', 60); w = d.textlength(s, font=f)+90; x0 = W-48-w if mine else 48; d.rounded_rectangle((x0, y, x0+w, y+134), 48, fill='#1E4FD0' if mine else '#DDE6FF'); d.text((x0+45, y+68), s, fill='#FFFFFF' if mine else INK, font=f, anchor='lm')
    d.rounded_rectangle((44, 2060, 880, 2192), 66, fill='#16204A', outline='#2B3A78', width=3); d.text((96, 2128), 'Message', fill='#6B7AA8', font=F('Medium', 60), anchor='lm'); d.ellipse((900, 2060, 1032, 2192), fill='#2F6BFF'); d.polygon([(940, 2096), (1004, 2126), (940, 2156), (952, 2126)], fill='#FFFFFF'); return im
def reply():
    """Ma's telephone when she has answered, in her letters."""
    im = hers(None, '12:01'); d = ImageDraw.Draw(im); f = F('ExpandedExtraBold', 170); L = ('I can', 'hear you', 'typing.'); d.rounded_rectangle((70, 980, 1040, 980+len(L)*190+130), 90, fill=BLUE); [d.text((130, 980+162+i*190), w, fill='#FFFFFF', font=f, anchor='lm') for i, w in enumerate(L)]; g = F('ExpandedExtraBold', 118); d.rounded_rectangle((40, 350, 960, 910), 80, fill='#FFFFFF', outline='#DCE3F5', width=4); [d.text((100, 480+i*150), w, fill=INK, font=g, anchor='lm') for i, w in enumerate(('Happy', 'new year,', 'Ma'))]; return im
# ------------------------------------------------------------------ Ma's telephone in the shots 09 and 10: it lights up, she reads, she answers with one finger
PING, SENT = 536, 636                                                                      # frames of the film
HERS = ((588, 'I'), (590, ' '), (593, 'c'), (596, 'a'), (599, 'n'), (601, ' '), (604, 'h'), (606, 'e'), (608, 'a'), (610, 'r'), (612, ' '), (614, 'y'), (616, 'o'), (618, 'u'), (620, ' '), (625, 't'), (626, 'y'), (627, 'p'), (628, 'i'), (629, 'n'), (630, 'g'), (632, '.'))
def hers_state(f): return 'dark' if f < PING else 'sent' if f >= SENT else 'read' if f < 582 else ''.join(c for g, c in HERS if g <= f)
def hers_name(f): k = hers_state(f); return {'dark': 'hers-dark', 'sent': 'hers-reply', 'read': 'hers'}.get(k, 'hers-%02d' % len(k))
def answering(text):
    """Her answer in the making: the field has grown to three lines of her letters, a thick cursor."""
    im = hers(None, '12:01'); d = ImageDraw.Draw(im); g = F('ExpandedExtraBold', 118); d.rounded_rectangle((40, 350, 960, 910), 80, fill='#FFFFFF', outline='#DCE3F5', width=4); [d.text((100, 480+i*150), w, fill=INK, font=g, anchor='lm') for i, w in enumerate(('Happy', 'new year,', 'Ma'))]
    d.rectangle((0, 2030, W, H), fill='#F4F6FC'); d.rounded_rectangle((36, 1480, 1044, 2210), 90, fill='#FFFFFF', outline=BLUE, width=9); f = F('ExpandedExtraBold', 170); L = ('I can ', 'hear you ', 'typing.'); n = len(text); x, y = 96, 1480+150
    for i, w in enumerate(L):
        k = w[:max(0, n)]; n -= len(w); y = 1480+150+i*190; d.text((96, y), k, fill=INK, font=f, anchor='lm'); x = 96+d.textlength(k, font=f)
        if n < 0 or i == 2: break
    d.rounded_rectangle((x+10, y-84, x+24, y+76), 7, fill=BLUE); d.ellipse((880, 2060, 1012, 2192), fill=BLUE); d.polygon([(920, 2096), (984, 2126), (920, 2156), (932, 2126)], fill='#FFFFFF'); return im
# ------------------------------------------------------------------ five other telephones, shot 04
THEIRS = (('అమ్మ', ('నూతన సంవత్సర', 'శుభాకాంక్షలు', 'అమ్మా'), 'anek-telugu'), ('അമ്മ', ('പുതുവത്സര', 'ആശംസകൾ', 'അമ്മേ'), 'anek-malayalam'), ('माँ', ('नया साल', 'मुबारक', 'माँ'), 'anek-devanagari'), ('ਮਾਂ', ('ਨਵਾਂ ਸਾਲ', 'ਮੁਬਾਰਕ', 'ਮਾਂ'), 'anek-gurmukhi'), ('মা', ('নতুন বছরের', 'শুভেচ্ছা', 'মা'), 'anek-bangla'))
def script(name, size, w=650):
    f = ImageFont.truetype('/opt/phe/ttf/greet/%s.ttf' % name, int(size), layout_engine=ImageFont.Layout.RAQM); ax = f.get_variation_axes(); f.set_variation_by_axes([w if 'eight' in str(a['name']) else 100 for a in ax]); return f
def theirs(i):
    """Somebody else's telephone at midnight: the same words to the same person, in another language."""
    who, L, n = THEIRS[i]; im = Image.new('RGB', (W, H), '#0A1024'); d = ImageDraw.Draw(im); bar(d, '12:00', '#EAF0FF'); d.line((70, 196, 48, 218, 70, 240), fill='#7FA9FF', width=8, joint='curve'); d.ellipse((108, 172, 200, 264), fill='#27407F'); d.text((232, 222), who, fill='#EAF0FF', font=script(n, 66), anchor='lm'); d.line((0, 296, W, 296), fill='#1B2650', width=3); z = 176; f = script(n, z, 750)
    while max(d.textlength(w, font=f) for w in L) > 840: z -= 4; f = script(n, z, 750)
    q = max(d.textlength(w, font=f) for w in L); y0, lh = 720, 236; d.rounded_rectangle((W-48-q-130, y0, W-48, y0+lh*3+110), 100, fill='#2563EB'); [d.text((W-48-q-65, y0+165+k*lh), w, fill='#FFFFFF', font=f, anchor='lm') for k, w in enumerate(L)]; d.text((W-70, y0+lh*3+160), '12:00', fill='#8FA3DA', font=F('Medium', 50), anchor='rm'); d.rounded_rectangle((44, 2060, 880, 2192), 66, fill='#16204A', outline='#2B3A78', width=3); d.ellipse((900, 2060, 1032, 2192), fill='#2F6BFF'); d.polygon([(940, 2096), (1004, 2126), (940, 2156), (952, 2126)], fill='#FFFFFF'); return im
def main(force=False):
    os.makedirs(CACHE, exist_ok=True)
    S = {}; [S.setdefault(shot(t), t) for t in range(54)]
    A = {}; [A.setdefault(hers_name(f), hers_state(f)) for f in range(528, 648)]
    for n, fn in (*((n, lambda t=t: yours(t)) for n, t in S.items()), *((n, lambda k=k: answering(k)) for n, k in A.items() if k not in ('dark', 'read', 'sent')), ('hers', lambda: hers()), *(('theirs-%d' % i, lambda i=i: theirs(i)) for i in range(5)), ('heard', heard), ('hers-reply', reply), ('hers-dark', lambda: Image.new('RGB', (W, H), '#04060C'))):
        if force or not os.path.exists(CACHE+n+'.png'): fn().save(CACHE+n+'.png')
if __name__ == '__main__': main(True)
