import argparse
import time
import sys
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.core.schemas import ResearchQuery

def run_baseline(query: str) -> None:
    print("\n" + "="*70)
    print("🚀 [RUNNING CHẾ ĐỘ BASELINE - SINGLE AGENT] 🚀")
    print("="*70)
    
    llm = LLMClient()
    start_time = time.time()
    
    prompt = f"Bạn là một trợ lý nghiên cứu độc lập. Hãy nghiên cứu sâu sắc câu hỏi sau và viết bài tổng hợp chi tiết: {query}"
    result = llm.generate(prompt)
    
    latency = time.time() - start_time
    
    print("\n📝 [CÂU TRẢ LỜI RIÊNG BIỆT TỪ CHẾ ĐỘ BASELINE]:")
    print("-" * 60)
    print(result)
    print("-" * 60)
    print(f"⏱️ Thời gian thực thi Baseline (Single-Agent): {latency:.2f} giây")
    print("="*70 + "\n")

def run_multi_agent(query: str) -> None:
    print("\n" + "="*70)
    print("🚀 [RUNNING CHẾ ĐỘ MULTI-AGENT WORKFLOW] 🚀")
    print("="*70)

    # Khởi tạo đối tượng ResearchState và ResearchQuery từ core chuẩn cấu trúc Pydantic
    request_obj = ResearchQuery(query=query)
    state = ResearchState(request=request_obj)
    
    workflow = MultiAgentWorkflow()
    start_time = time.time()
    
    final_output = workflow.run(state)
    latency = time.time() - start_time

    print("\n✨ [CÂU TRẢ LỜI RIÊNG BIỆT TỪ MULTI-AGENT WORKFLOW (WRITER)]:")
    print("-" * 60)
    print(final_output.final_answer if final_output.final_answer else "Không có câu trả lời cuối cùng.")
    print("-" * 60)
    print(f"⏱️ Tổng thời gian thực thi Multi-Agent Workflow: {latency:.2f} giây")
    print("="*70 + "\n")

def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-Agent Research System CLI")
    parser.add_argument("mode", choices=["baseline", "multi-agent"], help="Chế độ chạy thử nghiệm")
    parser.add_argument("--query", required=True, help="Câu hỏi nghiên cứu từ người dùng")
    
    args = parser.parse_args()
    
    if args.mode == "baseline":
        run_baseline(args.query)
    elif args.mode == "multi-agent":
        run_multi_agent(args.query)

if __name__ == "__main__":
    main()