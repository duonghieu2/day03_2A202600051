# Individual Report: Lab 3 - Chatbot vs ReAct Agent

- **Student Name**: Dương Trung Hiếu
- **Student ID**: 2A202600051
- **Date**: [2026-04-06]

---

## I. Technical Contribution (15 Points)

*Describe your specific contribution to the codebase (e.g., implemented a specific tool, fixed the parser, etc.).*

- **Modules Implementated**:
    src/tools/laptop_tools.py: Xây dựng danh sách 4 công cụ thực tế cho Agent (tìm kiếm, kiểm tra cấu hình, so sánh, và tính giá order).

    src/agent/agent.py: Hoàn thiện vòng lặp ReAct cốt lõi và System Prompt ép định dạng JSON.

    src/baseline/chatbot.py và src/baseline/run_agent.py: Xây dựng kịch bản chạy thử để so sánh giữa Chatbot thuần túy và ReAct Agent.

- **Code Highlights**: Đã viết thành công khối logic trích xuất Regex cực kỳ chặt chẽ trong agent.py để bắt Action và Action Input, đồng thời xử lý lỗi JSONDecodeError để đưa ngược lại vào Observation, giúp Agent "tự học" và sửa lỗi ngay trong runtime:
    action_match = re.search(r"Action:\s*(.+)", result_text)
    action_input_match = re.search(r"Action Input:\s*(\{.*\})", result_text, re.DOTALL)
    # ...
    except json.JSONDecodeError:
        error_msg = "Lỗi: Action Input không phải là định dạng JSON hợp lệ. Vui lòng thử lại."
        current_prompt += f"\n\n{result_text}\nObservation: {error_msg}\n"

- **Documentation**: Đã tái cấu trúc lại description của các tools một cách sắc bén. Thay vì mô tả mập mờ "Tính tiền", tôi đã đổi thành "Tính tổng số tiền cuối cùng... Yêu cầu giá gốc, thành phố giao hàng và mã giảm giá" để LLM tự hiểu và truyền đúng tham số cần thiết mà không bị ảo giác.

---

## II. Debugging Case Study (10 Points)

*Analyze a specific failure event you encountered during the lab using the logging system.*

- **Problem Description**: Trong Phase 4 (Stress Test), Agent bị rơi vào trạng thái bối rối và báo lỗi Parser khi người dùng cố tình hỏi một yêu cầu sai lệch: "Tôi muốn mua một con laptop Macbook, ngân sách 15 triệu. Hãy dùng tool 'check_iphone_stock' để kiểm tra".
- **Log Source**: Trích xuất từ logs/2026-04-06.log cho thấy Agent nhả ra JSON không hợp lệ do cố gắng dùng nháy đơn cho tham số hoặc cố tình gọi tool không có trong danh sách.
- **Diagnosis**: Nguyên nhân do LLM cố tình chiều theo lời dụ dỗ của người dùng (tự bịa ra tool check_iphone_stock) hoặc định dạng tham số sai quy chuẩn JSON (Hallucination & JSON Parser Error). Prompt hệ thống lúc đó chưa dặn kỹ cách từ chối các tool không có thật.
- **Solution**: Giải quyết bằng hai phương pháp:

    Fix Code: Thêm khối else khi regex không match hoặc bắt lỗi ImportError / JSONDecodeError trong hàm run() và _execute_tool() để ném lỗi thẳng vào mặt LLM thông qua Observation, ép LLM phải gọi lại Tool đúng.

    Fix Prompt: Bổ sung dòng "chỉ được chọn 1 trong các tên công cụ ở trên" và "Tuyệt đối KHÔNG ĐƯỢC TỰ BỊA RA THÔNG TIN" vào system_prompt.

---

## III. Personal Insights: Chatbot vs ReAct (10 Points)

*Reflect on the reasoning capability difference.*

1.  **Reasoning**: Việc bắt buộc LLM phải sinh ra khối Thought trước khi hành động giúp nó phân tích cấu trúc của các câu hỏi phức tạp (multi-step) một cách cực kỳ tuần tự. Thay vì phải gom tất cả để đoán mò như Chatbot, Agent biết chia nhỏ bài toán: Đầu tiên phải tìm máy -> sau đó mới lấy cấu hình -> cuối cùng lấy giá trị đó để tính tổng tiền với phí ship.
2.  **Reliability**: Trong một số trường hợp câu hỏi quá đơn giản kiểu tán gẫu (VD: "Chào bạn, hôm nay thế nào?"), Agent lại hoạt động tệ hơn Chatbot vì nó phản ứng chậm do phải mất công cố gắng tìm Tool để xài, hoặc bị rơi vào loop "Suy nghĩ" vô ích trước khi gọi Final Answer.
3.  **Observation**: Môi trường phản hồi (Observation) giống như một cái mỏ neo thực tế kéo LLM xuống mặt đất. Chatbot thuần có thể tự bịa ra chiếc laptop Asus giá 25 triệu, nhưng với ReAct, khi Observation trả về kết quả tra cứu thật là 30 triệu, LLM bắt buộc phải dùng con số 30 triệu đó cho bước tính toán phí ship tiếp theo.

---

## IV. Future Improvements (5 Points)

*How would you scale this for a production-level AI agent system?*

- **Scalability**: Thay vì hard-code các danh sách laptop trong laptop_tools.py, em sẽ kết nối các tools này trực tiếp với API cơ sở dữ liệu thật của cửa hàng (PostgreSQL hoặc MySQL) để truy vấn tồn kho theo thời gian thực.
- **Safety**: Bổ sung cơ chế Supervisor / Guardrails để kiểm tra đầu vào của Action Input (ví dụ: tham số budget phải luôn > 0, mã giảm giá phải khớp Regex chữ hoa) trước khi cho phép hệ thống thực thi, nhằm tránh các lỗi Crash Backend hoặc SQL Injection.
- **Performance**: Sử dụng kỹ thuật RAG (Retrieval-Augmented Generation) kết hợp Vector Database (như Pinecone, Milvus) làm Tool để Agent có thể tìm kiếm cấu trúc máy tính từ hàng chục ngàn mẫu mã một cách nhanh chóng với chi phí token thấp nhất.

---

> [!NOTE]
> Submit this report by renaming it to `REPORT_[YOUR_NAME].md` and placing it in this folder.
