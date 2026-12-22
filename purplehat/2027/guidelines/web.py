"""python web.py <folder>      the book as a web page: index.html, book.css, fonts/, img/. Pages fit the window; on a phone, tap one to read it close up."""
import os, re, shutil, sys; H = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[1]; shutil.rmtree(O, ignore_errors=True); os.makedirs(O+'/fonts'); os.makedirs(O+'/img')
s = open(H+'/book.html').read(); c = open(H+'/book.css').read().replace('../fonts/', 'fonts/')
for f in sorted(set(re.findall(r'fonts/([\w-]+\.woff2)', c))): shutil.copy(H+'/../fonts/'+f, O+'/fonts/'+f)
for f in sorted(set(re.findall(r'img/([\w-]+\.jpg)', s))): shutil.copy(H+'/img/'+f, O+'/img/'+f)
c += '''
@media screen{html{background:#0D0822;scroll-behavior:smooth}body{background:#0D0822}.sheet{overflow-x:auto;overflow-y:hidden;margin:0 0 18px;scrollbar-width:none}.sheet::-webkit-scrollbar{display:none}.sheet>.page{zoom:var(--z,.5);margin:0 auto}.sheet.near>.page{zoom:calc(var(--z,.5)*2.3);margin:0}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}'''
open(O+'/book.css', 'w').write(c)
s = re.sub(r'(<title>[^<]*</title>)', r'''\1<meta name="claude:search" content="The PurpleHat Events brand guidelines for 2027, a 33-page book: the PhE mark, the ring and the dot, colours, type in three scripts, pictures, motion, sound, words, and templates for badges, signs, slides, stationery, social posts and crew shirts. Blue and white pages with window light. Also called brand book, style guide, identity manual.">''', s, count=1)
s = re.sub(r'<style>.*?</style>', '<link rel="stylesheet" href="book.css">', s, count=1, flags=re.S).replace('content="width=1920"', 'content="width=device-width,initial-scale=1"').replace('<!doctype html>', '<!DOCTYPE html>', 1)
s = s.replace('</body>', '''<script>{
const fit = () => document.documentElement.style.setProperty('--z', Math.min(1, document.documentElement.clientWidth/1920));
document.querySelectorAll('.page').forEach(p => { const w = document.createElement('div'); w.className = 'sheet'; if (p.id) { w.id = p.id; p.removeAttribute('id'); } p.before(w); w.append(p); });
fit(); addEventListener('resize', fit); if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
addEventListener('click', e => { const w = e.target.closest('.sheet'); if (!w || e.target.closest('a') || document.documentElement.clientWidth > 900) return; const x = e.clientX/w.clientWidth, on = w.classList.toggle('near'); if (on) w.scrollLeft = x*w.scrollWidth-w.clientWidth/2; });
}</script></body>''')
open(O+'/index.html', 'w').write(s); print(sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(O) for f in F)//1024, 'KB,', sum(len(F) for _, _, F in os.walk(O)), 'files')
