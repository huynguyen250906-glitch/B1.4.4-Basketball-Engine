# B1.4.4 — Bàn giao toàn bộ dữ liệu sau P12 (25/12/2026)

## 0. Cách tiếp tục ở cuộc trò chuyện mới

Kho riêng tư: https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine
Bản dữ liệu gốc bất biến theo commit: `a8ecc36ebe942008d37b82b146d779921f7c19f3`.
Đọc **checkpoint.json** cùng thư mục này trước, rồi đọc các tài liệu gốc theo đường dẫn/hash trong checkpoint. **manifest.json** kiểm kê đủ 100 blob đã được giữ tại commit gốc, 3.967.407 byte. Không cần đọc toàn bộ JSON gần 1 MB vào mỗi lượt; lấy đúng phần cần dùng. Không cần cài Python trên máy của người dùng, không yêu cầu mua API, không phụ thuộc ZIP cũ.

Lệnh bàn giao có thể dán vào chat mới:

> Tiếp tục nghiên cứu B1.4.4 Basketball Engine từ checkpoint P12-2026-12-25 trong repository riêng tư titnguyendinh3105-pixel/B1.4.4-Basketball-Engine. Hãy mở archive/handoffs/P12-2026-12-25/checkpoint.json, README-vi.md và manifest.json, xác minh các đường dẫn và đọc hồ sơ gốc cần thiết. P12 đã chấm xong; đợt mới B013/P13. MASTER P9 và protocol cũ có con trỏ trạng thái lịch sử, không dùng chúng để quay ngược về B010/B011. Giữ nguyên dự báo đã khóa, sổ lịch sử, phân hạng U và trạng thái chưa kiểm định. Không giả định C1 đã chạy hoàn chỉnh, không tự thay trọng số, không dùng dữ liệu hậu trận làm đầu vào trước trận. Khi update chỉ chấm dữ liệu mới đã xác minh, kiểm tra tránh trùng. Nếu không truy cập được GitHub, báo rõ và dùng bản ZIP snapshot được cung cấp.

## 1. Trạng thái chính thức

- Champion: B1.4.4. Challenger: B1.4.4-C1, C01–C14 được duyệt nghiên cứu; chưa thành phần mềm thực thi đầy đủ, không fitted/calibrated/OOS-validated.
- A1 là comparator được đề xuất; nguyên bản baseline_a1(1).py không còn truy xuất nội dung. Các phép tính R2/B011 là phục dựng công thức theo dữ liệu ngày, không phải chạy lại mã gốc A1.
- Cuối kỳ B012/P12. Tiếp theo B013/P13. P10, P11, P12 đã đủ điểm để chấm, còn audit nguồn. Không có mã chính thức đang chờ chấm của ba đợt này.
- Số mẫu proxy C1 P9: 10, mốc xem xét đầu 30; không tính P10–P12 là C1 hoàn chỉnh. Không tăng mẫu C1 hợp lệ, không tự thăng Champion.
- Hạng S (>80% là mục tiêu nghiên cứu), A+/A/A-, B+/B/B-, C+/C/C-, D+/D/D-, U chưa đủ căn cứ. Hiện U; C19 chưa duyệt, không có ngưỡng xác suất đã hiệu chuẩn.
- Phạm vi NBA, CBA, KBL, NBL. F1.5 là dự án bóng đá riêng; chỉ chia sẻ thư viện chung, không chia sẻ trọng số và thống kê.
- Sổ lịch sử đến P8: 12W20L, 32 chân, 0/10 xiên; paper profit -10 units, ROI -100% theo sổ gốc, tiền thật không rõ. Không gộp P9–P12 vào sổ này. B007/B008 và các lần sửa có đối chứng riêng.
- MASTER gốc không bị sửa. C1 spec gốc cũng không bị sửa. Handoff này bổ sung con trỏ trạng thái và bằng chứng.

## 2. Quy tắc, phạm vi và thứ tự ưu tiên

Dữ liệu đầu vào phải có ID giải/trận/đội, lịch theo timezone, thời điểm quan sát và thu thập, status pre/live/final, kỳ HT/FT/OT, nguồn, độ đầy đủ, mã phiên bản. Không coi dữ liệu live là final. Không giả mạo đội hình chính thức, không suy từ danh sách sau trận thành thông tin trước trận. C01 thay hard-gate cũ bằng kiểm soát theo thành phần: phần thiếu không làm mất giá trị phần hợp lệ; phần sai phải cách ly.

Lệnh [phân tích] là yêu cầu theo lượt, không chạy nền; khoảng thời gian 2 giờ tới theo giờ Việt Nam được ghi ở protocol lịch sử. Kiểm tra giờ thực và trận bắt đầu; ghi rõ phạm vi dữ liệu truy xuất được, không mạo nhận đã vận hành đầy đủ. Không dùng API trả phí, không dùng The Odds API; danh mục cũ có entry đó chỉ là lịch sử. HAR/PLAY chưa xác minh end-to-end, không mạo nhận KU. Tỷ trọng 50/25/25 là quy tắc so sánh nguồn thị trường trong thiết kế, không phải trọng số dự báo, không dùng khi thiếu nguồn độc lập cùng line/kỳ/thời điểm. Quy tắc xiên lịch sử, giới hạn số nhóm, và lựa chọn mô phỏng đã khóa giữ nguyên theo spec/protocol/checkpoint. Không thực hiện giao dịch hoặc khuyến nghị tiền thật từ mô hình chưa kiểm định.

Lệnh update: mở đúng snapshot đã khóa; đối chiếu actual HT/FT, line và odds ban đầu, W/L/PUSH hoặc PENDING, signed margin, mỗi chân nhóm, mọi hướng không được chọn, các sai số home/away/total/margin. Mọi thay đổi nguồn là revision mới, không sửa snapshot trước trận; kiểm tra trùng fixture/revision. Tách nghiên cứu và sổ lịch sử. Không diễn giải tỷ lệ đúng quan sát là xác suất thắng tương lai.

Lệnh [xuất dữ liệu]: checkpoint, manifest, nguồn và hash, pending, quy tắc, lịch sử. Người dùng muốn cảnh báo khoảng 90% ngữ cảnh; không có thước đo chính xác, chủ động cảnh báo khi có nguy cơ mất mạch, nhất là cuối batch.

## 3. Module và thực trạng

| Module | Trạng thái thực tế |
|---|---|
| B00 | Schedule and FT collection works; source freshness, full roster and official HT audits incomplete |
| B01 | NBA date-level 7/20 arithmetic; CBA/KBL alternate windows only; adjusted offense/defense not executed |
| B02 | Availability and postgame observations only; no quantified replacement model |
| B03 | Qualitative context only; no quantified coaching/rotation model |
| B04 | Actual HT for B012, NBA HT incomplete in B011; no full state/possession model |
| B05 | Partial H2H context, no quantified matchup |
| B06 | Calendar rest, no verified fatigue/travel adjustment |
| B07 | Original user quotes retained; bookmaker/time/settlement often unconfirmed; HAR/PLAY not verified |
| B08 | Exploratory variants and diagnostics, not calibrated probabilities |
| B09 | P9–P12 retrospective grading; no complete timestamp-safe walk-forward training |
| B10 | No learned updates |
| B11 | Proxy comparisons only; full paired A/B/C unavailable |
| B12 | Versioned repo, frozen records, arithmetic checks, no immutable WORM guarantee |

C01–C14 đã duyệt nghiên cứu; đầy đủ nội dung và tiêu chí nghiệm thu trong C1_SPEC. C15 kiểm tra compliance; C16 chuẩn hóa sai số; C17 ablation; C18 chuẩn hóa dữ liệu; C19 phân hạng/xác suất: **đề xuất chưa duyệt**, không tự triển khai thành thay đổi chính thức. Giữ nguyên dữ liệu đề xuất P9, P10–P12. Không suy quan hệ nhân quả từ vài trận. Thống kê theo giải, kỳ và target, không trộn mẫu có kỳ/giải khác nhau để hiệu chuẩn.

## 4. P9 và lịch sử trước P10

P9: 10 fixture, 40 hướng, 23W16L1P. Mã chắt lọc 6W3L1P (66,67% decisive), không được chọn 17W13L. Tỷ lệ 66,67% không phải xác suất đã kiểm định. T01 thua, T02 reduced do push, T03 vi phạm giới hạn đã ghi riêng; không có full-three thắng. So sánh A/B/C chỉ proxy: MAE tổng FT khoảng 14,995/14,43/14,332; không phải C1 chạy đầy đủ. Khoảng stress HT ±3 chỉ phủ 1/10, FT ±5 chỉ 2/10. Audit primary còn thiếu. Đọc nguyên `B1.4.4_B009_P9.json` và `B1.4.4_B009_R1_snapshot.json` khi cần từng trận. P1–P8 giữ trong hai MASTER, các extension B008/P8 và B009/P9; file gốc B001 có phần trích xuất nhưng không đầy đủ.

## 5. P10 — NBA (10 trận)

Đủ HT/FT để chấm. 5 FT primary, 4 secondary, 1 do người dùng cung cấp (LAC–DEN); không tuyên bố đủ kiểm toán độc lập. R1 và R2 khác kỳ một số trận; không coi hai revision là độc lập. R2 FT là phục dựng 7/20 trên 336 bản ghi lịch sử chép theo ngày; 10 test tổng hợp cũ và kiểm tra số học không phải kiểm định dự báo. Không có HT 7/20 R2.

| ID | H–A | HT | FT | Mã chắt lọc R1 | Mã chắt lọc R2 |
|---|---|---|---|---|---|
| 401910161 | ORL–SAC | 70–49 | 136–103 | SAC +7 HT @0.92: L (-14.00) | SAC +11.5 FT @0.99: L (-21.50) |
| 401910160 | CLE–NYK | 53–47 | 107–100 | Over 219 FT @0.99: L (-12.00) | Over 219 FT @0.99: L (-12.00) |
| 401910159 | CHA–PHI | 61–55 | 107–96 | Over 109 HT @0.94: W (+7.00) | CHA +2 FT @1.01: W (+13.00) |
| 401910162 | BKN–POR | 63–49 | 112–95 | BKN +4.5 HT @0.99: W (+18.50) | BKN +9.5 FT @0.97: W (+26.50) |
| 401910163 | MIA–CHI | 65–53 | 128–122 | CHI +7.5 FT @1.00: W (+1.50) | CHI +7.5 FT @1.00: W (+1.50) |
| 401910164 | MIN–PHX | 58–65 | 113–119 | PHX +5.5 HT @0.93: W (+12.50) | PHX +9 FT @0.93: W (+15.00) |
| 401910166 | SAS–MIL | 50–47 | 118–103 | Over 224.5 FT @0.96: L (-3.50) | Over 224.5 FT @0.96: L (-3.50) |
| 401910165 | NOP–MEM | 43–52 | 90–102 | Under 117 HT @0.96: W (+22.00) | Under 228 FT @0.97: W (+36.00) |
| 401910167 | LAL–IND | 55–55 | 109–108 | Over 111.5 HT @0.91: L (-1.50) | IND +10 FT @0.97: W (+9.00) |
| 401910168 | LAC–DEN | 46–61 | 88–126 | LAC +11 FT @1.01: L (-27.00) | LAC +11 FT @1.01: L (-27.00) |

Mọi hướng, line, odds, biến thể và residual nằm trong P10 JSON. Hai nhóm R1 đã khóa:
- D1: L; Over 111.5 HT @0.91: L (-1.50); LAC +11 FT @1.01: L (-27.00); Under 117 HT @0.96: W (+22.00).
- D2: L; PHX +5.5 HT @0.93: W (+12.50); BKN +4.5 HT @0.99: W (+18.50); SAC +7 HT @0.92: L (-14.00).

| Thống kê | W | L | Push | Chờ | Tỷ lệ decisive |
|---|---:|---:|---:|---:|---:|
| R1_FT | 10 | 10 | 0 | 0 | 50.00% |
| R1_HT | 12 | 8 | 0 | 0 | 60.00% |
| R1_all | 22 | 18 | 0 | 0 | 55.00% |
| R2_FT | 10 | 10 | 0 | 0 | 50.00% |
R1 selected 5W5L; R2 selected 6W4L. Cả hai nhóm R1 thua; R2 không có nhóm mới.

| Phương pháp | n | MAE tổng | MAE cách biệt | RMSE tổng | RMSE cách biệt | MAE mỗi đội |
|---|---:|---:|---:|---:|---:|---:|
| R1_FT | 10 | 15.33 | 12.56 | 17.11 | 16.37 | 9.48 |
| R2_FT | 10 | 15.89 | 12.02 | 17.73 | 15.89 | 9.47 |
| R1_HT | 10 | 7.89 | 8.65 | 8.99 | 10.07 | 5.88 |
| FT_7 | 10 | 15.51 | 11.52 | 17.78 | 15.55 | 9.31 |
| FT_20 | 10 | 16.27 | 12.66 | 17.99 | 16.42 | 9.67 |
| KU_FT | 10 | 15.60 | 13.05 | 17.64 | 15.73 | 9.13 |
| KU_HT | 10 | 8.35 | 9.10 | 10.21 | 10.06 | 6.13 |

## 6. P11 — NBA (15 trận)

B011 snapshot khóa 01:05:49 VN 24/12, bổ sung nhóm nghiên cứu khoảng 01:15 trước trận. 349 bản ghi quan sát FT (336 cũ + 13 từ kho), tất cả 30 đội có ít nhất 20 dòng trong 60 ngày; không chứng minh đủ lịch hoặc thời điểm available_at. Kiểm tra 120 phép tính 10 fixture cũ, max abs residual 4,29e-9. Không có mã HT: 30 thị trường HT NOT_READY; có lưu HT thực tế. Không định lượng nhân sự/pace/venue/travel. Dữ liệu user quote không xác minh bookmaker, timestamp, OT; không đồng nhất với KU. B04 và B02 chưa hoàn thiện.
Phương pháp B011: H_n=(H_PF_n+A_PA_n)/2; A_n=(A_PF_n+H_PA_n)/2; trung bình 7 và 20. Hai cửa sổ chồng lấn, không độc lập. Xếp hạng số học và phân nhóm mô phỏng ghi nguyên trong supplement trước trận; không phải xác suất. 19/30 hướng đồng thuận, 13 fixture đủ điều kiện chắt lọc, 9 chân nghiên cứu. 14 FT qua ESPN, LAC qua NBA linescore; 14 bảng NBA primary còn cần đối chiếu. BOS–POR OT, grade không đổi nếu xét regulation-only. 
| ID audit | Trận | HT | FT | Tổng FT | Chấp FT | Hạng chắt lọc |
|---|---|---|---|---|---|---:|
| B011-R1-G01 | ORL–CHA | 55–60 | 114–129 | FT OVER +207 @0.96: W (+36.00) | FT CHA +3.5 @1.01: W (+18.50) | 2 |
| B011-R1-G02 | WAS–CLE | 61–69 | 112–125 | FT UNDER +226 @0.97: L (-11.00) | FT WAS +8.5 @0.96: L (-4.50) | 1 |
| B011-R1-G03 | ATL–DET | 80–65 | 129–102 | FT OVER +219 @0.95: W (+12.00) | FT DET +2.5 @0.97: L (-24.50) | 6 |
| B011-R1-G04 | BOS–POR | 40–51 | 107–104 | FT OVER +217 @0.97: L (-6.00) | FT POR +10 @0.93: W (+7.00) | 12 |
| B011-R1-G05 | BKN–SAS | 36–44 | 90–94 | FT OVER +215.5 @0.97: L (-31.50) | FT BKN +11 @1.00: W (+7.00) | 4 |
| B011-R1-G06 | PHI–HOU | 47–65 | 97–124 | FT OVER +223.5 @0.99: L (-2.50) | FT HOU -6 @0.99: W (+21.00) | 13 |
| B011-R1-G07 | MIA–CHI | 55–64 | 110–143 | FT UNDER +237.5 @0.99: L (-15.50) | FT CHI +9 @0.99: W (+42.00) | 3 |
| B011-R1-G08 | NYK–UTA | 59–65 | 114–127 | FT OVER +224 @0.97: W (+17.00) | FT UTA +6 @0.98: W (+19.00) | 8 |
| B011-R1-G09 | MEM–TOR | 75–52 | 141–104 | FT OVER +217 @0.98: W (+28.00) | FT TOR +7 @0.95: L (-30.00) | 7 |
| B011-R1-G10 | MIL–MIN | 47–51 | 96–104 | FT OVER +229 @0.97: L (-29.00) | FT MIL +10.5 @0.95: W (+2.50) | 5 |
| B011-R1-G11 | NOP–OKC | 53–60 | 98–108 | FT UNDER +226.5 @0.97: W (+20.50) | FT OKC -2 @0.99: W (+8.00) | 11 |
| B011-R1-G12 | PHX–IND | 49–52 | 82–111 | FT OVER +225 @0.98: L (-32.00) | FT IND +2.5 @0.95: W (+31.50) | 10 |
| B011-R1-G13 | LAL–DEN | 58–71 | 110–132 | FT UNDER +234 @0.98: L (-8.00) | FT DEN +3.5 @0.98: W (+25.50) | 9 |
| B011-R1-G14 | SAC–DAL | 59–62 | 111–117 | FT UNDER +227.5 @0.99: L (-0.50) | FT DAL -8 @1.00: L (-2.00) | — |
| B011-R1-G15 | LAC–GSW | 58–46 | 114–109 | FT UNDER +229.5 @0.97: W (+6.50) | FT GSW -4.5 @1.01: L (-9.50) | — |

- B011-R1-D1: L; B011-R1-G02-FT-AH-WAS-8.5 @0.96: L (-4.50); B011-R1-G01-FT-OU-OVER-207 @0.96: W (+36.00); B011-R1-G07-FT-OU-UNDER-237.5 @0.99: L (-15.50).
- B011-R1-D2: W; B011-R1-G05-FT-AH-BKN-11 @1.00: W (+7.00); B011-R1-G10-FT-AH-MIL-10.5 @0.95: W (+2.50); B011-R1-G03-FT-OU-OVER-219 @0.95: W (+12.00).
- B011-R1-D3: L; B011-R1-G09-FT-AH-TOR-7 @0.95: L (-30.00); B011-R1-G08-FT-AH-UTA-6 @0.98: W (+19.00); B011-R1-G13-FT-OU-UNDER-234 @0.98: L (-8.00).

| Thống kê | W | L | Push | Chờ | Tỷ lệ |
|---|---:|---:|---:|---:|---:|
| all_FT | 16 | 14 | 0 | 0 | 53.33% |
| total | 6 | 9 | 0 | 0 | 40.00% |
| spread | 10 | 5 | 0 | 0 | 66.67% |
| concordant | 12 | 7 | 0 | 0 | 63.16% |
| discordant | 4 | 7 | 0 | 0 | 36.36% |
| selected_13 | 7 | 6 | 0 | 0 | 53.85% |
| unselected_17 | 9 | 8 | 0 | 0 | 52.94% |
| group_legs_9 | 5 | 4 | 0 | 0 | 55.56% |
| selected_not_group_4 | 2 | 2 | 0 | 0 | 50.00% |

| Phương pháp | n | MAE tổng | MAE cách biệt | RMSE tổng | RMSE cách biệt | MAE mỗi đội |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 15 | 17.46 | 16.07 | 20.67 | 19.77 | 11.40 |
| w7 | 15 | 17.66 | 16.38 | 20.77 | 19.91 | 11.71 |
| w20 | 15 | 17.52 | 15.76 | 20.85 | 19.74 | 11.30 |
| market_line | 15 | 17.07 | 16.83 | 20.49 | 20.55 | 11.35 |

P11 selected 7/13 vs 9/17 không chọn: chỉ hơn 0,91 điểm phần trăm, chưa có chứng minh chắt lọc tốt. D1 thua 1/3 đúng, D2 thắng 3/3, D3 thua 1/3. P10-R2+P11: 25 fixture, 26W24L của 50 hướng FT, 52%, MAE tổng 16.83, cách biệt 14.45. Các thị trường trong cùng trận tương quan; không coi 50 hướng là 50 trận độc lập.

## 7. P12 — CBA & KBL (3 trận)

B012 trước trận 15:48:39 VN 24/12. 42 dòng theo đội, 40 trận riêng biệt. FT recent7+season, HT actual recent7+recent5; không phải tiêu chuẩn 7/20 nguyên bản. Có điểm từng hiệp. Hai cửa sổ lồng nhau; độ biến động quan sát thử nghiệm không phải phân phối residual. Chưa có định lượng nhân sự, đội hình chính thức trước trận, xác suất, hay EV. Sau trận cập nhật lineup/boxscore chỉ phục vụ hậu kiểm.

| Giải | Trận | Dự báo HT | HT | Dự báo FT | FT |
|---|---|---|---|---|---|
| CBA | BRF–QDE | 46.44–49.47 | 60–55 | 90.69–88.36 | 96–109 |
| KBL | KCC–DB | 41.76–43.71 | 44–49 | 84.16–85.89 | 101–84 |
| KBL | KT–ANY | 43.05–45.80 | 41–44 | 83.02–84.29 | 70–85 |

| Mã bất biến | Trận | Actual kỳ | Hướng, odds, grade, chênh lệch | Chắt lọc | Điểm số học |
|---|---|---|---|---|---:|
| B012-R1-G01-FT-OU-OVER-175 | BRF–QDE | 96–109 | FT Tài 175 @0.95: W (+30.00) | Không | 0.183 |
| B012-R1-G01-FT-AH-QDE-5.5 | BRF–QDE | 96–109 | FT QDE +5.5 @0.91: W (+18.50) | Không | 0.091 |
| B012-R1-G01-HT-OU-OVER-89.5 | BRF–QDE | 60–55 | HT Tài 89.5 @0.93: W (+25.50) | Có | 0.480 |
| B012-R1-G01-HT-AH-QDE-3 | BRF–QDE | 60–55 | HT QDE +3 @0.97: L (-2.00) | Không | 0.336 |
| B012-R1-G02-FT-OU-UNDER-173.5 | KCC–DB | 101–84 | FT Xỉu 173.5 @0.97: L (-11.50) | Không | 0.000 |
| B012-R1-G02-FT-AH-KCC-2 | KCC–DB | 101–84 | FT KCC +2 @0.94: W (+19.00) | Không | 0.013 |
| B012-R1-G02-HT-OU-UNDER-88.5 | KCC–DB | 44–49 | HT Xỉu 88.5 @0.93: L (-4.50) | Có | 0.280 |
| B012-R1-G02-HT-AH-DB--1 | KCC–DB | 44–49 | HT DB -1 @0.95: W (+4.00) | Không | 0.064 |
| B012-R1-G03-FT-OU-OVER-165.5 | KT–ANY | 70–85 | FT Tài 165.5 @0.94: L (-10.50) | Không | 0.094 |
| B012-R1-G03-FT-AH-ANY-3.5 | KT–ANY | 70–85 | FT ANY +3.5 @0.93: W (+18.50) | Không | 0.300 |
| B012-R1-G03-HT-OU-OVER-84 | KT–ANY | 41–44 | HT Tài 84 @0.96: W (+1.00) | Không | 0.328 |
| B012-R1-G03-HT-AH-ANY-1.5 | KT–ANY | 41–44 | HT ANY +1.5 @0.98: W (+4.50) | Có | 0.430 |

- B012-R1-D1: L; B012-R1-G01-HT-OU-OVER-89.5 @0.93: W (+25.50); B012-R1-G03-HT-AH-ANY-1.5 @0.98: W (+4.50); B012-R1-G02-HT-OU-UNDER-88.5 @0.93: L (-4.50).

| Thống kê | W | L | Push | Chờ | Tỷ lệ |
|---|---:|---:|---:|---:|---:|
| all | 8 | 4 | 0 | 0 | 66.67% |
| selected | 2 | 1 | 0 | 0 | 66.67% |
| unselected | 6 | 3 | 0 | 0 | 66.67% |
| HT | 4 | 2 | 0 | 0 | 66.67% |
| FT | 4 | 2 | 0 | 0 | 66.67% |
| total | 3 | 3 | 0 | 0 | 50.00% |
| spread | 5 | 1 | 0 | 0 | 83.33% |
| agreement | 8 | 3 | 0 | 0 | 72.73% |
| disagreement | 0 | 1 | 0 | 0 | 0.00% |

CBA 3W1L; KBL 5W3L. Selected 2W1L và unselected 6W3L cùng 66,67%, không chứng minh cải thiện. P11+P12 nhóm paper: 1 thắng/4 nhóm, 7/12 chân đúng, chỉ thống kê mô phỏng không gộp hiệu chuẩn. Không có xác nhận cược thật.

| Giải | Kỳ | Phương pháp | n | MAE tổng | MAE cách biệt |
|---|---|---|---:|---:|---:|
| CBA | HT | recent7 | 1 | 19.29 | 6.57 |
| CBA | HT | recent5 | 1 | 18.90 | 9.50 |
| CBA | HT | blend | 1 | 19.09 | 8.04 |
| CBA | HT | market_line | 1 | 25.50 | 2.00 |
| CBA | FT | recent7 | 1 | 27.21 | 13.64 |
| CBA | FT | season | 1 | 24.69 | 17.00 |
| CBA | FT | blend | 1 | 25.95 | 15.32 |
| CBA | FT | market_line | 1 | 30.00 | 18.50 |
| KBL | HT | recent7 | 2 | 4.79 | 2.00 |
| KBL | HT | recent5 | 2 | 6.60 | 1.30 |
| KBL | HT | blend | 2 | 5.69 | 1.65 |
| KBL | HT | market_line | 2 | 2.75 | 4.25 |
| KBL | FT | recent7 | 2 | 15.43 | 16.86 |
| KBL | FT | season | 2 | 11.84 | 15.61 |
| KBL | FT | blend | 2 | 13.63 | 16.23 |
| KBL | FT | market_line | 2 | 11.00 | 18.75 |

P12 actual quý: BRF QDE 25–30, 35–25, 16–33, 20–21; KCC DB 23–16, 21–33, 29–22, 28–13; KT ANY 19–22, 22–22, 17–21, 12–20. Ba FT khớp kho giải ở run-51628857172-1, HT từ nguồn bảng quý công khai (CBA) và StatGG (KBL); chưa đọc bảng quý chính thức của giải. Dữ liệu nhân sự sau trận: Ellenson 22 điểm, Heo Hoon 27 và 6/10 ba điểm, KCC 16/29 ba; Bass 29/70 của KT, Ha Yun Gi hạn chế phút; Qingdao Weatherspoon 25, Duan 24, Mickey 23. Đây là quan sát, không kết luận nhân quả, không sửa pregame.

## 8. Hạ tầng dữ liệu

Workflow `.github/workflows/daily-collector.yml`: cron 15 5,16 * * * UTC (12:15/23:15 VN danh nghĩa, có thể trễ), GitHub Actions private main, Python 3.12, sportsdataverse==0.2.0, NBA/NBL ESPN, CBA cba_schedule_day, KBL kbl_schedule. Lưu nguyên JSON, summary sha256, latest-run pointer. Không coi EMPTY_UNVERIFIED là không có trận. Ngày yêu cầu theo lịch VN, ngày nguồn theo provider, cần normalize. Lần chốt tại checkpoint: run-51628857172-1, 2026-12-24T16:53:41.073507Z. Dữ liệu mẫu NBA/CBA/KBL/NBL và validation nằm ở archive/samples/run-50879437319. Các library import/smoke test không chứng minh thực thi dự báo; chưa xác minh HAR/PLAY, lineup tự động, tự dispatch workflow bằng connector. Không thêm repo/tool vô lý; không cần người dùng vào GitHub hằng ngày.

## 9. Đường dẫn/hashes để truy xuất chính xác

Tất cả con trỏ bên dưới tại commit gốc `a8ecc36ebe942008d37b82b146d779921f7c19f3`. Manifest đầy đủ chứa toàn bộ 100 blob, kể cả revision sơ bộ, workflow và nguồn daily. Không xóa revision cũ, chỉ dùng complete-scoring-2 cho tổng thống kê tương ứng.

| Mục | Path | Git blob SHA |
|---|---|---|
| master | `B1.4.4_MASTER_P9_C1.json` | `2d8ed5289ceae35fd9231ae26b0b9dc0f9170254` |
| champion | `B1.4.4_MASTER (1).json` | `70fec53b87babbb5705c811fe1e75befa07b1c63` |
| spec | `B1.4.4_C1_SPEC.json` | `13cb19d1739b73a35de6c5c28661460e7cfd4e79` |
| R9 | `B1.4.4_B009_R1_snapshot.json` | `a1988b2a621df0e8240300747fe6413491e04651` |
| P9 | `B1.4.4_B009_P9.json` | `00b9d8a73af7f8daecdea5db25eacb3bddbe8e3e` |
| R10a | `archive/research/B010/R1-diagnostic.json` | `f27e1c3bd9547ce7f2b8ee1ea0b6409a9a47a335` |
| R10b | `archive/research/B010/R2-FT-window-audit.json` | `b60fef823c5059b400bdc6db17c55947373ed6df` |
| P10 | `archive/research/B010/P10-complete-scoring-2.json` | `010d647d78684d5b14f1e61a0f97b1d603abfcc1` |
| R11 | `archive/research/B011/R1-prelineup-diagnostic.json` | `e9678a999f8c06a3b6ba7ed1961a18e95f87c7fc` |
| G11 | `archive/research/B011/R1-paper-group-supplement.json` | `1521de64946d93906484f7390b7042a6f1a37a55` |
| P11 | `archive/research/B011/P11-complete-scoring-2.json` | `9bf42d2d3a5844f9e24cc7a2475fe832ef9bf0bc` |
| R12 | `archive/research/B012/R1-asia-paper-diagnostic.json` | `f6194731b7484b0d5dfaa880af26f9a51f196f7b` |
| P12 | `archive/research/B012/P12-complete-scoring-2.json` | `e6c1bfacba1f86c658887feb8f44181bad175985` |
| protocol | `protocol/on-demand-analysis-and-handoff-2026-12-23.json` | `3b55c59f3c5547b11f58f9d319f9b8b4921e4cc9` |
| daily | `archive/daily/latest-run.json` | `d9344cebcf137270ef33e9410304c511106a103e` |

## 10. Những gì chưa khôi phục được và công việc còn lại

- expired: Exact expired attachment list not exposed. MASTER source_archive_manifest lists 10 B001 originals not copied in full. Original baseline_a1(1).py Library content_missing_nonretryable; no runnable A1 source in Git tree. Reimplementations explicitly distinguished. Need original files only if exact original source audit required.
- historical: P8/P9 primary audits incomplete; P10 10 scored, 5 primary FT, 4 secondary, 1 user-supplied LAC–DEN; P11 14 ESPN FT and 1 NBA official linescore, 14 primary NBA reconciliations outstanding; P12 3 league FT confirmed but official HT quarter tables not retrieved.
- NBA_history: 336 transcribed date-level FT +13 archive finals =349 observed records before B011. Not proof of full schedule or strict original availability timestamps; synthetic older event keys.
- Asia_history: 42 team observations, 40 unique games in B012; FT recent7+season and HT recent7+5; not exact 7/20 standard, season totals and older lists not independently fully audited.
- runtime: No fully executable Champion/C1, trained weights, calibrated probabilities, end-to-end odds retrieval, full rotation/injury/PBP/possession coverage, or verified on-demand Actions dispatch. C1 catalog/import tests are not integration.
- selection: P11 selected 7/13 vs 9/17 unselected; P12 2/3 vs 6/9. No demonstrated selection skill or validated real-money advantage.

Danh sách 10 bản gốc được MASTER ghi là không sao chép trọn vẹn:
- `B1.4_B001_20261213_phan_tich.md`: original_not_copied; extracted portions or historical reference only
- `B1.4_quy_trinh_doc_lap.md`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_ho_so.json`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_odds_O1.csv`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_80_quan_sat.csv`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_80_quan_sat_chi_tiet_R2.csv`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_hau_kiem_P1.md`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_ket_qua_P1.json`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_cham_64_cua_P1.csv`: original_not_copied; extracted portions or historical reference only
- `B1.4_B001_20261213_nguon_NBA_P1.zip`: original_not_copied; extracted portions or historical reference only

Không có danh sách chính xác toàn bộ attachment đã hết hạn. Chỉ yêu cầu tải lại đúng bản gốc nếu kiểm toán nguồn yêu cầu. Không giả vờ đã xuất được phần không còn truy cập. 
Ưu tiên duy trì dữ liệu as-of, kiểm toán primary HT/FT, định danh/roster, chuẩn hóa theo giải, kiểm định lịch sử theo thời gian, tách training/calibration/holdout, kiểm tra độ tái lập. C15–C19 chỉ đề xuất; không đổi trọng số hoặc phê duyệt tự động. Trước khi có dữ liệu và bằng chứng, không gán xác suất hoặc khuyến nghị tiền thật.

## 11. Quy ước xác minh

Các giá và lựa chọn trong bảng là bản ghi lịch sử, không phải dự báo mới. `checkpoint.json` giữ nguyên nhiều đối tượng thống kê từ các P, không sao chép mọi raw row vì bản gốc đã có đầy đủ theo path. `manifest.json` là kiểm kê metadata Git chứ không phải chứng nhận kiểm toán byte-by-byte tất cả file. Git commit cố định cho phép tái truy xuất chính xác nội dung còn được giữ; kho private không đồng nghĩa lưu trữ WORM. Không có token, mật khẩu hoặc dữ liệu tài khoản được thêm vào. 
