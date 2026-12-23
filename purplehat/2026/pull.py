"""Pull photos and clips from iPads and iPhones that are plugged into this computer, sorted by device and day.

    python pull.py devices                              which devices are there, are they ready
    python pull.py look   <target> [--events <folder>]  only lists: how many clips and photos on which day (nothing is copied). --events: a disk with one folder per event, its days are shown next to the table
    python pull.py copy   <target> [--days 2026-02-13:2026-02-15,2026-05-02] [--only "Name of device"] [--clips]
    python pull.py check  <target> [--deep]             is everything there, complete, and what is there twice

It only ever READS from the devices: nothing is changed, renamed or deleted there. Hidden and deleted pictures are left alone. A copy that was interrupted goes on where it stopped.
Files arrive as <target>/<device>/<day>/<time>_<folder>_<name>, always the originals. Lists are in <target>/_lists."""
import argparse, asyncio, csv, hashlib, json, os, re, shutil, sqlite3, struct, sys, tempfile, time
from datetime import datetime, timedelta, timezone
CLIP = {'.mov', '.mp4', '.m4v'}; PIC = {'.jpg', '.jpeg', '.heic', '.heif', '.png', '.dng', '.tif', '.tiff', '.cr2', '.cr3', '.nef', '.arw', '.raf', '.webp'}; MORE = CLIP | {'.mts', '.m2ts', '.avi', '.mxf', '.insv', '.braw', '.r3d'}; CHUNK = 4 << 20
ext = lambda p: os.path.splitext(p)[1].lower()
clean = lambda s: re.sub(r'[^\w .()-]+', '', s.replace('\u2019', '').replace("'", '')).strip(' .') or 'device'
def say(*a): print(*a, flush=True)
# ---------------------------------------------------------------- when was it taken
async def taken(read, size, e):
    """The moment of the recording, from the file itself. read(offset, n) gives bytes. None if the file does not say."""
    try:
        if e in MORE:
            o = 0
            for _ in range(60):
                h = await read(o, 16)
                if len(h) < 8: return None
                n, k = struct.unpack('>I4s', h[:8]); n = struct.unpack('>Q', h[8:16])[0] if n == 1 else (size-o if n == 0 else n)
                if k == b'moov':
                    b = await read(o, min(n, 6 << 20)); m = re.search(rb'(20\d\d)-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)[+-]\d\d:?\d\d', b)
                    if m: return datetime(*map(int, m.groups()))                             # Apple writes the local time as text
                    i = b.find(b'mvhd')
                    if i < 0: return None
                    s = struct.unpack('>Q', b[i+8:i+16])[0] if b[i+4] == 1 else struct.unpack('>I', b[i+8:i+12])[0]
                    return (datetime(1904, 1, 1, tzinfo=timezone.utc)+timedelta(seconds=s)).astimezone().replace(tzinfo=None) if s > 3e9 else None
                if n < 8: return None
                o += n
                if o >= size: return None
        b = await read(0, 512 << 10); D = [tuple(map(int, m)) for m in re.findall(rb'(20\d\d):(\d\d):(\d\d) (\d\d):(\d\d):(\d\d)', b)]; D = [d for d in D if 1 <= d[1] <= 12 and 1 <= d[2] <= 31]
        return datetime(*min(D)) if D else None
    except (ValueError, struct.error, OSError): return None
# ---------------------------------------------------------------- where files come from
class Device:
    """An iPad or iPhone, over Apple's own file service. Reading only: list, look, open for reading, read."""
    def __init__(s, serial): s.serial = serial; s.name = serial; s.afc = None
    async def open(s):
        from pymobiledevice3.lockdown import create_using_usbmux
        from pymobiledevice3.services.afc import AfcService
        s.lock = await create_using_usbmux(serial=s.serial, autopair=True, pair_timeout=120); v = s.lock.all_values; s.name = clean(v.get('DeviceName', s.serial)); s.kind = '%s, iOS %s' % (v.get('ProductType', '?'), v.get('ProductVersion', '?')); s.afc = AfcService(s.lock); await s.afc.__aenter__(); return s
    async def close(s):
        for q in (getattr(s, 'afc', None), getattr(s, 'lock', None)):
            try:
                if q is not None: await asyncio.wait_for(q.aclose() if hasattr(q, 'aclose') else q.close(), 10)
            except Exception: pass
        s.afc = s.lock = None
    async def files(s):
        for d in sorted(await s.afc.listdir('/DCIM')):
            if d.startswith('.'): continue
            p = '/DCIM/'+d
            try: L = sorted(await s.afc.listdir(p))
            except Exception: continue
            for n in L:
                if ext(n) in CLIP | PIC:
                    t = await s.afc.stat(p+'/'+n); yield p+'/'+n, t['st_size'], t['st_birthtime']
    async def read_at(s, path):
        h = await s.afc.fopen(path, 'r')
        async def read(o, n): return await s.afc.pread(h, n, o)
        async def done(): await s.afc.fclose(h)
        return read, done
    async def whole(s, path):
        try: return await s.afc.get_file_contents(path)
        except Exception: return None
class Folder:
    """The same for a folder on a disk; also stands in for a device in the tests."""
    def __init__(s, root, name=None): s.root = root; s.serial = root; s.name = clean(name or os.path.basename(root.rstrip('/\\'))); s.kind = 'folder'
    async def open(s): return s
    async def close(s): pass
    async def files(s):
        for r, D, N in os.walk(os.path.join(s.root, 'DCIM')):
            for n in sorted(N):
                p = os.path.join(r, n)
                if ext(n) in CLIP | PIC: t = os.stat(p); yield '/'+os.path.relpath(p, s.root).replace(os.sep, '/'), t.st_size, datetime.fromtimestamp(t.st_mtime)
    async def read_at(s, path):
        f = open(os.path.join(s.root, path.lstrip('/')), 'rb')
        async def read(o, n): f.seek(o); return f.read(n)
        async def done(): f.close()
        return read, done
    async def whole(s, path):
        p = os.path.join(s.root, path.lstrip('/')); return open(p, 'rb').read() if os.path.exists(p) else None
async def sources():
    if os.environ.get('PULL_TEST'): r = os.environ['PULL_TEST']; return [Folder(os.path.join(r, d)) for d in sorted(os.listdir(r)) if os.path.isdir(os.path.join(r, d))]
    try: from pymobiledevice3.usbmux import list_devices
    except ImportError: sys.exit('Missing: python -m pip install "pymobiledevice3>=11,<12"')
    try: L = await list_devices()
    except Exception as e: sys.exit("Apple's USB service does not answer (%s). On Windows: install the app \"Apple Devices\" from the Microsoft Store, open it and leave it open, then try again. If that is not enough: iTunes from apple.com." % type(e).__name__)
    return [Device(x) for x in dict.fromkeys(d.serial for d in L if d.connection_type == 'USB')]
async def ready(verbose=True):
    """Every device that answers. Says in plain words what is missing on the others."""
    async def one(d):
        try: return await asyncio.wait_for(d.open(), 150)
        except Exception as e: say('NOT READY  %s: %s. Unlock the screen and tap "Trust", then run this again.' % (d.serial[:12], type(e).__name__))
    S = await sources()
    if S and isinstance(S[0], Device): say('%d connected. If a screen asks "Trust This Computer?": tap Trust, enter the passcode.' % len(S))
    out = sorted([d for d in await asyncio.gather(*map(one, S)) if d], key=lambda d: (d.name, d.serial))
    names = {}
    for d in out: names[d.name] = names.get(d.name, 0)+1
    for d in out:
        if names[d.name] > 1: d.name += ' '+re.sub(r'\W', '', d.serial)[-4:]                 # four iPads that are all called "iPad"
    if verbose: [say('ready      %s (%s)' % (d.name, d.kind)) for d in out]
    return out
# ---------------------------------------------------------------- what is on them
async def library(d):
    """The device's own list of its pictures: day, hidden, deleted, and which originals are only in iCloud."""
    with tempfile.TemporaryDirectory() as t:
        for x in ('', '-wal', '-shm'):
            b = await d.whole('/PhotoData/Photos.sqlite'+x)
            if b: open(os.path.join(t, 'p.sqlite'+x), 'wb').write(b)
        if not os.path.exists(os.path.join(t, 'p.sqlite')): return None
        try:
            c = sqlite3.connect(os.path.join(t, 'p.sqlite')); R = c.execute('select ZDIRECTORY, ZFILENAME, ZDATECREATED, ZHIDDEN, ZTRASHEDSTATE from ZASSET').fetchall(); c.close()
            return {'/%s/%s' % (a.strip('/'), b): (None if s is None else (datetime(2001, 1, 1, tzinfo=timezone.utc)+timedelta(seconds=s)).astimezone().replace(tzinfo=None), bool(h), bool(z)) for a, b, s, h, z in R if a and b}
        except sqlite3.Error: return None
async def survey(d, out):
    lib = await library(d); L = []; hidden = 0; T = time.time(); there = set()
    async for p, size, birth in d.files():
        there.add(p); q = lib.get(p) if lib else None
        if q and (q[1] or q[2]): hidden += 1; continue
        t = None
        if ext(p) in CLIP or not (q and q[0]):
            read, done = await d.read_at(p); t = await taken(read, size, ext(p)); await done()
        t = t or (q and q[0]) or birth; L.append(dict(path=p, size=size, when=t.strftime('%Y-%m-%d %H:%M:%S')))
        if len(L) % 500 == 0: say('  %s: %d files read' % (d.name, len(L)))
    cloud = [p for p, q in (lib or {}).items() if p.startswith('/DCIM') and ext(p) in CLIP | PIC and p not in there and not q[1] and not q[2]]; os.makedirs(out+'/_lists', exist_ok=True)
    json.dump(dict(name=d.name, serial=d.serial, kind=d.kind, files=L, only_in_icloud=cloud), open('%s/_lists/%s.json' % (out, d.name), 'w'), indent=0)
    say('%s: %d clips, %d photos, %.1f GB (%.0f s)%s%s' % (d.name, sum(ext(x['path']) in CLIP for x in L), sum(ext(x['path']) in PIC for x in L), sum(x['size'] for x in L)/1e9, time.time()-T, ', %d hidden or deleted ones left alone' % hidden if hidden else '', '\n   ATTENTION: %d originals are only in iCloud. On the device: Settings, Apps, Photos, "Download and Keep Originals", wait, then look again.' % len(cloud) if cloud else '' if lib else '\n   (its own list could not be read: compare the number with the Photos app)')); return L
async def events(root, out):
    """The days of every event folder on the disk with the photographer's pictures."""
    R = {}
    for top in sorted(os.listdir(root)):
        p = os.path.join(root, top)
        if not os.path.isdir(p) or top.startswith(('.', '$', 'System Volume')): continue
        F = [os.path.join(r, n) for r, _, N in os.walk(p) for n in N if ext(n) in MORE | PIC and not n.startswith('.')]; C = {}; step = max(1, len(F)//600)            # 600 files tell the days of an event
        async def one(q):
            def rd(o, n):
                with open(q, 'rb') as f: f.seek(o); return f.read(n)
            async def read(o, n): return await asyncio.to_thread(rd, o, n)
            try: return await taken(read, os.path.getsize(q), ext(q))
            except OSError: return None
        for i in range(0, len(F), step*16):
            for t in await asyncio.gather(*[one(q) for q in F[i:i+step*16:step]]):
                if t: k = t.strftime('%Y-%m-%d'); C[k] = C.get(k, 0)+1
        n = sum(C.values()); R[top] = sorted(k for k, v in C.items() if v >= max(2, .02*n)); say('%s: %d files, days: %s' % (top, len(F), ', '.join(R[top]) or 'not written in the files'))
    os.makedirs(out+'/_lists', exist_ok=True); json.dump(R, open(out+'/_lists/_events.json', 'w'), indent=1); return R
def table(out):
    P = [p for p in sorted(os.listdir(out+'/_lists')) if p.endswith('.json') and not p.startswith(('_', '.'))]; S = [json.load(open(out+'/_lists/'+p)) for p in P]; E = json.load(open(out+'/_lists/_events.json')) if os.path.exists(out+'/_lists/_events.json') else {}; T = {}
    for s in S:
        for x in s['files']: q = T.setdefault(x['when'][:10], {}).setdefault(s['name'], [0, 0, 0]); q[0 if ext(x['path']) in CLIP else 1] += 1; q[2] += x['size']
    say('\nDay         '+' | '.join('%-22s' % s['name'][:22] for s in S)+' | Event on the disk')
    for k in sorted(T): say('%s  %s | %s' % (k, ' | '.join('%-22s' % ('%d clips %d photos %.1f GB' % (T[k][s['name']][0], T[k][s['name']][1], T[k][s['name']][2]/1e9))[:22] if s['name'] in T[k] else ' '*22 for s in S), ', '.join(e for e, D in E.items() if k in D)))
# ---------------------------------------------------------------- copying
def days(a):
    if not a: return lambda k: k.startswith('2026')
    R = [(x.split(':')[0], x.split(':')[-1]) for x in a.split(',')]; return lambda k: any(u <= k <= v for u, v in R)
target = lambda out, name, x: os.path.join(out, name, x['when'][:10], '%s_%s_%s' % (x['when'][11:].replace(':', ''), x['path'].split('/')[-2], x['path'].split('/')[-1]))
async def fetch(d, x, to):
    """One file: into .part, size checked, then its name. Returns its fingerprint."""
    os.makedirs(os.path.dirname(to), exist_ok=True); h = hashlib.blake2b(digest_size=16); n = 0; read, done = await d.read_at(x['path'])
    try:
        with open(to+'.part', 'wb') as f:
            while n < x['size']:
                b = await asyncio.wait_for(read(n, min(CHUNK, x['size']-n)), 60)
                if not b: raise IOError('ends after %d of %d bytes' % (n, x['size']))
                h.update(b); await asyncio.to_thread(f.write, b); n += len(b)
            f.flush(); os.fsync(f.fileno())
    finally:
        try: await done()
        except Exception: pass
    if os.path.getsize(to+'.part') != x['size']: raise IOError('wrong size')
    t = datetime.strptime(x['when'], '%Y-%m-%d %H:%M:%S').timestamp(); os.utime(to+'.part', (t, t)); os.replace(to+'.part', to); return h.hexdigest()
async def copy_one(d, out, want, clips):
    p = '%s/_lists/%s.json' % (out, d.name)
    if not os.path.exists(p): await survey(d, out)
    L = [x for x in json.load(open(p))['files'] if want(x['when'][:10]) and (not clips or ext(x['path']) in CLIP)]; log = '%s/_lists/%s.csv' % (out, d.name); have = {}
    if os.path.exists(log): have = {r[0]: r for r in csv.reader(open(log, encoding='utf-8')) if len(r) == 5}
    todo = [x for x in L if not (x['path'] in have and os.path.exists(target(out, d.name, x)) and os.path.getsize(target(out, d.name, x)) == x['size'])]; al = sum(x['size'] for x in todo); free = shutil.disk_usage(out).free
    say('%s: %d files to copy, %.1f GB (%d are already here)' % (d.name, len(todo), al/1e9, len(L)-len(todo)))
    if al > free-20e9: say('%s: NOT ENOUGH ROOM: %.0f GB needed, %.0f GB free (20 GB stay free). Nothing copied from this device.' % (d.name, al/1e9, free/1e9)); return len(todo)
    n = got = bad = 0; T = tl = time.time(); it = iter(todo); lock = asyncio.Lock(); line = [0]
    with open(log, 'a', newline='', encoding='utf-8') as g:
        w = csv.writer(g)
        async def worker():
            """Three of these share the list: while one waits for the disk, another one reads from the device."""
            nonlocal n, got, bad, tl
            for x in it:
                to = target(out, d.name, x)
                for k in range(6):
                    was = line[0]
                    try: q = await fetch(d, x, to); w.writerow([x['path'], x['size'], x['when'], os.path.relpath(to, out).replace(os.sep, '/'), q]); g.flush(); n += 1; got += x['size']; break
                    except Exception as e:
                        if not os.path.isdir(out): raise SystemExit('%s: the target disk is gone. Plug it in again and run copy again.' % d.name)
                        if k == 5: bad += 1; say('%s: %s could not be copied (%s)' % (d.name, x['path'], e)); break
                        async with lock:
                            if line[0] == was:                                               # the first one to notice connects again, for all
                                say('%s: connection lost at %s (%s). Unlock it, plug it in again; I go on by myself.' % (d.name, x['path'], type(e).__name__)); await d.close()
                                for _ in range(int(os.environ.get('PULL_WAIT', 60))):
                                    await asyncio.sleep(5)
                                    try: nm = d.name; await asyncio.wait_for(d.open(), 60); d.name = nm; break
                                    except Exception: d.name = nm
                                line[0] += 1
                if time.time()-tl > 20: tl = time.time(); v = got/(tl-T); say('  %s: %d of %d files, %.1f of %.1f GB, %.0f MB/s, about %.0f minutes to go' % (d.name, n, len(todo), got/1e9, al/1e9, v/1e6, (al-got)/max(v, 1)/60))
        await asyncio.gather(*[worker() for _ in range(int(os.environ.get('PULL_AT_ONCE', 3)))])
    say('%s: DONE, %d files, %.1f GB in %.0f minutes%s' % (d.name, n, got/1e9, (time.time()-T)/60, ', %d FAILED: run copy again' % bad if bad else '')); return bad
def check(out, want, clips, deep):
    tot = miss = 0; H = {}
    for p in sorted(os.listdir(out+'/_lists')):
        if not p.endswith('.json') or p.startswith(('_', '.')): continue
        s = json.load(open(out+'/_lists/'+p)); log = '%s/_lists/%s.csv' % (out, s['name']); R = {r[0]: r for r in csv.reader(open(log, encoding='utf-8')) if len(r) == 5} if os.path.exists(log) else {}; L = [x for x in s['files'] if want(x['when'][:10]) and (not clips or ext(x['path']) in CLIP)]; bad = []
        for x in L:
            to = target(out, s['name'], x); ok = os.path.exists(to) and os.path.getsize(to) == x['size'] and x['path'] in R
            if ok and deep:
                h = hashlib.blake2b(digest_size=16)
                with open(to, 'rb') as f:
                    for b in iter(lambda: f.read(CHUNK), b''): h.update(b)
                ok = h.hexdigest() == R[x['path']][4]
                if not ok: os.replace(to, to+'.damaged')                                     # so that the next copy fetches it again
            if ok: H.setdefault(R[x['path']][4], []).append(R[x['path']][3])
            else: bad.append(x['path'])
        tot += len(L); miss += len(bad); say('%s: %d of %d files are here and complete%s' % (s['name'], len(L)-len(bad), len(L), '' if not bad else ', MISSING OR DAMAGED, run copy again: '+', '.join(bad[:5])+(' ...' if len(bad) > 5 else '')))
    D = [v for v in H.values() if len(v) > 1]; json.dump(D, open(out+'/_lists/_twice.json', 'w'), indent=1); say('%d files, %d missing, %d are there more than once (list: _lists/_twice.json; nothing is deleted)' % (tot, miss, sum(len(v)-1 for v in D))); return miss
async def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=('devices', 'look', 'copy', 'check')); a.add_argument('target', nargs='?'); a.add_argument('--events'); a.add_argument('--days'); a.add_argument('--only'); a.add_argument('--clips', action='store_true'); a.add_argument('--deep', action='store_true'); a = a.parse_args(); want = days(a.days)
    if a.what != 'devices' and not a.target: sys.exit('Where to? python pull.py %s <target folder>' % a.what)
    if a.what == 'check': return check(a.target, want, a.clips, a.deep)
    D = [] if a.what == 'look' and a.only == 'none' else await ready()
    if a.only and a.only != 'none':
        for d in D:
            if d.name != a.only: await d.close()
        D = [d for d in D if d.name == a.only]
    if not D and a.only != 'none': say('No device is ready.')
    r = 0
    if a.what == 'look':
        os.makedirs(a.target, exist_ok=True)
        if a.events: await events(a.events, a.target)
        for q in await asyncio.gather(*[survey(d, a.target) for d in D], return_exceptions=True):
            if isinstance(q, Exception): say('A device stopped answering:', type(q).__name__, q); r = 1
        table(a.target)
    if a.what == 'copy': os.makedirs(a.target, exist_ok=True); r = sum(await asyncio.gather(*[copy_one(d, a.target, want, a.clips) for d in D]))
    for d in D: await d.close()
    return r
if __name__ == '__main__':
    try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError: pass
    sys.exit(1 if asyncio.run(main()) else 0)
