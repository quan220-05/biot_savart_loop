"""Từ trường của vòng dây tròn (nằm trong mặt phẳng xy, tâm tại gốc tọa độ)."""
import numpy as np
import matplotlib.pyplot as plt

MU0 = 4 * np.pi * 1e-7   # độ từ thẩm chân không (T·m/A)
N = 100                  # số đoạn chia vòng dây


def nhap_so(loi_nhac, dieu_kien, thong_bao):
    """Hỏi lại cho đến khi người dùng nhập một số hợp lệ."""
    while True:
        try:
            so = float(input(loi_nhac).replace(",", "."))
        except ValueError:
            print("Không phải số, hãy nhập lại.")
            continue
        if np.isfinite(so) and dieu_kien(so):
            return so
        print(thong_bao)


# 0. Nhập bán kính và cường độ dòng điện
R = nhap_so("Nhập bán kính R (m), ví dụ 0.1: ", lambda v: v > 0, "R phải > 0.")
I = nhap_so("Nhập cường độ dòng điện I (A), ví dụ 1: ", lambda v: v > 0, "I phải > 0.")
chieu = nhap_so("Chọn chiều dòng điện, nhìn từ +z (1: ngược kim đồng hồ, -1: cùng kim đồng hồ): ",
                lambda v: v in (1, -1), "Chỉ nhập 1 hoặc -1.")
I = chieu * I            # I âm nghĩa là dòng điện chạy theo chiều ngược lại
ten_chieu = "ngược" if chieu == 1 else "cùng"

# 1. Chia vòng dây thành N đoạn nhỏ
phi = np.linspace(0, 2 * np.pi, N + 1)
dinh = np.column_stack([R * np.cos(phi), R * np.sin(phi), np.zeros(N + 1)])
dl = np.diff(dinh, axis=0)               # vector từng đoạn
giua = (dinh[:-1] + dinh[1:]) / 2        # trung điểm từng đoạn


# 2. Định luật Biot–Savart: cộng từ trường của tất cả các đoạn
def tinh_B(x, y, z):
    """Trả về (Bx, By, Bz) tại điểm (x, y, z), đơn vị Tesla."""
    r = np.array([x, y, z]) - giua       # vector từ mỗi đoạn đến điểm cần tính
    d = np.linalg.norm(r, axis=1)        # khoảng cách
    if d.min() < 0.05 * R:               # quá gần dây: kết quả không tin cậy
        return np.full(3, np.nan)
    tong = np.sum(np.cross(dl, r) / d[:, None] ** 3, axis=0)
    return MU0 * I / (4 * np.pi) * tong


# 3. Vẽ đường sức (có mũi tên) trong mặt phẳng xz
def ve_duong_suc():
    x = np.linspace(-3 * R, 3 * R, 60)
    z = np.linspace(-3 * R, 3 * R, 60)
    Bx = np.zeros((len(z), len(x)))
    Bz = np.zeros((len(z), len(x)))
    for i in range(len(z)):
        for j in range(len(x)):
            Bx[i, j], _, Bz[i, j] = tinh_B(x[j], 0, z[i])

    plt.figure(figsize=(7, 7))
    plt.streamplot(x, z, Bx, Bz, density=1.8, arrowsize=1.5)

    # Hai chỗ dây cắt mặt phẳng hình: x = dòng đi vào, . = dòng đi ra
    trai, phai = (".", "x") if I > 0 else ("x", ".")
    plt.plot([-R, R], [0, 0], "o", ms=14, mfc="white", mec="black")
    plt.plot(-R, 0, "k" + trai, ms=8)
    plt.plot(R, 0, "k" + phai, ms=8)

    plt.title("Đường sức từ của vòng dây tròn (mặt phẳng xz)\n"
              f"Dòng điện {ten_chieu} chiều kim đồng hồ (nhìn từ +z)")
    plt.xlabel("x (m)")
    plt.ylabel("z (m)")
    plt.axis("equal")
    plt.savefig("duong_suc.png", dpi=150)
    plt.show()


# 4. Chương trình chính
if __name__ == "__main__":
    x, y, z = map(float, input("Nhập tọa độ điểm cần tính P(B) x y z (m), ví dụ 0.05 0 0.05: ").split())
    B = tinh_B(x, y, z)

    if np.isnan(B[0]):
        print("Điểm quá gần dây dẫn, không tính được.")
    else:
        Bx, By, Bz = B * 1e6             # đổi T sang µT
        print(f"Bx = {Bx:.4f} µT")
        print(f"By = {By:.4f} µT")
        print(f"Bz = {Bz:.4f} µT")
        print(f"|B| = {np.linalg.norm(B) * 1e6:.4f} µT")

    ve_duong_suc()
