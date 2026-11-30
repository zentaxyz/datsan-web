import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import ollama

from functions.knowledge import Knowledge
from tools.tool_definitions import tools
from tools.tool_executor import execute_function

knowledge = Knowledge()

BASE_DIR = Path(__file__).resolve().parent
PROMPT_DIR = BASE_DIR / "prompts"


def load_prompt(filename, required=True):
    """Đọc prompt từ file Markdown trong thư mục prompts."""
    prompt_path = PROMPT_DIR / filename

    if not prompt_path.is_file():
        if required:
            raise FileNotFoundError(
                f"Không tìm thấy prompt: {prompt_path}. "
                "Hãy kiểm tra thư mục prompts và tên file."
            )
        return ""

    return prompt_path.read_text(encoding="utf-8").strip()


def build_system_prompt():
    system_prompt = load_prompt("system.md")
    rag_prompt = load_prompt("rag.md", required=False)
    sql_prompt = load_prompt("sql.md", required=False)
    now = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))

    time_context = f"""## THỜI GIAN HIỆN TẠI
    Ngày hiện tại: {now.strftime("%d/%m/%Y")}
    Giờ hiện tại: {now.strftime("%H:%M:%S")}
    """
    routing_prompt = """
    ## QUY TẮC SỬ DỤNG TOOL

    1. SQL: Dùng các Tool SQL tương ứng khi hỏi về sân, loại sân, giá thuê, lịch đặt, tình trạng sân, khách hàng và phiếu đặt.
    2. RAG: Gọi search_knowledge khi hỏi về điều khoản, chính sách, quy định, quy trình hoặc nội dung trong PDF/TXT.
    3. NGUYÊN TẮC:
    - Không dùng PDF thay thế dữ liệu SQL.
    - Không tự tạo hoặc suy đoán dữ liệu.
    - Nếu câu hỏi cần cả hai nguồn, hãy gọi cả SQL và RAG.
    - Luôn dựa trên kết quả Tool để trả lời.
    - Nếu không có dữ liệu, thông báo không tìm thấy.
    """

    prompt_parts = [
        system_prompt,
        routing_prompt,
        time_context,
        rag_prompt,
        sql_prompt,
    ]

    return "\n\n".join(part for part in prompt_parts if part)


def chatbot(user_message):
    system_prompt = build_system_prompt()
    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": user_message,
        },
    ]
    for _ in range(5):
        response = ollama.chat(
            model="qwen3:4b-instruct",
            messages=messages,
            tools=tools,
            options={
                "temperature": 0.2,
                "num_ctx": 8192,
            },
        )

        assistant_message = response.message
        # Lưu phản hồi của AI vào lịch sử lượt hỏi hiện tại
        messages.append(assistant_message)
        if not assistant_message.tool_calls:
            return assistant_message.content

        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name
            arguments = tool_call.function.arguments

            # print(f"\n[AI called function: {function_name}]")
            # print(f"[Arguments: {arguments}]")
            result = execute_function(
                function_name,
                arguments,
            )
            # print(f"[Tool result: {result}]")

            messages.append(
                {
                    "role": "tool",
                    "tool_name": function_name,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str,
                    ),
                }
            )
    return "Tôi chưa thể hoàn thành yêu cầu."


def initialize_knowledge():
    print("Checking knowledge base...")
    knowledge.index_knowledge()
    print("Knowledge base ready!")


GREETING_REPLY = (
    "Xin chào! Tôi là trợ lý AI của AloBooking, có thể hỗ trợ bạn về đặt sân, "
    "chính sách, điều khoản và thông tin sân thể thao. Bạn cần giúp gì ạ?"
)
if __name__ == "__main__":
    initialize_knowledge()

    print("Sports Field Chatbot")
    print("\nChatbot:", GREETING_REPLY)
    print("(Gõ 'exit' để thoát.)")
    while True:
        user_message = input("\nBạn: ")
        if user_message.lower() == "exit":
            print("Chatbot: Goodbye!")
            break
        answer = chatbot(user_message)
        print("\nChatbot:", answer)
