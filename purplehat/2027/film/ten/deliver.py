"""Puts a finished film of this computer into the person's private repository, in pieces of 80 MB (GitHub takes at most 100 MB per file), so that it can be fetched from elsewhere.
    python ten/deliver.py <file> <folder there> <name there>
It uses the sign-in git already has on this computer and never asks for one. It works in a light copy that cannot download the old films (WORK4/deliver) and throws it away afterwards. A piece that is already there is not sent again."""
import os, sys, stat, time, shutil, hashlib, subprocess as sp
URL = os.environ.get('DELIVER', 'https://github.com/AkashMedishetty/phe-wrap-2026.git'); PIECE = int(os.environ.get('PIECE', 80*2**20)); WORK = os.environ.get('WORK4', '/opt/phe/work/4k')+'/deliver'; ENV = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GCM_INTERACTIVE': 'never'}
class Stop(Exception): pass
def git(*a, data=None, cwd=WORK):
    r = sp.run(['git', *a], cwd=cwd, capture_output=True, env=ENV, **(dict(input=data) if data is not None else dict(stdin=sp.DEVNULL)))
    if r.returncode: raise Stop('git %s: %s' % (a[0], r.stderr.decode('utf-8', 'ignore').strip()[-500:]))
    return r.stdout.decode('utf-8', 'ignore').strip()
def away():
    def writable(f, p, _): os.chmod(p, stat.S_IWRITE); f(p)                                    # git writes its files read-only, Windows does not delete such files otherwise
    if os.path.isdir(WORK): shutil.rmtree(WORK, onerror=writable)
def light():
    away(); os.makedirs(os.path.dirname(WORK), exist_ok=True); git('clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout', '--branch', 'main', URL, WORK, cwd=os.path.dirname(WORK))
    git('remote', 'set-url', '--push', 'origin', URL); git('remote', 'set-url', 'origin', '/nonexistent/no-downloads'); git('config', 'gc.auto', '0'); git('read-tree', 'HEAD')
def there(path): o = git('ls-tree', 'HEAD', '--', path); return o.split()[2] if o else ''
def put(path, data, why):
    """One piece, one commit, one push. If somebody else was faster, or the line broke, once more from a fresh copy."""
    for i in range(6):
        try:
            if i: time.sleep(min(60, 5*2**i)); light()
            h = git('hash-object', '-w', '--stdin', data=data)
            if there(path) == h: return 'was there'
            git('update-index', '--add', '--cacheinfo', '100644,%s,%s' % (h, path)); c = git('-c', 'user.name=laptop', '-c', 'user.email=laptop@localhost', 'commit-tree', git('write-tree', '--missing-ok'), '-p', 'HEAD', '-m', why); git('update-ref', 'refs/heads/main', c); git('-c', 'pack.window=0', 'push', '-q', 'origin', 'main:main'); return 'sent'
        except Stop as e: err = e; print('  try %d: %s' % (i+1, e), flush=True)
    raise SystemExit('NOT DELIVERED: %s' % err)
def deliver(file, folder, name):
    n = os.path.getsize(file); m = -(-n//PIECE); s = hashlib.sha256(); t = time.time()
    try: light()
    except Stop as e: raise SystemExit('NOT DELIVERED, the private repository cannot be reached from here: %s' % e)
    with open(file, 'rb') as f:
        for i in range(m): b = f.read(PIECE); s.update(b); print('%s, piece %d of %d (%d bytes): %s' % (name, i+1, m, len(b), put('%s/%s.part%02d' % (folder, name, i), b, 'New Year films in 4K: %s, piece %d of %d' % (name, i+1, m))), flush=True)
    put('%s/%s.txt' % (folder, name), ('%s  %s\n%d bytes in %d pieces. On a Mac, in this folder: cat %s.part* > %s\n' % (s.hexdigest(), name, n, m, name, name)).encode(), 'New Year films in 4K: %s, how to join it' % name); away(); print('DELIVERED: %s, %.0f MB, %.0f minutes' % (name, n/1e6, (time.time()-t)/60), flush=True)
if __name__ == '__main__': deliver(*sys.argv[1:4])
