"""Gömme (embedding) tabanlı gözetimsiz anomali skorlama ve değerlendirme.

Girdi : EMB/<snr_tag>_<id>.npz  (02_extract_embeddings.py çıktısı)
Çıktı : results/embedding_results.csv  (+ --cross ile results/cross_snr.csv)

Skorlayıcılar (yalnızca NORMAL eğitim klipleriyle kurulur, etiket kullanılmaz):
    knn1, knn5 : kosinüs uzaklığında en yakın k komşunun ortalama uzaklığı
    maha       : Ledoit-Wolf büzülmeli kovaryansla Mahalanobis uzaklığı
Katmanlar: 0..12 ve 'avg' (1..12 katman ortalaması, önceden belirlenmiş bir seçenek).
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf

sys.path.insert(0, os.path.dirname(__file__))
from common import SNR_TAGS, MACHINE_IDS, get_split, auc_pauc  # noqa: E402


def l2n(x):
    return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12)


def knn_score(train, test, k):
    d = 1.0 - l2n(test) @ l2n(train).T
    k = min(k, d.shape[1])
    return np.partition(d, k - 1, axis=1)[:, :k].mean(1)


def maha_score(train, test):
    lw = LedoitWolf().fit(train)
    dlt = test - lw.location_
    return np.einsum("ij,jk,ik->i", dlt, lw.precision_, dlt)


SCORERS = {
    "knn1": lambda tr, te: knn_score(tr, te, 1),
    "knn5": lambda tr, te: knn_score(tr, te, 5),
    "maha": maha_score,
}


def layer_view(E, layer):
    """E: [N, L, D] -> [N, D]"""
    if layer == "avg":
        return E[:, 1:].astype(np.float32).mean(1)
    return E[:, int(layer)].astype(np.float32)


def load_all(emb_dir, pool):
    data = {}
    for snr in SNR_TAGS:
        for mid in MACHINE_IDS:
            f = os.path.join(emb_dir, f"{snr}_{mid}.npz")
            if not os.path.exists(f):
                continue
            z = np.load(f, allow_pickle=True)
            names = z["names"]
            order = np.argsort(names)  # deterministik sıra
            data[(snr, mid)] = dict(E=z[pool][order], y=z["y"][order], names=names[order])
    return data


def run(args):
    data = load_all(args.emb_dir, args.pool)
    if not data:
        raise SystemExit(f"{args.emb_dir} içinde .npz bulunamadı")
    n_layers = next(iter(data.values()))["E"].shape[1]
    layers = list(range(n_layers)) + ["avg"]
    rows = []
    for (snr, mid), d in sorted(data.items()):
        for protocol, seeds in (("rand", range(args.seeds)), ("block", [0])):
            for seed in seeds:
                tr, te = get_split(protocol, d["names"], d["y"], seed, mid)
                for layer in layers:
                    X = layer_view(d["E"], layer)
                    for sc_name, sc in SCORERS.items():
                        s = sc(X[tr], X[te])
                        auc, pauc = auc_pauc(d["y"][te], s)
                        rows.append(dict(method=f"{args.model_name}_{sc_name}", protocol=protocol, seed=seed,
                                         snr=snr, machine_id=mid, layer=str(layer), auc=auc, pauc=pauc,
                                         n_train=len(tr), n_test=len(te)))
        print(f"tamam: {snr} id_{mid}", flush=True)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    pd.DataFrame(rows).to_csv(args.out, index=False)
    print("yazıldı:", args.out, len(rows), "satır")

    if args.cross:
        run_cross(args, data)


def run_cross(args, data):
    """Çapraz SNR: bir SNR'ın normal kayıtlarıyla eğit, başka SNR'ın test kliplerinde değerlendir.
    Not: klipler üç SNR'da aynı kayıtlardır (yalnızca gürültü sürümü değişir)."""
    rows = []
    for mid in MACHINE_IDS:
        for seed in range(args.seeds):
            for layer in ("12", "avg"):
                for sc_name in ("knn1", "maha"):
                    for a in SNR_TAGS:
                        for b in SNR_TAGS:
                            if (a, mid) not in data or (b, mid) not in data:
                                continue
                            da, db = data[(a, mid)], data[(b, mid)]
                            if not np.array_equal(da["names"], db["names"]):
                                continue
                            tr, te = get_split("rand", da["names"], da["y"], seed, mid)
                            Xa, Xb = layer_view(da["E"], layer), layer_view(db["E"], layer)
                            s = SCORERS[sc_name](Xa[tr], Xb[te])
                            auc, pauc = auc_pauc(db["y"][te], s)
                            rows.append(dict(method=f"{args.model_name}_{sc_name}", seed=seed, machine_id=mid,
                                             layer=layer, train_snr=a, test_snr=b, auc=auc, pauc=pauc))
    pd.DataFrame(rows).to_csv(args.cross_out, index=False)
    print("yazıldı:", args.cross_out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb_dir", default="EMB")
    ap.add_argument("--pool", default="patch", choices=["patch", "cls"])
    ap.add_argument("--model_name", default="ast")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--out", default="results/embedding_results.csv")
    ap.add_argument("--cross", action="store_true")
    ap.add_argument("--cross_out", default="results/cross_snr.csv")
    run(ap.parse_args())
