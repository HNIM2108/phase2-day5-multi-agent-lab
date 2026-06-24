from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.core.schemas import SourceDocument
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient

class ResearcherAgent(BaseAgent):
    name = "researcher"

    def __init__(self, llm_client: LLMClient, search_client: SearchClient):
        self.llm = llm_client
        self.search_client = search_client

    def run(self, state: ResearchState) -> ResearchState:
        print("\n🔬 [RESEARCHER] Đang tiếp nhận chỉ thị nghiên cứu...")
        
        # Lấy chỉ thị từ bản ghi kết quả cuối cùng của supervisor
        instructions = ""
        if state.agent_results:
            instructions = state.agent_results[-1].metadata.get("instructions", "")
            
        user_query = state.request.query #
        search_results = self.search_client.search(query=user_query)
        
        state.sources = [
            SourceDocument(title=r['title'], snippet=r['content'], url=r['source']) 
            for r in search_results
        ] #
        
        search_context = "\n".join([f"- Title: {r['title']}\n  Content: {r['content']}\n  URL: {r['source']}" for r in search_results])
        
        prompt = f"""Dựa trên chỉ thị điều phối: {instructions}
Và thông tin tìm kiếm được từ dữ liệu:
{search_context}

Hãy tổng hợp lại thành một bản Ghi chú Nghiên cứu (Research Notes) chi tiết, lưu lại đầy đủ tiêu đề và link nguồn URL để phục vụ trích dẫn."""
        
        state.research_notes = self.llm.generate(prompt=prompt, system_instruction="Bạn là một nhà nghiên cứu thông tin chuyên nghiệp.")
        state.record_route(self.name) #
        
        print("✅ [RESEARCHER] Đã hoàn tất ghi chú nghiên cứu.")
        return state