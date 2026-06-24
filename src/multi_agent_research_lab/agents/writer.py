from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient

class WriterAgent(BaseAgent):
    name = "writer"

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(self, state: ResearchState) -> ResearchState:
        print("\n✍️ [WRITER] Đang tiến hành biên soạn bài tổng hợp cuối cùng...")
        
        instructions = ""
        for res in reversed(state.agent_results):
            if res.metadata and "instructions" in res.metadata:
                instructions = res.metadata["instructions"]
                break
                
        prompt = f"""Dựa trên chỉ thị sáng tạo: {instructions}
Dữ liệu nghiên cứu: {state.research_notes}
Tài liệu phân tích: {state.analysis_notes}

Hãy viết một bài tóm tắt nghiên cứu khoa học chuyên sâu, phân định rõ ràng các luận điểm, giữ nguyên các đường link nguồn (URL) làm trích dẫn ở cuối bài viết đúng định dạng chuẩn mực."""
        
        state.final_answer = self.llm.generate(prompt=prompt, system_instruction="Bạn là một nhà báo khoa học và chuyên gia viết tài liệu chuyên sâu.")
        state.record_route(self.name) #
        
        print("✅ [WRITER] Bài viết cuối cùng đã hoàn thiện.")
        return state