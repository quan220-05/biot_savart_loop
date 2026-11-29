"""Vẽ đường sức từ trường (có mũi tên) trong mặt phẳng xz (y = 0)."""
import numpy as np
import matplotlib.pyplot as plt

from config import GRID_EXTENT_FACTOR, GRID_POINTS, SINGULAR_EPS_FACTOR
from physics.biot_savart import field_on_grid
from visualization import save_figure


def _current_marker(ax, x, z, into_screen, size=14):
    """⊗ (dòng đi vào mặt phẳng hình) hoặc ⊙ (dòng đi ra khỏi mặt phẳng hình)."""
    ax.plot(x, z, "o", ms=size, mfc="white", mec="black", mew=1.5, zorder=5)
    if into_screen:
        ax.plot(x, z, "x", ms=size * 0.6, mec="black", mew=1.8, zorder=6)
    else:
        ax.plot(x, z, ".", ms=size * 0.6, color="black", zorder=6)


def plot_field_lines(R, I, midpoints, dl, save_path=None):
    """Vẽ đường sức trong mặt phẳng xz (y = 0).

    - plt.streamplot(color=log10|B|, arrowsize=1.5) → đường sức có mũi tên
    - ⊗ / ⊙ đánh dấu chỗ dây cắt mặt phẳng hình (theo chiều dòng điện)
    - colorbar, tiêu đề, nhãn trục, tỉ lệ hai trục bằng nhau
    """
    L = GRID_EXTENT_FACTOR * R
    x = np.linspace(-L, L, GRID_POINTS)
    z = np.linspace(-L, L, GRID_POINTS)
    X, Z = np.meshgrid(x, z)
    Y = np.zeros_like(X)

    # Bán kính loại bỏ: ít nhất 0.05R và cỡ vài lần độ dài đoạn chia
    # (gần dây hơn độ dài đoạn thì xấp xỉ trung điểm không còn chính xác)
    seg = np.linalg.norm(dl, axis=1).mean()
    eps = max(SINGULAR_EPS_FACTOR * R, 1.5 * seg)

    Bx, By, Bz = field_on_grid(X, Y, Z, midpoints, dl, I, eps=eps)
    Bmag = np.sqrt(Bx**2 + By**2 + Bz**2)

    bad = ~np.isfinite(Bx)
    u = np.ma.masked_array(Bx, mask=bad)
    v = np.ma.masked_array(Bz, mask=bad)
    logB = np.ma.masked_array(np.log10(np.where(bad, 1.0, Bmag)), mask=bad)

    fig, ax = plt.subplots(figsize=(8, 7))
    strm = ax.streamplot(X, Z, u, v, color=logB, cmap="viridis",
                         density=2.0, linewidth=1.1, arrowsize=1.5,
                         arrowstyle="-|>")
    cbar = fig.colorbar(strm.lines, ax=ax, pad=0.02)
    cbar.set_label(r"$\log_{10}|\vec B|$  ($|\vec B|$ tính bằng T)")

    # Dòng điện chiều +φ (ngược chiều kim đồng hồ nhìn từ +z) với I > 0:
    # tại x = +R dòng chạy theo +y (đi VÀO mặt phẳng hình, trục x sang phải, z lên)
    _current_marker(ax, +R, 0, into_screen=(I > 0))
    _current_marker(ax, -R, 0, into_screen=(I < 0))

    ax.set_xlim(-L, L)
    ax.set_ylim(-L, L)
    ax.set_aspect("equal")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("z (m)")
    direction = "ngược chiều kim đồng hồ" if I > 0 else "cùng chiều kim đồng hồ"
    ax.set_title(f"Đường sức từ trường của vòng dây tròn (mặt phẳng xz)\n"
                 f"R = {R:g} m, I = {I:g} A ({direction}, nhìn từ +z)")
    ax.grid(alpha=0.25)

    fig.tight_layout()
    save_figure(fig, save_path)
    return fig
