import time
import random
from typing import Dict, Any, Optional, Generator
from google import genai
from google.genai import types
from google.genai.errors import APIError
from src.core.llm_provider import LLMProvider


class GeminiProvider(LLMProvider):
    """
    LLM Provider sử dụng Google Gemini qua SDK mới (google-genai).
    Hỗ trợ Gemini 2.5 Flash và các model mới nhất.
    """

    def __init__(self, model_name: str = "gemini-2.5-flash", api_key: Optional[str] = None):
        super().__init__(model_name, api_key)
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        start_time = time.time()

        config = None
        if system_prompt:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
            )

        # Retry tối đa 5 lần nếu gặp lỗi 429 (Rate limit) hoặc 503 (Server overload)
        max_retries = 5
        response = None
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=config,
                )
                break
            except APIError as e:
                err_str = str(e)
                if "429" in err_str or "503" in err_str:
                    if attempt < max_retries - 1:
                        # Dãn cách theo cấp số nhân: 15s, 30s, 45s, 60s
                        wait = 15 * (attempt + 1) + random.uniform(0, 5)
                        print(f"\n⏳  API quá tải. Thử lại sau {wait:.0f}s... (lần {attempt + 1}/{max_retries - 1})\n")
                        time.sleep(wait)
                    else:
                        # Hết lượt retry → trả về graceful thay vì crash
                        print(f"\n⚠️  API vẫn bận sau {max_retries} lần thử. Trả kết quả tạm.\n")
                        return {
                            "content": "Final Answer: Xin lỗi, hệ thống đang quá tải. Vui lòng thử lại sau vài phút.",
                            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                            "latency_ms": int((time.time() - start_time) * 1000),
                            "provider": "google",
                        }
                else:
                    raise

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        content = response.text
        usage = {
            "prompt_tokens": response.usage_metadata.prompt_token_count,
            "completion_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count,
        }

        return {
            "content": content,
            "usage": usage,
            "latency_ms": latency_ms,
            "provider": "google",
        }

    def stream(self, prompt: str, system_prompt: Optional[str] = None) -> Generator[str, None, None]:
        config = None
        if system_prompt:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
            )

        for chunk in self.client.models.generate_content_stream(
            model=self.model_name,
            contents=prompt,
            config=config,
        ):
            if chunk.text:
                yield chunk.text
