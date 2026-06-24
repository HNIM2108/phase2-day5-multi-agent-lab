import os
import logging
from typing import Optional, Type
from openai import OpenAI
from pydantic import BaseModel
# Thư viện hỗ trợ tự động tìm kiếm và nạp file .env ở thư mục cha
from dotenv import load_dotenv, find_dotenv

logger = logging.getLogger(__name__)

class LLMClient:
    """Client gọi Gemini 2.5 Flash thông qua giao thức tương thích OpenAI."""
    
    def __init__(self, api_key: Optional[str] = None):
        # Tự động tìm và nạp file .env từ thư mục gốc
        load_dotenv(find_dotenv())
        
        # Lấy key từ biến môi trường
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "❌ Lỗi: Không tìm thấy API Key! Vui lòng kiểm tra lại file .env ở thư mục gốc "
                "hoặc chắc chắn đã điền biến OPENAI_API_KEY."
            )
            
        # Endpoint chính thức kết nối tính năng tương thích OpenAI của Google AI Studio
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        # Sử dụng bản flash-lite để chạy mượt mà và chống nghẽn 503
        self.model_name = "gemini-2.5-flash-lite"

    def generate(self, prompt: str, system_instruction: Optional[str] = None, temperature: float = 0.0) -> str:
        """Hàm sinh văn bản thông thường cho các Worker Agent."""
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"❌ Lỗi gọi LLM: {e}")
            raise e

    def generate_structured(self, prompt: str, response_model: Type[BaseModel], system_instruction: Optional[str] = None) -> BaseModel:
        """Hàm sinh cấu trúc JSON ép kiểu qua Pydantic cho Supervisor."""
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.beta.chat.completions.parse(
                model=self.model_name,
                messages=messages,
                response_format=response_model,
                temperature=0.0
            )
            return response.choices[0].message.parsed
        except Exception as e:
            logger.error(f"❌ Lỗi sinh định dạng JSON cấu trúc: {e}")
            raise e