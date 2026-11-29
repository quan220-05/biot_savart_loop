"""Tính từ trường bằng định luật Biot–Savart rời rạc.

B(P) ≈ μ0 I / (4π) · Σ_k  Δl_k × r_k / |r_k|³,   r_k = P − M_k
"""
import numpy as np

from config import MU0


def field_at_point(P, midpoints, dl, I, eps=None):
    """B (vector 3 thành phần, đơn vị Tesla) tại điểm P bằng tổng Biot–Savart.

    Nếu P trùng trung điểm đoạn dây hoặc cách các trung điểm < eps (khi đặt eps),
    trả về mảng NaN để tránh kỳ dị r → 0.
    """
    P = np.asarray(P, dtype=float)
    r = P - midpoints                              # (N, 3)
    r_norm = np.linalg.norm(r, axis=1)             # (N,)
    dmin = r_norm.min()
    if dmin == 0 or (eps is not None and dmin < eps):
        return np.full(3, np.nan)
    contrib = np.cross(dl, r) / r_norm[:, None] ** 3
    return MU0 * I / (4 * np.pi) * contrib.sum(axis=0)


def field_on_grid(X, Y, Z, midpoints, dl, I, eps=None, chunk=2000):
    """B trên cả lưới điểm (numpy broadcasting, không dùng for lồng).

    X, Y, Z: mảng cùng shape.
    Các điểm cách dây (gần nhất tới các trung điểm) < eps được gán NaN
    để tránh kỳ dị r → 0.
    Trả về Bx, By, Bz cùng shape với X.
    """
    X = np.asarray(X, dtype=float)
    shape = X.shape
    pts = np.stack([X.ravel(),
                    np.asarray(Y, dtype=float).ravel(),
                    np.asarray(Z, dtype=float).ravel()], axis=1)   # (M, 3)
    M = pts.shape[0]

    B = np.empty((M, 3))
    dmin = np.empty(M)
    dl_b = dl[None, :, :]                                           # (1, N, 3)

    # Chia lưới thành từng khối để không tốn quá nhiều bộ nhớ khi M, N lớn
    for s in range(0, M, chunk):
        p = pts[s:s + chunk, None, :]                               # (m, 1, 3)
        r = p - midpoints[None, :, :]                               # (m, N, 3)
        rn = np.linalg.norm(r, axis=2)                              # (m, N)
        B[s:s + chunk] = (np.cross(dl_b, r) / rn[..., None] ** 3).sum(axis=1)
        dmin[s:s + chunk] = rn.min(axis=1)

    B *= MU0 * I / (4 * np.pi)
    if eps is not None:
        B[dmin < eps] = np.nan

    return (B[:, 0].reshape(shape),
            B[:, 1].reshape(shape),
            B[:, 2].reshape(shape))
