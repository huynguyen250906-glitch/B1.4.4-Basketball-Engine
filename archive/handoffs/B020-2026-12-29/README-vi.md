# B1.4.4 — Bàn giao đầy đủ B020/P19 — 29/12/2026

## Tiếp tục ở cuộc trò chuyện mới
Kho riêng tư: https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine
Nguồn dữ liệu bất biến theo commit Git: `4ac7dfcd31b55d36cb1102ce161399e98e272017`.
Bản xuất kiểm kê 327 tệp, 11282327 byte dữ liệu theo metadata Git tree. Bản ZIP toàn bộ nguồn (cần đăng nhập được cấp quyền): https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/archive/4ac7dfcd31b55d36cb1102ce161399e98e272017.zip

Đọc checkpoint.json, STATE.json mới nhất, B020-detail.json và manifest.json. Bản ZIP ở trên chứa nguồn gốc trước khi thêm bốn tệp bàn giao; thư mục này được lưu trong commit bàn giao mới. Không cần tải lại toàn bộ file ở mỗi lượt; đọc đúng hồ sơ cần dùng.

> Tiếp tục B1.4.4 từ archive/handoffs/B020-2026-12-29/checkpoint.json và README-vi.md. Mở STATE.json mới nhất, xác minh blob/hash và đọc B020-detail.json. P19 đã chấm nghiên cứu, P20 còn chờ, P13 còn audit nghiêm ngặt. Không tạo lại B020 hay đếm trùng revision. Khi update, hậu kiểm dự báo đã khóa, không lấy tỷ số sau trận để sửa dự báo. Dùng Champion đã nghiệm thu mới nhất, theo dõi lỗi dài hạn và tiến độ giảm sai số. Không tự nâng phiên bản hoặc trộn F1.5.

## Trạng thái
- Champion B1.4.4, Challenger B1.4.4-C1, hạng U. Không fitted/calibrated/validated, không đổi trọng số.
- B020 khóa 02:49:20 VN 29/12, P20 đang mở trong ledger. Trạng thái này không phải kết luận các trận chưa bắt đầu. Lượt xuất không kiểm tra điểm live.
- P19 đã chốt paper 11W–17L; chắt lọc 4W–3L. P13 còn thiếu xác minh nghiêm ngặt. P19 đối chiếu provider mới chưa thực hiện.
- C20 có mã replay, collector, kho dữ liệu và nghiên cứu hồi cứu; chưa tích hợp toàn bộ pipeline chạy thực tế. Giữ nguyên source và các hạn chế.
- Phạm vi NBA/CBA/KBL/NBL; không sửa F1.5.

## B020 — hồ sơ đã khóa
| Mã / fixture ID | Trận | HT H–A | FT H–A |
|---|---|---:|---:|
| B020-G01 / 401910207 | TOR–NOP | 54,22–53,88 | 108,54–108,90 |
| B020-G02 / 401910208 | BOS–CLE | 57,73–55,10 | 116,54–111,18 |
| B020-G03 / 401910209 | PHX–GSW | 57,03–52,92 | 113,29–110,25 |
| B020-G04 / 401910210 | DEN–MIN | 57,32–55,05 | 115,36–111,71 |

B020-detail.json chứa nguyên vẹn snapshot 32 giá gốc, 16 thị trường, tất cả cửa sổ 7/20/5/sân, 160 quan sát đội FT và 160 HT, 4 marker nghiên cứu, không có group, phản chứng nhân sự, nguồn và 6 sự kiện lỗi trước trận. Không có kết quả P20 mới.

## Sổ hậu kiểm gần nhất
| Batch | Phạm vi | W–L–P toàn bộ | Chắt lọc W–L–P | Ghi chú |
|---|---|---|---|---|
| P13 | CBA | 12–8–0 | 5–0–0 | 7 CBA scores reconciled but only 5 frozen analysed fixtures; separate NBL late-freeze quarantine excluded. |
| P14-R1/R2 | NBA | 9–11–0 | 2–3–0 | Paired with R3, not additional fixtures. |
| P14-R3 | NBA | 10–10–0 | 2–3–0 | Use one revision in cumulative cohort. |
| P15 | CBA timing exception | 3–9–0 | 0–3–0 | 2 original highlighted, 1 later marker. Exclude strict validation and normal CBA cohort. |
| P16 | NBA | 16–11–1 | 4–3–0 | Paper complete; provenance unresolved. |
| P17 | CBA | 10–5–1 | 2–2–0 | FT provider confirmation 4/4, HT secondary. |
| P18 | NBA | 22–26–0 | 4–8–0 | 12/12 provider period reconciliation. |
| P19 | CBA 6 + KBL 1 | 11–17–0 | 4–3–0 | Paper complete; P19 collector later archived provider evidence not reconciled in this export. |

P14 có hai revision cùng fixture, P15 là ngoại lệ thời điểm; không cộng như mẫu độc lập. Thống kê mô phỏng, không phải lợi nhuận thực tế.

## Sai số nền (MAE, điểm)
| Chỉ tiêu | NBA 24 trận | CBA 15 trận |
|---|---:|---:|
| HT mỗi đội | 5,69 | 6,60 |
| HT tổng điểm | 8,70 | 10,01 |
| HT cách biệt | 8,74 | 8,66 |
| FT mỗi đội | 8,85 | 9,58 |
| FT tổng điểm | 11,25 | 14,89 |
| FT cách biệt | 11,32 | 11,32 |

Lộ trình G0–G4, mục tiêu nghiên cứu, MAE/RMSE, bias và quantile sai số chi tiết trong checkpoint. G0: NBA 24/50, CBA 15/50; KBL P19 có 1 trận, không đủ xác lập nền. Mục tiêu chưa là điều kiện nghiệm thu. Theo dõi riêng từng giải/kỳ, giảm lỗi cực lớn trước.

## Quy tắc và việc cần làm
- Nạp STATE mới nhất và kho lỗi trước phân tích. Gửi kèo trực tiếp phân tích tất cả trận chưa bắt đầu; lệnh độc lập +180 phút, gia hạn tối đa +30 phút theo STATE; protocol cũ +120 phút là lịch sử.
- B02–B03: mô hình nhân sự chưa định lượng; B01–B04: cách biệt còn yếu; B08: chắt lọc chưa chứng minh hiệu quả; B00: CBA period adapter thất bại, phân biệt thiếu lịch với lỗi dữ liệu.
- Hậu kiểm P1–P9, giữ nguyên R1, revision tách biệt, không đếm trùng và không gán nhân quả theo W/L. Kỹ thuật kiểm thử được sửa; mô hình thử ngoài mẫu trước thay đổi Champion.
- Lần tiếp theo hậu kiểm P20 theo actual HT/FT đã xác minh, kiểm tra P19 provider mới nếu thích hợp. Batch mới B021.
- Chưa hoàn tất chứng nhận pipeline, nguồn, timestamp, lịch, roster, calibration hay làm mới warehouse. Không hứa chạy nền.

## Kiểm kê
57 tham chiếu STATE, 57 khớp blob trong source tree. 0 không khớp, xem manifest nếu có. Đây là kiểm kê Git metadata chứ không phải kiểm định lại chất lượng mọi tệp. Không lưu mật khẩu/token, không công khai repo.
