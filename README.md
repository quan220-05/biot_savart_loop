# Từ trường dòng điện tròn bằng định luật Biot–Savart

Chương trình Python ([main.py](main.py)) chia vòng dây tròn bán kính `R` (nằm trong mặt phẳng `xy`, tâm ở gốc tọa độ) thành `N = 100` đoạn thẳng nhỏ, cộng từ trường do từng đoạn tạo ra tại điểm khảo sát `P(x, y, z)` theo định luật Biot–Savart, và vẽ đồ thị đường sức từ có mũi tên trong mặt phẳng `xz`.

$$\vec B(\vec P) \approx \frac{\mu_0 I}{4\pi}\sum_{k=1}^{N}\frac{\Delta\vec l_k \times \vec r_k}{|\vec r_k|^3},\qquad \vec r_k=\vec P-\vec M_k$$

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy chương trình

```bash
python main.py                 # nhập R, I, chiều dòng điện và điểm P từ bàn phím (Enter = mặc định)
python main.py --defaults      # dùng giá trị mặc định (R = 0.1 m, I = 1 A, P = (0.05, 0, 0.05) m)
python main.py --no-show       # chỉ lưu hình, không mở cửa sổ đồ thị
```

## Kết quả đầu ra

- In ra các thành phần $B_x, B_y, B_z$ và độ lớn $|\vec B|$ tại điểm `P` theo đơn vị `µT` (có kiểm tra vùng quá gần dây `< 0.05R`).
- Lưu đồ thị đường sức từ có mũi tên và ký hiệu chiều dòng điện ($\otimes/\odot$) tại `outputs/figures/duong_suc.png`.
