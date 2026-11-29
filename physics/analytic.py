"""Công thức giải tích (và suy diễn bằng sympy) để đối chiếu với kết quả số."""
import numpy as np

from config import MU0


def derive_axis_formula_symbolic():
    """Dùng sympy tích phân Biot–Savart trên trục z, trả về biểu thức B_z(z).

    Kết quả: μ0 I R² / (2 (R² + z²)^(3/2))
    (các thành phần Bx, By triệt tiêu do đối xứng).

    sympy chỉ được nạp khi gọi hàm này; nếu chưa cài sẽ ném ImportError.
    """
    import sympy as sp

    phi = sp.symbols("phi", real=True)
    R, z, I, mu0 = sp.symbols("R z I mu_0", positive=True)

    # dl = R(−sinφ, cosφ, 0) dφ ;  r = P − r' = (−R cosφ, −R sinφ, z)
    dl = sp.Matrix([-R * sp.sin(phi), R * sp.cos(phi), 0])
    r = sp.Matrix([-R * sp.cos(phi), -R * sp.sin(phi), z])
    r_mag3 = (R**2 + z**2) ** sp.Rational(3, 2)

    integrand = dl.cross(r) / r_mag3
    B = mu0 * I / (4 * sp.pi) * integrand.applyfunc(
        lambda f: sp.integrate(sp.simplify(f), (phi, 0, 2 * sp.pi)))

    Bz = sp.simplify(B[2])
    return Bz


def B_axis_exact(z, R, I):
    """Giá trị số của công thức giải tích trên trục z."""
    z = np.asarray(z, dtype=float)
    return MU0 * I * R**2 / (2 * (R**2 + z**2) ** 1.5)


def B_center_exact(R, I):
    """B tại tâm = μ0 I / (2R)."""
    return MU0 * I / (2 * R)
