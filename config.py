"""Hằng số và giá trị mặc định của chương trình."""
import numpy as np

MU0 = 4 * np.pi * 1e-7      # Độ từ thẩm chân không (T·m/A)
DEFAULT_R = 0.1             # m
DEFAULT_I = 1.0             # A
DEFAULT_N = 100             # số đoạn chia
GRID_EXTENT_FACTOR = 3      # vùng vẽ: [-3R, 3R]
GRID_POINTS = 80            # số điểm lưới mỗi chiều
SINGULAR_EPS_FACTOR = 0.05  # bỏ qua điểm cách dây < 0.05R
FIG_DIR = "outputs/figures"
