# Other Worlds — TouchDesigner side of the FluxRT bridge.
# Paste into a Text DAT named `bridge_ws_callbacks`, set as the Callbacks DAT of a WebSocket DAT named `bridge_ws` (Network Address: ws://<gpu-pc>:8765, Active: On).
# The restyled picture itself arrives over Spout ("OtherWorlds", run the bridge with --spout) or the virtual webcam
# (--vcam) — this socket is only the control and status channel, so TD can drive worlds from show cues or a hand-tracking CHOP.
#
# Expected network (see td/README.md):
#   bridge_ws        WebSocket DAT     → these callbacks
#   worlds           Table DAT         id | name | style   (one row per world, same ids as ../worlds.json)
#   status           Table DAT         written here: key | value  (fps, latency, world, engine)
#   world_index      Constant CHOP     chan `index` — change it (keyboard, OSC, a pinch trigger) to switch worlds
#   chopexec_world   CHOP Execute DAT  onValueChange → op('bridge_ws_callbacks').module.set_world(int(val))
import json


def _send(dat, obj):
    dat.sendText(json.dumps(obj))


def set_world(index):
    """Switch the bridge to worlds[index] (wraps around)."""
    tbl = op('worlds')
    n = tbl.numRows - 1
    if n <= 0:
        return
    wid = tbl[1 + (int(index) % n), 'id'].val
    _send(op('bridge_ws'), {'t': 'world', 'id': wid})


def set_prompt(text):
    """Operator override: any free prompt (kept short; the bridge truncates at 600 chars)."""
    _send(op('bridge_ws'), {'t': 'prompt', 'text': str(text)})


def keepsake(indices=(0, 1, 2, 3)):
    """Ask for a 2×2 keepsake of the current frame in four worlds; the sheet + QR land in the bridge's keepsake folder."""
    tbl = op('worlds')
    n = tbl.numRows - 1
    _send(op('bridge_ws'), {'t': 'keepsake', 'worlds': [tbl[1 + (i % n), 'id'].val for i in indices]})


# ---------- WebSocket DAT callbacks ----------
def onConnect(dat):
    debug('Other Worlds bridge connected')
    return


def onDisconnect(dat):
    debug('Other Worlds bridge disconnected (the DAT reconnects while Active)')
    return


def onReceiveText(dat, rowIndex, message):
    try:
        m = json.loads(message)
    except ValueError:
        return
    st = op('status')
    if m.get('t') == 'hello':
        st.clear()
        st.appendRow(['key', 'value'])
        for k in ('engine', 'width', 'height', 'out_width', 'out_height', 'keepsakes'):
            st.appendRow([k, m.get(k)])
        tbl = op('worlds')
        if tbl.numRows <= 1:  # fill the world table from the bridge if it is empty
            tbl.clear()
            tbl.appendRow(['id', 'name', 'style'])
            for wid in m.get('worlds', []):
                tbl.appendRow([wid, wid.replace('-', ' ').title(), ''])
    elif m.get('t') == 'status':
        for k in ('fps', 'latency', 'gpu_mb', 'world', 'busy'):
            if st.row(k):
                st[k, 'value'] = m.get(k)
            else:
                st.appendRow([k, m.get(k)])
    elif m.get('t') == 'keepsake':
        debug('keepsake', m.get('id'), m.get('url'))
    return


def onReceiveBinary(dat, contents):
    # live JPEG frames (0x01) are also sent here; TD takes the picture from Spout / the virtual camera instead
    return


def onReceivePing(dat, contents):
    dat.sendPong(contents)
    return


def onReceivePong(dat, contents):
    return


def onMonitorMessage(dat, message):
    return
