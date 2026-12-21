"""Ortak yardımcılar: dosya düzeni, bölünme protokolleri, metrikler.

Veri düzeni (01_download_mimii_pump.py yazar):
    DATA/<snr_tag>/id_<ID>/<normal|abnormal>/<dosya>.wav      (tek kanal, 16 kHz)
snr_tag: p6 (+6 dB), z0 (0 dB), m6 (-6 dB)
"""
import glob
import os
import zlib

import numpy as np
from sklearn.metrics import roc_auc_score

SNR_TAGS = ["p6", "z0", "m6"]
SNR_LABEL = {"p6": "+6 dB", "z0": "0 dB", "m6": "-6 dB"}
MACHINE_IDS = ["00", "02", "04", "06"]


def list_clips(data_root, snr_tag, mid):
    """(names, y, paths) döndürür; names = 'normal/00000012.wav' gibi, sıralı.
    y: 0 normal, 1 anormal."""
    base = os.path.join(data_root, snr_tag, f"id_{mid}")
    names, y, paths = [], [], []
    for cls, lab in (("normal", 0), ("abnormal", 1)):
        for p in sorted(glob.glob(os.path.join(base, cls, "*.wav"))):
            names.append(f"{cls}/{os.path.basename(p)}")
            y.append(lab)
            paths.append(p)
    return np.array(names), np.array(y), paths


def _rng(seed, mid, salt):
    # SNR'dan bağımsız: aynı (seed, id) için üç SNR'da aynı klipler seçilir.
    return np.random.RandomState((seed * 1000003 + zlib.crc32(f"{mid}{salt}".encode())) % (2**32))


def split_random(names, y, seed, mid):
    """Fan çalışmasıyla aynı mantık: test = tüm anormaller + eşit sayıda rastgele normal,
    eğitim = kalan normaller. Dönüş: (train_idx, test_idx)."""
    idx_n = np.where(y == 0)[0]
    idx_a = np.where(y == 1)[0]
    # normalleri ada göre sıralı al ki SNR'lar arasında aynı permütasyon uygulansın
    idx_n = idx_n[np.argsort(names[idx_n])]
    perm = _rng(seed, mid, "rand").permutation(len(idx_n))
    idx_n = idx_n[perm]
    n_test_n = min(len(idx_a), len(idx_n) - 1)
    test_n, train = idx_n[:n_test_n], idx_n[n_test_n:]
    test = np.concatenate([test_n, idx_a])
    return np.sort(train), np.sort(test)


def split_block(names, y, mid=None, frac=0.2):
    """Sıralı blok bölünme: her sınıfta dosya sırasına göre son %20 test, ilk %80 eğitim (yalnız normal)."""
    train, test = [], []
    for lab in (0, 1):
        idx = np.where(y == lab)[0]
        idx = idx[np.argsort(names[idx])]
        cut = int(round(len(idx) * (1 - frac)))
        if lab == 0:
            train += list(idx[:cut])
        test += list(idx[cut:])
    return np.sort(np.array(train)), np.sort(np.array(test))


def get_split(protocol, names, y, seed, mid):
    if protocol == "rand":
        return split_random(names, y, seed, mid)
    if protocol == "block":
        return split_block(names, y, mid)
    raise ValueError(protocol)


def auc_pauc(y_true, score, max_fpr=0.1):
    """AUC ve standartlaştırılmış pAUC (sklearn max_fpr; 0.5 rastgele, 1 kusursuz)."""
    return (float(roc_auc_score(y_true, score)),
            float(roc_auc_score(y_true, score, max_fpr=max_fpr)))
