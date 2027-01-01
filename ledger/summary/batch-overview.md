# Tổng hợp thống kê hậu kiểm B1.4.4 (Từ B022 trở đi)

Tệp này được tạo tự động bởi engine/build-summary.py từ các hồ sơ hậu kiểm trong archive/research/. Chi tiết từng kèo nằm trong ledger/summary/postmortem-ledger.csv.

| Batch | Ngày | Giải | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng | Xiên 3 | FT Tổng MAE | FT Cách biệt MAE | Trạng thái |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| B022 | 30/12/2026 | CBA · KBL · NBL | 8 | 5W–3L (62,5%) | +1,71u | 15W–16L–1P (48,4%) | −1,81u | 1/2 | 15,43 | 6,14 | Đã hậu kiểm (P22-final) |
| B023 | 31/12/2026 | NBA | 6 | 2W–4L (33,3%) | −2,07u | 9W–15L (37,5%) | −6,33u | 0/2 (D1 0/3 · D2 2/3) | 10,18 | 8,46 | Đã hậu kiểm (P23) |
| B024 | 31/12/2026 | CBA · KBL · NBL | 5 | 3W–2L (60,0%) | +0,77u | 4W–10L (28,6%) | −6,29u | 0/1 (D1 2/3) | 9,98 | 19,16 | Đã hậu kiểm (P24) |
| B025 | 01/01/2027 | NBA | 9 | 4W–5L (44,4%) | −1,07u | 14W–20L–2P (41,2%) | −6,42u | 0/1 (D1 2/3) | 12,65 | 12,41 | Đã hậu kiểm (P25) |
| B026 | 01/01/2027 | CBA | 6 | 3W–3L (50,0%) | −0,19u | 13W–11L (54,2%) | +1,38u | 0/1 (D1 2/3) | 10,28 | 8,52 | Đã hậu kiểm (P26) |

**Tích lũy B022–B026 (34 trận · 130 thị trường đã chấm):**
- **Marker chắt lọc:** 17W – 17L (50,0% · PnL −0,85u)
- **Toàn bộ thị trường:** 55W – 72L – 3P (43,3% · PnL −19,47u)
- **Xiên 3:** 1W – 6L (PnL +0,34u)

## Phân tách hiệu suất theo luồng giải đấu

| Luồng giải đấu | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng |
| :--- | :---: | :---: | :---: | :---: | :---: |
| NBA (luồng chính) | 15 | 6W–9L (40,0%) | −3,14u | 23W–35L–2P (39,7%) | −12,75u |
| Quốc tế (CBA · KBL · NBL) | 19 | 11W–8L (57,9%) | +2,29u | 32W–37L–1P (46,4%) | −6,72u |
