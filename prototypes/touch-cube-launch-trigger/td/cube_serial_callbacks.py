# cube_serial_callbacks.py — callbacks for a Serial DAT `serial_cube` (115200 8N1, Row/Callback Format: One Per Line)
# when the cube is on USB instead of Ethernet. Lines: HELLO fw pads · PAD i d · HB ms mask.
# To send state back over serial, replace ShowExt._toCube with: op('serial_cube').send('STATE %s %d\n' % (s, n))

def onReceive(dat, rowIndex, message, bytes):
	parts = message.strip().split()
	if not parts:
		return
	show = parent()
	if parts[0] == 'PAD' and len(parts) >= 3:
		show.Pad(int(parts[1]), int(parts[2]))
	elif parts[0] == 'HB' and len(parts) >= 3:
		mask = int(parts[2])
		for i in range(int(show.par.Pads)):
			show.Pad(i, (mask >> i) & 1)
	return
