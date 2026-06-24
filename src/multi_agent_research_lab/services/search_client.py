import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SearchClient:
    """Mock Search Client siêu nhẹ không tốn API Key."""
    
    def __init__(self, api_key: str = None):
        # Không cần xử lý key thực tế
        pass

    def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Hàm mô phỏng tìm kiếm trả về kiến thức GraphRAG chuẩn production."""
        logger.info(f"🔍 [Mock Search] Đang tìm kiếm từ khóa: '{query}'")
        
        # Kho dữ liệu kiến thức phục vụ bài lab
        mock_database = [
            {
                "title": "Microsoft GraphRAG Framework Overview",
                "content": "Microsoft GraphRAG kết hợp Kiến thức Đồ thị (Knowledge Graph) với RAG truyền thống. Nó sử dụng LLM để xây dựng đồ thị từ văn bản thô, nhóm các thực thể thành các cộng đồng (communities) ở nhiều cấp độ phân cấp để tóm tắt thông tin toàn cục.",
                "source": "https://arxiv.org/abs/2404.16130"
            },
            {
                "title": "State-of-the-art in Knowledge Graph RAG",
                "content": "Hệ thống GraphRAG hiện đại sử dụng các truy vấn đa bước (Multi-hop Querying). Nó giúp vượt qua giới hạn của Flat RAG (tìm kiếm vector thuần túy) nhờ khả năng liên kết dữ liệu gián tiếp và giải quyết hiện tượng ảo giác khi cần tổng hợp thông tin diện rộng.",
                "source": "https://github.com/microsoft/graphrag"
            },
            {
                "title": "GraphRAG vs Flat RAG Performance Benchmarks",
                "content": "Thực nghiệm cho thấy GraphRAG có chi phí xây dựng chỉ mục ban đầu (Indexing Cost) cao do phải gọi LLM bóc tách thực thể, nhưng lượng token tiêu thụ khi truy vấn (Querying Token) giảm từ 30% đến 40% và cho câu trả lời bao quát tốt hơn.",
                "source": "https://www.microsoft.com/en-us/research/blog/graphrag/"
            }
        ]
        
        return mock_database[:max_results]