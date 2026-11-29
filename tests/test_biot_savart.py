import numpy as np
import pytest

from config import MU0
from physics.geometry import discretize_loop
from physics.biot_savart import field_at_point, field_on_grid
from physics.analytic import B_axis_exact, B_center_exact, derive_axis_formula_symbolic

R, I, N = 0.1, 2.0, 100


@pytest.fixture
def loop():
    return discretize_loop(R, N)


def test_total_length_converges_to_circumference():
    errs = []
    for n in (16, 64, 256):
        _, dl = discretize_loop(R, n)
        length = np.linalg.norm(dl, axis=1).sum()
        errs.append(abs(length - 2 * np.pi * R) / (2 * np.pi * R))
    assert errs[0] > errs[1] > errs[2]
    assert errs[-1] < 1e-4


def test_loop_is_closed(loop):
    _, dl = loop
    assert np.allclose(dl.sum(axis=0), 0, atol=1e-12)


def test_center_with_offset():
    mids, dl = discretize_loop(R, N, center=(1, 2, 3))
    assert np.allclose(mids.mean(axis=0), (1, 2, 3), atol=1e-12)


def test_field_at_center(loop):
    mids, dl = loop
    B = field_at_point([0, 0, 0], mids, dl, I)
    exact = B_center_exact(R, I)
    assert abs(B[2] - exact) / exact < 1e-3        # < 0.1 % khi N = 100
    assert abs(B[0]) < 1e-9 * exact and abs(B[1]) < 1e-9 * exact


@pytest.mark.parametrize("z", [0.0, 0.03, 0.1, 0.25])
def test_field_on_axis(z):
    mids, dl = discretize_loop(R, 200)
    B = field_at_point([0, 0, z], mids, dl, I)
    exact = B_axis_exact(z, R, I)
    assert abs(B[0]) < 1e-9 * exact and abs(B[1]) < 1e-9 * exact
    assert B[2] == pytest.approx(exact, rel=1e-3)


def test_axis_symmetry(loop):
    mids, dl = loop
    for z in (0.02, 0.1, 0.3):
        up = field_at_point([0, 0, z], mids, dl, I)[2]
        down = field_at_point([0, 0, -z], mids, dl, I)[2]
        assert up == pytest.approx(down, rel=1e-9)


def test_reverse_current_flips_field(loop):
    mids, dl = loop
    P = [0.04, 0.02, 0.07]
    assert np.allclose(field_at_point(P, mids, dl, -I),
                       -field_at_point(P, mids, dl, I), rtol=1e-12, atol=0)


def test_grid_matches_point_version(loop):
    mids, dl = loop
    X, Z = np.meshgrid(np.linspace(-0.3, 0.3, 7), np.linspace(-0.3, 0.3, 7))
    Y = np.zeros_like(X)
    Bx, By, Bz = field_on_grid(X, Y, Z, mids, dl, I, chunk=10)   # chunk nhỏ để thử chia khối
    for i in range(X.shape[0]):
        for j in range(X.shape[1]):
            ref = field_at_point([X[i, j], Y[i, j], Z[i, j]], mids, dl, I)
            assert np.allclose([Bx[i, j], By[i, j], Bz[i, j]], ref, rtol=1e-9, atol=1e-15)


def test_grid_masks_singular_points(loop):
    mids, dl = loop
    Bx, By, Bz = field_on_grid(np.array([R, 0.0]), np.array([0.0, 0.0]),
                               np.array([0.0, 0.0]), mids, dl, I, eps=0.05 * R)
    assert np.isnan(Bx[0])        # nằm sát dây → NaN
    assert np.isfinite(Bz[1])     # tâm vòng → bình thường


def test_field_at_point_masks_singular_points(loop):
    mids, dl = loop
    B_near = field_at_point([R, 0.0, 0.0], mids, dl, I, eps=0.05 * R)
    B_on_seg = field_at_point(mids[0], mids, dl, I)
    B_center = field_at_point([0.0, 0.0, 0.0], mids, dl, I, eps=0.05 * R)
    assert np.isnan(B_near).all()
    assert np.isnan(B_on_seg).all()
    assert np.isfinite(B_center).all()


def test_symbolic_axis_formula():
    sp = pytest.importorskip("sympy")
    Bz = derive_axis_formula_symbolic()
    R_s, z_s, I_s, mu0_s = sp.symbols("R z I mu_0", positive=True)
    expected = mu0_s * I_s * R_s**2 / (2 * (R_s**2 + z_s**2) ** sp.Rational(3, 2))
    assert sp.simplify(Bz - expected) == 0


def test_analytic_center_matches_axis_at_zero():
    assert B_axis_exact(0.0, R, I) == pytest.approx(B_center_exact(R, I))
    assert B_center_exact(R, I) == pytest.approx(MU0 * I / (2 * R))
