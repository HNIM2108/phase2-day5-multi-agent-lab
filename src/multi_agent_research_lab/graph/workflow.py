from langgraph.graph import StateGraph, END
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient
from multi_agent_research_lab.agents.supervisor import SupervisorAgent
from multi_agent_research_lab.agents.researcher import ResearcherAgent
from multi_agent_research_lab.agents.analyst import AnalystAgent
from multi_agent_research_lab.agents.writer import WriterAgent

class MultiAgentWorkflow:
    def __init__(self) -> None:
        self.llm_client = LLMClient()
        self.search_client = SearchClient()
        
        self.supervisor = SupervisorAgent(self.llm_client)
        self.researcher = ResearcherAgent(self.llm_client, self.search_client)
        self.analyst = AnalystAgent(self.llm_client)
        self.writer = WriterAgent(self.llm_client)
        
        self.graph = self.build()

    def build(self) -> object:
        workflow = StateGraph(ResearchState)
        
        def supervisor_node(state: ResearchState) -> ResearchState:
            # Sử dụng biến đếm iteration có sẵn trong ResearchState
            if state.iteration > 10:
                print("\n🚨 [GUARDRAIL] Đạt số vòng lặp tối đa! Tự động ngắt hệ thống để tránh lặp vô hạn.")
                return state
            return self.supervisor.run(state)

        workflow.add_node("supervisor", supervisor_node)
        workflow.add_node("researcher", lambda state: self.researcher.run(state))
        workflow.add_node("analyst", lambda state: self.analyst.run(state))
        workflow.add_node("writer", lambda state: self.writer.run(state))
        
        workflow.set_entry_point("supervisor")
        
        workflow.add_edge("researcher", "supervisor")
        workflow.add_edge("analyst", "supervisor")
        workflow.add_edge("writer", "supervisor")
        
        # Hàm đọc thông tin định tuyến an toàn từ lịch sử kết quả của Supervisor
        def router_condition(state: ResearchState):
            if not state.agent_results:
                return END
            
            # Lấy bản ghi cuối cùng của supervisor
            last_res = state.agent_results[-1]
            next_step = last_res.metadata.get("next_agent", "__end__") if last_res.metadata else "__end__"
            
            if next_step == "__end__" or next_step is None:
                return END
            return next_step

        workflow.add_conditional_edges(
            "supervisor",
            router_condition,
            {
                "researcher": "researcher",
                "analyst": "analyst",
                "writer": "writer",
                END: END
            }
        )
        return workflow.compile()

    def run(self, state: ResearchState) -> ResearchState:
        result = self.graph.invoke(state)
        if isinstance(result, dict):
            return ResearchState(**result)
        return result