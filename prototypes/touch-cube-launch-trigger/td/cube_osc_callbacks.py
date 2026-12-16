# cube_osc_callbacks.py — callbacks for the OSC In DAT `oscin_cube` (Network Port 9000, inside `show`).
# The Ethernet cube sends /cube/pad i d, /cube/hb uptime mask, /cube/hello fw pads, /cube/go (standalone GO).
# Desk / QLab can also send /show/go, /show/reset, /show/arm 0|1 to the same port.

def onReceiveOSC(dat, rowIndex, message, bytes, timeStamp, address, args, peer):
	show = parent()
	if address == '/cube/pad' and len(args) >= 2:
		show.Pad(int(args[0]), int(args[1]))
	elif address == '/cube/hb' and len(args) >= 2:
		mask = int(args[1])
		for i in range(int(show.par.Pads)):
			show.Pad(i, (mask >> i) & 1)
	elif address == '/cube/hello':
		debug('cube online', args)
	elif address == '/cube/go':
		show.Go()      # the cube went standalone and fired; keep the screen in step
	elif address == '/show/go':
		show.Go()
	elif address == '/show/reset':
		show.Reset()
	elif address == '/show/arm' and args:
		show.par.Armed = bool(args[0])
	return
