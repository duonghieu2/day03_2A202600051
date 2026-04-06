"""
run_laptop_agent.py
-------------------
Entry-point chạy ReAct Agent tư vấn mua sắm laptop.
  • Model  : GPT-4o-mini (OpenAI)
  • Tools  : search_laptop_catalogue | get_user_location | find_nearby_laptop_shops
  • Source : dựa theo cấu trúc src/ của dự án Lab
"""

import os
import sys

# ── Load API keys từ .env ───────────────────────────────────────────────
if os.path.exists(".env"):
    with open(".env", "r") as _f:
        for _line in _f:
            if "=" in _line and not _line.startswith("#"):
                _k, _v = _line.strip().split("=", 1)
                if _k not in os.environ:
                    os.environ[_k] = _v.strip('"').strip("'")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    print("❌  Thiếu OPENAI_API_KEY trong file .env")
    sys.exit(1)

# ── Import theo cấu trúc src/ ────────────────────────────────────────────────
from src.agent.agent import ReActAgent
from src.core.openai_provider import OpenAIProvider
from src.tools.laptop_tools import LAPTOP_TOOLS

# ── Khởi tạo ─────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("   🤖  Laptop Shopping ReAct Agent  (GPT-4o-mini)")
    print("=" * 60)

    # GPT-4o-mini — nhanh, rẻ, vẫn rất mạnh
    llm = OpenAIProvider(
        model_name="gpt-4o-mini",
        api_key=OPENAI_API_KEY,
    )

    agent = ReActAgent(llm=llm, tools=LAPTOP_TOOLS, max_steps=6)

    # ── Câu hỏi của người dùng ──────────────────────────────────────────────
    print("\n💡 Gợi ý: Hãy thử nhập: 'Tôi ở Cầu Giấy, muốn mua laptop Acer màn 2K giá dưới 30 triệu, shop nào gần nhất?'")
    print("Nhập 'exit' hoặc 'quit' để thoát.\n")

    while True:
        try:
            user_message = input("👤  User: ")
            if user_message.strip().lower() in ['exit', 'quit']:
                break
            if not user_message.strip():
                continue
            
            print("-" * 60)
            final_answer = agent.run(user_message)

            print("\n" + "=" * 60)
            print("✅  FINAL ANSWER:")
            print("=" * 60)
            print(final_answer)
            print("\n" + "=" * 60 + "\n")
            
        except KeyboardInterrupt:
            break
        except EOFError:
            break


if __name__ == "__main__":
    main()
