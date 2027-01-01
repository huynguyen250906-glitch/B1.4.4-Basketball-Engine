# Tổng hợp thống kê hậu kiểm B1.4.4 (Từ B022 trở đi)

Tệp này được tạo tự động bởi engine/build-summary.py từ các hồ sơ hậu kiểm trong archive/research/. Chi tiết từng kèo nằm trong ledger/summary/postmortem-ledger.csv.

| Batch | Ngày | Giải | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng | Xiên 3 | FT Tổng MAE | FT Cách biệt MAE | Trạng thái |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| B022 | 30/12/2026 | CBA · KBL · NBL | 8 | 5W–3L (62,5%) | +1,71u | 15W–16L–1P (48,4%) | −1,81u | 1/2 | 15,43 | 6,14 | Đã hậu kiểm (P22-final) |
| B023 | 31/12/2026 | NBA | 6 | 2W–4L (33,3%) | −2,07u | 9W–15L (37,5%) | −6,33u | 0/2 (D1 0/3 · D2 2/3) | 10,18 | 8,46 | Đã hậu kiểm (P23) |
| B024 | 31/12/2026 | CBA · KBL · NBL | 5 | 3W–2L (60,0%) | +0,77u | 4W–10L (28,6%) | −6,29u | 0/1 (D1 2/3) | 9,98 | 19,16 | Đã hậu kiểm (P24) |
| B025 | 01/01/2027 | NBA | 9 | Chờ | — | Chờ (36 kèo) | — | Chờ kết quả | — | — | Đã khóa R1 (chờ P25) |
| B026 | 01/01/2027 | CBA | 6 | Chờ | — | Chờ (24 kèo) | — | Chờ kết quả | — | — | Đã khóa R1 (chờ P26) |

**Tích lũy B022–B024 (19 trận · 70 thị trường đã chấm):**
- **Marker chắt lọc:** 10W – 9L (52,6% · PnL +0,41u)
- **Toàn bộ thị trường:** 28W – 41L – 1P (40,6% · PnL −14,43u)
- **Xiên 3:** 1W – 4L (PnL +2,34u)

## Phân tách hiệu suất theo luồng giải đấu

| Luồng giải đấu | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng |
| :--- | :---: | :---: | :---: | :---: | :---: |
| NBA (luồng chính) | 6 | 2W–4L (33,3%) | −2,07u | 9W–15L (37,5%) | −6,33u |
| Quốc tế (CBA · KBL · NBL) | 13 | 8W–5L (61,5%) | +2,48u | 19W–26L–1P (42,2%) | −8,10u |
