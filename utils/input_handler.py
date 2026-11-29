"""Nhập và kiểm tra dữ liệu đầu vào."""
import math

from config import DEFAULT_R, DEFAULT_I, DEFAULT_N


def _ask(prompt, default, cast, is_valid, error_msg):
    """Hỏi đến khi hợp lệ. Enter (hoặc hết dữ liệu nhập) → dùng giá trị mặc định."""
    while True:
        try:
            raw = input(f"{prompt} [mặc định {default}]: ").strip()
        except EOFError:
            return default
        if raw == "":
            return default
        try:
            value = cast(raw.replace(",", "."))
        except ValueError:
            print("  ! Không phải số hợp lệ, hãy nhập lại.")
            continue
        if not math.isfinite(value):
            print("  ! Không phải số hợp lệ, hãy nhập lại.")
            continue
        if is_valid(value):
            return value
        print(f"  ! {error_msg}")


def _to_int(text):
    value = float(text)
    if value != int(value):
        raise ValueError("không phải số nguyên")
    return int(value)


def get_user_input(use_defaults=False):
    """Nhập R, I, N từ bàn phím. Enter để dùng giá trị mặc định.

    Kiểm tra: R > 0, I khác 0, N là số nguyên ≥ 3. Sai thì yêu cầu nhập lại.
    """
    if use_defaults:
        return DEFAULT_R, DEFAULT_I, DEFAULT_N

    R = _ask("Bán kính vòng dây R (m)", DEFAULT_R, float,
             lambda v: v > 0, "R phải > 0.")
    I = _ask("Cường độ dòng điện I (A)", DEFAULT_I, float,
             lambda v: v != 0, "I phải khác 0.")
    N = _ask("Số đoạn chia N", DEFAULT_N, _to_int,
             lambda v: v >= 3, "N phải là số nguyên ≥ 3.")
    return R, I, N


def get_observation_point(R, use_defaults=False):
    """Nhập điểm quan sát P = (x, y, z) (đơn vị m). Enter → (0.5R, 0, 0.5R)."""
    default = (0.5 * R, 0.0, 0.5 * R)
    if use_defaults:
        return default
    while True:
        try:
            raw = input(f"Điểm quan sát P = x y z (m) [mặc định {default[0]:g} 0 {default[2]:g}]: ").strip()
        except EOFError:
            return default
        if raw == "":
            return default
        try:
            parts = [float(t) for t in raw.replace(",", " ").split()]
        except ValueError:
            parts = []
        if len(parts) == 3 and all(math.isfinite(p) for p in parts):
            return tuple(parts)
        print("  ! Hãy nhập đúng 3 số, ví dụ: 0.05 0 0.1")
