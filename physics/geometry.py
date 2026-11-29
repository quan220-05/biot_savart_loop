"""Rời rạc hóa vòng dây tròn thành N đoạn thẳng."""
import numpy as np


def discretize_loop(R, N, center=(0, 0, 0)):
    """Chia vòng tròn bán kính R thành N đoạn thẳng.

    Vòng dây nằm trong mặt phẳng xy, dòng điện chạy ngược chiều kim đồng hồ
    khi nhìn từ phía +z (góc φ tăng dần).

    Trả về:
        midpoints : ndarray (N, 3) – trung điểm mỗi đoạn
        dl        : ndarray (N, 3) – vector mỗi đoạn (theo chiều dòng điện)
    """
    if R <= 0:
        raise ValueError("R phải > 0")
    if int(N) != N or N < 3:
        raise ValueError("N phải là số nguyên >= 3")
    N = int(N)

    phi = 2 * np.pi * np.arange(N + 1) / N
    A = np.stack([R * np.cos(phi), R * np.sin(phi), np.zeros(N + 1)], axis=1)
    A[-1] = A[0]                       # khép kín chính xác
    A = A + np.asarray(center, dtype=float)

    dl = A[1:] - A[:-1]                # Δl_k = A_{k+1} − A_k
    midpoints = 0.5 * (A[1:] + A[:-1]) # M_k
    return midpoints, dl
