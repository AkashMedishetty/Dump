"""The score of the 90-second wrap-up: 120 beats a minute, a beat is 12 units, a bar 48. The same two calls as before (F G B flat rises, D C B flat answers), now with room to grow:
0 the drum stands still in the air | 144 round things, one on every beat | 240 strings and low brass | 624 horns, choir | 1008 a club for three bars, the bass climbs | 1344 everybody, faster and faster | 1632 one bar of fire, then almost nothing: a cello, a piano | 1776 the lens pulls back, one long rise | 1920 "2027": B flat major, everybody | 1968 the mark."""
from wrap.notes import *; from wrap import notes as N_
NOTES[:] = []; HIT[:] = []; END = 2136; BARS = {}
WAY = N_.WAY; UP = N_.UP; HO = N_.HO
def chord(s, ch, d, brs=14, cho=False, st=True):
    lo, mid, hi = V[ch]; BARS[s] = ch; brs and p('brs', lo+mid[:3], s, brs); st and p('str', lo[1:]+mid, s, d); cho and p('cho', mid+hi[:2], s, d)
# ------------------------------------------------------------------ 0 the drummer, time crawls
lo, mid, hi = V['Gm']; hit(0, 3, 1); p('brs', lo+mid, 0, 26); p('cho', mid+hi, 0, 46); p('str', hi, 0, 46); line('str', 'D5@24+12 F5@36+12', 0, 12); ost(24, 48, 'Gm')
hit(48, 0, 0); p('str cho', lo[1:]+mid, 48, 47); ost(48, 96, 'Gm'); line('str mag', 'F5@0+12 G5@12+12 Bb5@24+24', 48); low(48, 'G2@24+6 Bb2@30+6 C3@36+6 D3@42+6')
lo, mid, hi = V['Eb']; hit(96, 1, 0); p('brs', lo+mid, 96, 20); p('str cho', mid+hi, 96, 46); ost(96, 144, 'Eb', True); line('str', 'G5@0+12 Bb5@12+12 D6@24+22', 96); low(96, 'Eb2@24+6 F2@30+6 G2@36+3 A2@39+3 Bb2@42+3 B2@45+3')
# ------------------------------------------------------------------ 144 one round thing on every beat: plucked, light, forward
for i, (ch, M) in enumerate((('Gm', 'G5@0+6 D5@6+6 Bb5@12+6 G5@18+6 A5@24+6 F5@30+6 C6@36+6 A5@42+6'), ('Eb', 'Bb5@0+6 G5@6+6 D6@12+6 Bb5@18+6 C6@24+6 A5@30+6 D6@36+3 Eb6@39+3 F6@42+6'))):
    s = 144+48*i; lo, mid, hi = V[ch]; BARS[s] = ch; line('mag', M, s); line('ost', M, s, -12); ost(s, s+48, ch); p('str', mid, s, 46); [(p('brs', lo[1:], s+12*q, 4), hit(s+12*q, -1 if q == 0 else -4, 0)) for q in range(4)]
hit(144, 2, 1); p('str cho', 'F4 A4 C5 Eb5', 228, 12)
# ------------------------------------------------------------------ 240 the first eight bars
for i, ch in enumerate(('Gm', 'Gm', 'Eb', 'Bb', 'F', 'Gm', 'Eb', 'F')):
    s = 240+48*i; big = i in (0, 3, 5); chord(s, ch, 47, 14, i > 2); hit(s, 1 if big else -1.5, big); ost(s, s+48, ch, i > 4); line('str', UP[ch] if i != 1 else 'Bb5@6+6 A5@12+6 F5@18+29', s); line('pno mag', UP[ch] if i != 1 else 'Bb5@6+6 A5@12+6 F5@18+29', s); low(s, WAY['F_' if i == 7 else ch])
# ------------------------------------------------------------------ 624 the next eight: horns sing, the choir comes in
for i, ch in enumerate(('Gm', 'Eb', 'Bb', 'F', 'Gm', 'Eb', 'Bb', 'F')):
    s = 624+48*i; big = i % 2 == 0; lo, mid, hi = V[ch]; BARS[s] = ch; p('brs', lo+mid[:3], s, 20); hit(s, 1 if big else 0, big); hit(s+12, -4, 0); p('str', hi, s, 47); p('cho', mid+hi[1:3], s, 47); ost(s, s+48, ch, True); up = 0 if i < 4 else 12; line('brs', HO[ch], s, -12); line('str', HO[ch], s, up); i > 3 and line('str', HO[ch], s); low(s, WAY['F_' if ch == 'F' and i == 3 else ch])
# ------------------------------------------------------------------ 1008 three bars of club: short chords off the beat, a bass in eighths
for i, ch in enumerate(('Cm', 'Eb', 'F')):
    s = 1008+48*i; lo, mid, hi = V[ch]; BARS[s] = ch; hit(s, 1, i == 0); [p('brs', lo[:2], s+6*q, 4) for q in range(8)]; [p('ost str', mid[1:]+hi[:2], s+12*q+6, 3) for q in range(4)]; [p('brs', mid, s+12*q+6, 3) for q in range(4)]; line('mag str', ('G5@0+9 Bb5@9+9 C6@18+18 G5@36+12', 'Bb5@0+9 G5@9+9 F5@18+18 G5@36+12', 'C6@0+9 A5@9+9 F5@18+12 G5@30+6 A5@36+6 C6@42+6')[i], s); p('cho', mid, s, 47)
# ------------------------------------------------------------------ 1152 the bass climbs
CL = ((1152, 'Gm', 48, 'G2@12+6 G2@18+6 Bb2@24+6 C3@30+6 D3@36+6 D3@42+6', 'D6@0+24 Bb5@24+12 G5@36+12'), (1200, 'Eb', 48, 'Eb2@12+6 Eb2@18+6 G2@24+6 A2@30+6 Bb2@36+6 C3@42+6', 'G5@0+24 Bb5@24+12 C6@36+12'), (1248, 'F', 24, 'F2@12+6 A2@18+6', 'A5@0+12 C6@12+12'), (1272, 'Gm', 48, 'G2@12+6 G2@18+6 A2@24+6 Bb2@30+6 C3@36+6 C#3@42+6', 'Bb5@0+24 D6@24+24'), (1320, 'D', 24, 'D3@12+3 E3@15+3 F#3@18+3 A3@21+3', 'C6@0+12 D6@12+12'))
for i, (s, ch, d, L, M) in enumerate(CL): lo, mid, hi = V[ch]; BARS[s] = ch; p('brs', lo+mid[:3], s, 11); hit(s, .6+.2*i, i in (0, 3)); p('str', hi, s, d-1); p('cho', mid+hi, s, d-1); ost(s, s+d, ch, True); low(s, L); line('str', M, s); line('str brs', M, s, -12)
# ------------------------------------------------------------------ 1344 everybody
TOP = (('Gm', 'F5@0+12 G5@12+12 Bb5@24+24'), ('Bb', 'D6@0+12 C6@12+12 Bb5@24+24'), ('Eb', 'F5@0+12 G5@12+12 Bb5@24+24'), ('F', 'C6@0+12 Bb5@12+12 A5@24+24'), ('Cm', 'G5@0+12 C6@12+12 Eb6@24+24'), ('D', 'D6@0+12 C6@12+12 A5@24+12 F#5@36+12'))
for i, (ch, M) in enumerate(TOP):
    s = 1344+48*i; lo, mid, hi = V[ch]; BARS[s] = ch; p('brs cho', lo, s, 46); p('brs', mid, s, 30); p('cho', mid+hi, s, 47); p('str', hi, s, 47); line('str', M, s); i > 1 and line('str', M, s, 12 if i < 4 else 0); line('str brs', M, s, -12); line('mag', M, s, 12 if i < 4 else 0); ost(s, s+48, ch, True); [hit(s+f, g+.2*i, b) for f, g, b in ((0, 1.5, i % 2 == 0), (12, -2, 0), (18, -5, 0), (24, -.5, 0), (36, -2, 0), (42, -5, 0))]; low(s, 'D3@36+3 E3@39+3 F#3@42+3 A3@45+3' if ch == 'D' else WAY.get(ch, 'C3@24+6 C3@30+6 D3@36+6 Eb3@42+3 E3@45+3'))
# ------------------------------------------------------------------ 1632 one bar of fire, then time hardly moves
lo, mid, hi = V['Eb']; BARS[1632] = 'Eb'; p('brs cho', lo+mid, 1632, 46); p('str cho', hi, 1632, 46); line('str', 'F5@0+12 G5@12+12 Bb5@24+22', 1632); line('str', 'F5@0+12 G5@12+12 Bb5@24+22', 1632, 12); line('brs', 'F5@0+12 G5@12+12 Bb5@24+22', 1632, -12); ost(1632, 1678, 'Eb', True); line('mag', 'F5@0+12 G5@12+12 Bb5@24+22', 1632, 12); [hit(1632+f, g, b) for f, g, b in ((0, 3, 1), (12, 0, 0), (24, 1, 0), (36, 0, 0), (42, -3, 0))]
run('pno', 1680, 1776, 'Eb3 Bb3 Eb4 G4 Bb4 G4 Eb4 Bb3', 6, 18); line('pno str', 'Bb4@0+30 G4@30+18 F4@48+24 G4@72+12 Bb4@84+12', 1680); p('str', 'Eb2 Bb2 G3', 1680, 48); p('str', 'F2 C3 A3', 1728, 46); p('cho', 'Eb4 G4 Bb4', 1704, 24); p('cho', 'F4 A4 C5', 1728, 46); hit(1680, -4, 1)
# ------------------------------------------------------------------ 1776 the lens pulls back
for i, (ch, M) in enumerate((('Eb', 'F4@0+12 G4@12+12 Bb4@24+24'), ('F', 'G4@0+12 A4@12+12 C5@24+24'), ('F7', 'Bb4@0+12 C5@12+12 D5@24+12 Eb5@36+12'))):
    s = 1776+48*i; lo, mid, hi = V[ch]; BARS[s] = ch; p('str', lo[1:]+mid, s, 48); p('cho', mid if i == 0 else mid+hi, s, 48); line('str', M, s); i > 0 and line('str', M, s, 12); line('brs', M, s, -12) if i else None; i == 2 and p('brs', lo+mid, s, 44); run('ost', s, s+48, V[ch][1]+V[ch][2][:3] if i < 2 else 'F4 A4 C5 Eb5 F5 Eb5 C5 A4', 3 if i < 2 else 3); run('mag', s, s+48, V[ch][1]+V[ch][2], 6 if i == 0 else 3, 8); hit(s, -4+2*i, 0); i == 2 and [hit(s+12*q, -4+q, 0) for q in (1, 2, 3)]
run('ost str', 1896, 1920, 'F4 G4 A4 Bb4 C5 D5 Eb5 F5'); run('mag', 1896, 1920, 'F4 G4 A4 Bb4 C5 D5 Eb5 F5 G5 A5 Bb5 C6 D6 Eb6 F6 G6', 1.5, 3)
# ------------------------------------------------------------------ 1920 2027, and 1968 the mark
for s, M, d in ((1920, 'F5@0+12 G5@12+12 Bb5@24+24', 48), (1968, 'D6@0+12 C6@12+12 Bb5@24+30', 60)):
    lo, mid, hi = V['Bb']; BARS[s] = 'Bb'; p('brs cho', lo+mid, s, d-2); p('cho str', hi, s, d); line('str', M, s); line('str', M, s, 12); line('brs', M, s, -12); line('mag', M, s, 12); p('str', lo+mid[:2], s, d); hit(s, 4, 1); ost(s, s+(48 if s < 1968 else 24), 'Bb', True); s < 1968 and [hit(s+f, g, 0) for f, g in ((12, -1), (24, 0), (36, -1), (42, -4))]
p('brs', 'F2 C3 F3 A3', 1950, 17); run('pno', 2028, 2064, 'Bb2 F3 Bb3 D4', 6, 24); line('pno', 'D5@2052+12 C5@2064+12 Bb4@2076+30'); p('str', 'Bb2 F3 D4', 2028, 78); p('pno', 'Bb1 Bb2', 2076, 40)
NOTES[:] = [n for n in NOTES if n[3] > 0]
PNO, STR, OST, BRS, CHO, MAG, TUT, CEL = N_.PNO, N_.STR, N_.OST, N_.BRS, N_.CHO, N_.MAG, N_.TUT, N_.CEL
STYLE = dict(pno=[[0, {PNO: 1}]], str=[[0, {STR: 1}], [1676, {CEL: 1}], [1772, {STR: 1}]], ost=[[0, {OST: 1}]], brs=[[0, {BRS: 1}]], cho=[[0, {CHO: 1}]], mag=[[0, {MAG: 1}]], tut=[[0, {TUT: 1}], [1676, {CEL: 1}], [1772, {TUT: 1}]])
if __name__ == '__main__':
    from collections import Counter; print(Counter(n[0] for n in NOTES), len(HIT), 'hits, last note ends at', max(f+d for _, _, f, d in NOTES), 'of', END); g = np.zeros(END+60) if False else None
