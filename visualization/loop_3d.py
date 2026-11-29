"""Vẽ vòng dây 3D cùng các vector Δl minh họa cách chia đoạn."""
import numpy as np
import matplotlib.pyplot as plt

from visualization import save_figure


def plot_loop_3d(midpoints, dl, save_path=None, max_arrows=40):
    """Vẽ vòng dây 3D với quiver các vector dl (minh họa cách chia đoạn)."""
    N = len(midpoints)
    R = np.linalg.norm(midpoints[:, :2] - midpoints[:, :2].mean(axis=0), axis=1).max()

    # Đỉnh đa giác: A_k = M_k − Δl_k / 2, khép kín
    verts = midpoints - dl / 2
    verts = np.vstack([verts, verts[:1]])

    step = max(1, N // max_arrows)
    idx = np.arange(0, N, step)

    fig = plt.figure(figsize=(7, 7))
    ax = fig.add_subplot(projection="3d")
    ax.plot(verts[:, 0], verts[:, 1], verts[:, 2], "-", color="tab:blue",
            lw=1.5, label=f"Vòng dây chia {N} đoạn")
    ax.scatter(verts[:-1, 0], verts[:-1, 1], verts[:-1, 2], s=6, color="tab:blue")

    v = dl[idx] * step * 0.9
    ax.quiver(midpoints[idx, 0], midpoints[idx, 1], midpoints[idx, 2],
              v[:, 0], v[:, 1], v[:, 2], color="tab:red", arrow_length_ratio=0.4,
              normalize=False, label=r"$\Delta\vec l_k$ (chiều dòng điện)")

    # Trục đối xứng z
    ax.plot([0, 0], [0, 0], [-1.3 * R, 1.3 * R], "k--", lw=0.8)
    ax.text(0, 0, 1.35 * R, "z", ha="center")

    lim = 1.3 * R
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-lim, lim)
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_zlabel("z (m)")
    ax.set_title("Rời rạc hóa vòng dây: N đoạn thẳng nhỏ")
    ax.legend(loc="upper left")

    fig.tight_layout()
    save_figure(fig, save_path)
    return fig
