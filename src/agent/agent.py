import os
import re
from typing import List, Dict, Any, Optional
from src.core.llm_provider import LLMProvider
from src.telemetry.logger import logger

class ReActAgent:
    """
    SKELETON: A ReAct-style Agent that follows the Thought-Action-Observation loop.
    Students should implement the core loop logic and tool execution.
    """
    
    def __init__(self, llm: LLMProvider, tools: List[Dict[str, Any]], max_steps: int = 5):
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps
        self.history = []

    def get_system_prompt(self) -> str:
        """
        System prompt tiếng Việt cho agent tư vấn mua sắm laptop.
        Hướng dẫn LLM bám sát vòng lặp Thought → Action → Observation → Final Answer.
        """
        tool_descriptions = "\n".join(
            [f"  - {t['name']}: {t['description']}" for t in self.tools]
        )
        return f"""Bạn là một trợ lý tư vấn mua sắm laptop thông minh, nói tiếng Việt.
Nhiệm vụ của bạn là giúp người dùng tìm được chiếc laptop phù hợp nhất và cửa hàng gần nhất.

Bạn có quyền truy cập các công cụ (tools) sau:
{tool_descriptions}

## QUY TẮC QUAN TRỌNG:
1. Luôn suy nghĩ từng bước một theo định dạng bên dưới.
2. Mỗi lần chỉ được gọi DUY NHẤT một Action.
3. Sau khi nhận Observation, tiếp tục Thought tiếp theo.
4. Khi đã đủ thông tin, viết "Final Answer:" và trình bày kết quả đầy đủ, thân thiện bằng tiếng Việt.
5. KHÔNG được bịa đặt thông tin. Chỉ dùng dữ liệu từ Observation.
6. Nếu người dùng đề cập vị trí (quận, thành phố), hãy trích xuất và truyền vào get_user_location.

## YÊU CẦU VỀ NỘI DUNG FINAL ANSWER:
Khi trình bày kết quả laptop, BẮT BUỘC phải bao gồm cho mỗi sản phẩm:
- **Tên máy** (tên đầy đủ, model)
- **CPU** (chip xử lý)
- **RAM** (dung lượng)
- **Ổ cứng** (SSD/HDD, dung lượng)
- **Màn hình** (kích thước, độ phân giải, tấm nền)
- **Giá bán** (VNĐ)
- **Link mua** (URL từ kết quả tìm kiếm)
Nếu thông tin nào không có trong Observation, ghi "Xem chi tiết tại link".

## ĐỊNH DẠNG BẮT BUỘC (giữ nguyên keyword):

Thought: <suy luận của bạn về bước tiếp theo>
Action: <tên_tool>(<tham số>)

hoặc khi xong:

Final Answer: <câu trả lời đầy đủ cho người dùng>

## VÍ DỤ VÒNG LẶP:

Thought: Người dùng cần laptop Acer màn 2K, giá dưới 30 triệu. Tôi cần tìm trên các trang đại lý bán laptop.
Action: search_laptop_catalogue(laptop Acer màn hình 2K giá dưới 30 triệu)

[Observation từ tool sẽ được thêm vào đây]

Thought: Đã có danh sách sản phẩm. Người dùng nói ở Long Biên, tôi cần xác định vị trí.
Action: get_user_location(Long Biên)

[Observation...]

Thought: Biết vị trí rồi. Tìm shop gần nhất.
Action: find_nearby_laptop_shops(laptop)

[Observation...]

Final Answer: <tổng hợp: tên máy, cấu hình, giá, link mua + cửa hàng gần nhất>
"""

    def run(self, user_input: str) -> str:
        """
        TODO: Implement the ReAct loop logic.
        1. Generate Thought + Action.
        2. Parse Action and execute Tool.
        3. Append Observation to prompt and repeat until Final Answer.
        """
        logger.log_event("AGENT_START", {"input": user_input, "model": self.llm.model_name})
        
        current_prompt = user_input
        steps = 0

        while steps < self.max_steps:
            result = self.llm.generate(current_prompt, system_prompt=self.get_system_prompt())
            content = result.get('content', '')
            
            # Print the step for visibility
            print(f"--- Step {steps + 1} ---")
            print(content)
            
            self.history.append({"role": "assistant", "content": content})
            
            if "Final Answer:" in content:
                final_answer = content.split("Final Answer:")[1].strip()
                logger.log_event("AGENT_END", {"steps": steps + 1, "final_answer": final_answer})
                return final_answer
                
            action_match = re.search(r"Action:\s*(.*?)\((.*?)\)", content)
            if action_match:
                tool_name = action_match.group(1).strip()
                args_str = action_match.group(2).strip()
                
                observation = self._execute_tool(tool_name, args_str)
                print(f"Observation: {observation}\n")
                
                # Append thought/action and observation to current prompt for next loop
                current_prompt += f"\n{content}\nObservation: {observation}\n"
            else:
                # If no Action or Final Answer, force the model to proceed
                current_prompt += f"\n{content}\nObservation: Error: No Action or Final Answer found. Please provide an Action or Final Answer.\n"
                
            steps += 1
            
            # Dãn cách 2s giữa các lần gọi API
            if steps < self.max_steps:
                import time
                time.sleep(2)
            
        logger.log_event("AGENT_END", {"steps": steps})
        return "Max steps reached without a Final Answer."

    def _execute_tool(self, tool_name: str, args: str) -> str:
        """
        Helper method to execute tools by name.
        """
        for tool in self.tools:
            if tool['name'] == tool_name:
                if 'func' in tool:
                    try:
                        return tool['func'](args)
                    except Exception as e:
                        return f"Error executing tool {tool_name}: {str(e)}"
                return f"Result of {tool_name}"
        return f"Tool {tool_name} not found."
