# CyberRisk_Control_Insurance

## 1. Giới thiệu dự án

Dự án xây dựng mô hình mô phỏng nhằm phân tích và so sánh các chiến lược
quản lý rủi ro an ninh mạng, tập trung vào:

-   **Control:** Đầu tư biện pháp kiểm soát để giảm tổn thất.
-   **Insurance:** Chuyển giao một phần rủi ro tài chính thông qua bảo
    hiểm mạng.
-   **Self-retention:** Doanh nghiệp tự chịu phần tổn thất không được
    bảo hiểm chi trả.

Dữ liệu sự cố được lấy từ **VERIS Community Database (VCDB)**. Dự án xây
dựng 16 phương án kết hợp các mức đầu tư kiểm soát và gói bảo hiểm để mô
phỏng, so sánh chi phí và tổn thất tài chính.

## 2. Cấu trúc thư mục

``` text
CyberRisk_Control_Insurance/
├── Control/
│   └── du_lieu_control.csv
├── Insurance/
│   └── du_lieu_bao_hiem.csv
├── KetQuaMoPhong/
│   ├── 01_bang_16_phuong_an_da_su_dung.csv
│   ├── 02_ton_that_tung_su_co.csv
│   ├── 03_tong_hop_ket_qua_monte_carlo.csv
│   └── 04_chi_tiet_10000_lan_mo_phong.csv
├── VCDB_213_dulieu/
│   └── vcdb_du_lieu_da_quy_doi_usd.csv
├── VCDB-master_goc/
│   └── Dữ liệu VCDB gốc
├── 16_kich_ban.csv
├── mo_phong_control_insurance_v2.py
└── README.md
```

## 3. Giới thiệu các thư mục và tệp

  -----------------------------------------------------------------------------------------
  Thư mục/tệp                                           Nội dung
  ----------------------------------------------------- -----------------------------------
  `Control/du_lieu_control.csv`                         Các mức đầu tư kiểm soát, chi phí
                                                        hằng năm và tỷ lệ giảm tổn thất giả
                                                        định.

  `Insurance/du_lieu_bao_hiem.csv`                      Các gói bảo hiểm, tỷ lệ bảo hiểm,
                                                        mức khấu trừ, hạn mức chi trả và tỷ
                                                        lệ phụ phí.

  `VCDB_213_dulieu/vcdb_du_lieu_da_quy_doi_usd.csv`     Dữ liệu 213 sự cố VCDB đã xử lý và
                                                        quy đổi giá trị tổn thất sang USD.

  `VCDB-master_goc/`                                    Dữ liệu VCDB gốc để tham khảo và
                                                        đối chiếu.

  `16_kich_ban.csv`                                     Danh sách 16 phương án kết hợp
                                                        Control và Insurance.

  `mo_phong_control_insurance_v2.py`                    Chương trình Python thực hiện mô
                                                        phỏng.

  `KetQuaMoPhong/01_bang_16_phuong_an_da_su_dung.csv`   Bảng phương án được sử dụng trong
                                                        mô phỏng.

  `KetQuaMoPhong/02_ton_that_tung_su_co.csv`            Kết quả tổn thất theo từng sự cố và
                                                        phương án.

  `KetQuaMoPhong/03_tong_hop_ket_qua_monte_carlo.csv`   Kết quả tổng hợp mô phỏng Monte
                                                        Carlo.

  `KetQuaMoPhong/04_chi_tiet_10000_lan_mo_phong.csv`    Dữ liệu chi tiết của 10.000 lần mô
                                                        phỏng.
  -----------------------------------------------------------------------------------------

## 4. Yêu cầu cài đặt

-   Python 3.
-   Visual Studio Code hoặc trình soạn thảo Python tương đương.
-   Các thư viện Python cơ bản cần cài: `pandas`, `numpy`, `matplotlib`.

## 5. Hướng dẫn cài đặt và chạy

### Bước 1: Tải dự án

``` bash
git clone <URL_REPOSITORY>
```

Hoặc tải mã nguồn về máy và giải nén.

### Bước 2: Mở dự án

Mở thư mục `CyberRisk_Control_Insurance` bằng Visual Studio Code.

### Bước 3: Tạo môi trường ảo (khuyến nghị)

``` bash
python -m venv .venv
```

Kích hoạt trên Windows:

``` bash
.venv\Scripts\activate
```

### Bước 4: Cài đặt thư viện

``` bash
python -m pip install pandas numpy matplotlib
```

### Bước 5: Chạy chương trình

Mở Terminal tại thư mục gốc dự án và chạy:

``` bash
python mo_phong_control_insurance_v2.py
```

Kết quả được lưu trong thư mục `KetQuaMoPhong` theo cấu hình của chương
trình.

> **Lưu ý:** Đây là hướng dẫn cài đặt cơ bản dựa trên cấu trúc thư mục.
> Nếu mã nguồn thực tế sử dụng thêm thư viện hoặc đường dẫn dữ liệu
> khác, cần bổ sung thư viện và điều chỉnh đường dẫn tương ứng.

## 6. Các nhóm phương án mô phỏng

Dự án gồm 16 phương án:

-   **Phương án cơ sở:** Không áp dụng Control và không mua Insurance.
-   **Chỉ bảo hiểm:** Không đầu tư Control, lựa chọn các gói Insurance
    khác nhau.
-   **Chỉ kiểm soát:** Đầu tư Control nhưng không mua Insurance.
-   **Kết hợp:** Áp dụng đồng thời Control và Insurance.

Các mức Control gồm không đầu tư, cơ bản, trung bình và nâng cao. Các
gói Insurance gồm không mua bảo hiểm, bao phủ một phần, bao phủ cao và
bao phủ thấp.

## 7. Kết quả mô phỏng

Thư mục `KetQuaMoPhong/` lưu kết quả theo từng sự cố, bảng tổng hợp
Monte Carlo và dữ liệu chi tiết của 10.000 lần mô phỏng. Các kết quả
được dùng để so sánh chi phí và tổn thất giữa các phương án.

## 8. Nguồn dữ liệu

-   **VERIS Community Database (VCDB):** https://github.com/vz-risk/VCDB
-   **VERIS Framework:** https://verisframework.org/

## 9. Ghi chú

-   Tỷ lệ giảm tổn thất, chi phí kiểm soát và điều khoản bảo hiểm là
    tham số đầu vào của mô hình; cần phân biệt với dữ liệu sự cố thực tế
    từ VCDB.
-   Không đổi tên hoặc di chuyển các tệp CSV đầu vào nếu chương trình
    đang tham chiếu trực tiếp đến đường dẫn hiện tại.
-   Nên giữ bản sao dữ liệu VCDB gốc để kiểm tra và đối chiếu.
