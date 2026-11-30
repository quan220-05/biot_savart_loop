"""Từ trường của vòng dây tròn bằng định luật Biot–Savart (mặt phẳng xy, tâm O)."""
import argparse
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import matplotlib  # noqa: E402

_headless = (sys.platform.startswith("linux")
             and not os.environ.get("DISPLAY")
             and not os.environ.get("WAYLAND_DISPLAY"))
if "--no-show" in sys.argv or _headless:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

MU0 = 4 * np.pi * 1e-7   # Độ từ thẩm chân không (T·m/A)
N = 100                  # Số đoạn thẳng chia vòng dây


def nhap_so(loi_nhac, dieu_kien, thong_bao, mac_dinh=None):
    """Hỏi lại cho đến khi người dùng nhập một số hữu hạn hợp lệ."""
    while True:
        try:
            chuoi = input(loi_nhac).strip()
        except EOFError:
            if mac_dinh is not None:
                return mac_dinh
            raise
        if chuoi == "" and mac_dinh is not None:
            return mac_dinh
        try:
            so = float(chuoi.replace(",", "."))
        except ValueError:
            print("Không phải số hợp lệ, hãy nhập lại.")
            continue
        if np.isfinite(so) and dieu_kien(so):
            return so
        print(thong_bao)


def nhap_diem(loi_nhac, mac_dinh=(0.05, 0.0, 0.05)):
    """Nhập tọa độ điểm P = (x, y, z) từ bàn phím; Enter để dùng mặc định."""
    while True:
        try:
            chuoi = input(loi_nhac).strip()
        except EOFError:
            return mac_dinh
        if chuoi == "":
            return mac_dinh
        try:
            toado = [float(t) for t in chuoi.replace(",", " ").split()]
        except ValueError:
            toado = []
        if len(toado) == 3 and all(np.isfinite(v) for v in toado):
            return tuple(toado)
        print("Hãy nhập đúng 3 số thực (x y z), ví dụ: 0.05 0 0.05")


def chia_vong_day(R, so_doan=N):
    """Chia vòng tròn bán kính R thành so_doan đoạn thẳng nhỏ."""
    phi = np.linspace(0, 2 * np.pi, so_doan + 1)
    dinh = np.column_stack([R * np.cos(phi), R * np.sin(phi), np.zeros(so_doan + 1)])
    dinh[-1] = dinh[0]
    dl = np.diff(dinh, axis=0)          # vector từng đoạn Δl_k
    giua = 0.5 * (dinh[:-1] + dinh[1:]) # trung điểm M_k
    return giua, dl


def tinh_B(x, y, z, R, I, giua, dl):
    """Tính vector từ trường (Bx, By, Bz) [T] tại điểm (x, y, z) theo Biot–Savart."""
    r = np.array([x, y, z], dtype=float) - giua
    d = np.linalg.norm(r, axis=1)
    if d.min() < 0.05 * R:              # quá gần dây dẫn → bỏ qua kỳ dị r → 0
        return np.full(3, np.nan)
    tong = np.sum(np.cross(dl, r) / d[:, None] ** 3, axis=0)
    return MU0 * I / (4 * np.pi) * tong


def ve_duong_suc(R, I, ten_chieu, giua, dl, save_path="outputs/figures/duong_suc.png", show=True):
    """Vẽ đường sức từ trường (có mũi tên) trong mặt phẳng xz (y = 0)."""
    x = np.linspace(-3 * R, 3 * R, 60)
    z = np.linspace(-3 * R, 3 * R, 60)
    Bx = np.zeros((len(z), len(x)))
    Bz = np.zeros((len(z), len(x)))
    for i, zi in enumerate(z):
        for j, xj in enumerate(x):
            Bx[i, j], _, Bz[i, j] = tinh_B(xj, 0.0, zi, R, I, giua, dl)

    Bmag = np.sqrt(Bx**2 + Bz**2)
    bad = ~np.isfinite(Bx) | (Bmag == 0)
    u = np.ma.masked_array(Bx, mask=bad)
    v = np.ma.masked_array(Bz, mask=bad)
    logB = np.ma.masked_array(np.log10(np.where(bad, 1.0, Bmag)), mask=bad)

    fig, ax = plt.subplots(figsize=(8, 7))
    strm = ax.streamplot(x, z, u, v, color=logB, cmap="viridis",
                         density=1.8, linewidth=1.1, arrowsize=1.5, arrowstyle="-|>")
    cbar = fig.colorbar(strm.lines, ax=ax, pad=0.02)
    cbar.set_label(r"$\log_{10}|\vec B|$  ($|\vec B|$ tính bằng T)")

    # Ký hiệu tiết diện dây cắt mặt phẳng xz: x = dòng đi vào, . = dòng đi ra
    trai, phai = (".", "x") if I > 0 else ("x", ".")
    ax.plot([-R, R], [0, 0], "o", ms=14, mfc="white", mec="black", mew=1.5, zorder=5)
    ax.plot(-R, 0, "k" + trai, ms=8, mew=1.8, zorder=6)
    ax.plot(R, 0, "k" + phai, ms=8, mew=1.8, zorder=6)

    ax.set_xlim(-3 * R, 3 * R)
    ax.set_ylim(-3 * R, 3 * R)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("z (m)")
    ax.set_title("Đường sức từ của vòng dây tròn (mặt phẳng xz)\n"
                 f"R = {R:g} m, I = {abs(I):g} A (dòng điện {ten_chieu} chiều kim đồng hồ, nhìn từ +z)")
    ax.grid(alpha=0.25)
    fig.tight_layout()

    if save_path:
        parent = os.path.dirname(save_path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        fig.savefig(save_path, dpi=150)

    if show and matplotlib.get_backend().lower() != "agg":
        plt.show()
    return fig


def main():
    parser = argparse.ArgumentParser(description="Từ trường vòng dây tròn bằng định luật Biot–Savart")
    parser.add_argument("--defaults", action="store_true", help="dùng giá trị mặc định, không hỏi")
    parser.add_argument("--no-show", action="store_true", help="chỉ lưu hình, không mở cửa sổ đồ thị")
    args = parser.parse_args()

    if args.defaults:
        R, I, chieu, P = 0.1, 1.0, 1, (0.05, 0.0, 0.05)
    else:
        R = nhap_so("Nhập bán kính R (m) [mặc định 0.1]: ",
                    lambda v: v > 0, "R phải > 0.", mac_dinh=0.1)
        I = nhap_so("Nhập cường độ dòng điện I (A) [mặc định 1]: ",
                    lambda v: v > 0, "I phải > 0.", mac_dinh=1.0)
        chieu = int(nhap_so("Chọn chiều dòng điện nhìn từ +z (1: ngược, -1: cùng kim đồng hồ) [mặc định 1]: ",
                            lambda v: v in (1, -1), "Chỉ nhập 1 hoặc -1.", mac_dinh=1))
        P = nhap_diem(f"Nhập tọa độ điểm P = x y z (m) [mặc định {0.5 * R:g} 0 {0.5 * R:g}]: ",
                      mac_dinh=(0.5 * R, 0.0, 0.5 * R))

    I_co_dau = chieu * I
    ten_chieu = "ngược" if chieu == 1 else "cùng"
    giua, dl = chia_vong_day(R, N)
    B = tinh_B(P[0], P[1], P[2], R, I_co_dau, giua, dl)

    print(f"\nVòng dây: R = {R:g} m, I = {I:g} A ({ten_chieu} chiều kim đồng hồ), chia {N} đoạn")
    if np.isnan(B[0]):
        print(f"Tại P = {P} m: điểm quá gần dây dẫn (< 0.05R), không tính được.")
    else:
        Bx, By, Bz = B * 1e6
        print(f"Từ trường tại P = {P} m:")
        print(f"  Bx  = {Bx:.4f} µT")
        print(f"  By  = {By:.4f} µT")
        print(f"  Bz  = {Bz:.4f} µT")
        print(f"  |B| = {np.linalg.norm(B) * 1e6:.4f} µT")

    save_path = "outputs/figures/duong_suc.png"
    ve_duong_suc(R, I_co_dau, ten_chieu, giua, dl, save_path=save_path, show=not args.no_show)
    print(f"Đã lưu đồ thị đường sức tại: {save_path}")


if __name__ == "__main__":
    main()
