# Báo cáo Kiểm thử Cuốn chiếu Challenger B1.5-dev vs Champion B1.4.4 (Bước 4)

- **Mô hình thử nghiệm:** B1.5-dev (nhánh nghiên cứu độc lập, chưa thay thế Champion)
- **Champion đang đóng băng:** B1.4.4 (weights_changed=false, hạng U)
- **Tập dữ liệu kiểm thử:** 319 trận NBA thực tế (30 đội, 315 trận có HT thực tế, từ 06/11/2026 đến 27/12/2026); kiểm thử cuốn chiếu ngoài mẫu (walk-forward out-of-sample) trên **194 trận** (29 ngày thi đấu, từ 24/11/2026 đến 27/12/2026)
- **Cam kết chống rò rỉ dữ liệu:** 100% dự báo ngày D chỉ khớp tham số trên các trận có ngày nhỏ hơn D (5/5 kiểm thử tự động đạt)

## 1. Bảng so sánh hiệu năng ngoài mẫu (194 trận NBA · FT và HT)

| Chỉ số (194 trận ngoài mẫu) | Trung bình giải | Champion B1.4.4 | B1.5 Ridge đối thủ | Challenger B1.5-dev | Chênh lệch (B1.5-dev − B1.4.4) | Xác suất tốt hơn (Bootstrap) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **FT Tổng điểm — MAE** | 13,515 | 13,747 | 13,524 | **13,519** | **−0,228** | **96,3%** (CI: −0,519 đến +0,027) |
| **FT Tổng điểm — RMSE** | 17,239 | 17,323 | 17,131 | **17,185** | **−0,138** | — |
| **HT Tổng điểm — MAE** | 8,663 | 8,964 | 8,718 | **8,705** | **−0,259** | **99,5%** (CI: −0,458 đến −0,063) |
| **HT Tổng điểm — RMSE** | 10,895 | 11,061 | 10,926 | **10,941** | **−0,120** | — |
| **HT Cách biệt — MAE** | 8,874 | 8,766 | 8,729 | **8,711** | **−0,055** | **74,3%** (CI: −0,234 đến +0,121) |
| **FT Cách biệt — MAE** | 11,829 | **11,092** | 11,253 | 11,191 | +0,098 | 19,9% (CI: −0,128 đến +0,313) |
| **FT Đoán đúng đội thắng** | 46,9% | 60,8% | 57,7% | 60,3% | −0,5% | — |

## 2. Độ ổn định theo giai đoạn (Nửa đầu vs Nửa sau)

| Giai đoạn | Số trận | FT Tổng MAE (B1.4.4 → B1.5-dev) | FT Cách biệt MAE (B1.4.4 → B1.5-dev) |
| :--- | :---: | :---: | :---: |
| Nửa đầu (24/11 – 14/12) | 97 | 14,066 → **13,807** (−0,259) | 11,195 → 11,386 (+0,190) |
| Nửa sau (14/12 – 27/12) | 97 | 13,428 → **13,231** (−0,197) | 10,989 → 10,996 (+0,006) |

## 3. Nhận xét & Điều kiện sang Bước 5

- **Điểm cải thiện rõ rệt:** B1.5-dev giảm sai số Tổng điểm ở cả FT (−0,228 điểm, nhất quán cả hai nửa giai đoạn và khớp với mốc −0,223 điểm trên tập 765 trận lịch sử C20) lẫn HT (−0,259 điểm, đạt ý nghĩa thống kê 95% với xác suất tốt hơn 99,5%).
- **Điểm cần theo dõi tiếp ở Bước 5:** Cách biệt FT ở nửa đầu mùa (mẫu mỗi đội còn mỏng) bị phạt Ridge co cụm hơi mạnh (+0,190), nhưng sang nửa sau khi dữ liệu dày hơn đã thu hẹp về hòa (+0,006).
- **Quyết định quản trị:** Giữ nguyên Champion B1.4.4 đóng băng; chuyển B1.5-dev sang **Bước 5 (Shadow Mode tiến cứu 30–50 trận + hiệu chuẩn xác suất thị trường)** trước khi xét nâng cấp.
