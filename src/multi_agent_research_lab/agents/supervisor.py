from pydantic import BaseModel, Field
from typing import Literal
import json
from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.core.schemas import AgentResult, AgentName
from multi_agent_research_lab.services.llm_client import LLMClient

class RouterResponse(BaseModel):
    next_agent: Literal["researcher", "analyst", "writer", "__end__"] = Field(
        description="Tên của Agent tiếp theo bằng chữ viết thường hoặc '__end__' nếu đã hoàn thành."
    )
    instructions: str = Field(description="Chỉ thị chi tiết công việc giao cho agent tiếp theo.")

class SupervisorAgent(BaseAgent):
    name = "supervisor"

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(self, state: ResearchState) -> ResearchState:
        print("\n" + "="*60)
        print("🧠 [SUPERVISOR] Đang phân tích trạng thái và điều phối luồng...")
        
        system_prompt = (
            "Bạn là một Giám sát viên hệ thống (Supervisor). Nhiệm vụ của bạn là điều phối "
            "3 chuyên gia (researcher, analyst, writer) để giải quyết câu hỏi nghiên cứu của người dùng.\n"
            "Quy trình logic bắt buộc:\n"
            "1. Nếu `research_notes` đang trống hoặc None -> Bạn BẮT BUỘC phải chọn next_agent là 'researcher'.\n"
            "2. Nếu đã có dữ liệu `research_notes` nhưng `analysis_notes` đang trống hoặc None -> Bạn phải chọn next_agent là 'analyst'.\n"
            "3. Nếu đã có đầy đủ tài liệu nghiên cứu và tài liệu phân tích kỹ thuật nhưng `final_answer` đang trống hoặc None -> Bạn phải chọn next_agent là 'writer'.\n"
            "4. Nếu bài viết `final_answer` đã được hoàn thiện xuất sắc và đầy đủ dẫn chứng -> Bạn phải chọn next_agent là '__end__'.\n"
            "Tuyệt đối tuân thủ tên agent bằng chữ viết thường."
        )
        
        user_prompt = f"""Câu hỏi gốc từ người dùng: {state.request.query}
Ghi chú nghiên cứu hiện tại (research_notes): {state.research_notes if state.research_notes else 'Trống'}
Ghi chú phân tích hiện tại (analysis_notes): {state.analysis_notes if state.analysis_notes else 'Trống'}
Bài viết cuối cùng hiện tại (final_answer): {state.final_answer if state.final_answer else 'Trống'}
"""
        
        response = self.llm.generate_structured(
            prompt=user_prompt,
            response_model=RouterResponse,
            system_instruction=system_prompt
        )
        
        print(f"👉 [ĐIỀU PHỐI] Bước tiếp theo: \033[94m{response.next_agent}\033[0m")
        print(f"📋 [Chỉ thị]: {response.instructions}")
        print("="*60)
        
        # Đóng gói quyết định vào trường metadata của AgentResult để workflow đọc một cách an toàn
        result_data = AgentResult(
            agent=AgentName.SUPERVISOR,
            content=response.instructions,
            metadata={"next_agent": response.next_agent, "instructions": response.instructions}
        )
        state.agent_results.append(result_data)
        state.record_route(self.name) #
        
        return state