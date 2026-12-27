"""The two telephones' pictures, 1080 x 2340: yours, with the message typed and not yet sent, and Ma's, whose letters are as large as a telephone allows."""
import os, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
CACHE = '/opt/phe/cache/nextroom/'
W, H = 1080, 2340; F = lambda k, s: ImageFont.truetype('/opt/phe/ttf/AnekLatin-%s.ttf' % k, int(s)); BLUE, INK, GREY = '#2563EB', '#0F1530', '#7C86A6'
def bar(d, at, ink): d.text((96, 74), at, fill=ink, font=F('SemiBold', 50), anchor='lm'); d.rounded_rectangle((890, 56, 968, 92), 11, outline=ink, width=4); d.rounded_rectangle((897, 63, 940, 85), 6, fill=ink); d.rounded_rectangle((971, 67, 977, 81), 3, fill=ink); [d.rounded_rectangle((800+i*17, 92-10-i*8, 811+i*17, 92), 3, fill=ink) for i in range(4)]
def head(d, name, dark):
    ink = '#EAF0FF' if dark else INK; d.line((70, 196, 48, 218, 70, 240), fill=BLUE if not dark else '#7FA9FF', width=8, joint='curve'); d.ellipse((108, 172, 200, 264), fill='#27407F' if dark else '#D9E4FF'); d.text((154, 220), name[0], fill='#CFE0FF' if dark else BLUE, font=F('ExpandedSemiBold', 50), anchor='mm'); d.text((232, 220), name, fill=ink, font=F('ExpandedSemiBold', 54), anchor='lm')
def yours(sent=False, down=0., at='11:59', text='Happy new year, Ma', dark=True):
    """The chat as you see it in bed: dark, the message in the field, the blue button."""
    im = Image.new('RGB', (W, H), '#0A1024'); d = ImageDraw.Draw(im); bar(d, at, '#EAF0FF'); head(d, 'Ma', True); d.line((0, 296, W, 296), fill='#1B2650', width=3)
    def said(y, s, mine, t): f = F('Medium', 52); w = d.textlength(s, font=f)+76; x0 = W-48-w if mine else 48; d.rounded_rectangle((x0, y, x0+w, y+112), 42, fill='#1E3F97' if mine else '#1A2446'); d.text((x0+38, y+56), s, fill='#EAF0FF', font=f, anchor='lm'); d.text((W-60 if mine else 60, y+142), t, fill='#5E6C98', font=F('Medium', 34), anchor='rm' if mine else 'lm')
    said(900, 'Sleep early today', False, '10:02 pm'); said(1090, 'Haan Ma', True, '10:15 pm'); said(1280, 'Did you eat?', False, '10:15 pm'); said(1470, 'Yes yes', True, '10:41 pm')
    if sent: said(1690, text, True, 'Sending')
    y = 2060; d.rounded_rectangle((44, y, 880, y+132), 66, fill='#16204A', outline='#2B3A78', width=3)
    if not sent: d.text((96, y+68), text, fill='#FFFFFF', font=F('SemiBold', 58), anchor='lm'); x = 96+d.textlength(text, font=F('SemiBold', 58))+10; d.rounded_rectangle((x, y+34, x+6, y+100), 3, fill='#7FA9FF')
    else: d.text((96, y+68), 'Message', fill='#5E6C98', font=F('Medium', 54), anchor='lm')
    r = 66-7*down; cx, cy = 966, y+66; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill='#2F6BFF' if down < .5 else '#1D4FD6'); k = r/66; d.polygon([(cx-26*k, cy-30*k), (cx+38*k, cy), (cx-26*k, cy+30*k), (cx-14*k, cy)], fill='#FFFFFF'); d.rounded_rectangle((400, 2296, 680, 2305), 4, fill='#EAF0FF'); return im
BUTTON = (966, 2126)                                                                       # where the Send button is
def hers(words=('Happy', 'new', 'year,', 'Ma'), at='12:00', reply=None, typing=None):
    im = Image.new('RGB', (W, H), '#F4F6FC'); d = ImageDraw.Draw(im); bar(d, at, INK); head(d, 'Chintu', False); d.line((0, 296, W, 296), fill='#DCE3F5', width=3); z = 268; f = F('ExpandedExtraBold', z)
    while words and max(d.textlength(w, font=f) for w in words) > 850: z -= 4; f = F('ExpandedExtraBold', z)
    if words: d.rounded_rectangle((40, 350, 1010, 350+len(words)*272+110), 90, fill='#FFFFFF', outline='#DCE3F5', width=4); [d.text((100, 350+185+i*272), w, fill=INK, font=f, anchor='lm') for i, w in enumerate(words)]
    d.rounded_rectangle((44, 2060, 880, 2192), 66, fill='#FFFFFF', outline='#D3DCF3', width=4); d.text((96, 2128), 'Message', fill='#A3ACC8', font=F('Medium', 70), anchor='lm'); d.ellipse((900, 2060, 1032, 2192), fill=BLUE); d.polygon([(940, 2096), (1004, 2126), (940, 2156), (952, 2126)], fill='#FFFFFF'); return im
def heard():
    """Your telephone when her answer is there."""
    im = Image.new('RGB', (W, H), '#0A1024'); d = ImageDraw.Draw(im); bar(d, '12:01', '#EAF0FF'); head(d, 'Ma', True); d.line((0, 296, W, 296), fill='#1B2650', width=3)
    for y, s, mine in ((1290, 'Yes yes', True), (1500, 'Happy new year, Ma', True), (1710, 'I can hear you typing.', False)): f = F('SemiBold', 60); w = d.textlength(s, font=f)+90; x0 = W-48-w if mine else 48; d.rounded_rectangle((x0, y, x0+w, y+134), 48, fill='#1E4FD0' if mine else '#DDE6FF'); d.text((x0+45, y+68), s, fill='#FFFFFF' if mine else INK, font=f, anchor='lm')
    d.rounded_rectangle((44, 2060, 880, 2192), 66, fill='#16204A', outline='#2B3A78', width=3); d.ellipse((900, 2060, 1032, 2192), fill='#2F6BFF'); return im
def reply():
    """Ma's telephone when she has answered, in her letters."""
    im = hers(None, '12:01'); d = ImageDraw.Draw(im); f = F('ExpandedExtraBold', 170); L = ('I can', 'hear you', 'typing.'); d.rounded_rectangle((70, 1040, 1040, 1040+len(L)*190+130), 90, fill=BLUE); [d.text((130, 1040+162+i*190), w, fill='#FFFFFF', font=f, anchor='lm') for i, w in enumerate(L)]; g = F('ExpandedExtraBold', 118); d.rounded_rectangle((40, 350, 960, 960), 80, fill='#FFFFFF', outline='#DCE3F5', width=4); [d.text((100, 460+i*150, ), w, fill=INK, font=g, anchor='lm') for i, w in enumerate(('Happy', 'new year,', 'Ma'))]; return im
def main(force=False):
    os.makedirs(CACHE, exist_ok=True)
    for n, fn in (('yours', lambda: yours()), ('yours-new', lambda: yours(at='12:00')), ('yours-down', lambda: yours(down=1., at='12:00')), ('hers', lambda: hers()), ('heard', heard), ('hers-reply', reply), ('hers-dark', lambda: Image.new('RGB', (W, H), '#04060C'))):
        if force or not os.path.exists(CACHE+n+'.png'): fn().save(CACHE+n+'.png')
if __name__ == '__main__': main(True)
