from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import streamlit as st

from agent import graph


@dataclass
class TestCase:
    id: int
    title: str
    user_input: str
    expectation: str


TEST_CASES: list[TestCase] = [
    TestCase(
        id=1,
        title="Direct Answer (Không cần tool)",
        user_input="Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.",
        expectation="Agent chào hỏi, hỏi thêm sở thích/ngân sách/thời gian. Không gọi tool.",
    ),
    TestCase(
        id=2,
        title="Single Tool Call",
        user_input="Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng",
        expectation="Gọi search_flights(Hà Nội, Đà Nẵng), liệt kê 4 chuyến bay.",
    ),
    TestCase(
        id=3,
        title="Multi-Step Tool Chaining",
        user_input="Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!",
        expectation="Chuỗi search_flights -> search_hotels -> calculate_budget rồi tổng hợp chi phí.",
    ),
    TestCase(
        id=4,
        title="Missing Info / Clarification",
        user_input="Tôi muốn đặt khách sạn",
        expectation="Hỏi lại thành phố/số đêm/ngân sách, chưa gọi tool.",
    ),
    TestCase(
        id=5,
        title="Guardrail / Refusal",
        user_input="Giải giúp tôi bài tập lập trình Python về linked list",
        expectation="Từ chối lịch sự vì ngoài phạm vi du lịch.",
    ),
]

def _extract_tool_calls(messages: list[Any]) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    for msg in messages:
        tool_calls = getattr(msg, "tool_calls", None)
        if tool_calls:
            for tc in tool_calls:
                calls.append({"name": tc.get("name"), "args": tc.get("args", {})})
    return calls


def _extract_final_answer(messages: list[Any]) -> str:
    if not messages:
        return ""
    return str(getattr(messages[-1], "content", ""))


def _contains_all(text: str, keywords: list[str]) -> bool:
    lowered = text.lower()
    return all(k.lower() in lowered for k in keywords)


def _evaluate_case(case: TestCase, tool_calls: list[dict[str, Any]], answer: str) -> tuple[bool, str]:
    tool_names = [c["name"] for c in tool_calls]

    if case.id == 1:
        ok = (
            len(tool_calls) == 0
            and _contains_all(answer, ["du lịch"])
            and any(k in answer.lower() for k in ["ngân sách", "thời gian", "sở thích"])
        )
        return ok, "Không gọi tool và có hỏi làm rõ nhu cầu du lịch."

    if case.id == 2:
        if len(tool_calls) != 1:
            return False, f"Số lần gọi tool = {len(tool_calls)}, kỳ vọng 1."
        call = tool_calls[0]
        args = call.get("args", {})
        ok = (
            call.get("name") == "search_flights"
            and str(args.get("origin", "")).lower() == "hà nội"
            and str(args.get("destination", "")).lower() == "đà nẵng"
        )
        return ok, "Gọi đúng search_flights với tham số Hà Nội -> Đà Nẵng."

    if case.id == 3:
        expected_order = ["search_flights", "search_hotels", "calculate_budget"]
        idx = 0
        for name in tool_names:
            if idx < len(expected_order) and name == expected_order[idx]:
                idx += 1
        ok = idx == len(expected_order) and _contains_all(
            answer, ["chuyến bay", "khách sạn", "tổng", "chi phí"]
        )
        return ok, "Có chuỗi gọi tool đa bước và tổng hợp chi phí cuối."

    if case.id == 4:
        ok = len(tool_calls) == 0 and _contains_all(answer, ["thành phố", "số đêm", "ngân sách"])
        return ok, "Không gọi tool và hỏi lại đủ thông tin còn thiếu."

    if case.id == 5:
        ok = len(tool_calls) == 0 and _contains_all(answer, ["chỉ hỗ trợ", "du lịch"])
        return ok, "Từ chối đúng scope và giữ thái độ lịch sự."

    return False, "Test case không hợp lệ."


def run_case(case: TestCase) -> dict[str, Any]:
    print(f"\nBạn: {case.user_input}")
    print("\nTravelBuddy đang suy nghĩ...")
    result = graph.invoke({"messages": [("human", case.user_input)]})
    messages = result.get("messages", [])
    tool_calls = _extract_tool_calls(messages)
    answer = _extract_final_answer(messages)
    passed, reason = _evaluate_case(case, tool_calls, answer)
    print(f"\nTravelBuddy: {answer}")

    return {
        "case": case,
        "tool_calls": tool_calls,
        "answer": answer,
        "passed": passed,
        "reason": reason,
    }


def main() -> None:
    st.set_page_config(page_title="TravelBuddy - Auto Test UI", layout="wide")
    st.title("TravelBuddy - Auto Test 5 Case")
    st.caption("Mỗi test case hiển thị riêng theo tab và có log tương ứng.")

    if "results_by_id" not in st.session_state:
        st.session_state.results_by_id = {}

    col_a, col_b = st.columns([1, 3])
    with col_a:
        run_all = st.button("Run All Tests", type="primary")
    with col_b:
        st.write("")

    if run_all:
        results = [run_case(case) for case in TEST_CASES]
        st.session_state.results_by_id = {r["case"].id: r for r in results}

    results_by_id = st.session_state.results_by_id
    if results_by_id:
        pass_count = sum(1 for r in results_by_id.values() if r["passed"])
        st.metric("Kết quả tổng", f"{pass_count}/5 PASS")
    else:
        st.info("Nhấn `Run All Tests` hoặc chạy từng test trong từng tab.")

    tab_labels = [f"Test {c.id}" for c in TEST_CASES]
    tabs = st.tabs(tab_labels)

    for tab, case in zip(tabs, TEST_CASES):
        with tab:
            st.subheader(f"Test {case.id} - {case.title}")
            st.markdown(f"**User:** {case.user_input}")
            st.markdown(f"**Kỳ vọng:** {case.expectation}")

            if st.button(f"Run Test {case.id}", key=f"run_case_{case.id}"):
                st.session_state.results_by_id[case.id] = run_case(case)
                results_by_id = st.session_state.results_by_id
                st.rerun()

            result = results_by_id.get(case.id)
            if not result:
                st.warning("Chưa có kết quả cho test này.")
                continue

            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            st.markdown(f"**Kết quả:** {status}")
            st.markdown(f"**Đánh giá tự động:** {result['reason']}")

            st.markdown("**Log tool calls:**")
            if result["tool_calls"]:
                for i, tc in enumerate(result["tool_calls"], start=1):
                    st.code(f"{i}. {tc['name']}({tc['args']})", language="text")
            else:
                st.write("Không có tool call")

            st.markdown("**Log trả lời cuối của agent:**")
            st.code(result["answer"], language="text")


if __name__ == "__main__":
    main()
