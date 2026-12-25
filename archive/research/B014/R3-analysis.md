# B014 — Phân tích lại R3 theo B1.4.4 và C1

**Ngày phân tích: 25/12/2026, giờ Việt Nam.** Phạm vi là cả năm trận người dùng đã gửi, đủ 20 thị trường FT/HT. Báo cáo chấn thương đã đọc: **11:30 ET = 23:30 VN**, tải lúc **23:39:08 VN**. R3 là hồ sơ nghiên cứu mô phỏng; không thay R1/R2, không nâng phiên bản engine và không sửa sổ thành tích chính.

## 1. Các mã sau khi phân tích lại

| Mã R3 | Trận | Hướng nghiên cứu và giá HK gốc | Thay đổi | Trạng thái |
|---|---|---|---|---|
| B014-R3-M01 | NYK–SAS | **SAS −2.5 HT @0.95** | Thay Xỉu HT108.5 | Nghiêng nhẹ, ngoài nhóm |
| B014-R3-M02 | BOS–MIA | **MIA +3.5 HT @0.95** | Giữ | Trong nhóm mô phỏng |
| B014-R3-M03 | LAL–PHI | **LAL −1 FT @1.03** | Chuyển từ LAL −0.5 HT sang FT | Trong nhóm mô phỏng |
| B014-R3-M04 | MIN–OKC | **OKC +4.5 FT @0.99** | Giữ | Trong nhóm mô phỏng |
| B014-R3-M05 | GSW–DEN | **GSW +5 FT @1.00** | Bỏ ưu tiên DEN −2.5 HT | Hướng tạm, Curry còn Q; ngoài nhóm |

**Nhóm B014-R3-D1: M02 + M03 + M04.** Cả năm mã đều **U — chưa hiệu chuẩn**. Không có xác suất thắng hoặc EV đã kiểm chứng. M05 được ghi nhận theo thông tin tại thời điểm này để hậu kiểm; tin nhân sự mới phải tạo revision mới, không hồi tố xóa dự báo sau khi biết kết quả.

## 2. Sửa đúng phần đã thiếu trong bản trước

Bản cũ tái lập đúng số học của các dữ liệu đã lưu, nhưng sử dụng **HT7/5**, chưa có đủ HT20 và chưa xử lý đầy đủ tính đại diện theo sân, rotation, OT, giao dịch và diễn biến trận. Vì vậy, trình bày nó như đầu ra đầy đủ của engine là quá mức.

Lượt này đã xử lý **181 gamebook NBA mùa thường riêng biệt**, tương ứng **200 quan sát đội–trận của 10 đội**, từ 08/11 đến 23/12. Có đủ FT, HT thực tế, Q1–Q4, OT, box và phút cầu thủ. **200/200 FT và 70/70 HT đã có ở bản cũ khớp nguồn chính thức**; đã bổ sung 130 HT còn thiếu. Kiểm tra ngày, đội, tổng hiệp, điểm cầu thủ và counts không có lỗi cứng. 15 bản ghi gamebook trùng giữa các nhóm nghiên cứu đã được khử trùng; không phát hiện xung đột dữ liệu. Cảnh báo làm tròn phút vài giây được giữ riêng.

Ngoài ra có năm H2H chính thức cho mỗi cặp và gamebook Cup BOS–SAS để kiểm tra workload. Cup không được đưa vào mẫu sức mạnh mùa thường nhưng không bị bỏ khỏi lịch vận động. Hồ sơ nguồn, hash, giờ tải, dữ liệu và nhận định của cả 20 thị trường nằm trong các JSON R3 đi kèm.

Các mốc điểm ở dưới là **đối chứng A1 đã mô tả trong C1**:

`Điểm H ở cửa sổ n = (PF của H + PA của A)/2`; tính tương tự cho A, rồi lấy trung bình hai cửa sổ 7 và 20. HT dùng tỷ số HT thật. Vì cửa sổ chồng lấn, bảy trận mới chiếm tổng trọng số 67,5%, 13 trận cũ chiếm 32,5%; không coi hai cửa sổ là hai bằng chứng độc lập.

Từ box Q1–Q4, possessions được ước tính bằng `FGA + 0.44×FTA − ORB + team turnovers`, sau đó lấy trung bình hai phía. Đây là proxy, không phải NBA official Pace/ORtg và chưa điều chỉnh sức mạnh đối thủ. `team turnovers` lấy đúng dòng TOT TO, có thể khác tổng turnover cá nhân.

**B00–B08 đã được rà soát thủ công với độ phủ ghi rõ.** Phần chưa có gồm mô hình lineup/possession đã fit, hiệu chỉnh chất lượng đối thủ, giá trị chấn thương đã ước lượng, phân loại clutch/garbage từ PBP, residual calibration và xác suất. Không dùng trọng số 45/25/20/10, không tự cộng trừ PPG người vắng, không tự nhận đã chạy toàn bộ Champion/C1 tự động.

## 3. M01 — New York Knicks vs San Antonio Spurs

**Giờ dự kiến: 00:00 ngày 26/12 VN.** Mốc đối chứng FT **NYK105,69–SAS110,47**, tổng216,15; HT **51,85–54,75**, tổng106,60. Đây là mốc mô tả, chưa phải điểm dự báo đã hiệu chỉnh rotation.

### B01 — Phong độ và chất lượng số liệu

NYK7 ghi/nhận **108,29/109,86** điểm, gần như không khác 13 trận trước **108,62/109,69**. SAS7 ghi/nhận **108,86/101,71**, so với **115,85/105,62** của 13 trận trước: SAS giảm cả điểm ghi và điểm nhận, không chỉ có câu chuyện “đang thắng nhiều”.

Proxy 48 phút ở mẫu7: NYK pace97,81, ORtg110,71, DRtg112,31; SAS pace99,29, ORtg107,62, DRtg101,14. Dữ liệu hỗ trợ việc xem phòng ngự gần đây của SAS là yếu tố đáng chú ý. Tuy vậy, chưa có điều chỉnh đối thủ nên không đổi các số này thành xác suất cover.

### B02/B03/B06 — Nhân sự, rotation và tải vận động

Báo cáo 23:30: **Clarkson Available; McBride/Shamet/Diawara OUT. SAS thiếu Fox/Keldon/Quaintance.** Fox và Keldon vắng cả bảy trận gần đây, đã nằm trong baseline; trừ thêm ảnh hưởng vắng họ sẽ tính trùng. Clarkson cũng vắng cả bảy trận nhưng nay có thể trở lại, tạo thay đổi mới ở bench NYK với giới hạn phút chưa xác minh.

Brunson vắng 21/12, trở lại 23/12 chơi **37:33**. Hart chơi40:37, Bridges40:02, Towns38:26 ở trận mới nhất. SAS có Wembanyama/Vassell cùng trở lại ngày23 sau khi nghỉ/vắng ngày21. Vì vậy cả hai mẫu đều trộn đội hình khác nhau. Hai đội có một ngày nghỉ lịch; SAS vừa thi đấu tại Brooklyn nên không được dựng một chuyến đi dài từ San Antonio để cộng bất lợi di chuyển.

Mike Brown và Mitch Johnson được đối chiếu với hồ sơ hiện tại. Box cho biết phân bổ phút và shot profile; chưa đủ để khẳng định HLV chủ động giảm nhịp hay thay đổi chiến thuật chỉ từ điểm từng hiệp.

### B04/B05 — Diễn biến thống nhất và H2H

NYK thua Utah114–127: Q **23–30,36–35,31–38,24–24**; HT59–65, chênh lệch xấu thêm trong Q3. SAS thắng Brooklyn94–90: Q **9–21,35–15,24–26,26–28**; từ bị dẫn12 sau Q1 chuyển sang dẫn8 ở HT. SAS chỉ3/23FG trong Q1 trận đó; không nên coi một hiệp lạnh ném là đặc tính ổn định.

Năm H2H gần nhất đều thuộc Finals tháng6: NYK thắng FT4/5, tổng FT trung bình206,4, HT107,2. SAS dẫn HT trung bình5,6 nhưng riêng một trận dẫn27 kéo số này lên mạnh; bỏ riêng trận đó trong phép kiểm độ nhạy thì còn0,25. Fox xuất phát cả năm H2H, khác hiện tại. H2H chỉ là bối cảnh, không nâng tín nhiệm cho cửa SAS.

### B07/B08 — Đánh giá đủ bốn thị trường

| Thị trường và giá HK | Mốc7 / mốc20 | Kết luận |
|---|---|---|
| FT214: Tài0.96 / Xỉu0.96 | Tổng214,36 /217,95 | Nghiêng Tài rất nhẹ; mẫu7 chỉ cao hơn0,36. Bỏ OT riêng cho mốc gộp214,67, sát line. |
| FT NYK+5@0.93 / SAS−5@1.01 | SAS hơn4,36 /5,20 | Hai cửa sổ hai phía line; mẫu đúng sân SAS hơn5,05, cũng sát. |
| HT108.5: Tài0.94 / Xỉu0.98 | Tổng104,86 /108,35 | Xỉu bị mẫu đúng sân111,825 phản bác. Bỏ ưu tiên mã cũ. |
| HT NYK+2.5@0.99 / SAS−2.5@0.95 | SAS hơn3,14 /2,65 | Mẫu đúng sân SAS hơn4,00 cùng hướng; chỉ nghiêng nhẹ vì đệm20 còn0,15. |

**R3 chọn SAS−2.5 HT ở mức yếu, không vào D1.** Lý do đổi là phản chứng sân làm Xỉu kém bền hơn handicap. Nếu NYK trở lại rotation đầy đủ hơn và Clarkson hỗ trợ bench, khoảng đệm rất nhỏ của SAS dễ biến mất. Không có cơ sở gọi đây là một mã mạnh.

## 4. M02 — Boston Celtics vs Miami Heat

**Giờ dự kiến: 02:30 ngày26/12 VN.** Mốc FT **116,05–112,40**, tổng228,45; HT **57,11–56,79**, tổng113,89.

### B01/B02/B03 — Phân biệt đầu trận và cuối trận

Boston thắng7/7 cửa sổ gần, thực tế chuỗi mùa thường là10 trận. PF tăng từ108,46 ở 13 trận trước lên121,14 ở bảy trận mới; PA cũng tăng từ101,92 lên109,57. Miami giảm PF từ122,15 xuống115,57, PA gần như giữ114,08→115,57.

Điểm đáng dùng cho chọn thị trường: **Miami HT gần như không đổi**, từ61,77/55,08 ở 13 trận trước sang61,57/55,00 ở bảy trận mới. Trong khi Q4 mẫu7 của Miami là **26–33**. Do đó suy giảm FT không tự động phủ định Miami ở HT.

Wiggins Available; Boston thiếu Amari Williams. Mẫu năm trận Boston chứa nghỉ luân phiên: Tatum, White, George, Queta mỗi người chỉ ra sân4/5. Miami có Giannis/Bam đủ5/5, trung bình khoảng30,75/34,45 phút mỗi lần ra sân. Các trụ cột Boston không bị báo OUT trong bản hiện tại, nhưng lineup chưa được xác nhận. Khả năng họ trở lại sau những trận nghỉ luân phiên là phản chứng đối với MIA+3.5.

Không suy “25 phút ở trận thua cách biệt” thành giới hạn phút y tế của Giannis. Vai trò Giannis/Bam và rotation hiện tại được xem xét theo box; chưa có mô hình matchup theo lineup để lượng hóa lợi thế vị trí.

### B04/B05/B06 — OT, diễn biến và H2H

Boston thắng Portland107–104 sau OT, nhưng HT bị dẫn40–51 và 48 phút chỉ90–90. Mốc tổng gộp7/20 sau khi tách OT là **226,96**, so với228,45 khi giữ FT. Khoảng chênh này đủ đưa mốc sang phía kia của line227, vì vậy FT Tài không bền.

Miami thua Chicago110–143, HT55–64; Chicago ném ba21/41 và thắng Q4 44–27. Đây là một trận ném rất tốt của đối thủ và thua sâu cuối trận, không phải bằng chứng rằng Miami sẽ lặp lại cùng hiệu suất phòng ngự ở HT hôm nay.

Boston thắng FT4/5 H2H gần nhất, nhưng đó là các roster cũ. Không dùng Brown ở Boston trong quá khứ để mô tả đội hiện có George, cũng không bỏ Giannis khỏi Miami hiện tại. Boston vừa có OT nhưng có ngày nghỉ lịch; không tự trừ điểm vì mệt.

| Thị trường và giá HK | Mốc7 / mốc20 | Kết luận |
|---|---|---|
| FT227: Tài0.95 / Xỉu0.99 | Tổng230,93 /225,98 | Hai phía line; độ nhạy OT làm Tài kém bền. |
| FT BOS−6.5@0.97 / MIA+6.5@0.97 | BOS hơn5,79 /1,53 | Nghiêng MIA theo mẫu chung, nhưng đúng sân BOS hơn6,59; không ưu tiên. |
| HT117: Tài0.99 / Xỉu0.92 | Tổng115,29 /112,50 | Nghiêng Xỉu; last5 lại117,60 nên chỉ phương án phụ. |
| HT BOS−3.5@0.99 / MIA+3.5@0.95 | BOS hơn0,29 /0,35 | Giữ MIA+3.5. Mẫu đúng sân BOS hơn2,25, còn đệm1,25 cho MIA. |

**M02 giữ Miami+3.5 HT.** Hướng này cùng phía ở các cửa sổ5/7/20 và mẫu sân, đồng thời tránh kéo kết luận HT sang phần Q4 đang yếu của Miami. Các cửa sổ chồng lấn không tạo nhiều “phiếu độc lập”; Boston ra sân với đầy đủ trụ cột vẫn là kịch bản có thể làm nhận định sai; đây chưa phải lineup đã xác nhận.

## 5. M03 — Los Angeles Lakers vs Philadelphia 76ers

**Giờ dự kiến: 05:00 ngày26/12 VN.** Mốc FT **115,42–109,07**, tổng224,49; HT **60,48–56,64**, tổng117,12.

### B01/B02/B03 — Tấn công Philadelphia giảm, roster đang chuyển trạng thái

Philadelphia7 chỉ ghi **99,43** điểm so với **116,77** ở 13 trận trước; PA là115,29 so với115,23. Sự sa sút gần đây chủ yếu nằm ở đầu tấn công. Tuy nhiên đây không phải nền ổn định để bê nguyên sang trận tới.

**Luka/Embiid OUT; LeBron/Bona Probable; Grimes/Thiero Available.** Luka có mặt4/7,16/20; Reaves7/7 nhưng14/20. Brown chỉ3/7, vừa trở lại với tải25:22→31:50→31:18. LeBron vắng trận mới nhất nhưng có mặt6/7; Embiid có mặt5/7. Vì vậy không quy toàn bộ99,43PPG của PHI cho Embiid vắng, cũng không coi PHI hôm nay giống hệt trận thua Houston thiếu cả LeBron.

Reaves/Kessler/Grimes đều có rotation thực tế gần đây; những phút họ đã chơi giúp mô tả phương án thay thế, nhưng không chứng minh họ bù trọn giá trị Luka. Ba trận gần không Luka có FT114,67/109,67, HT60,00/59,67. Đối thủ và sân khác nhau nên không kết luận Lakers tốt hơn khi không Luka.

### B04/B05/B06 — Phản chứng khiến chuyển HT sang FT

Lakers thua Denver110–132: HT58–71, chênh lệch tiếp tục xấu trong Q3 rồi thu hẹp Q4. PHI thua Houston97–124: HT47–65, Q **20/27/20/30**. Houston ném ba17/33, trong khi LeBron/Embiid đều không thi đấu. Không coi kết quả một trận đó là giá trị chắc chắn của PHI với LeBron có khả năng trở lại.

Quan trọng hơn: trong20 trận, mẫu đúng sân gồm **LAL8 sân nhà / PHI8 sân khách**. Mốc **FT LAL hơn2,375**, nhưng **HT PHI hơn1,5625**. Lakers chỉ dẫn HT2/8 trận sân nhà, hòa một. Đây là phản chứng cụ thể đủ mạnh để bỏ ưu tiên LAL−0.5 HT cũ.

Lakers thắng FT4/5 H2H, nhưng ba trận thuộc2024/2025 và LeBron hiện ở PHI. H2H cũ không sửa được vấn đề tính đại diện của mẫu HT. PHI chuyển từ lịch sân nhà sang Los Angeles; không có lịch bay hoặc số giờ nghỉ chính xác để gán hệ số di chuyển.

| Thị trường và giá HK | Mốc7 / mốc20 | Kết luận |
|---|---|---|
| FT220: Tài0.96 / Xỉu0.98 | Tổng222,93 /226,05 | Nghiêng Tài theo mẫu chung; kiểm mẫu không Luka với PHI7 lại219,52, nên hạ. |
| FT LAL−1@1.03 / PHI+1@0.90 | LAL hơn8,79 /3,90 | Đúng sân vẫn LAL hơn2,38; ưu tiên paper mới. |
| HT115: Tài0.98 / Xỉu0.94 | Tổng117,71 /116,53 | Nghiêng Tài, đúng sân117,44; phương án phụ sát FT handicap về chỉ số mô tả. |
| HT LAL−0.5@0.98 / PHI+0.5@0.96 | LAL hơn5,00 /2,68 | Đúng sân đảo sang PHI+1,56; bỏ mã chính cũ. |

**M03 chuyển sang LAL−1 FT.** Chỉ số mô tả FT handicap0,24774 và HT Tài0,24731 gần như ngang nhau; không dùng một thứ hạng rất sát để tuyên bố FT vượt trội. Lý do ưu tiên FT còn nằm ở phản chứng HT theo sân và độ nhạy của total với roster. Nếu LeBron trở lại và Brown tiếp tục hồi phục tải, sức tấn công PHI có thể khác đáng kể mẫu7; vì vậy vẫn là U.

## 6. M04 — Minnesota Timberwolves vs Oklahoma City Thunder

**Giờ dự kiến: 08:00 ngày26/12 VN.** Mốc FT **113,47–113,46**, tổng226,93; HT **57,07–55,89**, tổng112,96.

### B01/B02/B03 — Tách vắng dài hạn khỏi thay đổi mới

MIN7 margin−0,43 so với+7,77 ở 13 trận trước; OKC7+4,86 so với−3,23 trước đó. Đây là thay đổi phong độ cần xem, nhưng lịch đối thủ chưa được hiệu chỉnh nên không thể chỉ lấy chuỗi7 rồi kết luận sức mạnh ổn định đã đảo hoàn toàn.

**Kuminga/DiVincenzo Q; Edwards/Hyland/Beringer/Shannon OUT. OKC thiếu Holmgren, Jalen/Jaylin Williams, Wallace, Mitchell, Sorber.** Edwards/DiVincenzo và Holmgren/Jalen Williams/Wallace đều0 lần ra sân trong20 trận: không trừ thêm “thiệt hại mới” khỏi baseline.

Ngược lại Kuminga ra sân19/20 và đủ5 trận gần, hiệnQ; Hyland vừa chơi18:40 hôm23 nhưng nayOUT. Đây là các thay đổi mới có tác động đến tính đại diện. Ball/Kuminga/Gobert gần đây chơi khoảng33–34 phút mỗi lần ra sân; SGA34,66, Hartenstein31,52 ở4/5, Aday Mara28,61 ở5/5. Không lấy một danh sách tên chấn thương dài để mặc định đội nào bất lợi hơn mà bỏ vai trò đã thể hiện.

### B04/B05/B06 — Vì sao ưu tiên FT hơn HT

MIN thua riêng **Q4 cả7/7 trận gần nhất**, trung bình25,29–31,29. HT trung bình vẫn+3,57 nhưng nửa sau−4,00; OKC Q4 trung bình+1,86. Dữ liệu này ủng hộ phân biệt cửa FT với HT. Chưa phân loại clutch/garbage từ PBP nên không khẳng định tất cả sự sa sút đều là lỗi HLV hay thể lực.

H2H gần nhất25/11: MIN thắng113–106 dù HT bị dẫn47–53. Đó là phản chứng thực tế cho việc suy “OKC dẫn đầu thì chắc giữ đến cuối”. Tổng FT trung bình năm H2H221,8 cũng không nâng hướng Tài. Một H2H nằm trong cửa sổ20 phải được nhận diện là dữ liệu trùng, không cộng thêm một bằng chứng độc lập.

Mẫu đúng sân **MIN12 nhà / OKC12 khách** cho FT MIN hơn1,58 và HT hơn0,58. Hai đội có ngày nghỉ lịch sau các chuyến thi đấu23/12; chưa có giờ bay để tính chính xác workload theo giờ.

| Thị trường và giá HK | Mốc7 / mốc20 | Kết luận |
|---|---|---|
| FT223.5: Tài0.96 / Xỉu0.98 | Tổng228,21 /225,65 | Nghiêng Tài; đúng sân224,67 chỉ còn đệm1,17, xếp sau handicap. |
| FT MIN−4.5@0.95 / OKC+4.5@0.99 | OKC hơn2,64 / MIN hơn2,65 | Cả hai vẫn hỗ trợ OKC+4.5; giữ. |
| HT113.5: Tài0.94 / Xỉu0.98 | Tổng113,57 /112,35 | Hai phía line; bỏ đồng thuận Tài của HT7/5 cũ. |
| HT MIN−2.5@0.96 / OKC+2.5@0.98 | MIN hơn0,71 /1,65 | Nghiêng OKC, nhưng đệm nhỏ hơn FT. |

**M04 giữ OKC+4.5 FT.** Phản chứng lớn vẫn là mẫu13 trận cũ cho MIN hơn5,5, đủ thắng chấp4,5; việc hồi phục rotation hoặc thay đổi diễn biến Q4 có thể làm lựa chọn sai. Không xóa phản chứng này vì gần đây OKC trông tốt hơn.

## 7. M05 — Golden State Warriors vs Denver Nuggets

**Giờ dự kiến: 10:30 ngày26/12 VN.** Mốc FT **114,24–117,60**, tổng231,84; HT **54,18–58,94**, tổng113,13.

### B01/B02/B03 — Đứt mẫu theo sân và giao dịch

GSW thua HT7/7 gần nhất nhưng **6/7 là sân khách**. Trong20 trận, GSW chỉ có7 trận nhà; ghép đúng sân với13 trận khách Denver cho **HT GSW hơn3,29**, ngược với mốc chung Denver hơn4,76. Không được mang nguyên chuỗi sân khách của GSW sang sân nhà để nâng Denver HT.

**Curry Q, Green Probable; Butler/Melton/Moody/Porzingis OUT. Denver thiếu DeRozan/Brazile/Spencer Jones.** Curry chỉ5/7 và9/20 lần xuất hiện; Green3/7 và14/20. Mẫu20 chứa11 trận không Curry, vì vậy tình trạng hiện tại chưa giải quyết thì không thể nâng một mốc trung bình thành dự báo chắc.

Ngày16/12, Denver giao dịch với **Clippers**: nhận Hachimura/Dunn/Jones, gửi Gordon/Nnaji chiều ngược. Có bốn trận sau thông báo giao dịch, nhưng bộ ba mới chỉ thi đấu ở ba trận19/21/23 gặpLAL–LAC–LAL; trận17/12 họ còn được ghi Trade Pending. Ba trận có bộ ba mới cho FT trung bình121,33–104, HT64–55. Mẫu nhỏ và lặp đối thủ; không quy toàn bộ cải thiện cho giao dịch, cũng không áp lịch sử cũ như roster chưa đổi.

DeRozan có mặt5/5 trận gần nhưng chỉ6:18 trận23, hiệnOUT. GSW Butler/Moody/Porzingis0/20, đã nằm trong nền gần; Melton vắng trọnlast5. Các loại vắng này không được tính như nhau.

### B04/B05/B06 — Ném nóng, thu hẹp Q4 và tính đại diện

Denver thắng Lakers132–110, HT71–58; Murray39 điểm,8/12 ba điểm, cả đội22/47. GSW thua Clippers109–114, HT46–58, rồi thắng Q4 37–25 để thu hẹp. Một đêm Denver ném nóng và một Q4 hồi điểm của GSW đều cần giữ trong diễn biến cả trận, không tách thành quy luật mới.

GSW thắng hai H2H mùa này, nhưng cả hai xảy ra trước giao dịch Denver. Mẫu năm H2H có roster khác và trùng một phần với lịch20. Hai đội vừa thi đấu ở Los Angeles trước trận tại San Francisco; không tự gán một hành trình hoặc bất lợi múi giờ không có chứng cứ.

| Thị trường và giá HK | Mốc7 / mốc20 | Kết luận |
|---|---|---|
| FT235: Tài0.99 / Xỉu0.95 | Tổng235,50 /228,18 | Mốcgộp nghiêng Xỉu nhưng hai cửa sổ trái phía; không gọi đồng thuận. |
| FT GSW+5@1.00 / DEN−5@0.94 | DEN hơn4,64 /2,08 | GSW+5 là hướng tạm; mẫu7 chỉ còn đệm0,36, CurryQ. |
| HT114.5: Tài0.99 / Xỉu0.92 | Tổng115,43 /110,83 | Hai phía line; không ưu tiên. |
| HT GSW+2.5@0.98 / DEN−2.5@0.96 | DEN hơn7,00 /2,525 | Mẫu20 chỉ dư0,025; đúng sân đảo hướng. Bỏ ưu tiên DenverHT. |

**M05 là GSW+5 FT ở mức tạm, ngoài D1.** Điểm sửa quan trọng là hạ Denver HT khỏi vị trí mạnh nhất trước đây. Chỉ số mô tả DenverHT giảm từ0,7691 của HT7/5 xuống0,00427 với HT7/20; đó không phải xác suất. Curry vắng hoặc hạn chế đáng kể sẽ làm giả định GSW thay đổi, cần revision mới, không tự đảo cửa bằng một hệ số chấn thương chưa fit.

## 8. Nhóm mô phỏng, quy tắc lưu và hậu kiểm

**B014-R3-D1 = MIA+3.5 HT @0.95 × LAL−1 FT @1.03 × OKC+4.5 FT @0.99.** Ba trận khác nhau, đúng giới hạn một nhóm cho năm trận. Nếu cả ba thắng, tích giá decimal là **1,95×2,03×1,99 = 7,877415**; đây là tích giá, không phải xác suất hay bằng chứng EV dương. Lakers thắng đúng một điểm ở−1 là PUSH theo giả định chấm thông thường.

Giá được giữ đúng bản người dùng gửi. Chưa xác minh nhà cái, giờ chụp hoặc quy tắc OT của nhà cái; không gọi đây là giá mở cửa, closing odds hay biến động dòng tiền. FT gồm OT là giả định phục vụ hậu kiểm; HT chỉ Q1+Q2. Không tạo tiền cược thực tế.

R1 và R2 cùng nhóm B014-D1 cũ được giữ nguyên. R3 có mã và timestamp riêng. P14 sẽ so sánh bộ gốc R1+R2 với R3 theo từng phiên bản, không gộp hai lần cùng trận vào một tỷ lệ thắng. Sổ chính không thay đổi vì bản phân tích này.

Quy tắc thao tác giữ nguyên: **người dùng gửi đủ kèo thì tự phân tích đủ danh sách**. Cửa sổ180 phút và phần mở rộng30 phút chỉ dùng cho lệnh tìm trận khi người dùng nói “phân tích” mà chưa gửi kèo; không dùng để loại trận trong danh sách đã gửi.

## Nguồn và dữ liệu

- [NBA injury report 11:30 ET,25/12/2026](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-25_11_30AM.pdf), đã tải và so với11:15; các trạng thái không đổi.
- [Lịch/định danh NYK–SAS](https://www.nba.com/game/sas-vs-nyk-0022600010).
- Gamebook chính thức mẫu mới nhất: [UTA–NYK](https://statsdmz.nba.com/pdfs/20261223/20261223_UTANYK_book.pdf), [SAS–BKN](https://statsdmz.nba.com/pdfs/20261223/20261223_SASBKN_book.pdf), [POR–BOS](https://statsdmz.nba.com/pdfs/20261223/20261223_PORBOS_book.pdf), [CHI–MIA](https://statsdmz.nba.com/pdfs/20261223/20261223_CHIMIA_book.pdf), [DEN–LAL](https://statsdmz.nba.com/pdfs/20261223/20261223_DENLAL_book.pdf), [HOU–PHI](https://statsdmz.nba.com/pdfs/20261223/20261223_HOUPHI_book.pdf), [MIN–MIL](https://statsdmz.nba.com/pdfs/20261223/20261223_MINMIL_book.pdf), [OKC–NOP](https://statsdmz.nba.com/pdfs/20261223/20261223_OKCNOP_book.pdf), [GSW–LAC](https://statsdmz.nba.com/pdfs/20261223/20261223_GSWLAC_book.pdf).
- [Thông báo giao dịch của Denver](https://www.nba.com/nuggets/news/nuggets-acquire-rui-hachimura-derrick-jones-jr-and-kris-dunn) và [Clippers](https://www.nba.com/clippers/news/clippers-acquire-gordon-nnaji-and-draft-capital-from-denver).
- Toàn bộ181 URL gamebook, giờ lấy và hash nằm trong `R3-primary-evidence.json`; box số liệu đầy đủ trong hai tệp `R3-primary-boxes-*`; 25 H2H, Cup và nhân sự trong `R3-context-evidence.json`; toàn bộ phép tính20 thị trường, phản chứng và quyết định trong `R3-engine-reanalysis.json`.
