# B011-R1 — Phân tích trước đội hình, NBA 24/12/2026

**Quyết định tại snapshot 01:05:49 24/12/2026 giờ Việt Nam: NO BET cho tiền thật. Không có mã chốt chính thức, không có vé xiên.**

Đây là phép tái tính công thức thống kê R2 với dữ liệu mới. Bảng dưới giữ các hướng số học để nghiên cứu và hậu kiểm; chưa có xác suất thắng kèo được hiệu chuẩn, EV hay đánh giá mức tiền.

## 1. Phạm vi và trạng thái thực thi

- Đúng 15 cặp đấu người dùng gửi, lịch Mỹ 23/12 tương ứng sáng Việt Nam 24/12, từ 07:00 đến 10:30.
- Đã nhập và đối chiếu 60 thị trường, 120 mức trả: mỗi trận FT tổng/chấp và HT tổng/chấp.
- Dữ liệu FT: 336 kết quả lưu trong B010-R2 cộng 13 kết quả ngày 21–22/12, tổng 349. Mỗi đội có 21–25 bản ghi, đủ 20 bản ghi trong 60 ngày.
- Kiểm tra cấu trúc không thấy trùng trận, đội chơi hai trận trong cùng ngày nguồn, điểm âm hay FT hòa. Đây chưa phải kiểm tra đầy đủ chính xác nguồn và tính đầy đủ lịch đấu.
- 336 bản ghi cũ được chép lại từ nguồn trước, chưa được đối chiếu độc lập toàn bộ. Cụm “7/20 trận” ở đây nghĩa là 7/20 bản ghi gần nhất có trong kho; chưa khẳng định không bỏ sót một trận thực tế.
- C1 vẫn ở trạng thái approved_specification_not_executable_engine; fitted/calibrated/out_of_sample_validated đều false trong đặc tả đã kiểm tra.
- File baseline A1 nguyên gốc không khôi phục được từ Library (content_missing). Không báo cáo đã chạy file đó. Đã tái hiện chính xác công thức số học lưu trong R2, rồi cập nhật dữ liệu.
- Trước lần tính này, tái hiện 10 trận B010 với 120 phép so: sai lệch tối đa do làm tròn dưới 0.00000001 điểm. Điều này xác minh phép tính, không xác minh khả năng dự báo.
- Không có lịch sử điểm HT 7/20: cả 30 thị trường HT là NOT_READY.
- Báo cáo chấn thương đọc được: 00:45 ngày 24/12 giờ Việt Nam. DET, TOR, OKC, DAL, GSW còn chưa nộp. Chưa quan sát được đội hình xuất phát xác nhận.
- Nguồn nhà cái, giờ lấy kèo và quy tắc OT chưa được người dùng xác nhận. Định dạng giá tạm hiểu theo Hong Kong như các lượt trước. Giá người dùng được giữ nguyên; không đổi nhãn thành KU.

## 2. Công thức giữ nguyên

Với n=7 hoặc 20, PF là điểm ghi trung bình, PA là điểm thủng trung bình trong các bản ghi đã quan sát:

H_n = (PF_H,n + PA_A,n) / 2; A_n = (PF_A,n + PA_H,n) / 2.

H = (H_7 + H_20)/2; A = (A_7 + A_20)/2; tổng = H+A; chênh chủ = H-A.

Chênh tài = tổng - đường tài/xỉu. Chênh cửa chủ = chênh chủ + handicap của chủ. Giá trị dương lần lượt nghiêng tài/chủ; âm nghiêng xỉu/khách. Đó là khoảng cách điểm số, không phải xác suất hoặc lợi nhuận kỳ vọng.

Cửa sổ 7 nằm trong 20: bảy trận gần nhất mang tổng trọng số 67.5% trong trung bình kép. Hai cửa sổ không độc lập. Công thức chưa có tham số sân nhà, sở hữu bóng, đối thủ, tác động nhân sự hay phân phối sai số đã kiểm định.

## 3. Tổng quan 15 trận

Mã G01…G15 có tiền tố B011-R1. “Khác hướng” nghĩa là kết quả 7 và 20 nằm hai phía đường kèo. Tất cả hàng đều có quyết định tiền thật NO BET.

| Mã | Trận H–A / giờ VN | Điểm FT tham chiếu H–A | Tổng | Hướng tổng @ HK | Hướng chấp @ HK | 7/20 khác hướng |
|---|---|---:|---:|---|---|---|
| G01 | ORL–CHA / 07:00 | 108.60–106.34 | 214.94 | Tài 207 @ 0.96 | CHA +3.5 @ 1.01 | không |
| G02 | WAS–CLE / 07:00 | 112.26–112.43 | 224.69 | Xỉu 226 @ 0.97 | WAS +8.5 @ 0.96 | tổng |
| G03 | ATL–DET / 07:00 | 110.92–111.51 | 222.43 | Tài 219 @ 0.95 | DET +2.5 @ 0.97 | không |
| G04 | BOS–POR / 07:30 | 114.53–107.09 | 221.62 | Tài 217 @ 0.97 | POR +10 @ 0.93 | chấp |
| G05 | BKN–SAS / 07:30 | 107.13–112.38 | 219.52 | Tài 215.5 @ 0.97 | BKN +11 @ 1.00 | tổng |
| G06 | PHI–HOU / 07:30 | 108.51–115.67 | 224.18 | Tài 223.5 @ 0.99 | HOU -6 @ 0.99 | tổng |
| G07 | MIA–CHI / 07:30 | 116.88–113.16 | 230.04 | Xỉu 237.5 @ 0.99 | CHI +9 @ 0.99 | không |
| G08 | NYK–UTA / 07:30 | 114.82–112.02 | 226.84 | Tài 224 @ 0.97 | UTA +6 @ 0.98 | tổng |
| G09 | MEM–TOR / 08:00 | 111.46–108.59 | 220.05 | Tài 217 @ 0.98 | TOR +7 @ 0.95 | không |
| G10 | MIL–MIN / 08:00 | 111.37–118.23 | 229.60 | Tài 229 @ 0.97 | MIL +10.5 @ 0.95 | tổng |
| G11 | NOP–OKC / 08:00 | 110.92–114.97 | 225.89 | Xỉu 226.5 @ 0.97 | OKC -2 @ 0.99 | tổng |
| G12 | PHX–IND / 09:00 | 113.40–114.59 | 227.99 | Tài 225 @ 0.98 | IND +2.5 @ 0.95 | không |
| G13 | LAL–DEN / 10:00 | 115.64–114.43 | 230.07 | Xỉu 234 @ 0.98 | DEN +3.5 @ 0.98 | không |
| G14 | SAC–DAL / 10:00 | 109.27–118.06 | 227.33 | Xỉu 227.5 @ 0.99 | DAL -8 @ 1.00 | tổng, chấp |
| G15 | LAC–GSW / 10:30 | 111.09–116.41 | 227.51 | Xỉu 229.5 @ 0.97 | GSW -4.5 @ 1.01 | tổng, chấp |

Có 8/15 thị trường tổng và 3/15 thị trường chấp đổi hướng. Cả hai thị trường cùng hướng qua hai cửa sổ ở 6/15 trận; đây là kiểm tra độ nhạy, không phải tỷ lệ đúng dự kiến.

## 4. Đánh giá từng trận

### G01 — Orlando Magic – Charlotte Hornets

Tổng 7 trận và 20 trận lần lượt 213.93 và 215.95, cùng cao hơn 207. Chênh lệch tổng 7.94 điểm là tín hiệu số học cần theo dõi. Kèo CHA +3.5 chỉ có chênh lệch trung bình 1.24 điểm; ở cửa sổ 20 trận còn 0.05 điểm, vì vậy sự đồng hướng này rất mong manh. Cần kiểm tra mẫu thi đấu có đại diện cho nhân sự hiện tại hay không trước khi diễn giải tín hiệu tổng.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G01-FT-OU-OVER-207`; HK 0.96; khoảng cách số học 7.9393 điểm.
- `B011-R1-G01-FT-AH-CHA-3.5`; HK 1.01; khoảng cách số học 1.2393 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G02 — Washington Wizards – Cleveland Cavaliers

WAS +8.5 có chênh lệch số học 8.33 điểm; hai cửa sổ dự báo chênh lệch chủ nhà +0.71 và -1.05, đều gần một trận cân bằng. Kèo tổng rất nhạy: 220.57 ở cửa sổ 7 và 228.80 ở cửa sổ 20 nằm hai phía 226. Washington vừa thi đấu ngày trước; chưa có hệ số đã kiểm định để điều chỉnh lịch thi đấu hay tình trạng cầu thủ. Không suy ra xác suất thắng kèo từ khoảng cách 8.33.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G02-FT-OU-UNDER-226`; HK 0.97; khoảng cách số học 1.3143 điểm.
- `B011-R1-G02-FT-AH-WAS-8.5`; HK 0.96; khoảng cách số học 8.3321 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G03 — Atlanta Hawks – Detroit Pistons

Hai tổng tham chiếu cùng gần 222.43, cao hơn 219 khoảng 3.43 điểm. Hai chênh lệch chủ nhà -1.14 và -0.025 cùng hướng DET +2.5. Các cửa sổ dùng chung dữ liệu nên sự trùng nhau không phải hai xác nhận độc lập. Detroit chưa nộp báo cáo tại snapshot; cần chờ trạng thái nhân sự sau trận liên tiếp.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G03-FT-OU-OVER-219`; HK 0.95; khoảng cách số học 3.4268 điểm.
- `B011-R1-G03-FT-AH-DET-2.5`; HK 0.97; khoảng cách số học 3.0839 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G04 — Boston Celtics – Portland Trail Blazers

Kèo chấp không ổn định: cửa sổ 7 cho BOS thắng 11.00, cửa sổ 20 cho thắng 3.875; hai kết quả nằm hai phía mức chấp 10. Trung bình nghiêng POR +10 không thể che đi sự đổi hướng này. Tổng 224.71 và 218.53 đều trên 217 nhưng mức chênh nhỏ nhất chỉ 1.53. Rủi ro nhân sự cần kiểm chứng bằng mẫu phù hợp, chưa có điểm điều chỉnh định lượng.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G04-FT-OU-OVER-217`; HK 0.97; khoảng cách số học 4.6196 điểm.
- `B011-R1-G04-FT-AH-POR-10`; HK 0.93; khoảng cách số học 2.5625 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G05 — Brooklyn Nets – San Antonio Spurs

Chênh lệch dự kiến của Brooklyn là -4.07 và -6.43; so với +11, khoảng cách thuận cho cửa dưới lần lượt 6.93 và 4.58 điểm. Tổng 7 trận 215.36 hơi thấp hơn 215.5, còn tổng 20 trận 223.68 cao hơn: tài/xỉu đổi hướng. Vì vậy kèo chấp nhất quán hơn về số học, nhưng chưa có xác suất hay EV để chốt tiền.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G05-FT-OU-OVER-215.5`; HK 0.97; khoảng cách số học 4.0161 điểm.
- `B011-R1-G05-FT-AH-BKN-11`; HK 1.00; khoảng cách số học 5.7518 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G06 — Philadelphia 76ers – Houston Rockets

Trung bình cho HOU thắng 7.16 so với chấp 6, khoảng cách chỉ 1.16. Cửa sổ 20 cho Houston thắng 6.10, chỉ vượt đường kèo 0.10. Tổng 224.18 gần mức 223.5 và hai cửa sổ 221.36/227.00 đổi hướng. Thiếu mô hình thay thế cầu thủ nên không thể lấy tên cầu thủ vắng mặt để gắn thêm điểm một cách cơ học.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G06-FT-OU-OVER-223.5`; HK 0.99; khoảng cách số học 0.6786 điểm.
- `B011-R1-G06-FT-AH-HOU--6`; HK 0.99; khoảng cách số học 1.1571 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G07 — Miami Heat – Chicago Bulls

Hai tổng 228.36 và 231.73 cùng thấp hơn 237.5, khoảng cách xỉu nhỏ nhất 5.78 và trung bình 7.46. Miami được dự báo hơn 4.50/2.93 điểm, cùng thuận CHI +9; khoảng cách trung bình 5.29. Đây là hai hướng số học nhất quán trong một trận, nhưng chúng có thể tương quan. Không nhân xác suất giả định, không xem hai mã là hai cơ hội độc lập và không tạo xiên tiền thật.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G07-FT-OU-UNDER-237.5`; HK 0.99; khoảng cách số học 7.4589 điểm.
- `B011-R1-G07-FT-AH-CHI-9`; HK 0.99; khoảng cách số học 5.2875 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G08 — New York Knicks – Utah Jazz

Cửa sổ 7 cho tổng 230.36, cửa sổ 20 cho 223.33, nằm hai phía mức 224. Kèo UTA +6 đồng hướng vì chênh lệch Knicks chỉ 3.07/2.53. Khoảng cách trung bình của UTA +6 là 3.20, chưa phải lợi thế đã kiểm định. Trạng thái nhân sự cần được khóa trước khi tạo kịch bản; hiện không có trọng số kịch bản đáng tin để gán xác suất.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G08-FT-OU-OVER-224`; HK 0.97; khoảng cách số học 2.8411 điểm.
- `B011-R1-G08-FT-AH-UTA-6`; HK 0.98; khoảng cách số học 3.2018 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G09 — Memphis Grizzlies – Toronto Raptors

Hai tổng 220.36/219.75 cùng cao hơn 217; khoảng cách nhỏ nhất 2.75 điểm. Hai chênh lệch Memphis 1.79/3.95 cùng thấp hơn mức chấp 7, hướng TOR +7 với khoảng cách trung bình 4.13. Toronto vừa thi đấu và chưa nộp báo cáo tại snapshot. Không áp một mức trừ điểm mệt mỏi tùy ý và không suy ra đội hình hôm nay từ hôm trước.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G09-FT-OU-OVER-217`; HK 0.98; khoảng cách số học 3.0536 điểm.
- `B011-R1-G09-FT-AH-TOR-7`; HK 0.95; khoảng cách số học 4.1321 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G10 — Milwaukee Bucks – Minnesota Timberwolves

Hai cửa sổ cho Minnesota hơn khoảng 6.86/6.88, cùng thuận MIL +10.5 khoảng 3.63. Tổng 231.43 và 227.78 nằm hai phía 229; chênh lệch trung bình tài chỉ 0.60. Sự ổn định gần tuyệt đối của chênh lệch hai cửa sổ vẫn không giải quyết được tính đại diện nhân sự hay thiếu phân phối sai số.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G10-FT-OU-OVER-229`; HK 0.97; khoảng cách số học 0.6018 điểm.
- `B011-R1-G10-FT-AH-MIL-10.5`; HK 0.95; khoảng cách số học 3.6339 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G11 — New Orleans Pelicans – Oklahoma City Thunder

Baseline cho OKC thắng 4.05, nghiêng OKC -2 khoảng 2.05; hai cửa sổ thắng 4.14/3.95. Tổng 225.89 cách 226.5 chỉ 0.61 và hai cửa sổ đổi hướng. Có cập nhật nhân sự mới sau báo cáo trước, trong khi phía OKC chưa nộp. Không giải thích đường chấp thấp bằng suy đoán nghỉ ngơi và không cộng trừ điểm chấn thương chưa đo lường.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G11-FT-OU-UNDER-226.5`; HK 0.97; khoảng cách số học 0.6143 điểm.
- `B011-R1-G11-FT-AH-OKC--2`; HK 0.99; khoảng cách số học 2.0464 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G12 — Phoenix Suns – Indiana Pacers

Hai cửa sổ dự báo người thắng khác nhau: Phoenix thua 3.07 hoặc thắng 0.70. Tuy nhiên cả hai cùng thuận IND +2.5; đây là khác biệt giữa dự báo thắng trận và thắng kèo. Tổng 228.93/227.05 cùng cao hơn 225. Khoảng cách trung bình IND +2.5 là 3.69; cần xác minh tình trạng ra sân và số phút trước khi gắn ý nghĩa đặt cược.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G12-FT-OU-OVER-225`; HK 0.98; khoảng cách số học 2.9893 điểm.
- `B011-R1-G12-FT-AH-IND-2.5`; HK 0.95; khoảng cách số học 3.6857 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G13 — Los Angeles Lakers – Denver Nuggets

Baseline cho Lakers hơn 1.21; hai cửa sổ chỉ hơn 0.29/2.13, cùng thuận DEN +3.5. Hai tổng 231.71/228.43 thấp hơn 234, khoảng cách trung bình xỉu 3.93. Cửa Denver được chấp không đồng nghĩa dự báo Denver thắng trận. Hai khoảng cách tương đối vừa phải và chưa có hiệu chuẩn để quy thành xác suất.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G13-FT-OU-UNDER-234`; HK 0.98; khoảng cách số học 3.9304 điểm.
- `B011-R1-G13-FT-AH-DEN-3.5`; HK 0.98; khoảng cách số học 2.2946 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G14 — Sacramento Kings – Dallas Mavericks

Tổng 227.33 gần như trùng 227.5, khoảng cách chỉ 0.17. Hai tổng 229.93/224.73 đổi hướng. Kèo chấp cũng đổi hướng: Dallas thắng 10.21 ở cửa sổ 7 nhưng chỉ 7.38 ở cửa sổ 20, nằm hai phía -8. Cả hai thị trường FT thiếu nhất quán; không dùng các chữ số thập phân để tạo cảm giác chính xác.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G14-FT-OU-UNDER-227.5`; HK 0.99; khoảng cách số học 0.1732 điểm.
- `B011-R1-G14-FT-AH-DAL--8`; HK 1.00; khoảng cách số học 0.7946 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

### G15 — LA Clippers – Golden State Warriors

Tổng trung bình 227.51 nghiêng xỉu 229.5 khoảng 1.99, nhưng hai cửa sổ 230.29/224.73 đổi hướng. Kèo GSW -4.5 cũng đổi hướng: chênh thắng 7.71 hoặc 2.93, trung bình chỉ vượt kèo 0.82. Một kết quả thua đậm trước đó không đủ để xác nhận việc tiếp tục theo hoặc chống Clippers. Phía Golden State còn thiếu báo cáo tại snapshot.

**Mã nghiên cứu lưu để hậu kiểm:**

- `B011-R1-G15-FT-OU-UNDER-229.5`; HK 0.97; khoảng cách số học 1.9946 điểm.
- `B011-R1-G15-FT-AH-GSW--4.5`; HK 1.01; khoảng cách số học 0.8196 điểm.

**Tiền thật: NO BET. HT: NOT_READY.**

## 5. Ngưỡng giá và điều kiện đặt cược

Với giá Hong Kong b, thắng lãi b đơn vị trên một đơn vị cược. EV = b×P(thắng) − P(thua). Nếu có hoàn tiền, xác suất hòa vốn tính trên các kết quả không hoàn tiền: P(thắng | không hoàn) = 1/(1+b).

| Giá HK | Xác suất thắng hòa vốn, loại kết quả hoàn tiền |
|---:|---:|
| 0.90 | 52.6316% |
| 0.91 | 52.3560% |
| 0.92 | 52.0833% |
| 0.93 | 51.8135% |
| 0.94 | 51.5464% |
| 0.95 | 51.2821% |
| 0.96 | 51.0204% |
| 0.97 | 50.7614% |
| 0.98 | 50.5051% |
| 0.99 | 50.2513% |
| 1.00 | 50.0000% |
| 1.01 | 49.7512% |
| 1.03 | 49.2611% |

Chưa có xác suất mô hình đáng tin để so với những ngưỡng này. Giá 0.97 và xác suất thật 50%, nếu không hoàn tiền, cho EV −0.015 đơn vị mỗi đơn vị cược. Khoảng cách nhiều điểm không tự chứng minh EV dương.

P10 trước đó ghi R2 FT 10 thắng/10 thua trên 20 hướng thị trường của 10 trận; MAE tổng 15.89, MAE chênh lệch 12.02 điểm. Mẫu nhỏ và các thị trường cùng trận liên quan nhau. Không dùng 6/10 mã được chọn ở lần trước làm xác suất 60% cho lần này. P10 vẫn còn mục đối chiếu nguồn chính thức chưa hoàn tất.

## 6. Vì sao HT chưa được chốt

Chưa có lịch sử điểm hiệp một đủ 7/20 và chưa có mô hình HT đã kiểm định. Không suy HT bằng FT/2; tổng FT có thể chứa OT, cấu trúc số phút, phạm lỗi và nhịp từng hiệp khác nhau. Các giá HT vẫn được lưu đầy đủ ở phụ lục để đối chiếu nguồn, nhưng không có dự báo HT được tính hay chấm kết quả.

## 7. Cần hoàn thiện cho lần cập nhật sau

1. Xác nhận nguồn, thời gian của giá và quy tắc FT/OT; đọc lại giá trước quyết định.
2. Khóa đội hình thực tế, trạng thái ra sân và thông tin số phút nếu có nguồn.
3. Đối chiếu tính đầy đủ của lịch sử và thay thế bản chép cũ bằng dữ liệu có mã trận/thời gian khi có thể.
4. Chạy kiểm định ngoài mẫu theo thời gian và hiệu chuẩn xác suất trên mô hình có thể thực thi. Có lineup không tự giải quyết được bước này.

Mọi lượt cập nhật tạo revision mới, giữ nguyên R1. Không cập nhật âm thầm khi cuộc trò chuyện kết thúc. Không thêm engine, thư viện hay thay trọng số từ vài kết quả.

## 8. Quy tắc P11

Đối chiếu đủ 30 hướng FT đã lưu; từng dòng ghi mã, đội/cửa, kỳ, line, giá, kết quả, W/L/hoàn, chênh lệch thanh toán. 30 thị trường HT không có dự báo để chấm. Sổ đặt cược thật chỉ ghi giao dịch người dùng xác nhận; báo cáo này không giả định người dùng đã đặt mã nào. Các revision cùng một trận không được tính là mẫu độc lập.

## 9. Toàn bộ bảng kèo người dùng cung cấp

Quy ước mỗi kỳ: tổng (giá Tài/giá Xỉu); handicap chủ (giá chủ/giá khách). Handicap khách là dấu đối của handicap chủ. Đây là dữ liệu người dùng cung cấp, thời gian nguồn chưa biết.

| Mã | Trận | FT tổng (T/X) | FT chấp chủ (H/A) | HT tổng (T/X) | HT chấp chủ (H/A) |
|---|---|---|---|---|---|
| G01 | ORL–CHA | 207 (0.96/0.98) | -3.5 (0.93/1.01) | 106 (0.92/0.99) | -2 (1.01/0.92) |
| G02 | WAS–CLE | 226 (0.97/0.97) | +8.5 (0.96/0.98) | 109.5 (1.00/0.91) | +4 (0.99/0.95) |
| G03 | ATL–DET | 219 (0.95/0.99) | -2.5 (0.97/0.97) | 112.5 (0.92/0.99) | -1 (0.95/0.99) |
| G04 | BOS–POR | 217 (0.97/0.97) | -10 (1.01/0.93) | 111.5 (0.95/0.97) | -6 (1.01/0.92) |
| G05 | BKN–SAS | 215.5 (0.97/0.97) | +11 (1.00/0.94) | 111 (0.99/0.92) | +6.5 (1.01/0.92) |
| G06 | PHI–HOU | 223.5 (0.99/0.95) | +6 (0.95/0.99) | 109 (0.99/0.92) | +3 (1.01/0.92) |
| G07 | MIA–CHI | 237.5 (0.95/0.99) | -9 (0.95/0.99) | 116.5 (0.98/0.94) | -5.5 (0.98/0.96) |
| G08 | NYK–UTA | 224 (0.97/0.97) | -6 (0.96/0.98) | 109.5 (0.96/0.96) | -3.5 (0.99/0.95) |
| G09 | MEM–TOR | 217 (0.98/0.96) | -7 (0.99/0.95) | 105.5 (0.91/1.00) | -4 (0.97/0.97) |
| G10 | MIL–MIN | 229 (0.97/0.97) | +10.5 (0.95/0.99) | 111 (0.94/0.98) | +6.5 (0.92/1.01) |
| G11 | NOP–OKC | 226.5 (0.97/0.97) | +2 (0.95/0.99) | 110.5 (0.91/1.00) | +0.5 (0.90/1.03) |
| G12 | PHX–IND | 225 (0.98/0.96) | -2.5 (0.99/0.95) | 109.5 (0.94/0.98) | -1 (0.93/1.00) |
| G13 | LAL–DEN | 234 (0.96/0.98) | -3.5 (0.96/0.98) | 114.5 (0.96/0.96) | -2 (0.97/0.97) |
| G14 | SAC–DAL | 227.5 (0.95/0.99) | +8 (0.94/1.00) | 117 (0.94/0.98) | +3.5 (1.01/0.92) |
| G15 | LAC–GSW | 229.5 (0.97/0.97) | +4.5 (0.93/1.01) | 112 (0.94/0.98) | +2.5 (0.92/1.01) |

## 10. Nguồn và khả năng tái lập

- [Lịch NBA chính thức](https://cdn.nba.com/manage/2026/08/2026-27-NBA-Regular-Season-Schedule-By-Date-1.pdf).
- [NBA injury report 12:45 ET, 23/12](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-23_12_45PM.pdf); thông tin nhân sự chọn lọc được ghi trong snapshot JSON, không mặc định là đội hình xuất phát.
- [Trang đội hình NBA](https://www.nba.com/players/todays-lineups): phần đọc được là projected, không quan sát được danh sách xuất phát xác nhận.
- [Đặc tả C1](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/B1.4.4_C1_SPEC.json).
- [Công thức và dữ liệu R2 đã đóng băng](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/archive/research/B010/R2-FT-window-audit.json).
- [P10](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/archive/research/B010/P10-complete-scoring-2.json).
- [Kết quả mới ngày 21/12](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/archive/daily/run-51115897505-1/2026-12-21/NBA.json).
- [Kết quả mới ngày 22/12](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/archive/daily/run-51387415118-1/2026-12-22/NBA.json).
- [Lịch đích ESPN đã lưu](https://github.com/titnguyendinh3105-pixel/B1.4.4-Basketball-Engine/blob/main/archive/daily/run-51387415118-1/2026-12-23/NBA.json).
- [NBA gamebook TOR–WAS](https://statsdmz.nba.com/pdfs/20261222/20261222_TORWAS_book.pdf#page=20), [NBA gamebook DET–OKC](https://statsdmz.nba.com/pdfs/20261222/20261222_DETOKC_book.pdf#page=17), [Warriors recap DAL–GSW](https://www.nba.com/warriors/news/gameday-recap-20261222): đối chiếu độc lập ba kết quả mới nhất.

Snapshot JSON đi kèm chứa cửa sổ dữ liệu từng đội, mã trận, PF/PA, ba biến thể FT, nguồn và blob SHA, giá gốc, trạng thái thiếu dữ liệu, mã nghiên cứu và quy tắc hậu kiểm. Các mã công thức, trạng thái và nguồn được giữ để có thể kiểm tra lại các con số, không tạo một mô hình đã huấn luyện mới.
