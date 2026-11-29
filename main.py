"""Điểm vào: nhập liệu → tính → vẽ → lưu hình.

Cách dùng:
    python main.py                 # nhập R, I, N từ bàn phím
    python main.py --defaults      # dùng giá trị mặc định, không hỏi
    python main.py --no-show       # chỉ lưu hình, không mở cửa sổ đồ thị
"""
import argparse
import os
import sys

# In được tiếng Việt kể cả khi console hoặc pipe dùng bảng mã không phải UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import matplotlib  # noqa: E402

# Không có màn hình (server) hoặc có --no-show → dùng backend không cửa sổ
_headless = (sys.platform.startswith("linux")
             and not os.environ.get("DISPLAY")
             and not os.environ.get("WAYLAND_DISPLAY"))
if "--no-show" in sys.argv or _headless:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from config import FIG_DIR, SINGULAR_EPS_FACTOR  # noqa: E402
from utils.input_handler import get_user_input, get_observation_point  # noqa: E402
from physics.geometry import discretize_loop  # noqa: E402
from physics.biot_savart import field_at_point  # noqa: E402
from physics.analytic import B_center_exact, derive_axis_formula_symbolic  # noqa: E402
from visualization.field_lines import plot_field_lines  # noqa: E402
from visualization.loop_3d import plot_loop_3d  # noqa: E402
from visualization.validation_plots import plot_axis_comparison, plot_convergence  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Từ trường vòng dây tròn bằng định luật Biot–Savart")
    parser.add_argument("--defaults", action="store_true", help="dùng giá trị mặc định, không hỏi")
    parser.add_argument("--no-show", action="store_true", help="chỉ lưu hình, không hiển thị")
    args = parser.parse_args()

    R, I, N = get_user_input(use_defaults=args.defaults)
    mids, dl = discretize_loop(R, N)
    P = get_observation_point(R, use_defaults=args.defaults)

    print(f"\nVòng dây: R = {R:g} m, I = {I:g} A, chia N = {N} đoạn")

    B0 = field_at_point([0, 0, 0], mids, dl, I)
    print("B tại tâm (số)       :", B0, "T")
    print("B tại tâm (giải tích):", B_center_exact(R, I), "T")

    BP = field_at_point(P, mids, dl, I, eps=SINGULAR_EPS_FACTOR * R)
    P_str = tuple(round(c, 6) for c in P)
    if np.isnan(BP).any():
        print(f"B tại P = {P_str} m: điểm quá gần dây dẫn (< {SINGULAR_EPS_FACTOR:g}R), không tính được.")
    else:
        Bx_uT, By_uT, Bz_uT = BP * 1e6
        Bmag_uT = np.linalg.norm(BP) * 1e6
        print(f"B tại P = {P_str} m (số): {BP} T")
        print(f"  (Bx = {Bx_uT:.4f} µT, By = {By_uT:.4f} µT, "
              f"Bz = {Bz_uT:.4f} µT, |B| = {Bmag_uT:.4f} µT)")

    try:
        print("Công thức trên trục  : Bz(z) =", derive_axis_formula_symbolic())
    except ImportError:
        print("Công thức trên trục  : (chưa cài sympy: pip install sympy) "
              "Bz(z) = mu_0*I*R**2 / (2*(R**2 + z**2)**(3/2))")

    plot_loop_3d(mids, dl, f"{FIG_DIR}/loop_3d.png")
    plot_field_lines(R, I, mids, dl, f"{FIG_DIR}/field_lines.png")
    plot_axis_comparison(R, I, mids, dl, f"{FIG_DIR}/axis_comparison.png")
    plot_convergence(R, I, [8, 16, 32, 64, 128, 256, 512], f"{FIG_DIR}/convergence.png")
    print(f"\nĐã lưu 4 hình vào thư mục: {FIG_DIR}/")

    if matplotlib.get_backend().lower() != "agg":
        plt.show()


if __name__ == "__main__":
    main()
