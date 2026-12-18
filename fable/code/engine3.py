"""protocol_4: IEEE-CIS withheld segment released on a ramp (F7b)."""
import numpy as np
import engine2 as E2

RAMP = 4


class IEEE3(E2.IEEE2):
    def frac(self, w, onset):
        return 0.0 if onset is None or w < onset else min(1.0, (w - onset + 1) / RAMP)

    def key(self, w, onset):
        return (w, self.frac(w, onset))

    def window(self, w, onset):
        k = self.key(w, onset)
        if k not in self.cw:
            idx = self.draw[w]
            win = self.R._S["stream"].iloc[idx].copy()
            win["p_base"] = self.p0[idx]
            hit = ((win.isFraud == 1) & (win[self.seg[0]] == self.seg[1])).values
            u = np.random.default_rng([40_000 + self.seed, int(w)]).random(len(win))   # one draw per row and window: nested release
            rel = hit & (u < k[1])
            win["injected"] = rel.astype(int)
            self.cw[k] = win[~hit | rel]
        return self.cw[k]
