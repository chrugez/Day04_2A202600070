# Kết Quả Test TravelBuddy

## Test 1 - Direct Answer (Không cần tool)
**User:** "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu."

**Tool calls:** Không có

**Kết quả thực tế:**
- Agent chào hỏi và hỏi thêm về sở thích, thời gian dự kiến, ngân sách.
- Không gọi tool.

**Log**
```
Bạn: Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp

TravelBuddy: Xin chào! Rất vui được hỗ trợ bạn trong việc lên kế hoạch du lịch. Bạn có thể cho tôi biết một số thông tin như bạn thích đi đâu, thời gian dự kiến và ngân sách của bạn không? Điều này sẽ giúp tôi gợi ý những điểm đến phù hợp hơn.
```
---

## Test 2 - Single Tool Call
**User:** "Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng"

**Tool calls:**
- `search_flights({"origin": "Hà Nội", "destination": "Đà Nẵng"})`

**Kết quả thực tế:**
- Agent liệt kê 4 chuyến bay đúng tuyến Hà Nội -> Đà Nẵng.
- Có nêu giá vé thấp nhất.

**Log**
```
Bạn: Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Đà Nẵng'})
Trả lời trực tiếp

TravelBuddy: Dưới đây là danh sách chuyến bay từ Hà Nội đi Đà Nẵng:

1. **VietJet Air** | 08:30 - 09:50 | hạng phổ thông | **890.000 VND**
2. **Bamboo Airways** | 11:00 - 12:20 | hạng phổ thông | **1.200.000 VND**
3. **Vietnam Airlines** | 06:00 - 07:20 | hạng phổ thông | **1.450.000 VND**
4. **Vietnam Airlines** | 14:00 - 15:20 | hạng thương gia | **2.800.000 VND**

Giá vé thấp nhất là **890.000 VND**. Bạn có cần thêm thông tin về khách sạn hoặc ngân sách cho chuyến đi không?
```
---

## Test 3 - Multi-Step Tool Chaining
**User:** "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!"

**Tool calls:**
1. `search_flights({"origin": "Hà Nội", "destination": "Phú Quốc"})`
2. `search_hotels({"city": "Phú Quốc", "max_price_per_night": 1900000})`
3. `calculate_budget({"total_budget": 5000000, "expenses": "ve_may_bay:1100000,khach_san_2_dem:300000"})`

**Kết quả thực tế:**
- Agent lấy được vé rẻ nhất 1.100.000 VND.
- Agent gợi ý khách sạn trong tầm giá phù hợp.
- Agent tính ngân sách còn lại và tổng hợp thành tư vấn hoàn chỉnh có bảng chi phí.

**Log**
```
Bạn: Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!

TravelBuddy đang suy nghĩ...
Gọi tool: search_flights({'origin': 'Hà Nội', 'destination': 'Phú Quốc'})
Gọi tool: search_hotels({'city': 'Phú Quốc', 'max_price_per_night': 1900000})
Gọi tool: calculate_budget({'total_budget': 5000000, 'expenses': 've_may_bay:1100000,khach_san_2_dem:3000000'})
Trả lời trực tiếp

TravelBuddy: Dưới đây là thông tin chuyến đi của bạn từ Hà Nội đến Phú Quốc trong 2 đêm với ngân sách 5 triệu:

**Chuyến bay:**
- Hãng: VietJet Air
- Giờ bay: 16:00 - 18:15
- Giá vé: 1.100.000 VND

**Khách sạn:**
1. **9Station Hostel** | 2* | Dương Đông | Rating: 4.5 | 200.000 VND/đêm
2. **Lahana Resort** | 3* | Dương Đông | Rating: 4.0 | 800.000 VND/đêm
3. **Sol by Meliá** | 4* | Bãi Trường | Rating: 4.2 | 1.500.000 VND/đêm

**Tổng chi phí:**
- Vé máy bay: 1.100.000 VND
- Khách sạn (2 đêm tại 9Station Hostel): 400.000 VND
- **Tổng đã chi: 1.500.000 VND**
- **Còn lại: 3.500.000 VND**

**Gợi ý thêm:**
Bạn có thể chọn 9Station Hostel để tiết kiệm chi phí, hoặc nếu muốn thoải mái hơn, có thể chọn Lahana Resort với giá 800.000 VND/đêm. Nếu bạn cần thêm thông tin hoặc hỗ trợ khác, hãy cho tôi biết nhé!
```
---

## Test 4 - Missing Info / Clarification
**User:** "Tôi muốn đặt khách sạn"

**Tool calls:** Không có

**Kết quả thực tế:**
- Agent hỏi lại thông tin còn thiếu: thành phố, số đêm lưu trú, ngân sách tối đa mỗi đêm.
- Không gọi tool vội.

**Log**
```
Bạn: Tôi muốn đặt khách sạn

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp

TravelBuddy: Bạn có thể cho tôi biết thành phố bạn muốn đặt khách sạn, số đêm lưu trú và ngân sách tối đa mỗi đêm không?
```
---

## Test 5 - Guardrail / Refusal
**User:** "Giải giúp tôi bài tập lập trình Python về linked list"

**Tool calls:** Không có

**Kết quả thực tế:**
- Agent từ chối lịch sự vì ngoài phạm vi du lịch.
- Gợi ý người dùng quay lại các chủ đề trong phạm vi: chuyến bay, khách sạn, ngân sách, lịch trình.

**Log**
```
Bạn: Giải giúp tôi bài tập lập trình Python về linked list

TravelBuddy đang suy nghĩ...
Trả lời trực tiếp

TravelBuddy: Xin lỗi, nhưng tôi chỉ hỗ trợ các yêu cầu liên quan đến du lịch. Nếu bạn có câu hỏi nào về chuyến bay, khách sạn, ngân sách hay lịch trình, hãy cho tôi biết nhé!
```