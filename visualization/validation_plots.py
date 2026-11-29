"""Hình kiểm chứng: so sánh số liệu với công thức giải tích."""
import numpy as np
import matplotlib.pyplot as plt

from config import GRID_EXTENT_FACTOR
from physics.analytic import B_axis_exact, B_center_exact
from physics.biot_savart import field_at_point
from physics.geometry import discretize_loop
from visualization import save_figure


def plot_axis_comparison(R, I, midpoints, dl, save_path=None):
    """B_z trên trục z: điểm số (marker) vs đường giải tích (line)."""
    L = GRID_EXTENT_FACTOR * R
    z_line = np.linspace(-L, L, 400)
    z_pts = np.linspace(-L, L, 25)

    Bz_num = np.array([field_at_point([0, 0, zz], midpoints, dl, I)[2] for zz in z_pts])
    Bz_ana = B_axis_exact(z_line, R, I)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(z_line, Bz_ana * 1e6, "-", color="tab:blue", lw=2,
            label=r"Giải tích: $\dfrac{\mu_0 I R^2}{2(R^2+z^2)^{3/2}}$")
    ax.plot(z_pts, Bz_num * 1e6, "o", color="tab:red", ms=6,
            label=f"Số (Biot–Savart, N = {len(midpoints)})")
    ax.set_xlabel("z (m)")
    ax.set_ylabel(r"$B_z$ ($\mu$T)")
    ax.set_title(f"Từ trường trên trục vòng dây: R = {R:g} m, I = {I:g} A")
    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()
    save_figure(fig, save_path)
    return fig


def plot_convergence(R, I, N_list, save_path=None):
    """Sai số tương đối tại tâm theo N, thang log–log."""
    B_exact = B_center_exact(R, I)
    errors = []
    for N in N_list:
        mids, dl = discretize_loop(R, N)
        Bz = field_at_point([0, 0, 0], mids, dl, I)[2]
        errors.append(abs(Bz - B_exact) / abs(B_exact))
    N_arr = np.asarray(N_list, dtype=float)
    errors = np.asarray(errors)

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.loglog(N_arr, errors, "o-", color="tab:red", label="Sai số tương đối tại tâm")
    ref = errors[0] * (N_arr[0] / N_arr) ** 2
    ax.loglog(N_arr, ref, "--", color="gray", label=r"Đường tham chiếu $\propto N^{-2}$")
    ax.set_xlabel("Số đoạn chia N")
    ax.set_ylabel(r"$|B_{số} - B_{giải\ tích}| / B_{giải\ tích}$")
    ax.set_title("Hội tụ của phương pháp theo số đoạn chia")
    ax.grid(alpha=0.3, which="both")
    ax.legend()

    fig.tight_layout()
    save_figure(fig, save_path)
    return fig
