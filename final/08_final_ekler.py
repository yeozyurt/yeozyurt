"""Final dönemi ekleri (yeni gömme çıkarımı GEREKMEZ; mevcut EMB/*.npz kullanılır, ~5-10 dk).

EK-1 (valsel) : Katman seçiminin ayrı doğrulama kümesiyle yapılması.
                Rastgele bölünmenin test kümesi tabakalı olarak ikiye ayrılır: doğrulama yarısında
                (az sayıda etiketli arıza) en iyi katman seçilir, nihai test yarısında raporlanır.
                Aynı yarıda kıyas: son katman (12), katman ort. (önceden belirlenmiş), seçilen, üst sınır.
EK-2 (thresh) : Eşik belirleme ve sahada kullanım ölçütleri. Skorlayıcı = katman ort. + Mahalanobis.
                Eğitim normallerinin %20'si kalibrasyon için ayrılır (skorlayıcı kalan %80 ile kurulur);
                eşik = kalibrasyon skorlarının %95 / %99 persentili (yalnızca normal veri, etiket yok).
                Test: yanlış alarm oranı (FPR), yakalama (recall), kesinlik, F1.
                Senaryo 'ayni'  : eşik ve skorlayıcı test ile aynı SNR'da kurulur.
                Senaryo 'p6kal' : eşik ve skorlayıcı +6 dB'de kurulur, aynı kliplerin 0 / -6 dB sürümünde kullanılır
                                  (sahada gürültü arttığında eşiğin kayması).

Çıktı: results/final_ek1.csv, results/final_ek2.csv, figures/final_ek2.png ve ekrana özet tablolar.
Kullanım: python 08_final_ekler.py --emb_dir EMB
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SNR_TAGS, MACHINE_IDS, SNR_LABEL, get_split, _rng  # noqa: E402
from evaluate import maha_score, load_all, layer_view  # noqa: E402


def ek1(data, seeds):
    rows = []
    for (snr, mid), d in sorted(data.items()):
        E, y, names = d["E"], d["y"], d["names"]
        layers = [str(i) for i in range(E.shape[1])] + ["avg"]
        views = {L: layer_view(E, L) for L in layers}
        for seed in range(seeds):
            tr, te = get_split("rand", names, y, seed, mid)
            r = _rng(seed, mid, "valsel")  # SNR'dan bağımsız: üç SNR'da aynı doğrulama/test yarıları
            val, fin = [], []
            for c in (0, 1):
                t = te[y[te] == c]
                t = t[r.permutation(len(t))]
                h = len(t) // 2
                val += list(t[:h]); fin += list(t[h:])
            val, fin = np.array(val), np.array(fin)
            av, af = {}, {}
            for L in layers:
                X = views[L]
                s = maha_score(X[tr], X[np.concatenate([val, fin])])
                av[L] = roc_auc_score(y[val], s[:len(val)])
                af[L] = roc_auc_score(y[fin], s[len(val):])
            sel = max(av, key=av.get)
            rows.append(dict(snr=snr, machine_id=mid, seed=seed, n_val_anom=int(y[val].sum()),
                             selected_layer=sel, last=af[str(E.shape[1] - 1)], avg=af["avg"],
                             selected=af[sel], oracle=max(af.values())))
        print(f"EK-1 tamam: {snr} id_{mid}", flush=True)
    return pd.DataFrame(rows)


def metrics(yt, s, thr):
    p = s > thr
    tp = int((p & (yt == 1)).sum()); fp = int((p & (yt == 0)).sum())
    fn = int((~p & (yt == 1)).sum()); tn = int((~p & (yt == 0)).sum())
    rec = tp / max(tp + fn, 1); prec = tp / max(tp + fp, 1)
    return dict(fpr=fp / max(fp + tn, 1), recall=rec, precision=prec,
                f1=2 * prec * rec / max(prec + rec, 1e-12))


def ek2(data, seeds):
    rows = []
    for mid in MACHINE_IDS:
        if ("p6", mid) not in data:
            continue
        ref = data[("p6", mid)]
        Xref = layer_view(ref["E"], "avg")
        for snr in SNR_TAGS:
            if (snr, mid) not in data:
                continue
            d = data[(snr, mid)]
            assert np.array_equal(d["names"], ref["names"]), "SNR'lar arasında klip listesi farklı"
            X, y = layer_view(d["E"], "avg"), d["y"]
            for seed in range(seeds):
                tr, te = get_split("rand", d["names"], y, seed, mid)
                tr = tr[_rng(seed, mid, "calib").permutation(len(tr))]
                k = int(round(len(tr) * 0.8))
                fit, cal = tr[:k], tr[k:]
                scen = [("ayni", X)] + ([("p6kal", Xref)] if snr != "p6" else [])
                for name, Xtr in scen:
                    s_cal = maha_score(Xtr[fit], Xtr[cal])
                    s_te = maha_score(Xtr[fit], X[te])
                    for q in (95, 99):
                        rows.append(dict(scenario=name, threshold=f"p{q}", snr=snr, machine_id=mid, seed=seed,
                                         **metrics(y[te], s_te, np.percentile(s_cal, q))))
        print(f"EK-2 tamam: id_{mid}", flush=True)
    return pd.DataFrame(rows)


def fig_ek2(df, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = df[df.threshold == "p95"].groupby(["scenario", "snr"])[["fpr", "recall"]].mean()
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    x = np.arange(len(SNR_TAGS))
    for a, col, title in ((ax[0], "fpr", "Yanlış alarm oranı"), (ax[1], "recall", "Yakalama oranı (recall)")):
        for j, (sc, lab) in enumerate((("ayni", "Eşik aynı SNR'da"), ("p6kal", "Eşik +6 dB'de"))):
            v = [g.loc[(sc, s), col] if (sc, s) in g.index else np.nan for s in SNR_TAGS]
            a.bar(x + (j - 0.5) * 0.38, v, 0.38, label=lab)
        a.set_xticks(x, [SNR_LABEL[s] for s in SNR_TAGS]); a.set_title(title); a.set_ylim(0, 1)
        a.grid(axis="y", alpha=.3)
    ax[0].legend(fontsize=8)
    fig.suptitle("Eşik %95 persentil · katman ort. + Mahalanobis", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb_dir", default="EMB")
    ap.add_argument("--pool", default="patch", choices=["patch", "cls"])
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--only", nargs="+", default=["ek1", "ek2"])
    a = ap.parse_args()
    data = load_all(a.emb_dir, a.pool)
    if not data:
        raise SystemExit(f"{a.emb_dir} içinde .npz bulunamadı")
    os.makedirs("results", exist_ok=True); os.makedirs("figures", exist_ok=True)
    pd.set_option("display.width", 200)
    if "ek1" in a.only:
        d1 = ek1(data, a.seeds); d1.to_csv("results/final_ek1.csv", index=False)
        print("\n=== EK-1: nihai test yarısı AUC (4 kimlik x tohum ort.) ===")
        print(d1.groupby("snr")[["last", "avg", "selected", "oracle"]].mean().reindex(SNR_TAGS).round(3))
        print("\nKimlik bazında (seçilen):")
        print(d1.pivot_table(index="machine_id", columns="snr", values="selected")[SNR_TAGS].round(3))
        print("\nSeçilen katman sayımı:")
        print(pd.crosstab(d1.snr, d1.selected_layer).reindex(SNR_TAGS))
        print("Doğrulamadaki arızalı klip sayısı:", sorted(d1.n_val_anom.unique()))
    if "ek2" in a.only:
        d2 = ek2(data, a.seeds); d2.to_csv("results/final_ek2.csv", index=False)
        print("\n=== EK-2: eşikli karar ölçütleri (4 kimlik x tohum ort.) ===")
        print(d2.groupby(["scenario", "threshold", "snr"])[["fpr", "recall", "precision", "f1"]].mean().round(3))
        print("\nKimlik bazında yanlış alarm (p95):")
        print(d2[d2.threshold == "p95"].pivot_table(index=["scenario", "machine_id"], columns="snr",
                                                    values="fpr")[SNR_TAGS].round(3))
        fig_ek2(d2, "figures/final_ek2.png")
        print("şekil: figures/final_ek2.png")
