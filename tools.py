from langchain_core.tools import tool
import re
import unicodedata

# ============================================================
# MOCK DATA - Dữ liệu giả lập hệ thống du lịch
# Lưu ý: Giá cả có logic (ví dụ: hạng cao đắt hơn)
# Sinh viên cần đọc hiểu data để debug test cases.
# ============================================================

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1450000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2800000, "class": "business"},
        {"airline": "VietJet Air", "departure": "08:30", "arrival": "09:50", "price": 890000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "11:00", "arrival": "12:20", "price": 1200000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2100000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "10:00", "arrival": "12:15", "price": 1350000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "16:00", "arrival": "18:15", "price": 1100000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1600000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "07:30", "arrival": "09:40", "price": 950000, "class": "economy"},
        {"airline": "Bamboo Airways", "departure": "12:00", "arrival": "14:10", "price": 1300000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3200000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1300000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "13:00", "arrival": "14:20", "price": 780000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1100000, "class": "economy"},
        {"airline": "VietJet Air", "departure": "15:00", "arrival": "16:00", "price": 650000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury", "stars": 5, "price_per_night": 1800000, "area": "Mỹ Khê", "rating": 4.5},
        {"name": "Sala Danang Beach", "stars": 4, "price_per_night": 1200000, "area": "Mỹ Khê", "rating": 4.3},
        {"name": "Fivitel Danang", "stars": 3, "price_per_night": 650000, "area": "Sơn Trà", "rating": 4.1},
        {"name": "Memory Hostel", "stars": 2, "price_per_night": 250000, "area": "Hải Châu", "rating": 4.6},
        {"name": "Christina's Homestay", "stars": 2, "price_per_night": 350000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort", "stars": 5, "price_per_night": 3500000, "area": "Bãi Dài", "rating": 4.4},
        {"name": "Sol by Meliá", "stars": 4, "price_per_night": 1500000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort", "stars": 3, "price_per_night": 800000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel", "stars": 2, "price_per_night": 200000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel", "stars": 5, "price_per_night": 2800000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central", "stars": 4, "price_per_night": 1400000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel", "stars": 3, "price_per_night": 550000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room", "stars": 2, "price_per_night": 180000, "area": "Quận 1", "rating": 4.6},
    ],
}


def _format_vnd(amount: int) -> str:
    return f"{amount:,}".replace(",", ".") + " VND"


def _normalize_city_name(name: str) -> str:
    compact = " ".join(name.strip().split()).lower()
    without_marks = "".join(
        ch
        for ch in unicodedata.normalize("NFD", compact)
        if unicodedata.category(ch) != "Mn"
    )
    return without_marks.replace("đ", "d")


def _find_city_key(city: str, db_keys) -> str | None:
    normalized = _normalize_city_name(city)
    for key in db_keys:
        if _normalize_city_name(key) == normalized:
            return key
    return None


# ============================================================
# TOOL 1: SEARCH FLIGHTS
# ============================================================

@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.

    Tham số:
    - origin: thành phố khởi hành (ví dụ: 'Hà Nội', 'Hồ Chí Minh')
    - destination: thành phố đến (ví dụ: 'Đà Nẵng', 'Phú Quốc')

    Trả về:
    - Danh sách chuyến bay với hãng, giờ bay, giá vé.
    - Nếu không tìm thấy thì trả thông báo.
    """
    try:
        all_cities = {city for route in FLIGHTS_DB.keys() for city in route}
        origin_key = _find_city_key(origin, all_cities)
        destination_key = _find_city_key(destination, all_cities)

        if not origin_key or not destination_key:
            return (
                "Không tìm thấy thành phố hợp lệ trong hệ thống.\n"
                f"- origin nhận được: {origin}\n"
                f"- destination nhận được: {destination}"
            )

        direct_key = (origin_key, destination_key)
        reverse_key = (destination_key, origin_key)

        flights = FLIGHTS_DB.get(direct_key)
        used_reverse_lookup = False

        # Nếu không có chiều đi trực tiếp thì thử tra ngược chiều.
        if flights is None:
            flights = FLIGHTS_DB.get(reverse_key)
            used_reverse_lookup = flights is not None

        if not flights:
            return f"Không tìm thấy chuyến bay cho tuyến {origin_key} -> {destination_key}."

        sorted_flights = sorted(flights, key=lambda x: (x["price"], x["departure"]))
        cheapest = sorted_flights[0]

        lines = [f"Tuyến yêu cầu: {origin_key} -> {destination_key}"]
        if used_reverse_lookup:
            lines.append(
                "Lưu ý: Không có dữ liệu chiều đi trực tiếp, đang hiển thị kết quả tuyến ngược để tham khảo."
            )

        lines.append("Danh sách chuyến bay (sắp xếp theo giá tăng dần):")
        for idx, flight in enumerate(sorted_flights, start=1):
            lines.append(
                f"{idx}. {flight['airline']} | {flight['departure']}-{flight['arrival']} | "
                f"{flight['class']} | {_format_vnd(flight['price'])}"
            )

        # Chuỗi gợi ý để LLM đưa thẳng vào calculate_budget.
        lines.append(f"Gợi ý expense cho budget: ve_may_bay:{cheapest['price']}")
        lines.append(
            f"Giá vé thấp nhất để tính ngân sách tiếp theo: {_format_vnd(cheapest['price'])}"
        )
        return "\n".join(lines)
    except Exception as exc:
        return f"Lỗi hệ thống khi tìm chuyến bay: {exc}"


# ============================================================
# TOOL 2: SEARCH HOTELS
# ============================================================

@tool
def search_hotels(city: str, max_price_per_night: int = 99999999) -> str:
    """
    Tìm kiếm khách sạn tại một thành phố.

    Tham số:
    - city: tên thành phố
    - max_price_per_night: giá tối đa mỗi đêm

    Trả về:
    - Danh sách khách sạn phù hợp
    - Nếu không có thì thông báo lỗi
    """
    try:
        city_key = _find_city_key(city, HOTELS_DB.keys())
        if city_key is None:
            return f"Không tìm thấy dữ liệu khách sạn tại thành phố '{city}'."

        if max_price_per_night <= 0:
            return "max_price_per_night phải là số dương."

        hotels = HOTELS_DB.get(city_key, [])
        if not hotels:
            return f"Thành phố {city_key} hiện chưa có dữ liệu khách sạn."

        # Lọc theo ngân sách mỗi đêm.
        filtered = [h for h in hotels if h["price_per_night"] <= max_price_per_night]
        if not filtered:
            return (
                f"Không có khách sạn nào tại {city_key} với giá <= {_format_vnd(max_price_per_night)}.\n"
                "Bạn có thể tăng max_price_per_night để mở rộng lựa chọn."
            )

        # Sắp xếp: giá tăng dần, sau đó rating giảm dần, sau đó số sao giảm dần.
        filtered_sorted = sorted(
            filtered,
            key=lambda h: (h["price_per_night"], -h["rating"], -h["stars"]),
        )

        lines = [
            f"Khách sạn tại {city_key} (lọc giá <= {_format_vnd(max_price_per_night)}):",
            "Sắp xếp theo: giá tăng dần -> rating giảm dần -> sao giảm dần",
        ]
        for idx, hotel in enumerate(filtered_sorted, start=1):
            lines.append(
                f"{idx}. {hotel['name']} | {hotel['stars']}* | {hotel['area']} | "
                f"rating {hotel['rating']} | {_format_vnd(hotel['price_per_night'])}/đêm"
            )

        min_hotel = filtered_sorted[0]["price_per_night"]
        lines.append(f"Gợi ý expense budget (1 đêm tối thiểu): khach_san_1_dem:{min_hotel}")
        return "\n".join(lines)
    except Exception as exc:
        return f"Lỗi hệ thống khi tìm khách sạn: {exc}"


# ============================================================
# TOOL 3: CALCULATE BUDGET
# ============================================================

@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính toán ngân sách còn lại.

    Tham số:
    - total_budget: tổng ngân sách
    - expenses: 'tên:giá, tên:giá'

    Trả về:
    - Bảng chi phí
    - Số tiền còn lại
    - Nếu vượt ngân sách thì cảnh báo
    """
    try:
        if total_budget <= 0:
            return "total_budget phải là số dương."

        raw = expenses.strip()
        if not raw:
            return "expenses rỗng. Định dạng đúng: 'ten:gia, ten:gia'."

        items = [item.strip() for item in raw.split(",") if item.strip()]
        if not items:
            return "Không đọc được khoản chi phí nào trong expenses."

        parsed_expenses: list[tuple[str, int]] = []
        errors: list[str] = []

        for idx, item in enumerate(items, start=1):
            if ":" not in item:
                errors.append(f"Mục {idx} sai định dạng (thiếu ':'): '{item}'")
                continue

            name, amount_text = item.split(":", 1)
            name = name.strip()
            amount_text = amount_text.strip()

            if not name:
                errors.append(f"Mục {idx} sai định dạng (tên chi phí rỗng): '{item}'")
                continue

            # Hỗ trợ các kiểu 1200000, 1.200.000, 1,200,000, 1200000 VND.
            normalized_amount = re.sub(r"[^\d-]", "", amount_text)
            if not re.fullmatch(r"-?\d+", normalized_amount or ""):
                errors.append(f"Mục {idx} sai số tiền: '{item}'")
                continue

            amount = int(normalized_amount)
            if amount < 0:
                errors.append(f"Mục {idx} có giá trị âm không hợp lệ: '{item}'")
                continue

            parsed_expenses.append((name, amount))

        if errors:
            return "Lỗi định dạng expenses:\n- " + "\n- ".join(errors)

        total_expense = sum(amount for _, amount in parsed_expenses)
        remaining = total_budget - total_expense

        lines = [f"Tổng ngân sách: {_format_vnd(total_budget)}", "Bảng chi phí:"]
        for idx, (name, amount) in enumerate(parsed_expenses, start=1):
            lines.append(f"{idx}. {name}: {_format_vnd(amount)}")

        lines.append(f"Tổng đã chi: {_format_vnd(total_expense)}")
        lines.append(
            f"Còn lại: {_format_vnd(abs(remaining)) if remaining < 0 else _format_vnd(remaining)}"
        )

        if remaining < 0:
            lines.append("Cảnh báo: Vượt ngân sách. Nên chọn vé/khách sạn rẻ hơn.")
        else:
            # Gợi ý giới hạn giá khách sạn mỗi đêm để nối với search_hotels.
            lines.append(f"Gợi ý max_price_per_night cho search_hotels: {remaining}")

        return "\n".join(lines)
    except Exception as exc:
        return f"Lỗi hệ thống khi tính ngân sách: {exc}"
