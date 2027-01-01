# Batch B026 — CBA Regular Season Round 21 (2027-01-01)

- **Pipeline**: intl_regional (CBA)
- **Champion Engine**: B1.4.4 (frozen, weights_changed=false, grade=U)
- **Shadow Filter**: marker-selection-v2 (Step 3 Shadow Mode)
- **Snapshot Time**: 2027-01-01T18:21:29+07:00 (13,5 phút trước giờ giao bóng 18:35+07:00; ghi nhận cờ LATE_PREMATCH_BEFORE_TIPOFF do nằm trong khung cutoff 20 phút của pipeline intl_regional nhưng vẫn trước giờ thi đấu)
- **Dữ liệu đầu vào**: 20 trận gần nhất cho cả 12 đội, 100% điểm HT thực tế (16–20 trận HT thực tế/đội, 0 trận ước lượng)
- **Trạng thái hậu kiểm**: Chờ hậu kiểm (P26)

## Bảng Kèo Tiêu Biểu (Champion B1.4.4 vs Shadow v2)

| Trận | Champion B1.4.4 | DI | Odds | Shadow v2 | Ghi chú Shadow v2 |
| --- | --- | ---: | ---: | --- | --- |
| B026-G01 Guangzhou – Jiangsu | HT HDC Jiangsu +2,5 | 0,477 | 0,92 | **CHỌN HT HDC Jiangsu +2,5** | Đạt ngưỡng DI và trần kèo dưới (FT HDC +4,5 cũng đạt DI 0,394) |
| B026-G02 Ningbo – Xinjiang | HT TX Tài 87,5 | 0,284 | 0,95 | **BỎ QUA (PASS)** | Dưới ngưỡng DI tối thiểu 0,30 |
| B026-G03 Qingdao – Shanxi | FT HDC Shanxi +2 | 0,252 | 0,94 | **BỎ QUA (PASS)** | Dưới ngưỡng DI tối thiểu 0,30 |
| B026-G04 Shandong – Zhejiang Lions | FT HDC Zhejiang Lions +4,5 | 0,328 | 0,93 | **CHỌN FT HDC Zhejiang Lions +4,5** | Đạt ngưỡng DI và trần kèo dưới |
| B026-G05 Shanghai – Beijing | HT HDC Beijing −1,5 | 0,206 | 0,94 | **BỎ QUA (PASS)** | Dưới ngưỡng DI tối thiểu 0,30 |
| B026-G06 Tianjin – Sichuan | FT HDC Sichuan +15 | 0,637 | 0,95 | **BỎ QUA (PASS)** | Vượt trần kèo dưới sâu (+15 > +11,5 FT; +8 > +6,5 HT) |

## Xiên 3 Nghiên Cứu

- **Champion B1.4.4 (B026-D1)**: Sichuan +15 (FT, 0,95) × Jiangsu +2,5 (HT, 0,92) × Zhejiang Lions +4,5 (FT, 0,93) — Tích thập phân 7,2259 (+6,23u cho 1u)
- **Shadow v2**: Không lập xiên (chỉ có 2 kèo đạt chuẩn, dưới mức tối thiểu 3 chân)

## Danh Sách Tệp

- `user-snapshot.json`: Bảng kèo gốc người dùng cung cấp
- `R1-history.json`: Lịch sử 20 trận FT và HT thực tế của 12 đội CBA
- `R1-paper-engine-analysis.json`: Kết quả tính toán đầy đủ 24 thị trường (Champion B1.4.4 + Step 2 Validator + Step 3 Shadow v2)
