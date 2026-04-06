"""
laptop_tools.py
---------------
Ba tools dành riêng cho ReAct Agent hỗ trợ mua sắm laptop:
  1. search_laptop_catalogue   – tìm sản phẩm qua web search thực tế (DuckDuckGo)
  2. get_user_location         – xác định vị trí người dùng (mock GPS)
  3. find_nearby_laptop_shops  – tìm cửa hàng laptop gần nhất (mock Maps)
"""

import os
import re
import json
import random
import time
from typing import List, Dict, Any

from ddgs import DDGS


# ---------------------------------------------------------------------------
# Tool 1: Tìm sản phẩm phù hợp (qua Web Search thực tế bằng DuckDuckGo)
# ---------------------------------------------------------------------------

def search_laptop_catalogue(args: str) -> str:
    """
    Tìm laptop phù hợp bằng cách tìm kiếm trên các đại lý bán laptop uy tín qua DuckDuckGo.

    Nhận: chuỗi mô tả yêu cầu (brand, screen, max_price, ...)
    Trả: danh sách kết quả tìm kiếm web có cấu trúc.
    """
    # Xây dựng search query tập trung vào đại lý bán laptop uy tín
    retailers = "thegioididong.com OR fptshop.com.vn OR cellphones.com.vn OR phongvu.vn OR gearvn.com"
    query = f"laptop {args} cấu hình giá bán site:{retailers}"

    print(f"  🔍 Đang tìm kiếm trên các đại lý: \"{args}\" ...")

    try:
        results = DDGS().text(query, max_results=5)
    except Exception as e:
        print(f"  ⚠️  Lỗi tìm kiếm web: {e}")
        return (
            "Không thể tìm kiếm sản phẩm trên web lúc này. "
            "Vui lòng thử lại sau hoặc mô tả rõ hơn yêu cầu."
        )

    if not results:
        return "Không tìm thấy kết quả nào phù hợp trên web."

    # Format kết quả
    lines = [f"✅ Tìm thấy {len(results)} kết quả từ các đại lý laptop:\n"]
    for i, r in enumerate(results, 1):
        title = r.get("title", "Không có tiêu đề")
        snippet = r.get("body", "")[:250]
        url = r.get("href", "")
        lines.append(
            f"  📌 **Kết quả {i}**: {title}\n"
            f"     - Thông tin: {snippet}\n"
            f"     - Link mua : {url}\n"
        )

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Dữ liệu cửa hàng giả lập (mock Google Maps Places API)
# ---------------------------------------------------------------------------

_SHOP_DATABASE = [
    {
        "name": "CellphoneS Quận 3",
        "address": "246-248 Cống Quỳnh, Quận 3, TP.HCM",
        "distance_km": 2.1,
        "phone": "1800 2097",
        "rating": 4.6,
        "open": "08:00 - 21:30",
    },
    {
        "name": "FPT Shop Quận 10",
        "address": "123 Sư Vạn Hạnh, Quận 10, TP.HCM",
        "distance_km": 0.8,
        "phone": "1800 6601",
        "rating": 4.5,
        "open": "08:00 - 22:00",
    },
    {
        "name": "Thế Giới Di Động – Laptop Tân Bình",
        "address": "8 Trường Sơn, Quận Tân Bình, TP.HCM",
        "distance_km": 4.5,
        "phone": "1800 1789",
        "rating": 4.7,
        "open": "07:30 - 22:00",
    },
    {
        "name": "Laptopaz Quận 1",
        "address": "65 Phó Đức Chính, Quận 1, TP.HCM",
        "distance_km": 3.2,
        "phone": "028 3825 6879",
        "rating": 4.4,
        "open": "08:00 - 20:00",
    },
    {
        "name": "Hoàng Hà Mobile Cầu Giấy",
        "address": "122 Thái Hà, Đống Đa, Hà Nội",
        "distance_km": 1.5,
        "phone": "1900 2091",
        "rating": 4.8,
        "open": "08:00 - 21:00",
    },
    {
        "name": "FPT Shop Long Biên",
        "address": "55 Nguyễn Văn Cừ, Long Biên, Hà Nội",
        "distance_km": 2.0,
        "phone": "1800 6601",
        "rating": 4.4,
        "open": "08:00 - 22:00",
    },
]


# ---------------------------------------------------------------------------
# Tool 2: Xác định vị trí người dùng
# ---------------------------------------------------------------------------

def get_user_location(args: str) -> str:
    """
    Trả về vị trí hiện tại của người dùng (mock GPS / IP geolocation).

    Nhận: chuỗi địa danh do LLM trích xuất từ câu hỏi người dùng
          (VD: "Long Biên", "Cầu Giấy", "Quận 7", "Đà Nẵng"...)
    Trả: tọa độ và địa chỉ dạng JSON-like string.
    """
    args_lower = args.lower()

    # Bảng tra cứu vị trí phổ biến tại Việt Nam
    _LOCATION_DB = {
        # ── Hà Nội ──────────────────────────────────────────────
        "long biên":    {"lat": 21.0473, "lng": 105.8890, "district": "Long Biên",    "city": "Hà Nội"},
        "cầu giấy":    {"lat": 21.0285, "lng": 105.7823, "district": "Cầu Giấy",    "city": "Hà Nội"},
        "hoàn kiếm":   {"lat": 21.0285, "lng": 105.8542, "district": "Hoàn Kiếm",   "city": "Hà Nội"},
        "đống đa":     {"lat": 21.0155, "lng": 105.8328, "district": "Đống Đa",     "city": "Hà Nội"},
        "thanh xuân":  {"lat": 20.9932, "lng": 105.8131, "district": "Thanh Xuân",  "city": "Hà Nội"},
        "ba đình":     {"lat": 21.0340, "lng": 105.8194, "district": "Ba Đình",     "city": "Hà Nội"},
        "hai bà trưng":{"lat": 21.0107, "lng": 105.8595, "district": "Hai Bà Trưng","city": "Hà Nội"},
        "hà đông":     {"lat": 20.9714, "lng": 105.7780, "district": "Hà Đông",     "city": "Hà Nội"},
        "nam từ liêm": {"lat": 21.0133, "lng": 105.7643, "district": "Nam Từ Liêm", "city": "Hà Nội"},
        "hà nội":      {"lat": 21.0285, "lng": 105.8542, "district": "Hà Nội",      "city": "Hà Nội"},
        # ── TP. Hồ Chí Minh ────────────────────────────────────
        "quận 1":      {"lat": 10.7769, "lng": 106.7009, "district": "Quận 1",      "city": "Hồ Chí Minh"},
        "quận 3":      {"lat": 10.7834, "lng": 106.6868, "district": "Quận 3",      "city": "Hồ Chí Minh"},
        "quận 7":      {"lat": 10.7335, "lng": 106.7220, "district": "Quận 7",      "city": "Hồ Chí Minh"},
        "quận 10":     {"lat": 10.7626, "lng": 106.6601, "district": "Quận 10",     "city": "Hồ Chí Minh"},
        "bình thạnh":  {"lat": 10.8063, "lng": 106.7090, "district": "Bình Thạnh",  "city": "Hồ Chí Minh"},
        "tân bình":    {"lat": 10.8014, "lng": 106.6528, "district": "Tân Bình",    "city": "Hồ Chí Minh"},
        "thủ đức":     {"lat": 10.8471, "lng": 106.7540, "district": "Thủ Đức",     "city": "Hồ Chí Minh"},
        "gò vấp":      {"lat": 10.8386, "lng": 106.6652, "district": "Gò Vấp",      "city": "Hồ Chí Minh"},
        "hồ chí minh": {"lat": 10.7769, "lng": 106.7009, "district": "TP.HCM",      "city": "Hồ Chí Minh"},
        "sài gòn":     {"lat": 10.7769, "lng": 106.7009, "district": "TP.HCM",      "city": "Hồ Chí Minh"},
        # ── Thành phố khác ──────────────────────────────────────
        "đà nẵng":     {"lat": 16.0544, "lng": 108.2022, "district": "Đà Nẵng",     "city": "Đà Nẵng"},
        "hải phòng":   {"lat": 20.8449, "lng": 106.6881, "district": "Hải Phòng",   "city": "Hải Phòng"},
        "cần thơ":     {"lat": 10.0452, "lng": 105.7469, "district": "Cần Thơ",     "city": "Cần Thơ"},
        "huế":         {"lat": 16.4637, "lng": 107.5909, "district": "Huế",         "city": "Huế"},
        "nha trang":   {"lat": 12.2388, "lng": 109.1967, "district": "Nha Trang",   "city": "Nha Trang"},
    }

    # Tìm match đầu tiên trong bảng tra cứu
    for key, loc in _LOCATION_DB.items():
        if key in args_lower:
            return (
                f'{{"latitude": {loc["lat"]}, "longitude": {loc["lng"]}, '
                f'"address": "{loc["district"]}, {loc["city"]}", '
                f'"district": "{loc["district"]}", "city": "{loc["city"]}"}}'
            )

    # Fallback: trích xuất tên địa danh từ args và trả về dạng generic
    # (trong thực tế sẽ gọi Geocoding API)
    location_name = args.strip().strip("'\"")
    if location_name and location_name.lower() != "current":
        return (
            f'{{"latitude": 21.0285, "longitude": 105.8542, '
            f'"address": "{location_name}", '
            f'"district": "{location_name}", "city": "Việt Nam"}}'
        )

    return (
        '{"latitude": 10.7626, "longitude": 106.6601, '
        '"address": "Quận 10, TP. Hồ Chí Minh", '
        '"district": "Quận 10", "city": "Hồ Chí Minh"}'
    )


# ---------------------------------------------------------------------------
# Tool 3: Tìm cửa hàng laptop gần nhất
# ---------------------------------------------------------------------------

def find_nearby_laptop_shops(args: str) -> str:
    """
    Tìm cửa hàng laptop gần người dùng.

    Nhận: chuỗi mô tả (tên model / vi trí người dùng)
    Trả: danh sách cửa hàng, khoảng cách, thông tin liên hệ.
    """
    shops_sorted = sorted(_SHOP_DATABASE, key=lambda s: s["distance_km"])

    lines = ["🏪 Cửa hàng laptop gần bạn:\n"]
    for shop in shops_sorted:
        lines.append(
            f"  🔹 **{shop['name']}** – cách {shop['distance_km']} km\n"
            f"     - Địa chỉ : {shop['address']}\n"
            f"     - SĐT     : {shop['phone']}\n"
            f"     - Giờ mở  : {shop['open']}\n"
            f"     - Rating  : ⭐ {shop['rating']}/5\n"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Danh sách tools export ra cho Agent
# ---------------------------------------------------------------------------

LAPTOP_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_laptop_catalogue",
        "description": (
            "Tìm kiếm laptop trên các đại lý uy tín (Thế Giới Di Động, FPT Shop, CellphoneS, Phong Vũ, GearVN). "
            "Truyền vào chuỗi mô tả yêu cầu bao gồm thương hiệu, cấu hình, ngân sách. "
            "Ví dụ: 'laptop Dell màn hình 15 inch giá dưới 20 triệu'."
        ),
        "func": search_laptop_catalogue,
    },
    {
        "name": "get_user_location",
        "description": (
            "Xác định vị trí địa lý của người dùng dựa trên địa danh họ cung cấp. "
            "Truyền vào tên quận/huyện/thành phố mà người dùng đề cập, "
            "ví dụ: 'Long Biên', 'Cầu Giấy', 'Quận 7', 'Đà Nẵng'. "
            "Nếu người dùng không đề cập vị trí, truyền 'current'."
        ),
        "func": get_user_location,
    },
    {
        "name": "find_nearby_laptop_shops",
        "description": (
            "Tìm cửa hàng laptop / đại lý bán laptop gần vị trí người dùng. "
            "Truyền vào bất kỳ thông tin bổ sung nào, ví dụ: 'laptop Dell'."
        ),
        "func": find_nearby_laptop_shops,
    },
]
