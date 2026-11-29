"""Phần đồ họa."""
import os


def save_figure(fig, save_path, dpi=150):
    """Lưu hình, tự tạo thư mục đích nếu chưa có."""
    if save_path:
        folder = os.path.dirname(save_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fig.savefig(save_path, dpi=dpi, bbox_inches="tight")
