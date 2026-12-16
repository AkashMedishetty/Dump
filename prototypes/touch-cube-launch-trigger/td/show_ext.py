# show_ext.py — TouchDesigner extension for the touch-cube launch trigger (TD 2023.1x+).
# Put on a Base COMP named `show` (Extensions: ShowExt, promote). Same states, timings and cue names as the web
# build (main.js) and the cube firmware, so the cube, the bridge and either renderer are interchangeable.
#
# Expects inside `show`:
#   oscout_cube      OSC Out DAT → cube IP 10.0.0.50 : 9001
#   oscout_lighting  OSC Out DAT → desk ; oscout_laser, oscout_media likewise (optional)
#   cues             Table DAT: name | target | address | args   (same rows as bridge/config.json "cues")
#   params           custom pars on `show`: Pads (int 4), Armed (toggle), Holdtime (float 1.0),
#                    Countfrom (int 3), Countstep (float 1.0), Revealhold (float 9; 0 = until reset)
#   out_chop         Constant CHOP (written here) → drives visuals: state_id, count, open, reveal, held, hold_p
STATES = ['STANDBY', 'ATTRACT', 'ENGAGE', 'HOLD', 'COUNT', 'GO', 'REVEAL', 'RESET']


class ShowExt:
	def __init__(self, ownerComp):
		self.o = ownerComp
		self.pads = [False] * 8
		self.state = 'ATTRACT'
		self.n = 0
		self.since = absTime.seconds
		self.holdStart = None
		self.latched = False
		self.lastBeat = 0

	# ---------- inputs ----------
	def Pad(self, i, down):
		"""called by the OSC In / Serial callbacks"""
		if 0 <= i < 8 and self.pads[i] != bool(down):
			self.pads[i] = bool(down)
			if down:
				self.Cue('palm')
				if self.state in ('ATTRACT', 'STANDBY'):
					self.Cue('first-palm')

	def Go(self):
		if self.state not in ('COUNT', 'GO', 'REVEAL'):
			self._enter('COUNT', int(self.o.par.Countfrom))

	def Reset(self):
		self._enter('RESET', 0)

	# ---------- per-frame (call from an Execute DAT onFrameStart) ----------
	def Frame(self):
		t = absTime.seconds
		st = t - self.since
		p = self.o.par
		N = int(p.Pads)
		held = sum(self.pads[:N])
		if held == 0:
			self.latched = False
		allHeld = held >= N and p.Armed and not self.latched
		s = self.state
		if s in ('ATTRACT', 'STANDBY'):
			if held:
				self._enter('ENGAGE', held)
		elif s == 'ENGAGE':
			if allHeld:
				self._enter('HOLD', 0)
			elif held == 0 and st > 12:
				self._enter('RESET', 0)
			elif held != self.n:
				self._enter('ENGAGE', held)
		elif s == 'HOLD':
			if not allHeld:
				self._enter('ENGAGE', held)
			elif st >= float(p.Holdtime):
				self.latched = True
				self._enter('COUNT', int(p.Countfrom)) if int(p.Countfrom) > 0 else self._enter('GO', 0)
		elif s == 'COUNT':
			if st >= float(p.Countstep):
				self._enter('COUNT', self.n - 1) if self.n > 1 else self._enter('GO', 0)
		elif s == 'GO':
			if st >= 2.4:
				self._enter('REVEAL', 0)
		elif s == 'REVEAL':
			rh = float(p.Revealhold)
			if rh > 0 and st >= rh:
				self._enter('ENGAGE' if held else 'RESET', held)
		elif s == 'RESET':
			if st >= 2.4:
				self._enter('ATTRACT' if p.Armed else 'STANDBY', 0)
		# 1 Hz heartbeat so the cube never drops to standalone while TD is alive
		if t - self.lastBeat >= 1.0:
			self.lastBeat = t
			self._toCube()
		# drive the visuals
		c = self.o.op('out_chop')
		if c:
			c.par.value0 = STATES.index(self.state)
			c.par.value1 = self.n if self.state == 'COUNT' else 0
			c.par.value2 = 1 if self.state in ('GO', 'REVEAL') else 0      # lag/filter downstream for the unfold
			c.par.value3 = 1 if self.state == 'REVEAL' else 0
			c.par.value4 = held
			c.par.value5 = min(1.0, st / float(p.Holdtime)) if self.state == 'HOLD' else 0

	# ---------- outputs ----------
	def _enter(self, s, n):
		if s == self.state and n == self.n:
			return
		self.state, self.n, self.since = s, n, absTime.seconds
		self._toCube()
		cue = {'COUNT': 'count%d' % n, 'GO': 'go', 'REVEAL': 'reveal', 'RESET': 'reset', 'ATTRACT': 'attract', 'HOLD': 'all-palms'}.get(s)
		if cue:
			self.Cue(cue)

	def _toCube(self):
		o = self.o.op('oscout_cube')
		if o:
			o.sendOSC('/cube/state', [self.state, int(self.n)] if self.state in ('COUNT', 'ENGAGE') else [self.state])

	def Cue(self, name):
		t = self.o.op('cues')
		if not t:
			return
		for r in range(1, t.numRows):
			if t[r, 'name'].val != name:
				continue
			out = self.o.op('oscout_' + t[r, 'target'].val)
			if out:
				args = [a for a in t[r, 'args'].val.split('|') if a != '']
				args = [int(a) if a.lstrip('-').isdigit() else a for a in args]
				out.sendOSC(t[r, 'address'].val, args)
		debug('cue', name)
