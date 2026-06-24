from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient

class AnalystAgent(BaseAgent):
    name = "analyst"

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(self, state: ResearchState) -> ResearchState:
        print("\n📊 [ANALYST] Đang phân tích và cấu trúc dữ liệu nghiên cứu...")
        
        instructions = ""
        # Quét ngược tìm chỉ thị gần nhất từ supervisor
        for res in reversed(state.agent_results):
            if res.metadata and "instructions" in res.metadata:
                instructions = res.metadata["instructions"]
                break
                
        prompt = f"""Dựa trên chỉ thị: {instructions}
Ghi chú nghiên cứu hiện tại:
{state.research_notes}

Hãy phân tích ưu nhược điểm, so sánh sâu sắc khía cạnh kỹ thuật và cấu trúc lại thông tin thành một tài liệu phân tích kỹ thuật (Analysis Notes). Thêm phần đánh giá rủi ro hệ thống nếu có."""
        
        state.analysis_notes = self.llm.generate(prompt=prompt, system_instruction="Bạn là một chuyên gia phân tích dữ liệu và hệ thống lớn.")
        state.record_route(self.name) #
        
        print("✅ [ANALYST] Đã lập xong tài liệu phân tích kỹ thuật.")
        return state