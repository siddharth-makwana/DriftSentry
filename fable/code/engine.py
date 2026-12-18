"""Closed-loop engine for F1-F3. Re-uses the original data loaders, detectors and _retrain functions in ../../src
(unchanged) and adds: mode reset/keep for any trigger, label/calendar floor clock, a withheld IEEE-CIS fraud segment,
and per-stream caching so arms that retrain on the same rows share the fitted model."""
import os
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(HERE, "..", "cache")
sys.path.insert(0, os.path.join(ROOT, "src"))
import detectors as D  # noqa: E402


class PaySim:
    """One seeded PaySim stream. onset=None -> no attack. Windows are identical to stream_runner.run."""
    def __init__(self, seed, pattern, magnitude, n_jobs=2):
        import drift_injection as DI
        import stream_runner as S
        if "test" not in S._STATE:
            S.init_worker(n_jobs)
        self.S, self.DI, self.seed, self.pattern, self.mag = S, DI, seed, pattern, magnitude
        self.windows, self.thr = S._STATE["windows"], S.THRESHOLD
        rng, boot = np.random.default_rng(seed), np.random.default_rng(30_000 + seed)
        self.draw = {}
        for w in self.windows:
            idx = S._STATE["idx"][w]
            self.draw[w] = (boot.choice(idx, size=len(idx), replace=True), int(rng.integers(1 << 31)))
        self.cw, self.cm, self.cp = {}, {}, {}

    def key(self, w, onset):
        return (w, onset if onset is not None and w >= onset else None)

    def window(self, w, onset):
        k = self.key(w, onset)
        if k not in self.cw:
            F = self.S.FEATURES
            idx, sh = self.draw[w]
            win = self.S._STATE["test"].iloc[idx][F + ["txn_type", "isFraud", "p_base"]].copy()
            win["injected"] = 0
            if k[1] is not None:
                r = np.random.default_rng(20_000 + self.seed)
                for _ in range(self.windows.index(w) - self.windows.index(onset) + 1):
                    inj = self.DI.generate(self.pattern, self.mag, r)
                inj["p_base"] = self.S._STATE["base"].predict_proba(inj[F])[:, 1]
                win = pd.concat([win, inj], ignore_index=True)
            self.cw[k] = win.sample(frac=1.0, random_state=sh).reset_index(drop=True)
        return self.cw[k]

    def fit(self, ws, onset):
        k = tuple(self.key(w, onset) for w in ws)
        if k not in self.cm:
            wins = [self.window(w, onset) for w in ws]
            self.cm[k] = self.S._retrain(wins if len(wins) > 1 else wins[0], self.seed)
        return k

    def score(self, mk, w, onset):
        win = self.window(w, onset)
        if mk is None:
            return win.p_base.values
        k = (mk, self.key(w, onset))
        if k not in self.cp:
            self.cp[k] = self.cm[mk].predict_proba(win[self.S.FEATURES])[:, 1]
        return self.cp[k]

    def new(self, w, onset):
        return self.window(w, onset).injected.values == 1

    def raw_first(self):
        return self.S._STATE["test"].p_base.values[self.S._STATE["idx"][self.windows[0]]]


class IEEE:
    """One seeded IEEE-CIS stream. segment = ProductCD codes whose fraud is withheld until the onset (None = natural)."""
    _base = {}

    def __init__(self, seed, segment=None, family="rf", n_jobs=2):
        import ieee_runner as R
        if R._S.get("family") != family:
            R.init_worker(n_jobs, family=family)
            IEEE._base = {}
        self.R, self.seed, self.seg, self.fam, self.nj = R, seed, segment, family, n_jobs
        self.windows = [int(w) for w in R._S["weeks"]]
        if None not in IEEE._base:
            IEEE._base[None] = (None, R._S["thr"], R._S["replay"], R._S["stream"].p_base.values)
        if segment not in IEEE._base:
            IEEE._base[segment] = self._segment_base(segment)
        self.model0, self.thr, self.replay, self.p0 = IEEE._base[segment]
        boot = np.random.default_rng(30_000 + seed)
        self.draw = {w: boot.choice(R._S["idx"][w], size=len(R._S["idx"][w]), replace=True) for w in R._S["weeks"]}
        self.cw, self.cm, self.cp = {}, {}, {}

    def _segment_base(self, seg):
        """Same recipe as ieee_data.base_model_and_replay, without the segment's fraud."""
        import ieee_data as ID
        import models as M
        path = os.path.join(CACHE, f"base_{self.fam}_{'-'.join(map(str, seg))}.joblib")
        feats = self.R._S["feats"]
        if not os.path.exists(path):
            df = ID.stream()
            tr = df[(df.week < ID.TRAIN_WEEKS) & ~((df.isFraud == 1) & df.ProductCD.isin(seg))]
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

    def key(self, w, onset):
        return (w, self.seg is None or (onset is not None and w >= onset))

    def window(self, w, onset):
        k = self.key(w, onset)
        if k not in self.cw:
            idx = self.draw[w]
            win = self.R._S["stream"].iloc[idx].copy()
            win["p_base"] = self.p0[idx]
            win["injected"] = 0
            if self.seg is not None:
                hit = (win.isFraud == 1) & win.ProductCD.isin(self.seg)
                win = win[~hit] if not k[1] else win.assign(injected=hit.astype(int))
            self.cw[k] = win
        return self.cw[k]

    def fit(self, ws, onset):
        k = tuple(self.key(w, onset) for w in ws)
        if k not in self.cm:
            wins = [self.window(w, onset) for w in ws]
            self.R._S["replay"] = self.replay
            self.cm[k] = self.R._retrain(wins if len(wins) > 1 else wins[0], self.seed)
        return k

    def score(self, mk, w, onset):
        win = self.window(w, onset)
        if mk is None:
            return win.p_base.values
        k = (mk, self.key(w, onset))
        if k not in self.cp:
            self.cp[k] = self.cm[mk].predict_proba(win[self.R._S["feats"]])[:, 1]
        return self.cp[k]

    def new(self, w, onset):
        return self.window(w, onset).injected.values == 1

    def raw_first(self):
        return self.p0[self.R._S["idx"][self.R._S["weeks"][0]]]


def run(ds, trigger, floor=None, mode="keep", clock="calendar", d=0, onset=None, end=None, recal=False):
    """trigger: a detectors.registry name, or None for the schedule alone. floor: scheduled retrain every `floor` windows.
    mode: what a *scheduled* retrain does to the trigger. Alarms always reset it. Retrains use all labelled windows.
    clock='label' reproduces H9 (floor counts labelled windows of the current model)."""
    mk_det = D.registry(ds.seed)[trigger] if trigger else D.Never
    det, k, mk, mid, min_id, pending, rows = mk_det(), 0, None, 0, 0, [], []
    last_fire = None
    first = ds.windows[0]
    q0 = float((ds.raw_first() >= ds.thr).mean())           # un-resampled first window, as H9
    for w in ds.windows:
        if end is not None and w > end:
            break
        win = ds.window(w, onset)
        y, p, new = win.isFraud.values == 1, ds.score(mk, w, onset), ds.new(w, onset)
        cut = float(np.quantile(p, 1 - q0)) if (recal and mk is not None) else ds.thr
        pred = p >= cut
        pending.append((w, mid, (pred != y).astype(np.int8), (~pred[y]).astype(np.int8), p))
        fired = False
        if clock == "calendar":
            k += 1
        for x in pending:
            if x[0] <= w - d and x[1] >= min_id:
                if clock == "label":
                    k += 1
                fired = det.update_window(x[2], x[3], x[4]) or fired
        pending = [x for x in pending if x[0] > w - d]
        sched = (not fired) and floor is not None and k >= floor
        usable = [v for v in ds.windows if v <= w - d]
        retr = bool((fired or sched) and usable)
        if retr:
            mk = ds.fit(usable, onset)
            mid += 1
            k = 0
            if fired and mode == "carry" and last_fire != w - 1:
                det.history = det.history[:-1]   # protocol_2 F5: drop the alarming window, keep the pre-drift reference
            elif fired or mode == "reset":
                det, min_id = mk_det(), mid
            elif clock == "label":
                min_id = mid                     # H9 behaviour: reference kept, unlabelled old-model windows dropped
        if fired:
            last_fire = w
        ps = ds.score(None, w, onset)
        rows.append(dict(window=w, n=len(y), n_fraud=int(y.sum()), n_new=int(new.sum()), alarm=bool(fired),
                         sched=bool(sched), retrained=retr, tp=int((pred & y).sum()), tp_new=int((pred & new).sum()),
                         flagged=int(pred.sum()), auc_pr=average_precision_score(y, p),
                         static_tp=int(((ps >= ds.thr) & y).sum()), static_auc_pr=average_precision_score(y, ps)))
    df = pd.DataFrame(rows)
    df["recall"] = df.tp / df.n_fraud
    return df
