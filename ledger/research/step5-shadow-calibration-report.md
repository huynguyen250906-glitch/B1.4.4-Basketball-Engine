# Báo cáo Bước 5 — Hiệu chuẩn Xác suất Thị trường & Khung Shadow Mode (30–50 trận)

- **Trạng thái quản trị:** Champion B1.4.4 giữ nguyên đóng băng (weights_changed=false, hạng U); Challenger B1.5-dev chính thức bước vào **Shadow Mode tiến cứu** bắt đầu từ Batch B027 (hiện tại 0/30 trận).
- **Kiểm thử tự động:** 6/6 bài kiểm thử đơn vị của bộ hiệu chuẩn xác suất và cổng nâng cấp 5 điều kiện đều đạt.

## 1. Tham số độ lệch chuẩn sai số hiệu chuẩn (Sigma)

- **Luồng chính NBA (từ RMSE ngoài mẫu 194 trận Walk-Forward B1.5-dev):** FT Tổng điểm 17,18 · FT Cách biệt 14,48 · HT Tổng điểm 10,94 · HT Cách biệt 10,97.
- **Luồng quốc tế CBA · KBL · NBL (mốc khởi đầu, sẽ hiệu chuẩn lại sau 30 trận Shadow):** FT Tổng điểm 15,50 · FT Cách biệt 13,50 · HT Tổng điểm 9,80 · HT Cách biệt 9,50.
- **Cổng lọc giá trị kỳ vọng (EV Gate):** Chỉ xét kèo khi xác suất thắng hiệu chuẩn đạt từ 53,5% trở lên, EV ròng đạt từ +2,0% trở lên (tính theo tỷ lệ ăn thực tế) và đồng thời vượt qua toàn bộ hàng rào Bước 3 (trần kèo dưới sâu, cổng chấn thương, HT thực tế).

## 2. Kiểm toán hiệu chuẩn lịch sử trên chuỗi B022–B024 (69 thị trường đã chấm)

| Nhóm kèo (B022–B024) | Số kèo | W–L (Tỷ lệ) | PnL (1u) | Xác suất dự báo TB | Brier Score | Log Loss | Sai số hiệu chuẩn (ECE) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Toàn bộ thị trường (B1.4.4 thô)** | 69 | 28W–41L (40,6%) | −14,43u | 52,8% | 0,2491 | 0,6909 | 0,1367 (quá tự tin) |
| **Qua cổng EV (từ +2,0% và p ≥ 53,5%)** | 16 | 8W–8L (50,0%) | −0,41u | 61,4% | 0,2471 | 0,6850 | 0,1787 |

## 3. Cổng 5 điều kiện bắt buộc để nâng cấp B1.5-dev thay Champion B1.4.4

1. **Cỡ mẫu tiến cứu:** Tối thiểu 30 trận mới (mục tiêu 50 trận) trên tối thiểu 10 ngày thi đấu độc lập, 100% sạch kiểm duyệt Bước 2.
2. **Độ chính xác điểm:** B1.5-dev có MAE thấp hơn B1.4.4 trên cùng tập tiến cứu với xác suất Bootstrap tốt hơn từ 80% trở lên.
3. **Hiệu chuẩn xác suất:** Brier Score của B1.5-dev nhỏ hơn hoặc bằng B1.4.4 và sai số hiệu chuẩn ECE không vượt quá 0,050 (5%).
4. **Giá trị thị trường:** CLV trung bình không âm (≥ 0,0 điểm) và PnL kèo tiêu biểu của Challenger bằng hoặc cao hơn Champion.
5. **An toàn & Phê duyệt thủ công:** 0 kèo lọt HT ước lượng, 0 bẫy kèo dưới sâu không gắn cờ, và chỉ mở khóa đổi Champion khi có xác nhận trực tiếp của chủ dự án.
