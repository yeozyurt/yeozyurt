"""
Brachistochrone (en hızlı iniş eğrisi) problemi: analitik ve sayısal çözüm.

Koordinatlar: A = (0, 0) başlangıç noktası, y ekseni AŞAĞI doğru pozitif.
Hedef nokta B = (X_B, Y_B). Cisim A'dan durgun halden, sürtünmesiz kayar.

1) Analitik çözüm: sikloid x = R(θ - sinθ), y = R(1 - cosθ)
2) Karşılaştırma: doğru, çember yayı, parabol, sikloid için iniş süreleri
3) Sayısal optimizasyon: eğri N parçalı kırık çizgiyle ayrıklaştırılır,
   ara düğüm yükseklikleri L-BFGS-B ile optimize edilir.
"""
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq, minimize

G = 9.81          # yerçekimi ivmesi [m/s^2]
X_B, Y_B = 2.0, 1.0   # hedef nokta [m]


# ---------------------------------------------------------------------------
# Kırık çizgi (polyline) üzerinde iniş süresi
# Her doğru parça üzerinde ivme sabittir; hızlar v_i = sqrt(2 g y_i) olduğundan
# parça süresi tam olarak  t_i = 2 L_i / (v_i + v_{i+1}).
# ---------------------------------------------------------------------------
def travel_time(x, y):
    v = np.sqrt(2.0 * G * np.maximum(y, 0.0))
    L = np.hypot(np.diff(x), np.diff(y))
    return np.sum(2.0 * L / (v[:-1] + v[1:]))


def travel_time_grad(x, y):
    """İç düğüm yüksekliklerine göre süre gradyanı (analitik)."""
    v = np.sqrt(2.0 * G * np.maximum(y, 1e-12))
    dv = G / v                                   # dv/dy
    dx, dy = np.diff(x), np.diff(y)
    L = np.hypot(dx, dy)
    s = v[:-1] + v[1:]
    # t_i = 2 L_i / s_i
    dt_dyleft = 2.0 * (-dy / L) / s - 2.0 * L / s**2 * dv[:-1]
    dt_dyright = 2.0 * (dy / L) / s - 2.0 * L / s**2 * dv[1:]
    grad = np.zeros_like(y)
    grad[:-1] += dt_dyleft
    grad[1:] += dt_dyright
    return grad[1:-1]


# ---------------------------------------------------------------------------
# 1) Analitik çözüm: sikloid
# ---------------------------------------------------------------------------
def cycloid_params(xb, yb):
    """(θ - sinθ)/(1 - cosθ) = xb/yb denklemini θ_B için çözer, R'yi bulur."""
    f = lambda th: (th - np.sin(th)) / (1.0 - np.cos(th)) - xb / yb
    theta_b = brentq(f, 1e-6, 2.0 * np.pi - 1e-6)
    R = yb / (1.0 - np.cos(theta_b))
    return theta_b, R


theta_B, R = cycloid_params(X_B, Y_B)
T_cycloid = theta_B * np.sqrt(R / G)     # T = θ_B * sqrt(R/g)

th = np.linspace(0.0, theta_B, 20001)
x_cyc, y_cyc = R * (th - np.sin(th)), R * (1.0 - np.cos(th))

# ---------------------------------------------------------------------------
# 2) Karşılaştırma eğrileri (hepsi A ve B'den geçer)
# ---------------------------------------------------------------------------
s = np.linspace(0.0, 1.0, 20001)
curves = {}

# Doğru parça
curves["Doğru parça"] = (X_B * s, Y_B * s)

# Çember yayı: A'da düşey teğetli, merkezi (r, 0)
r = (X_B**2 + Y_B**2) / (2.0 * X_B)
phi_B = np.arctan2(Y_B, X_B - r)            # merkezden B'ye açı
phi = np.pi - (np.pi - phi_B) * s           # π'den phi_B'ye
curves["Çember yayı"] = (r + r * np.cos(phi), r * np.sin(phi))

# Parabol: x = X_B (y/Y_B)^2  (A'da düşey teğet)
yy = Y_B * s
curves["Parabol"] = (X_B * (yy / Y_B) ** 2, yy)

curves["Sikloit (analitik)"] = (x_cyc, y_cyc)

times = {k: travel_time(*v) for k, v in curves.items()}
T_line_exact = np.hypot(X_B, Y_B) * np.sqrt(2.0 / (G * Y_B))

# ---------------------------------------------------------------------------
# 3) Sayısal optimizasyon (doğrudan yöntem: ayrıklaştır + NLP çöz)
# ---------------------------------------------------------------------------
def solve_discrete(N):
    # Sikloidin A'daki düşey teğetini yakalamak için x düğümleri A'ya yakın sıklaştırılır
    u = np.linspace(0.0, 1.0, N + 1)
    x = X_B * u**2
    y0 = Y_B * u                                       # başlangıç tahmini: doğru
    y_int0 = y0[1:-1]

    def full(yi):
        return np.concatenate(([0.0], yi, [Y_B]))

    fun = lambda yi: travel_time(x, full(yi))
    jac = lambda yi: travel_time_grad(x, full(yi))
    bounds = [(1e-9, None)] * (N - 1)
    t0 = time.perf_counter()
    res = minimize(fun, y_int0, jac=jac, method="L-BFGS-B", bounds=bounds,
                   options={"maxiter": 20000, "ftol": 1e-15, "gtol": 1e-12})
    cpu = time.perf_counter() - t0
    return x, full(res.x), res.fun, res.nit, cpu


results = []
for N in (5, 10, 20, 40, 80, 160):
    x_n, y_n, T_n, nit, cpu = solve_discrete(N)
    # Sikloide en büyük düşey sapma
    y_ref = np.interp(x_n, x_cyc, y_cyc)
    err = np.max(np.abs(y_n - y_ref))
    results.append((N, T_n, (T_n - T_cycloid) / T_cycloid * 100.0, err, nit, cpu, x_n, y_n))

# ---------------------------------------------------------------------------
# Çıktılar
# ---------------------------------------------------------------------------
print(f"B = ({X_B}, {Y_B}) m, g = {G} m/s^2")
print(f"Sikloid: theta_B = {theta_B:.6f} rad ({np.degrees(theta_B):.2f} deg), R = {R:.6f} m")
print(f"Sikloid en alt nokta y = 2R = {2 * R:.4f} m (B'nin {2 * R - Y_B:.4f} m altına iner)")
print(f"T_sikloid (analitik) = {T_cycloid:.6f} s")
print(f"T_doğru (kapalı form) = {T_line_exact:.6f} s")
print("\nEğri karşılaştırması:")
for k, t in sorted(times.items(), key=lambda kv: kv[1]):
    print(f"  {k:22s} T = {t:.5f} s   (+%{(t / T_cycloid - 1) * 100:6.2f})")
print("\nSayısal optimizasyon (L-BFGS-B):")
print("  N    T_N [s]     hata[%]   max|y-y_sik| [m]  iter  süre[s]")
for N, T_n, rel, err, nit, cpu, *_ in results:
    print(f"  {N:<4d} {T_n:.6f}  {rel:8.4f}   {err:.5f}          {nit:<5d} {cpu:.3f}")

# ---------------------------------------------------------------------------
# Şekiller (Times New Roman uyumlu yazı tipi, Türkçe ondalık virgül)
# ---------------------------------------------------------------------------
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 11,
})
virgul = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
tr = lambda v, d=3: f"{v:.{d}f}".replace(".", ",")

# Şekil 1: eğri karşılaştırması
fig, ax = plt.subplots(figsize=(6.3, 3.4))
styles = {"Doğru parça": ("#8c8c8c", "--"), "Çember yayı": ("#5a5a5a", "-."),
          "Parabol": ("#2e2e2e", ":"), "Sikloit (analitik)": ("#1f5fbf", "-")}
for k, (xc, yc) in curves.items():
    c, ls = styles[k]
    ax.plot(xc, yc, ls, color=c, lw=2.2 if "Sikloit" in k else 1.6,
            label=f"{k}: T = {tr(times[k])} s")
ax.plot([0, X_B], [0, Y_B], "ko", ms=5)
ax.annotate("A", (0, 0), xytext=(0.06, 0.06))
ax.annotate("B", (X_B, Y_B), xytext=(X_B + 0.05, Y_B - 0.04))
ax.invert_yaxis()
ax.set_aspect("equal")
ax.set_xlim(-0.1, X_B + 0.25)
ax.set_xlabel("x [m]")
ax.set_ylabel("y [m]")
ax.xaxis.set_major_formatter(virgul)
ax.yaxis.set_major_formatter(virgul)
ax.grid(alpha=0.3)
ax.legend(loc="upper right", fontsize=9, framealpha=0.95)
fig.tight_layout()
fig.savefig("sekil1_egri_karsilastirma.png", dpi=300)

# Şekil 2: sayısal çözümün sikloide yakınsaması
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 2.9), gridspec_kw={"width_ratios": [1.55, 1]})
ax1.plot(x_cyc, y_cyc, "-", color="#1f5fbf", lw=2.0, label="Sikloit (analitik)")
renk = {5: "#d95f02", 10: "#7570b3", 40: "#1b9e77"}
for N, *_rest in results:
    if N in renk:
        ax1.plot(_rest[-2], _rest[-1], "o-", ms=3, lw=0.9, color=renk[N], label=f"Sayısal, N = {N}")
ax1.invert_yaxis()
ax1.set_aspect("equal")
ax1.set_xlabel("x [m]")
ax1.set_ylabel("y [m]")
ax1.xaxis.set_major_formatter(virgul)
ax1.yaxis.set_major_formatter(virgul)
ax1.grid(alpha=0.3)
ax1.legend(fontsize=8)
ax1.set_title("(a)", fontsize=10)

Ns = [r_[0] for r_ in results]
errs = [r_[2] for r_ in results]
ax2.loglog(Ns, errs, "o-", color="#1f5fbf", ms=4)
ax2.set_xlabel("Parça sayısı N")
ax2.set_ylabel("Süre hatası [%]")
ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
ax2.grid(alpha=0.3, which="both")
ax2.set_title("(b)", fontsize=10)
fig.tight_layout()
fig.savefig("sekil2_sayisal_yakinsama.png", dpi=300)
print("\nŞekiller kaydedildi.")
