"""The score of the wrap-up "You were there.": one piece from the first second to the last, for a large orchestra, 120 beats a minute (a beat is 12 pictures).
Three notes rise, F G B flat: "You were there." Three notes answer, D C B flat: "So were we." In between the year goes by, one event to a bar: everybody lands on the first beat, where the picture freezes; the chord stays in the air; from the third beat on the low brass drives to the next event.
G minor in the beginning, B flat major in the end. NOTES: (part, midi, first picture, length). Parts: pno piano | str strings that sing | ost strings that run | brs brass | cho choir | mag harp, celesta, high woodwind."""
import re, os, json
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); NOTES = []; HIT = []; END = 1026
def mi(n): m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n); return PC[m[1]]+{'#': 1, 'b': -1, '': 0}[m[2]]+12*(int(m[3])+1)
def p(part, notes, f, d):
    for q in part.split():
        for n in (notes.split() if isinstance(notes, str) else notes): NOTES.append((q, mi(n), f, d))
def line(part, L, at=0, up=0):
    """'D4@0+12 A3@12+12': note, picture counted from at, length."""
    for w in L.split(): n, f, d = re.fullmatch(r'(.+)@(\d+)\+(\d+)', w).groups(); [NOTES.append((q, mi(n)+up, at+int(f), int(d))) for q in part.split()]
def run(part, a, b, L, st=3, d=None, up=0):
    L = L.split() if isinstance(L, str) else L; [NOTES.append((q, mi(L[i % len(L)])+up, a+st*i, d or st)) for i in range(int((b-a)/st)) for q in part.split()]
def hit(f, g=0., big=0): HIT.append((f, g, big))
V = dict(Gm=('G1 G2 D3', 'G3 Bb3 D4 G4', 'G4 Bb4 D5 G5'), Eb=('Eb1 Eb2 Bb2', 'G3 Bb3 Eb4 G4', 'G4 Bb4 Eb5 G5'), Bb=('Bb1 F2 Bb2', 'F3 Bb3 D4 F4', 'F4 Bb4 D5 F5'), F=('F1 F2 C3', 'F3 A3 C4 F4', 'F4 A4 C5 F5'), Cm=('C2 C3 G3', 'G3 C4 Eb4 G4', 'G4 C5 Eb5 G5'), D=('D2 D3 A3', 'F#3 A3 C4 F#4', 'F#4 A4 C5 F#5'), F7=('F1 F2 C3', 'F3 A3 C4 Eb4', 'A4 C5 Eb5 F5'))
V = {k: tuple(x.split() for x in v) for k, v in V.items()}
def ost(s, e, ch, two=False): lo, mid, hi = V[ch]; a = mid[1:]+hi[1:2]; run('ost', s, e, [a[0], a[2], a[1], a[2], a[3], a[2], a[1], a[2]]); two and run('ost', s, e, [a[0], a[2], a[1], a[2], a[3], a[2], a[1], a[2]], up=12)
def low(s, L):
    """The way to the next bar: 'G2@24+6 ...' in octaves."""
    line('brs', L, s); line('brs', L, s, -12); [hit(s+int(w.split('@')[1].split('+')[0]), -3, 0) for w in L.split()]
# ------------------------------------------------------------------ 0 a hall, and time stops: 2026
run('ost', 0, 12, 'G3 A3 Bb3 D4'); p('str', 'G3 D4', 0, 12); line('pno str', 'G4@0+6 Bb4@6+6'); s = 12; lo, mid, hi = V['Gm']
p('brs', lo+mid, s, 28); p('str cho', hi, s, 47); p('cho', mid, s, 47); hit(s, 2, 1); ost(s, s+48, 'Gm'); line('str', 'D5@0+24 F5@24+12 G5@36+12', s, 12); low(s, 'G2@30+6 Bb2@36+6 C3@42+6')
# ------------------------------------------------------------------ 60 the first four: strings and low brass
WAY = dict(Gm='G2@24+6 G2@30+6 Bb2@36+6 C3@42+3 D3@45+3', Eb='Eb2@24+6 Eb2@30+6 G2@36+6 Ab2@42+3 A2@45+3', Bb='Bb2@24+6 Bb2@30+6 A2@36+6 G2@42+3 G2@45+3', F='F2@24+6 F2@30+6 A2@36+6 F2@42+3 F#2@45+3', F_='F2@24+6 F2@30+6 A2@36+6 Bb2@42+3 B2@45+3')
UP = dict(Gm='D5@6+6 F5@12+6 G5@18+29', Eb='D5@6+6 F5@12+6 Bb5@18+29', Bb='F5@6+6 Bb5@12+6 D6@18+29', F='C5@6+6 F5@12+6 A5@18+29')
for i, ch in enumerate(('Gm', 'Eb', 'Bb', 'F')):
    s = 60+48*i; lo, mid, hi = V[ch]; p('brs', lo+mid[:3], s, 14); hit(s, 0, i == 0); p('str', lo[1:]+mid, s, 47); ost(s, s+48, ch); line('str', UP[ch], s); line('pno mag', UP[ch], s); low(s, WAY[ch]); i > 1 and p('cho', mid, s, 47)
# ------------------------------------------------------------------ 252 the next four: horns sing, the choir comes in
HO = dict(Gm='G4@0+24 Bb4@24+12 D5@36+12', Eb='G5@0+24 F5@24+12 Eb5@36+12', Bb='F5@0+24 D5@24+12 F5@36+12', F='A5@0+24 G5@24+12 F5@36+12')
for i, ch in enumerate(('Gm', 'Eb', 'Bb', 'F')):
    s = 252+48*i; lo, mid, hi = V[ch]; p('brs', lo+mid[:3], s, 22); hit(s, 1, i in (0, 2)); hit(s+12, -4, 0); p('str', hi, s, 47); p('cho', mid+hi[1:3], s, 47); ost(s, s+48, ch, True); line('brs', HO[ch], s, -12); line('str', HO[ch], s); line('str', HO[ch], s, 12); low(s, WAY['F_' if ch == 'F' else ch])
# ------------------------------------------------------------------ 444 faster: an event every three beats, the bass climbs
CL = (('Cm', 'C3@12+6 C3@18+6 D3@24+6 Eb3@30+6', 'G5@0+18 C6@18+18'), ('Eb', 'Eb3@12+6 Eb3@18+6 D3@24+6 Eb3@30+6', 'Bb5@0+18 G5@18+18'), ('F', 'F2@12+6 F2@18+6 G2@24+6 A2@30+6', 'A5@0+18 C6@18+18'), ('D', 'D3@12+6 D3@18+6 E3@24+6 F#3@30+6', 'C6@0+18 D6@18+18'))
for i, (ch, L, M) in enumerate(CL): s = 444+36*i; lo, mid, hi = V[ch]; p('brs', lo+mid[:3], s, 11); hit(s, 1+.4*i, i == 0); p('str', hi, s, 35); p('cho', mid+hi, s, 35); ost(s, s+36, ch, True); low(s, L); line('str', M, s); line('str brs', M, s, -12)
# ------------------------------------------------------------------ 588 the top of the year: F G B flat, D C ... and the answer is not there yet
for i, (ch, M) in enumerate((('Eb', 'F5@0+12 G5@12+12 Bb5@24+24'), ('F', 'D6@0+12 C6@12+12 A5@24+20'))):
    s = 588+48*i; lo, mid, hi = V[ch]; d = 48 if i == 0 else 44; p('brs cho', lo, s, d); p('brs', mid, s, d); p('cho', mid+hi, s, d); p('str', hi, s, d); line('str', M, s); line('str brs', M, s, -12); line('mag', M, s, 12); ost(s, s+d, ch, True); [hit(s+f, g, b) for f, g, b in ((0, 2, 1), (12, -1, 0), (18, -4, 0), (24, 0, 0), (36, -1, 0), (42, -4, 0))]
# ------------------------------------------------------------------ 684 the people who built it. One piano
run('pno', 684, 732, 'Bb2 F3 Bb3 D4 F4 D4 Bb3 F3', 6, 14); run('pno', 732, 768, 'Eb3 Bb3 Eb4 G4 Bb4 G4', 6, 14); line('pno', 'Bb4@0+22 F4@24+12 G4@36+12 Bb4@48+30', 684); p('str', 'Bb2 F3 D4', 696, 36); p('str', 'Eb3 Bb3 G4', 732, 36); p('str cho', 'F3 C4 Eb4 A4', 768, 12); run('ost', 756, 780, 'F4 A4 C5 Eb5'); hit(684, -5, 0)
# ------------------------------------------------------------------ 780 "You were there."
for s, ch, M in ((780, 'Eb', 'F5@0+24 G5@24+24'), (828, 'F7', 'Bb5@0+24 A5@24+12 C6@36+12')):
    lo, mid, hi = V[ch]; p('brs cho', lo, s, 48); p('brs', mid, s, 48); p('cho', mid+hi, s, 48); p('str', hi, s, 48); line('str', M, s); line('str', M, s, 12); line('brs str', M, s, -12); ost(s, s+48, ch, True); run('mag', s, s+48, V[ch][1]+V[ch][2][1:], 3, 6); [hit(s+f, g, b) for f, g, b in ((0, 3 if s == 780 else 1, 1), (12, -2, 0), (24, 0, 0), (36, -1, 0), (42, -3, 0))]
# ------------------------------------------------------------------ 876 the dark, full of pictures: "So were we."
p('cho', 'Bb1 F2 Bb2', 876, 46); line('pno brs str', 'D5@6+6 C5@12+6 Bb4@18+18', 876); line('pno brs', 'D5@6+6 C5@12+6 Bb4@18+18', 876, -12); [hit(876+f, -3, 0) for f in (6, 12, 18)]; p('str', 'Bb3 D4 F4', 882, 18)
run('ost', 900, 924, 'Bb4 C5 D5 Eb5 F5 G5 A5 C6'); run('mag', 900, 924, 'Bb3 C4 D4 Eb4 F4 G4 A4 Bb4 C5 D5 Eb5 F5 G5 A5 Bb5 C6', 1.5, 3); p('str cho', 'F3 A3 C4 Eb4', 900, 24); p('str cho', 'A4 C5 Eb5', 912, 12); p('brs', 'F2 C3 F3 A3', 906, 18)
# ------------------------------------------------------------------ 924 one mark, everybody
lo, mid, hi = V['Bb']; p('brs cho', lo+mid, 924, 44); p('cho str', hi, 924, 50); p('str', 'F5 Bb5 D6', 924, 50); p('str', lo+mid[:2], 924, 50); p('brs', 'D5 F5', 924, 38); hit(924, 4, 1); line('mag', 'F6@26+18 Bb6@32+20', 924); run('pno', 972, 996, 'Bb2 F3 Bb3 D4', 6, 24); line('pno', 'D5@996+8 C5@1002+8 Bb4@1008+18'); p('str', 'Bb2 F3 D4', 972, 52); p('pno', 'Bb1 Bb2', 1008, 18)
NOTES = [n for n in NOTES if n[3] > 0]
PNO = 'solo grand piano, slow, emotional, intimate cinematic film score'; STR = 'lush cinematic string orchestra, soaring legato violins and cellos, epic emotional film score'; OST = 'driving staccato string ostinato, spiccato violins and cellos, epic trailer music'; BRS = 'epic heroic brass, french horns, trombones, tuba and trumpets, cinematic film score'; CHO = 'epic choir with pipe organ, cathedral, cinematic film score'; MAG = 'magical orchestra, harp glissando, celesta, glockenspiel, flutes, fantasy film score'; TUT = 'epic cinematic orchestra, full tutti, soaring strings, french horns, brass, choir, timpani, blockbuster film score'; CEL = 'solo cello and strings, romantic, tender, intimate film score'
STYLE = dict(pno=[[0, {PNO: 1}]], str=[[0, {STR: 1}], [690, {CEL: 1}], [764, {STR: 1}]], ost=[[0, {OST: 1}]], brs=[[0, {BRS: 1}]], cho=[[0, {CHO: 1}]], mag=[[0, {MAG: 1}]], tut=[[0, {TUT: 1}], [680, {CEL: 1}], [764, {TUT: 1}]])
if __name__ == '__main__':
    from collections import Counter; print(Counter(n[0] for n in NOTES), len(HIT), 'hits, last note ends at', max(f+d for _, _, f, d in NOTES))
