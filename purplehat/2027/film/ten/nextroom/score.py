"""The score of "The next room.": ONE piece of music from the first second to the last, for a piano and a large orchestra.
Five notes for five syllables: Hap - py - new - year - Ma = A D F# E A. The last one always hangs in the air: the message is on its way and has not arrived. A piano says it while the words are being typed ("Ma" falls on Send).
In the city of chips the horns sing it broadly, in the five places each place is one of the five notes, under water it is heard from far away. When time stands still the piano has it alone. Once around the world it belongs to everybody.
Then the orchestra becomes smaller and smaller and never stops: a chord that rings, a piano in a kitchen, a cello while the lens goes up. Five steps to the door are the five notes again; the fourth one waits, and waits. The door opens, and for the first time the last note is D: home.
Time is counted in frames of the film (24 a second, 12 to a beat). NOTES: (part, midi, first frame, length). HIT: (frame, dB, big) the large drums. DYN: how loud the whole orchestra is, (frame, dB).
Parts: pno piano | str strings that sing | ost strings that run | brs brass | cho choir and organ | mag harp, celesta, high woodwind | all: the whole orchestra in one room"""
import re
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); NOTES = []; HIT = []; END = 912
def mi(n): m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', n); return PC[m[1]]+{'#': 1, 'b': -1, '': 0}[m[2]]+12*(int(m[3])+1)
def p(part, notes, f, d):
    for q in part.split():
        for n in notes.split(): NOTES.append((q, mi(n), f, d))
def line(part, L, up=0):
    """'D4@228+12 A3@240+12': note, frame, length."""
    for w in L.split(): n, f, d = re.fullmatch(r'(.+)@(\d+)\+(\d+)', w).groups(); [NOTES.append((q, mi(n)+up, int(f), int(d))) for q in part.split()]
def run(part, a, b, L, st=3, d=None):
    L = L.split(); [NOTES.append((q, mi(L[i % len(L)]), a+st*i, d or st)) for i in range(int((b-a)/st)) for q in part.split()]
def hit(f, g=0., big=0): HIT.append((f, g, big))
# ---------------------------------------------------------------- 0 in bed: a piano, very near, very soft. The five notes; "Ma" is Send (30)
line('pno', 'A4@0+6 D5@6+6 F#5@12+12 E5@24+6 A4@30+26'); run('pno', 0, 24, 'D3 A3 D4 A3', 6, 12); p('pno', 'C#3 A3', 24, 6); p('pno', 'D2 D3', 30, 26)
# ---------------------------------------------------------------- 33 the room goes: low strings, then everything climbs, and it is minor
p('str', 'D2 D3 A3', 33, 21); p('str', 'D4 F4', 40, 14); p('str', 'A4 D5', 46, 8); p('cho', 'D3 A3 D4', 42, 12); run('ost', 36, 54, 'D4 E4 F4 A4 D5 F5', 3, 3); run('mag', 42, 54, 'D4 F4 A4 D5 F5 A5 D6 F6', 1.5, 3)
# ---------------------------------------------------------------- 54 through the glass, up over the message, and down between the towers
hit(54, -4, 1); p('pno', 'D1 D2', 54, 24); p('pno', 'Bb1 F2 Bb2', 72, 12); run('ost', 54, 72, 'D4 A4 D5 A4 F4 A4', 3); run('ost', 72, 84, 'D4 F4 Bb4 F4', 3); p('str', 'D2 A2 D3 F3', 54, 18); p('str', 'Bb1 F2 Bb2 D3', 72, 12); line('str', 'A4@54+18 Bb4@72+12'); p('brs', 'D3 A3', 60, 12); p('brs', 'F3 Bb3', 72, 12)
run('mag', 57, 66, 'A4 D5 F5 A5 D6 F6', 1.5, 4); run('mag', 73, 84, 'A6 F6 D6 Bb5 A5 F5 D5 Bb4', 1.5, 3); hit(72, -6); hit(78, -7); hit(81, -7)
# ---------------------------------------------------------------- 84 the city of chips, the tunnel, the greetings: the five notes in the horns, broadly. Dm Bb C F
CITY = ((84, 24, 'D2 D3 A3', 'D4 F4 A4', 'D4 A4 D5 A4 F4 A4 D5 A4'), (108, 24, 'Bb1 Bb2 F3', 'D4 F4 Bb4', 'D4 Bb4 D5 Bb4 F4 Bb4 D5 Bb4'), (132, 24, 'C2 C3 G3', 'E4 G4 C5', 'E4 G4 C5 G4 E4 G4 E5 G4'), (156, 12, 'F1 F2 C3', 'F4 A4 C5', 'F4 A4 C5 A4'))
for i, (f, d, lo, hi, o) in enumerate(CITY):
    p('str all', lo, f, d); p('str all', hi, f, d); run('ost', f, f+d, o); p('pno', lo.split()[0]+' '+lo.split()[1], f, d)
    if i: p('cho', hi, f, d)
HORN = 'A3@84+12 D4@96+12 F4@108+24 E4@132+24 A3@156+12'; line('brs all', HORN); line('brs', HORN, 12); line('str', 'A4@84+12 D5@96+12 F5@108+24 E5@132+24 A5@156+12'); line('str', 'A5@108+12 Bb5@120+12 G5@132+12 C6@144+12'); p('brs', 'D2 D3', 84, 24); p('brs', 'Bb1 Bb2', 108, 24); p('brs', 'C2 C3 G3', 132, 24); p('brs', 'F2 C3', 156, 12)
line('mag', ' '.join('%s@%d+5' % (n, f) for f, n in zip(range(99, 168, 3), 'A5 D6 F5 A5 D5 F5 Bb5 D6 F6 D6 Bb5 E6 G5 C6 E6 G6 E6 C6 G5 F5 A5 C6 F6'.split())))          # one for every greeting that flies past
[hit(f, g, b) for f, g, b in ((84, 0, 1), (96, -5, 0), (102, -7, 0), (108, -1, 1), (120, -4, 0), (126, -6, 0), (132, -1, 1), (144, -3, 0), (150, -5, 0), (153, -5, 0), (156, 0, 0), (162, -3, 0), (165, -3, 0))]
# ---------------------------------------------------------------- 168 five places, five beats, five notes
FIVE = ((168, 'A', 4, 'F1 F2 C3 F3', 'C4 F4 A4', 'F4 A4 C5 A4'), (180, 'D', 5, 'Bb1 Bb2 F3', 'D4 F4 Bb4', 'F4 Bb4 D5 Bb4'), (192, 'F', 5, 'D2 D3 A3', 'D4 F4 A4', 'F4 A4 D5 A4'), (204, 'E', 5, 'C2 C3 G3', 'E4 G4 C5', 'G4 C5 E5 C5'), (216, 'A', 5, 'A1 A2 E3', 'A3 D4 E4 A4', 'A4 D5 E5 D5'))
for f, n, o, lo, hi, os_ in FIVE: p('brs all str', lo, f, 12); p('brs all cho', hi, f, 12); p('brs all str', n+str(o), f, 12); p('str all', n+str(o+1), f, 12); p('brs', n+str(o-1), f, 12); run('ost', f, f+12, os_); run('ost', f, f+12, ' '.join(x[:-1]+str(int(x[-1])+1) for x in os_.split())); hit(f, 1, 1); hit(f+6, -4, 0); hit(f+9, -5, 0)
# ---------------------------------------------------------------- 228 under water: the same music, far away and slow. From 252 on it climbs
p('brs all str', 'D1 D2 A2 D3', 228, 22); p('str', 'D3 A3 D4 F4', 228, 24); p('cho', 'D3 A3 D4 F4', 228, 26); run('ost', 228, 252, 'D4 A4 D5 A4 F4 A4 D5 A4'); line('mag', 'A5@228+12 D6@240+12 F6@252+12 E6@264+12'); line('mag', 'A4@228+12 D5@240+12 F5@252+12 E5@264+12'); hit(228, -1, 1); hit(240, -9); hit(252, -8)
p('str cho', 'Bb1 Bb2 F3 Bb3 D4 F4', 252, 12); p('str cho', 'C2 C3 G3 C4 E4 G4', 264, 12); p('brs', 'Bb2 F3', 252, 12); p('brs', 'C3 G3', 264, 12); run('ost', 252, 264, 'Bb4 D5 F5 D5'); run('ost', 264, 276, 'C5 E5 G5 E5'); hit(264, -5)
# ---------------------------------------------------------------- 276 it climbs: the dominant, everything runs up
p('str cho all', 'A1 A2 E3 A3 C#4 E4 G4', 276, 14); p('brs all', 'A1 A2 E3 A3', 276, 14); line('str all', 'A4@276+4 C#5@280+4 E5@284+3 G5@287+3'); line('brs', 'A3@276+4 C#4@280+4 E4@284+3 G4@287+3'); run('ost', 276, 290, 'A4 B4 C#5 D5 E5 F#5 G5 A5 B5', 1.5, 2); run('mag', 276, 290, 'E5 F#5 G5 A5 B5 C#6 D6 E6 G6', 1.5, 3); [hit(f, -5+.35*(f-276), 0) for f in (276, 279, 282, 284, 286, 288)]
# ---------------------------------------------------------------- 290 the largest firework ever: D major, everybody, and it rings and rings. Then a piano, one note at a time
hit(290, 4, 1); p('brs all', 'D1 D2 A2 D3 F#3 A3 D4 F#4 A4', 290, 26); p('str all', 'D2 D3 A3 D4 F#4 A4 D5 F#5 A5 D6', 290, 34); p('cho', 'D3 A3 D4 F#4 A4 D5 F#5', 290, 48); p('pno', 'D1 D2 A2', 290, 30); p('str', 'D3 A3 F#4 A4', 324, 14); run('mag', 293, 302, 'A6 F#6 D6 A5 F#5 D5', 1.5, 6)
line('pno', 'A4@302+12 D5@314+12 F#5@326+12 E5@338+12 A4@350+14'); p('pno', 'D3 F#3 A3', 314, 24); p('pno', 'C#3 E3 A3', 338, 12); p('pno', 'B2 D3 G3', 350, 16)
# ---------------------------------------------------------------- 338 every spark finds its town: strings, harp, then a wave that rises
p('str', 'C#3 A3 E4 A4', 338, 12); p('str', 'G2 D3 B3 D4 G4', 350, 12); p('str cho', 'A2 E3 A3 C#4 E4', 362, 10); line('str', 'A5@338+12 B5@350+12 C#6@362+10'); p('cho', 'D4 G4 B4', 350, 12); run('mag', 338, 350, 'A4 C#5 E5 A5 C#6 E6 A6 E6', 1.5, 4); run('mag', 350, 362, 'G4 B4 D5 G5 B5 D6 G6 D6', 1.5, 4); run('mag', 362, 372, 'A4 D5 E5 A5 D6 E6 A6', 1.5, 4); run('ost', 350, 372, 'D4 G4 B4 G4', 3); p('brs', 'A2 E3', 362, 10); [hit(f, -8+.5*(f-360), 0) for f in (360, 363, 366, 369)]
# ---------------------------------------------------------------- 372 once around the world, with midnight: everybody has the five notes. D A Bm G A
WORLD = ((372, 24, 'D2 D3 A3', 'D4 F#4 A4', 'F#4 A4 D5 A4'), (396, 12, 'C#2 C#3 A3', 'E4 A4 C#5', 'E4 A4 C#5 A4'), (408, 12, 'B1 B2 F#3', 'D4 F#4 B4', 'F#4 B4 D5 B4'), (420, 24, 'G1 G2 D3', 'D4 G4 B4', 'G4 B4 D5 B4'), (444, 12, 'A1 A2 E3', 'E4 A4 C#5', 'A4 C#5 E5 C#5'))
for f, d, lo, hi, o in WORLD: p('brs all str cho', lo, f, d); p('brs all cho', hi, f, d); p('str', hi, f, d); run('ost', f, f+d, o); run('ost', f, f+d, ' '.join(x[:-1]+str(int(x[-1])+1) for x in o.split()))
TUNE = 'A4@372+6 D5@378+6 F#5@384+12 E5@396+12 A4@408+12 B4@420+6 D5@426+6 G5@432+6 F#5@438+6 E5@444+6 G5@450+6'; line('brs all str', TUNE); line('str all cho', TUNE, 12); line('brs', TUNE, -12); run('mag', 372, 396, 'D6 F#6 A6 F#6', 3, 4); run('mag', 396, 408, 'E6 A6 C#6 A6', 3, 4); run('mag', 408, 420, 'D6 F#6 B6 F#6', 3, 4); run('mag', 420, 444, 'D6 G6 B6 G6', 3, 4); run('mag', 444, 456, 'E5 G5 A5 C#6 E6 G6 A6 C#7', 1.5, 3)
[hit(f, g, b) for f, g, b in ((372, 3, 1), (378, -3, 0), (384, 0, 0), (390, -3, 0), (393, -4, 0), (396, 1, 1), (402, -3, 0), (408, 1, 1), (414, -2, 0), (417, -3, 0), (420, 2, 1), (426, -3, 0), (432, 0, 0), (438, -2, 0), (441, -3, 0), (444, 1, 1), (447, -3, 0), (450, -1, 0), (453, 0, 0))]
# ---------------------------------------------------------------- 456 round. The chord rings out over the planet that is a flame
hit(456, 3, 1); p('brs all', 'D2 D3 A3 D4 F#4 A4', 456, 22); p('str all', 'D2 D3 A3 D4 F#4 A4 D5 A5', 456, 26); p('cho', 'D3 A3 D4 F#4 A4', 456, 30); p('pno', 'D1 D2', 456, 26); p('str', 'D3 A3 D4 F#4', 482, 24); run('mag', 459, 468, 'A6 F#6 D6 A5 F#5 D5', 1.5, 6)
# ---------------------------------------------------------------- 480 a kitchen at night: the piano rocks, slowly; the four notes, and the fifth is the telephone that lights up (536)
run('pno', 474, 504, 'D3 A3 F#4 A3 D4', 6, 12); run('pno', 504, 528, 'B2 F#3 D4 F#3', 6, 12); run('pno', 528, 552, 'G2 D3 B3 D3', 6, 12); line('pno', 'A4@480+12 D5@492+12 F#5@504+14 E5@518+18 A4@536+20'); p('str', 'B2 F#3 D4', 506, 22); p('str', 'G2 D3 B3 D4', 528, 24)
# ---------------------------------------------------------------- 552 she reads, she types. The harmony waits with us, and goes nowhere: D/F#, Em, A, A, A
run('pno', 552, 576, 'F#2 D3 A3 D3', 6, 12); run('pno', 576, 600, 'E2 B2 G3 B2', 6, 12); run('pno', 600, 636, 'A2 E3 A3 E3 B3 E3', 6, 12); p('str', 'F#2 D3 A3 D4', 552, 24); p('str', 'E2 B2 G3 D4', 576, 24); p('str', 'A2 E3 A3 D4', 600, 36); line('pno', 'D5@560+14 B4@584+14 A4@608+12 A4@624+10'); line('str', 'E5@612+24')
# ---------------------------------------------------------------- 636 "I can hear you typing." A small smile
line('mag', 'F#5@636+4 A5@639+4 D6@642+10'); p('pno', 'D3 A3 F#4', 636, 16); p('str', 'D3 A3 F#4 D5', 636, 18)
# ---------------------------------------------------------------- 652 up through the ceiling: a cello has the five notes, the strings rise under it. 694: five metres
line('str', 'A3@654+10 D4@664+10 F#4@674+10 E4@684+10 A3@694+18'); p('str', 'D2 A2', 654, 10); p('str', 'B1 F#2 D3', 664, 10); p('str', 'G2 D3 B3', 674, 10); p('str', 'A2 E3 C#4', 684, 10); p('str', 'D2 D3 F#4 D5 A5', 694, 16); line('str', 'A4@664+10 B4@674+10 C#5@684+10'); p('cho', 'D4 G4 B4', 674, 10); p('cho', 'E4 A4 C#5', 684, 10); p('cho', 'D4 F#4 A4 D5', 694, 18); p('brs', 'D3 A3', 684, 26); run('mag', 681, 694, 'A6 G6 F#6 E6 D6 C#6 B5 A5 G5', 1.5, 3); run('pno', 654, 684, 'D3 A3 D4 A3', 5, 10); run('pno', 684, 694, 'C#3 A3', 5, 8); p('pno', 'D2 D3 A3', 694, 16); hit(694, -7, 1)
# ---------------------------------------------------------------- 708 five steps: the piano, one note a step, the bass goes down with it. The fourth note is held, and held
line('pno', 'A4@708+12 D5@720+12 F#5@732+12 E5@744+36'); line('pno', 'D3@708+12 B2@720+12 G2@732+12 A2@744+34'); line('pno', 'F#3@708+12 F#3@720+12 D3@732+12 E3@744+34'); p('str', 'D3 A3', 712, 8); p('str', 'B2 F#3 D4', 720, 12); p('str', 'G2 D3 B3', 732, 12); p('str', 'A2 E3 A3 D4', 744, 26); p('str', 'A2 E3 G3 C#4', 770, 10); line('str', 'E4@744+36 E5@756+24')
# ---------------------------------------------------------------- 780 the door is open: home. Everybody, warm, not loud
p('str', 'D2 D3 A3 D4 F#4 A4', 780, 36); line('str brs', 'D5@780+12'); p('cho', 'D3 A3 D4 F#4', 780, 36); p('brs', 'D2 D3 A3', 780, 36); p('pno', 'D1 D2 D3', 780, 24); run('mag', 780, 792, 'D4 F#4 A4 D5 F#5 A5 D6 F#6', 1.5, 8); hit(780, -5, 1)
line('str', 'A4@792+6 D5@798+6 F#5@804+12 E5@816+12 D5@828+24'); line('str', 'A5@792+6 D6@798+6 F#6@804+12 E6@816+12 D6@828+24'); line('brs', 'A3@792+6 D4@798+6 F#4@804+12 E4@816+12 D4@828+24'); p('str brs cho', 'A2 E3 C#4', 816, 12); p('str cho', 'B2 F#3 D4 F#4', 828, 12); p('str cho', 'G2 D3 B3 G4', 840, 12); run('ost', 792, 816, 'D4 F#4 A4 F#4'); run('ost', 816, 828, 'C#4 E4 A4 E4'); run('ost', 828, 840, 'D4 F#4 B4 F#4'); run('ost', 840, 852, 'D4 G4 B4 G4')
# ---------------------------------------------------------------- 852 once more, small, and at the end the button of the first picture (888)
line('str', 'B4@840+12 A4@852+12 F#5@864+24'); p('str cho', 'D3 A3 D4 F#4', 852, 60); p('str', 'D2 D3', 852, 60); p('brs', 'D3 A3 D4', 852, 36); run('pno', 852, 888, 'D3 A3 D4 F#4 A4 F#4', 6, 14); line('mag', 'A5@852+10 D6@858+10 F#6@864+12 E6@876+10 D6@888+24'); line('pno', 'A4@852+6 D5@858+6 F#5@864+12 E5@876+12 D5@888+24'); p('pno', 'D2 D3 A3', 888, 24); p('str', 'A4 D5', 888, 24)
# ---------------------------------------------------------------- how loud: one arc up to frame 456, a long way down, and one warm wave at the end
DYN = ((0, -9), (30, -9), (40, -7), (54, -4), (72, -5), (84, -2.5), (132, -1.5), (168, 0), (226, 1), (229, -5), (250, -6), (264, -4), (276, -2), (289, 0), (290, 2), (304, 0), (326, -5), (344, -6), (362, -2.5), (371, 0), (372, 2), (420, 2.5), (456, 3), (470, 0), (486, -7), (528, -10), (632, -11), (640, -9), (654, -9), (684, -4), (694, -2.5), (708, -7), (744, -8), (768, -7), (780, -2.5), (816, -1.5), (840, -2.5), (870, -4), (912, -7))
NOTES = [n for n in NOTES if n[3] > 0]
def check():
    """One piece without a hole: at every frame somebody plays."""
    gaps = [f for f in range(END) if not any(a <= f < a+d for _, _, a, d in NOTES)]; return gaps
if __name__ == '__main__':
    from collections import Counter; print(Counter(n[0] for n in NOTES), len(HIT), 'hits; frames in which nobody plays:', check()); print('beyond the end:', [n for n in NOTES if n[2]+n[3] > END+6][:5], 'lowest, highest:', min(n[1] for n in NOTES), max(n[1] for n in NOTES))
    for f in range(0, END, 48): print(f, ' '.join(sorted({q for q, m, a, d in NOTES if a < f+48 and a+d > f})), sum(a < f+24 <= a+d for _, _, a, d in NOTES))
