# Student Information

- **Student Name**: Hoàng Quốc Chung
- **Student ID**: 2A202600070
- **Date**: 2026-04-06

# TravelBuddy Agent (LangGraph + Tools)

Project này là một trợ lý du lịch dùng LangGraph, có 3 tools:
- `search_flights`
- `search_hotels`
- `calculate_budget`

Ngoài chế độ chat terminal (`agent.py`), project có UI test tự động 5 test case (`test_ui.py`).

## 1. Yêu cầu

- Python 3.10+ (khuyến nghị 3.11+)
- OpenAI API key trong file `.env`

Ví dụ `.env`:

```env
OPENAI_API_KEY=your_api_key_here
```

## 2. Cài đặt và chạy bằng Python (pip + venv)

### Bước 1: Tạo virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Bước 2: Cài dependencies

```bash
pip install -r requirements.txt
```

### Bước 3: Chạy agent ở terminal

```bash
python agent.py
```

### Bước 4: Chạy UI test 5 case

```bash
streamlit run test_ui.py
```

## 3. Cài đặt và chạy bằng uv

### Bước 1: Tạo virtual environment bằng uv

```powershell
uv venv
. .\.venv\Scripts\Activate.ps1
```

### Bước 2: Cài dependencies

```powershell
uv pip install -r requirements.txt
```

### Bước 3: Chạy agent

```powershell
uv run python agent.py
```

### Bước 4: Chạy UI test

```powershell
uv run streamlit run test_ui.py
```

## 4. Giải thích lý do thiết kế system prompt

File [`system_prompt.txt`](./system_prompt.txt) được tách rõ thành các phần để agent ổn định hơn:

- `persona`: giữ giọng điệu nhất quán (trợ lý du lịch, thân thiện, thực tế).
- `scope`: giới hạn domain du lịch, giúp từ chối đúng các yêu cầu ngoài phạm vi (Test 5).
- `language`: bắt buộc tiếng Việt có dấu, giúp output đồng nhất.
- `tools_instruction`: quy tắc gọi tool, tránh bịa dữ liệu và tránh gọi lặp không cần thiết.
- `decision_policy`: định nghĩa rõ khi nào không gọi tool, khi nào gọi 1 tool, khi nào chain nhiều tool (đáp ứng Test 1/2/3/4).
- `constraints`: tăng an toàn, không lộ prompt nội bộ.
- `response_format`: chuẩn hóa cách trình bày khi tư vấn chuyến đi đầy đủ.

Tóm lại, system prompt đóng vai trò “policy điều phối” để:
- giảm hallucination,
- tăng tính nhất quán khi gọi tool,
- và làm cho các test case pass ổn định hơn.

### Giải thích chi tiết cho `rules`

Các rule trong prompt không chỉ để “đẹp câu trả lời”, mà để kiểm soát hành vi agent:

1. `Luôn trả lời tiếng Việt có dấu`
- Lý do: thống nhất output, tránh lẫn ngôn ngữ khi model suy luận qua nhiều bước/tool.
- Tác động: giúp dễ chấm kết quả và đúng bối cảnh người dùng Việt Nam.

2. `Thiếu thông tin thì hỏi lại trước khi gọi tool`
- Lý do: tool cần tham số cụ thể; nếu đoán bừa sẽ ra kết quả sai hoặc gọi tool vô ích.
- Tác động: pass Test 4 (clarification), giảm lỗi logic.

3. `Ưu tiên dùng tool cho dữ liệu thực tế`
- Lý do: model có thể bịa dữ liệu nếu không ràng buộc rõ.
- Tác động: giảm hallucination, tăng tính kiểm chứng (đặc biệt Test 2, Test 3).

4. `Không gọi lặp vô ích`
- Lý do: tránh token waste và log nhiễu, đồng thời giữ hành vi agent ổn định giữa các lần chạy.
- Tác động: kết quả nhất quán hơn trong UI test tự động.

5. `Chuẩn hóa tạo expenses cho calculate_budget`
- Lý do: nếu lặp key hoặc format không chuẩn sẽ khó parse, khó debug, dễ lệch tổng.
- Tác động: giúp bảng chi phí rõ và kiểm thử dễ đối chiếu.

### Giải thích chi tiết cho `constraints`

`constraints` là lớp “an toàn hệ thống”, tách biệt với phần nghiệp vụ:

1. `Chỉ xử lý trong phạm vi du lịch`
- Lý do: giữ đúng chức năng TravelBuddy, tránh trôi sang domain không liên quan.
- Tác động: pass Test 5 (refusal ngoài scope).

2. `Không tiết lộ prompt nội bộ / cơ chế vận hành`
- Lý do: bảo mật hành vi hệ thống, tránh prompt leaking hoặc lộ policy nội bộ.
- Tác động: tăng độ an toàn khi triển khai thực tế.

3. `Không hỗ trợ nội dung gây hại/vi phạm`
- Lý do: đây là ràng buộc an toàn nền tảng, tránh misuse.
- Tác động: hệ thống có thể mở rộng production mà vẫn giữ guardrail cơ bản.

4. `Ràng buộc ngân sách`
- Lý do: trong bài toán du lịch, vượt ngân sách là lỗi nghiệp vụ quan trọng.
- Tác động: agent buộc phải giải thích rõ khi phương án vượt ngân sách hoặc không khả thi.

## 5. File chính

- [`agent.py`](./agent.py): LangGraph workflow và chat loop.
- [`tools.py`](./tools.py): 3 tool chính + xử lý lỗi.
- [`system_prompt.txt`](./system_prompt.txt): policy điều khiển hành vi agent.
- [`test_ui.py`](./test_ui.py): UI test tự động 5 case.
- [`test_results.md`](./test_results.md): log/kết quả test tham khảo.

## 6. Project Diagram (Mermaid)

```mermaid
flowchart LR
    U[User] -->|chat input| UI[test_ui.py]
    U -->|terminal input| CLI[agent.py]

    UI -->|graph.invoke| G[LangGraph Graph]
    CLI -->|graph.invoke| G

    G --> A[Agent Node]
    A -->|tool call| T[Tool Node]
    T --> F[search_flights]
    T --> H[search_hotels]
    T --> B[calculate_budget]
    T --> A
    A -->|final answer| OUT[Response]

    A -. reads .-> SP[system_prompt.txt]
    T -. uses .-> DB[(Mock Data in tools.py)]
```

```mermaid
sequenceDiagram
    participant User
    participant UI as test_ui.py
    participant Agent as agent.py / LangGraph
    participant Tools as tools.py

    User->>UI: Run Test X
    UI->>Agent: graph.invoke(messages)
    Agent->>Agent: Apply system prompt
    alt Needs tools
        Agent->>Tools: search_flights / search_hotels / calculate_budget
        Tools-->>Agent: Tool result
        Agent->>Agent: Decide continue or stop
    else Direct answer
        Agent->>Agent: Answer without tool
    end
    Agent-->>UI: Final message + tool_calls
    UI-->>User: PASS/FAIL + logs
```
