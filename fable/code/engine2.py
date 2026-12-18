"""Datasets for protocol_2: BitcoinHeist real onsets (F4) and PaySim with two attacks (F5a). Same interface as engine.py."""
import os
import joblib
import numpy as np
import pandas as pd
import engine as E
import models as M

BH_CSV = os.path.join(E.HERE, "..", "data_ext", "bitcoinheist", "BitcoinHeistData.csv")
FEATS = ["length", "weight", "count", "looped", "neighbors", "income"]
FAMILIES = {"CryptoWall": "paduaCryptoWall", "CryptoLocker": "montrealCryptoLocker", "Cerber": "princetonCerber",
            "Locky": "princetonLocky", "CryptXXX": "montrealCryptXXX"}
_BH = {}


def bh_data():
    if "df" not in _BH:
        p = os.path.join(E.CACHE, "bh.joblib")
        if not os.path.exists(p):
            df = pd.read_csv(BH_CSV)
            date = pd.to_datetime(df.year.astype(str) + "-01-01") + pd.to_timedelta(df.day - 1, unit="D")
            df["week"] = ((date - pd.Timestamp("2011-01-01")).dt.days // 7).astype(int)
            df["isFraud"] = (df.label != "white").astype(int)
            os.makedirs(E.CACHE, exist_ok=True)
            joblib.dump(df[FEATS + ["week", "isFraud", "label"]].sort_values("week").reset_index(drop=True), p)
        _BH["df"] = joblib.load(p)
    return _BH["df"]


def bh_onset(fam):
    df = bh_data()
    c = df[df.label == FAMILIES[fam]].groupby("week").size()
    for w in sorted(c.index):
        if c.get(w, 0) >= 20 and c.get(w + 1, 0) >= 20:
            return int(w)


def bh_fit(X, y, seed, nj):
    return M.make_model("rf", seed, nj, 100, 20, y).fit(X[FEATS], y)


def bh_base(fam, nj=4):
    """(threshold, base training sample, base model) for one family; cached."""
    p = os.path.join(E.CACHE, f"bh_base_{fam}.joblib")
    if not os.path.exists(p):
        df, on = bh_data(), bh_onset(fam)
        tr = df[(df.week >= on - 68) & (df.week <= on - 17)]
        fit, val = tr[tr.week <= on - 21], tr[tr.week > on - 21]
        m = bh_fit(fit, fit.isFraud, 42, nj)
        fs = np.sort(m.predict_proba(val[FEATS])[:, 1][val.isFraud.values == 1])
        thr = float(fs[int(len(fs) * 0.4)])
        m = bh_fit(tr, tr.isFraud, 42, nj)
        leg = tr[tr.isFraud == 0]
        rep = pd.concat([tr[tr.isFraud == 1], leg.sample(n=min(100_000, len(leg)), random_state=42)])
        joblib.dump((thr, rep, m), p)
    return joblib.load(p)


class BH:
    """One seeded BitcoinHeist stream around the real onset of `fam`. start = first stream week (sets the schedule phase)."""
    def __init__(self, seed, fam, n_jobs=2):
        df = bh_data()
        self.seed, self.fam, self.nj, self.onset = seed, fam, n_jobs, bh_onset(fam)
        self.thr, self.replay, self.m0 = bh_base(fam)
        boot = np.random.default_rng(30_000 + seed)
        self.rows = {}
        for w in range(self.onset - 16, self.onset + 7):
            idx = np.flatnonzero(df.week.values == w)
            self.rows[w] = (idx, boot.choice(idx, size=len(idx), replace=True))
        self.windows, self.cw, self.cm, self.cp = [], {}, {}, {}

    def view(self, start):
        self.windows = list(range(start, self.onset + 7))
        return self

    def key(self, w, onset):
        return w

    def window(self, w, onset):
        if w not in self.cw:
            win = bh_data().iloc[self.rows[w][1]].copy()
            win["p_base"] = self.m0.predict_proba(win[FEATS])[:, 1]
            win["injected"] = (win.label == FAMILIES[self.fam]).astype(int)
            self.cw[w] = win
        return self.cw[w]

    def fit(self, ws, onset):
        k = tuple(ws)
        if k not in self.cm:
            tr = pd.concat([self.replay] + [self.window(w, onset) for w in ws])
            self.cm[k] = bh_fit(tr, tr.isFraud, self.seed, self.nj)
        return k

    def score(self, mk, w, onset):
        win = self.window(w, onset)
        if mk is None:
            return win.p_base.values
        if (mk, w) not in self.cp:
            self.cp[(mk, w)] = self.cm[mk].predict_proba(win[FEATS])[:, 1]
        return self.cp[(mk, w)]

    def new(self, w, onset):
        return self.window(w, onset).injected.values == 1

    def raw_first(self):
        df = bh_data()
        return self.m0.predict_proba(df.iloc[self.rows[self.windows[0]][0]][FEATS])[:, 1]


class PaySim2(E.PaySim):
    """PaySim with two attacks: pattern A from onset[0], pattern B from onset[1]. `new` marks attack B."""
    def __init__(self, seed, pat_a, pat_b, magnitude, n_jobs=2):
        super().__init__(seed, pat_a, magnitude, n_jobs)
        self.pats = (pat_a, pat_b)

    def key(self, w, onset):
        return (w, tuple(o if w >= o else None for o in onset))

    def window(self, w, onset):
        k = self.key(w, onset)
        if k not in self.cw:
            F = self.S.FEATURES
            idx, sh = self.draw[w]
            win = self.S._STATE["test"].iloc[idx][F + ["txn_type", "isFraud", "p_base"]].copy()
            win["injected"] = 0
            parts = [win]
            for i, o in enumerate(k[1]):
                if o is not None:
                    inj = self.DI.generate(self.pats[i], self.mag, np.random.default_rng([20_000 + self.seed, w, i]))
                    inj["p_base"] = self.S._STATE["base"].predict_proba(inj[F])[:, 1]
                    inj["injected"] = i + 1
                    parts.append(inj)
            self.cw[k] = pd.concat(parts, ignore_index=True).sample(frac=1.0, random_state=sh).reset_index(drop=True)
        return self.cw[k]

    def new(self, w, onset):
        return self.window(w, onset).injected.values == 2


class IEEE2(E.IEEE):
    """IEEE-CIS with a withheld fraud segment defined on any encoded column: segment = (column, code)."""
    def __init__(self, seed, col, code, family="rf", n_jobs=2):
        self.col = col
        super().__init__(seed, (col, code), family, n_jobs)

    def _segment_base(self, seg):
        import ieee_data as ID
        path = os.path.join(E.CACHE, f"base_{self.fam}_{seg[0]}-{seg[1]}.joblib")
        feats = self.R._S["feats"]
        if not os.path.exists(path):
            df = ID.stream()
            tr = df[(df.week < ID.TRAIN_WEEKS) & ~((df.isFraud == 1) & (df[seg[0]] == seg[1]))]
            fit, val = tr[tr.week < ID.TRAIN_WEEKS - 1], tr[tr.week == ID.TRAIN_WEEKS - 1]
            m = M.make_model(self.fam, 42, self.nj, ID.N_TREES, ID.LEAF, fit.isFraud).fit(fit[feats], fit.isFraud)
            fs = np.sort(m.predict_proba(val[feats])[:, 1][val.isFraud.values == 1])
            thr = float(fs[int(len(fs) * (1 - ID.TARGET_RECALL))])
            m = M.make_model(self.fam, 42, self.nj, ID.N_TREES, ID.LEAF, tr.isFraud).fit(tr[feats], tr.isFraud)
            rep = pd.concat([tr[tr.isFraud == 1], tr[tr.isFraud == 0].sample(n=ID.REPLAY_LEGIT, random_state=42)])
            p0 = m.predict_proba(self.R._S["stream"][feats])[:, 1]
            tmp = f"{path}.{os.getpid()}"
            joblib.dump((None, thr, rep, p0), tmp)
            os.replace(tmp, path)
        return joblib.load(path)

    def window(self, w, onset):
        k = self.key(w, onset)
        if k not in self.cw:
            idx = self.draw[w]
            win = self.R._S["stream"].iloc[idx].copy()
            win["p_base"] = self.p0[idx]
            hit = (win.isFraud == 1) & (win[self.seg[0]] == self.seg[1])
            win["injected"] = 0
            self.cw[k] = win[~hit] if not k[1] else win.assign(injected=hit.astype(int))
        return self.cw[k]
