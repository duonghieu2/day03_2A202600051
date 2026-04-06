# Group Report: Lab 3 - Production-Grade Agentic System


- **Team Name**: C401-E1
- **Team Members**: 
	-Lê Hà An - 2A202600376
	-Nguyễn Ngọc Cường - 2A202600186
	-Dương Trung Hiếu - 2A202600051
    -Nguyễn Anh Hào - 2A202600131
    -Nguyễn Đức Mạnh - 2A202600151


- **Deployment Date**: [2026-04-06]


---


## 1. Executive Summary


*Brief overview of the agent's goal and success rate compared to the baseline chatbot.*


- **Success Rate**: 80% (Thành công sau khi tối ưu hóa logic lọc dữ liệu từ Web).
- **Key Outcome**:  Agent đã giải quyết được các truy vấn phức tạp như "tìm shop gần tôi" mà các chatbot baseline (dữ liệu đóng) thường trả lời chung chung hoặc cung cấp địa chỉ đã quá hạn.
---


## 2. System Architecture & Tooling


### 2.1 ReAct Loop Implementation
Hệ thống triển khai vòng lặp Thought -> Action -> Observation. Agent sẽ "suy nghĩ" để chia nhỏ yêu cầu của người dùng thành các bước:


1. Tìm mẫu máy từ Search Engine.


2. Tìm cửa hàng thực tế có sẵn máy đó.


### 2.2 Tool Definitions (Inventory)
| Tool Name | Input Format | Use Case |
| SearchWeb |    string    | Truy cập DuckDuckGo để lấy thông tin sản  phẩm và giá thực tế
| get_user_location | none | Xác định tọa độ/địa chỉ thực tế của người dùng (giả lập/GPS) |
| find_shops_on_map | string | Tìm các cửa hàng bán laptop uy tín dựa trên vị trí tìm được |


### 2.3 LLM Providers Used
- **Primary**: ChatGPT 4o(Được chọn vì tốc độ xử lý nhanh, cho ra kết quả tốt).
- **Secondary (Backup)**: Gemini 2.5 Flash(Miễn phí, quota/ngày lớn).


---


## 3. Telemetry & Performance Dashboard


*Analyze the industry metrics collected during the final test run.*


Average Latency (P50): ~1775468057ms (Do phải chờ kết quả Search từ Internet).
Max Latency (P99): ~1875468057ms (Xảy ra khi kết quả Search Web quá dài hoặc mạng chập chập chờn).
Average Tokens per Task: ~1733 tokens (Kết quả Search Web chiếm dung lượng lớn).
Total Cost of Test Suite: $0.01733 (Sử dụng gói Free của Google AI Studio).
---


## 4. Root Cause Analysis (RCA) - Failure Traces


Case Study: "Empty Promises" (Dữ liệu rỗng)
Input: "Tìm mua laptop Acer 2K dưới 30 triệu."


Observation: Agent gọi SearchWeb nhưng tool trả về chuỗi "Đang tìm kiếm..." thay vì kết quả thực tế.


Root Cause: Hàm tool bị "hardcode" chuỗi thông báo thay vì trả về nội dung tìm được. Agent bị kẹt trong vòng lặp vì không có dữ liệu để so sánh giá.


Resolution: Sửa lại tool để trả về trực tiếp các đoạn Text snippet từ Google/DuckDuckGo.


### Case Study: [e.g., Hallucinated Argument]
- **Input**: "How much is the tax for 500 in Vietnam?"
- **Observation**: Agent called `calc_tax(amount=500, region="Asia")` while the tool only accepts 2-letter country codes.
- **Root Cause**: The system prompt lacked enough `Few-Shot` examples for the tool's strict argument format.


---


## 5. Ablation Studies & Experiments


### Experiment 1: Hardcoded Data vs Live Search
Diff: Thay đổi kết quả hàm Tool từ danh sách máy cố định sang kết quả từ thư viện duckduckgo-search.


Result: Agent tìm được các model mới nhất năm 2026 mà trong code ban đầu không hề có.


---


## 6. Production Readiness Review


-Security: Cần bổ sung lớp kiểm duyệt (Sanitization) cho kết quả Search Web để tránh "Prompt Injection" từ các trang web lạ.
-Guardrails: Đặt max_steps=5 để tránh Agent bị lặp vô hạn khi không tìm thấy shop phù hợp, giúp kiểm soát chi phí API.
-Scaling: Cần tích hợp thêm Serper API hoặc Google Search API chính thức để lấy dữ liệu có cấu trúc (JSON) thay vì text thô từ DuckDuckGo để Agent xử lý nhanh hơn.




---


> [!NOTE]
> Submit this report by renaming it to `GROUP_REPORT_[TEAM_NAME].md` and placing it in this folder.
