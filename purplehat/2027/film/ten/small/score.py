"""The score of "It starts small.": ONE piece of music from the first second to the last, for a large orchestra.
Seven notes, D A D C D F E. A piano says them once, slowly. After that they never leave: the low brass hammers them in the storm, the horns sing them when time stands still, the violins carry them over the city, a cello says them for love,
the piano plays the accompaniment alone when somebody is gone, and in front of the black hole every beat is one of the seven. Then the piano again, one note at a time, and everybody at once, in D major.
Time is counted in frames of the film (24 a second, 12 to a beat). NOTES: (part, midi, first frame, length). The harmony moves on, the pulse goes through; nothing stops except where the picture is black.
Parts: pno piano | str strings that sing | ost strings that run | brs brass | cho choir and organ | mag harp, celesta, high woodwind | all: the whole orchestra in one room"""
import re
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); NOTES = []; HIT = []
def mi(n): m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n); return PC[m[1]]+{'#': 1, 'b': -1, '': 0}[m[2]]+12*(int(m[3])+1)
def p(part, notes, f, d):
    for q in part.split():
        for n in notes.split(): NOTES.append((q, mi(n), f, d))
def line(part, L, up=0):
    """'D4@228+12 A3@240+12': note, frame, length."""
    for w in L.split(): n, f, d = re.fullmatch(r'(.+)@(\d+)\+(\d+)', w).groups(); [NOTES.append((q, mi(n)+up, int(f), int(d))) for q in part.split()]
def run(part, a, b, L, st=3, d=None):
    L = L.split(); [NOTES.append((q, mi(L[i % len(L)]), a+st*i, d or st)) for i in range(int((b-a)/st)) for q in part.split()]
def hit(f, g=0., big=0): HIT.append((f, g, big))                                              # the big drums
def riff(a, root='D', scale=1.):
    """The seven notes of the low brass, ten quavers long."""
    N = dict(D='D A D C D F E')[root].split(); O = dict(D=3, A=2, C=3, F=3, E=3)
    for n, o, d in zip(N, (0, 2, 3, 4, 5, 7, 8), (10, 6, 6, 6, 10, 6, 11)): p('brs all', '%s%d %s%d' % (n, O[n], n, O[n]-1), a+6*o, d); hit(a+6*o, -2 if o else 0, o == 0)
# ---------------------------------------------------------------- 0 a watch, a butterfly
run('pno', 0, 60, 'D2 A2 D3 F3 A3 F3 D3 A2 D3 A2', 6, 14); run('pno', 60, 96, 'Bb1 F2 Bb2 D3 F3 D3', 6, 14); run('pno', 96, 120, 'C2 G2 C3 E3', 6, 14)
line('pno', 'D5@0+12 A4@12+12 D5@24+12 C5@36+12 D5@48+12 F5@60+36 E5@96+24')
p('str', 'D3 A3 F4', 40, 20); p('str', 'Bb2 F3 D4 F4', 60, 36); p('str', 'C3 G3 E4 G4 C5', 96, 24); p('cho', 'E4 G4 C5', 100, 20)
# ---------------------------------------------------------------- 120 the storm
riff(120); p('brs all', 'D4 A4', 120, 42); p('brs all', 'F4 Bb4', 162, 6); p('brs all', 'G4 C5', 168, 12)
p('str all', 'A4 D5 A5', 120, 42); p('str all', 'Bb4 F5 Bb5', 162, 6); p('str all', 'C5 G5 C6', 168, 12); p('cho', 'D4 F4 A4 D5', 120, 42); p('cho', 'F4 Bb4 D5', 162, 6); p('cho', 'E4 G4 C5 E5', 168, 12)
run('ost', 120, 162, 'D5 D5 A5 D5 F5 D5 A5 D5'); run('ost', 162, 168, 'D5 F5'); run('ost', 168, 180, 'E5 C5 G5 C5')
# ---------------------------------------------------------------- 180 under water: the storm goes on above us, far away
run('ost', 180, 207, 'D4 A4 D5 A4 F4 A4 D5 A4'); p('brs', 'D2 A2 D3', 180, 27); p('cho', 'D3 A3 D4 E4 A4', 180, 27); p('str all', 'D3 A3 D4', 180, 27)
# ---------------------------------------------------------------- 208 the duck. It is a very serious moment
p('brs all', 'Bb1 Bb2 F3 Bb3 D4 F4 Bb4 D5', 208, 22); p('str all', 'F4 Bb4 D5 F5 Bb5 D6', 208, 44); p('cho', 'Bb3 D4 F4 Bb4 D5', 208, 44); hit(208, 2, 1)
line('brs', 'D4@230+10 A3@240+12 D4@252+12 C4@264+6 D4@270+6 F4@276+12 E4@288+12'); line('mag', 'D6@230+10 A5@240+12 D6@252+12 C6@264+6 D6@270+6 F6@276+12 E6@288+12')
p('str', 'Bb2 F3', 230, 22); p('str cho', 'G2 D3 Bb3 D4 G4', 252, 24); p('str cho', 'A2 D3 A3 D4 F4', 276, 12); p('str cho', 'A2 E3 G3 C#4 E4', 288, 12)
run('mag', 234, 252, 'Bb3 D4 F4 Bb4 D5 F5', 3, 6); run('mag', 252, 276, 'G3 Bb3 D4 G4 Bb4 D5 G5 Bb5', 3, 6); run('mag', 276, 300, 'A3 D4 F4 A4 C#5 E5 G5 A5', 3, 6)
# ---------------------------------------------------------------- 300 off its hinges: the bass walks down, everything else runs up
for i, n in enumerate(('D', 'C#', 'C', 'B', 'Bb')): o = 3 if n in ('D', 'C#', 'C') else 2; p('brs all', '%s%d %s%d' % (n, o, n, o-1), 300+12*i, 12); hit(300+12*i, -1+.4*i, i == 0)
p('cho all', 'A3 D4 F4', 300, 48); p('cho all', 'Bb3 D4 F4 Bb4', 348, 12); line('str all', 'D5@300+12 E5@312+12 F5@324+12 G5@336+12 A5@348+12'); line('str', 'D5@300+12 E5@312+12 F5@324+12 G5@336+12 A5@348+12', -12)
run('ost', 300, 312, 'D4 F4 A4 D5'); run('ost', 312, 324, 'C#4 F4 A4 C#5'); run('ost', 324, 336, 'C5 F4 A4 D5'); run('ost', 336, 348, 'B4 D5 F5 A5'); run('ost', 348, 360, 'Bb4 D5 F5 Bb5')
run('mag', 300, 330, 'D4 E4 F4 G4 A4 Bb4 C5 D5 E5 F5 G5 A5 Bb5 C6 D6 E6 F6 G6 A6 Bb6', 1.5, 3); run('mag', 330, 360, 'A6 F6 D6 B5 A5 F5 D5 B4 A4 F4 Bb4 D5 F5 A5 Bb5 D6 F6 A6 Bb6 D7', 1.5, 3)
# ---------------------------------------------------------------- 360 people at work: the riff below, the seven notes, long, above
riff(360); line('brs all', 'Bb2@420+12 F2@432+6 Bb2@438+6 A2@444+6 Bb2@450+6 C3@456+12 G2@468+6 C3@474+6 Bb2@480+6 C3@486+6'); line('brs all', 'Bb1@420+36 C2@456+36'); p('brs all', 'D4 F4 A4', 360, 60); p('brs all', 'D4 F4 Bb4', 420, 36); p('brs all', 'E4 G4 C5', 456, 36)
MEL = 'D5@360+24 A4@384+12 D5@396+24 C5@420+12 D5@432+24 F5@456+18 E5@474+18'; line('str all', MEL); line('str', MEL, 12); line('str', MEL, -12)
run('ost', 360, 420, 'D5 A4 D5 F5 D5 A4 D5 A5'); run('ost', 420, 456, 'D5 Bb4 D5 F5 D5 Bb4 F5 Bb5'); run('ost', 456, 492, 'E5 C5 E5 G5 E5 C5 G5 C6'); run('ost', 360, 420, 'D4 A3 D4 F4'); run('ost', 420, 456, 'D4 Bb3 D4 F4'); run('ost', 456, 492, 'E4 C4 E4 G4')
p('cho', 'D4 F4 Bb4', 420, 36); p('cho', 'E4 G4 C5 E5', 456, 36); [hit(420+f, -2+.05*f, f in (0, 36)) for f in (0, 12, 18, 24, 30, 36, 48, 54, 60, 63, 66, 69)]
# ---------------------------------------------------------------- 492 won
p('brs all', 'F1 F2 C3 F3 A3 C4', 492, 36); line('brs all', 'F4@492+12 C4@504+6 F4@510+6 E4@516+6 F4@522+6'); p('brs', 'A4 C5', 492, 36); p('str all', 'F4 A4 C5 F5 A5 C6', 492, 36); p('cho', 'F4 A4 C5 F5', 492, 36); run('ost', 492, 528, 'F5 C5 A4 C5 F5 A5 C5 A4')
p('brs all', 'Bb1 Bb2 F3 Bb3 D4', 528, 36); line('brs all', 'Bb4@528+12 F4@540+6 Bb4@546+6 A4@552+6 Bb4@558+6'); p('brs', 'D5', 528, 36); p('str all', 'F4 Bb4 D5 F5 Bb5 D6', 528, 36); p('cho', 'F4 Bb4 D5 F5', 528, 36); run('ost', 528, 564, 'F5 D5 Bb4 D5 F5 Bb5 D5 Bb4')
[hit(f, g, b) for f, g, b in ((492, 1, 1), (504, -3, 0), (510, -3, 0), (516, -2, 0), (528, 0, 1), (540, -3, 0), (546, -3, 0), (552, -2, 0), (558, -2, 0), (564, 0, 1))]
p('cho', 'C2 G2 C3 G3 E4 G4 C5', 564, 36); p('str', 'G4 C5 E5 E6', 564, 36); run('mag', 564, 600, 'E5 G5 C6 E6 C6 G5', 6, 9)
# ---------------------------------------------------------------- 600 love, 660 loss
run('pno', 600, 636, 'F2 C3 F3 A3 C4 A3', 6, 14); run('pno', 636, 660, 'Bb1 F2 Bb2 D3', 6, 14); line('str', 'F4@600+12 C4@612+12 F4@624+12 A4@636+12 G4@648+12'); p('str', 'F2 C3 A3', 600, 36); p('str', 'Bb2 F3 D4', 636, 24)
run('pno', 660, 684, 'D2 A2 D3 F3', 6, 14); run('pno', 684, 708, 'Bb1 F2 Bb2 D3', 6, 18); p('str', 'D3 A5', 660, 46)
# ---------------------------------------------------------------- 708 panic
p('str', 'D3 Eb3 D5 Eb5', 708, 33); p('str', 'Ab5 A5', 720, 21); p('brs', 'D2', 708, 33); p('cho', 'D3 Eb3 Ab3', 714, 27)
p('brs all str cho', 'D2 G#2 D3 C#4 D4 Eb4 G#4 D5 Eb5 C#6', 741, 10); hit(741, 2, 1); run('ost', 753, 768, 'D6 D6 D6 D6 D6', 3, 2); run('ost', 753, 768, 'Eb6 Eb6 Eb6 Eb6 Eb6', 3, 2); p('brs', 'A1 A2', 756, 12)
# ---------------------------------------------------------------- 768 the snap: soft, and then not
for f, c, h in ((768, 'D2 A2 D3 F3 A3', 'A4 D5'), (780, 'F2 C3 F3 A3', 'C5 F5'), (792, 'Bb1 F2 Bb2 D3 F3', 'D5 F5'), (804, 'C2 G2 C3 E3 G3', 'E5 G5'), (816, 'A1 E2 A2 C#3 E3', 'E5 A5')): p('str cho all', c, f, 12); p('str cho all', h, f, 12); hit(f, -6+(f-768)/12, 0)
line('brs all', 'D4@768+12 A3@780+12 D4@792+12 C4@804+6 D4@810+6 F4@816+6 E4@822+6'); run('ost', 792, 804, 'D5 F5 Bb4 F5'); run('ost', 804, 816, 'E5 G5 C5 G5'); run('ost', 816, 828, 'E5 A5 C#5 A5')
# ---------------------------------------------------------------- 828 the black hole: seven beats, seven notes
H7 = ((828, 'D', 5, 'D1 D2 A2 D3 F3 A3', 'D4 F4 A4'), (840, 'A', 4, 'F1 F2 C3 F3 A3', 'C4 F4 A4'), (852, 'D', 5, 'Bb1 Bb2 F3 Bb3', 'D4 F4 Bb4'), (864, 'C', 5, 'F1 F2 C3 F3 A3', 'C4 F4 A4'), (876, 'D', 5, 'G1 G2 D3 G3 Bb3', 'D4 G4 Bb4'), (888, 'F', 5, 'Bb1 Bb2 F3 Bb3', 'D4 F4 Bb4'), (900, 'E', 5, 'A1 A2 E3 A3 C#4', 'E4 G4 C#5'))
for f, n, o, lo, hi in H7: d = 12 if f < 900 else 11; p('brs all', lo, f, d); p('cho all', hi, f, d); p('cho', lo, f, d); p('brs all str', n+str(o), f, d); p('str all', n+str(o+1), f, d); p('brs', n+str(o-1), f, d); hit(f, 1, 1); hit(f+6, -3, 0); hit(f+9, -5, 0); a = hi.split(); run('ost', f, f+d, ' '.join((a[0], a[1], a[2], a[1]))); run('ost', f, f+d, ' '.join(x[:-1]+str(int(x[-1])+1) for x in (a[0], a[1], a[2], a[1])))
# ---------------------------------------------------------------- 912 nothing. One small light, then thousands
line('pno', 'D5@924+12 A4@936+10 D5@946+8 C#5@954+6 D5@960+5 F#5@965+4 E5@969+3'); line('pno', 'D3@924+14 F#3@936+14 A3@946+12 D3@954+14 A2@960+12')
p('str', 'D3 A3 D4 F#4', 936, 36); p('str', 'A4 D5 A5', 948, 24); p('cho', 'D4 F#4 A4 D5', 948, 24); run('mag', 948, 972, 'D4 E4 F#4 G4 A4 B4 C#5 D5 E5 F#5 G5 A5 B5 C#6 D6 E6', 1.5, 3); run('ost', 954, 972, 'A4 D5 F#5 D5')
# ---------------------------------------------------------------- 972 everybody
F9 = ((972, 30, 'D2 D3 A3', 'D4 F#4 A4'), (1002, 18, 'B1 B2 F#3', 'D4 F#4 B4'), (1020, 12, 'A1 A2 E3', 'E4 A4 C#5'), (1032, 24, 'G1 G2 D3', 'D4 G4 B4'), (1056, 24, 'A1 A2 E3', 'E4 A4 C#5'), (1080, 44, 'D2 D3 A3', 'D4 F#4 A4'))
for f, d, lo, hi in F9: p('brs all cho', lo, f, d); p('brs all cho', hi, f, d); p('str', lo, f, d); a = hi.split(); f < 1080 and [run('ost', f, f+d, ' '.join(x[:-1]+str(int(x[-1])+k) for x in (a[0], a[1], a[2], a[1]))) for k in (0, 1)]
TOP = 'D5@972+12 A4@984+6 D5@990+6 C#5@996+6 D5@1002+12 F#5@1014+6 E5@1020+12 G5@1032+12 D5@1044+6 G5@1050+6 A5@1056+12 E5@1068+6 C#6@1074+6 D6@1080+44'; line('brs all str cho', TOP); line('str all', TOP, 12); p('str cho', 'F#5 A5', 1080, 44)
[hit(f, g, b) for f, g, b in ((972, 3, 1), (984, -1, 0), (990, -1, 0), (996, -1, 0), (1002, 1, 0), (1008, -3, 0), (1014, 0, 0), (1020, 1, 1), (1026, -2, 0), (1029, -2, 0), (1032, 2, 1), (1044, -1, 0), (1050, -1, 0), (1056, 1, 1), (1062, -2, 0), (1068, -1, 0), (1071, -1, 0), (1074, 0, 0), (1077, 0, 0), (1080, 3, 1))]
line('mag', 'A5@1083+20 D6@1089+20 F#6@1095+30'); run('mag', 972, 1080, 'D6 F#6 A6 F#6', 6, 6)
NOTES = [n for n in NOTES if n[3] > 0]
if __name__ == '__main__':
    from collections import Counter; print(Counter(n[0] for n in NOTES), len(HIT))
