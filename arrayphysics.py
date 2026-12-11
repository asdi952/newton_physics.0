import numpy as np


class Arrays:
    @staticmethod
    def make_mats(n):
        """Allocate once. Bottom row is [0, 0, 1] for every matrix."""
        m = np.zeros((n, 3, 3))
        m[:, 2, 2] = 1.0
        return m

    @staticmethod
    def translate(t, out):
        # t: (n, 2), out: (n, 3, 3)
        out[:, 0, 0] = 1.0;  out[:, 0, 1] = 0.0;  out[:, 0, 2] = t[:, 0]
        out[:, 1, 0] = 0.0;  out[:, 1, 1] = 1.0;  out[:, 1, 2] = t[:, 1]
        return out

    @staticmethod
    def rotate(angle, out):
        # angle: (n,), out: (n, 3, 3)
        c, s = np.cos(angle), np.sin(angle)
        out[:, 0, 0] = c;  out[:, 0, 1] = -s;  out[:, 0, 2] = 0.0
        out[:, 1, 0] = s;  out[:, 1, 1] = c;   out[:, 1, 2] = 0.0
        return out

    @staticmethod
    def scale(sc, out):
        # sc: (n, 2), out: (n, 3, 3)
        out[:, 0, 0] = sc[:, 0];  out[:, 0, 1] = 0.0;       out[:, 0, 2] = 0.0
        out[:, 1, 0] = 0.0;       out[:, 1, 1] = sc[:, 1];  out[:, 1, 2] = 0.0
        return out

    @staticmethod
    def trs(pos, angle, sc, out):
        # out = translate(pos) @ rotate(angle) @ scale(sc)
        c, s = np.cos(angle), np.sin(angle)
        out[:, 0, 0] = c * sc[:, 0];  out[:, 0, 1] = -s * sc[:, 1];  out[:, 0, 2] = pos[:, 0]
        out[:, 1, 0] = s * sc[:, 0];  out[:, 1, 1] = c * sc[:, 1];   out[:, 1, 2] = pos[:, 1]
        return out

    @staticmethod
    def rotate_about(pos, angle, pivot, out):
        # out = translate(pos) @ rotate(angle) @ translate(-pivot)
        c, s = np.cos(angle), np.sin(angle)
        out[:, 0, 0] = c;  out[:, 0, 1] = -s
        out[:, 1, 0] = s;  out[:, 1, 1] = c
        out[:, 0, 2] = pos[:, 0] - (c * pivot[:, 0] - s * pivot[:, 1])
        out[:, 1, 2] = pos[:, 1] - (s * pivot[:, 0] + c * pivot[:, 1])
        return out

    @staticmethod
    def multiply(a, b, out):
        # out = a @ b, batched. `out` must be a different array from a and b.
        np.matmul(a, b, out=out)
        return out


class RigidbodyArrays:
    def __init__(self, n:int):
        self.pos       = np.zeros((n, 2))
        self.vel       = np.zeros((n, 2))
        self.acc       = np.zeros((n, 2))
        self.angle     = np.zeros(n)
        self.angvel    = np.zeros(n)
        self.angacc    = np.zeros(n)
        self.cmass     = np.zeros((n, 2))   # local center of mass
        self.mats      = np.zeros((n, 3, 3))
        self.mats[:, 2, 2] = 1.0

        self.lrects = np.zeros((n,4))
        self.wrects = np.zeros((n,4))

    def integrate(self, dt:float, s:slice):
        self.vel[s]   += self.acc[s] * dt
        self.pos[s]   += self.vel[s] * dt
        self.angvel[s] += self.angacc[s] * dt
        self.angle[s] += self.angvel[s] * dt

    def build_tmats(self, s:slice):
        _c, _s = np.cos(self.angle[s]), np.sin(self.angle[s])
        m = self.mats
        m[s, 0, 0] = _c
        m[s, 0, 1] = -_s
        m[s, 1, 0] = _s
        m[s, 1, 1] = _c
        # T(pos) @ R @ T(-cmass)  ->  translation = pos - R @ cmass
        m[s, 0, 2] = self.pos[s, 0] - (_c * self.cmass[s, 0] - _s * self.cmass[s, 1])
        m[s, 1, 2] = self.pos[s, 1] - (_s * self.cmass[s, 0] + _c * self.cmass[s, 1])
        return m

    def build_rects(self, s:slice):
        self.wrects[s,:] = self.mats[s,:] @ self.lrects

