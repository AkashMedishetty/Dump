"""How high the still floor is at (x, y): entrance hall, steps and ramp, concourse, stairs, upper floor."""
import numpy as np
RY0, RY1, ZB, RX, NST, TR, EY0, EY1, ZC = 620., 1320., -105., -70., 7, 40., 3480., 3826., 95.
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); steps = -np.clip(np.ceil((y-RY0)/TR), 0, NST)*(-ZB/NST); ramp = ZB*np.clip((y-RY0)/(RY1-RY0), 0, 1); n = 13; fl = ZB+np.clip(np.ceil((y-EY0)/((EY1-EY0)/n)), 0, n)*(ZC-ZB)/n; z = np.where(x < RX, steps, ramp); return np.where(y >= EY1, ZC, np.where(y > EY0, np.where(np.abs(x-40) < 64, ZB+(y-EY0)*(ZC-ZB)/(EY1-EY0), fl), z))
