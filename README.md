# Từ trường dòng điện tròn bằng định luật Biot–Savart

Chương trình Python chia vòng dây tròn bán kính `R` thành `N` đoạn thẳng nhỏ, cộng từ trường
do từng đoạn tạo ra (định luật Biot–Savart rời rạc), rồi vẽ đường sức từ có mũi tên.

$$\vec B(\vec P) \approx \frac{\mu_0 I}{4\pi}\sum_{k=1}^{N}\frac{\Delta\vec l_k \times \vec r_k}{|\vec r_k|^3},\qquad \vec r_k=\vec P-\vec M_k$$

Vòng dây nằm trong mặt phẳng xy, tâm ở gốc tọa độ, trục đối xứng là z;
dòng điện chạy ngược chiều kim đồng hồ (nhìn từ +z) khi `I > 0`.

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy

```bash
python main.py                 # nhập R, I, N và điểm P từ bàn phím (Enter = mặc định)
python main.py --defaults      # dùng giá trị mặc định, không hỏi
python main.py --no-show       # chỉ lưu hình, không mở cửa sổ đồ thị
```

Kết quả: in B tại tâm (số và giải tích), B tại điểm P, công thức trên trục (sympy),
và lưu 4 hình vào `outputs/figures/`:

| File | Nội dung |
|---|---|
| `loop_3d.png` | Vòng dây 3D chia N đoạn, mũi tên Δl |
| `field_lines.png` | Đường sức từ (streamplot có mũi tên) trong mặt phẳng xz |
| `axis_comparison.png` | B_z trên trục: số vs giải tích |
| `convergence.png` | Sai số tương đối tại tâm theo N (log–log) |

## Kiểm thử

```bash
pytest
```

## Muốn sửa gì thì mở file nào

| Muốn thay đổi | Sửa file |
|---|---|
| Hình dạng dây (vuông, solenoid, Helmholtz…) | `physics/geometry.py` |
| Cách tính (vd. công thức đoạn thẳng hữu hạn) | `physics/biot_savart.py` |
| Màu sắc, mật độ đường sức, kích thước hình | `visualization/field_lines.py` |
| Giá trị mặc định R, I, N, kích thước lưới | `config.py` |
| Cách nhập dữ liệu | `utils/input_handler.py` |
