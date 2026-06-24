# Design Template: Multi-Agent Research System

## Problem
Xây dựng một hệ thống trợ lý nghiên cứu khoa học thông minh, có khả năng nhận câu hỏi dài phức tạp từ người dùng, tự động lập kế hoạch truy xuất thông tin, phản biện phân tích kỹ thuật và biên soạn bài viết hoàn chỉnh có kèm nguồn dẫn chứng trích dẫn rõ ràng.

## Why multi-agent?
Một mô hình Single-Agent (Baseline) khi đối mặt với câu hỏi dài thường phải xử lý quá nhiều tác vụ cùng lúc (vừa tìm kiếm, vừa tóm tắt, vừa phản biện), dẫn đến hiện tượng loãng ngữ cảnh (context dilution), dễ bị ảo giác (hallucination) và câu trả lời mang tính bề nổi, thiếu chiều sâu kỹ thuật. Hệ thống Multi-Agent chia nhỏ trách nhiệm giúp tăng chất lượng đầu ra một cách rõ rệt.

## Agent roles

| Agent | Responsibility | Input | Output | Failure mode |
|---|---|---|---|---|
| **Supervisor** | Đọc trạng thái, lập kế hoạch và định tuyến luồng chạy sang các agent con thích hợp hoặc dừng đồ thị. | `ResearchState` hiện tại | Quyết định tên agent tiếp theo và chỉ thị công việc. | Ép kiểu sai cấu trúc JSON hoặc định tuyến sai chủ đề gốc. |
| **Researcher** | Tiếp nhận chỉ thị, gọi Search Engine thu thập dữ liệu nguồn và lưu trữ vào state. | Chỉ thị từ Supervisor | `research_notes` và danh sách `sources`. | Trả về mảng trống nếu từ khóa tìm kiếm quá hẹp. |
| **Analyst** | Đọc ghi chú nghiên cứu, thực hiện so sánh, phản biện, phân tích ưu nhược điểm kỹ thuật sâu sắc. | `research_notes` | `analysis_notes` | Bỏ sót các phản biện quan trọng nếu tài liệu nguồn nghèo nàn. |
| **Writer** | Tổng hợp toàn bộ dữ liệu nghiên cứu và phân tích để biên soạn bài tóm tắt khoa học 500 từ có trích dẫn nguồn. | `research_notes` + `analysis_notes` | `final_answer` (Bài viết hoàn chỉnh) | Thiếu link trích dẫn nguồn (URL) ở cuối bài viết. |

## Shared state
Sử dụng Pydantic `ResearchState` làm nguồn sự thật duy nhất (Single source of truth) truyền qua các Node của LangGraph để lưu giữ: `request`, `sources`, `research_notes`, `analysis_notes`, `final_answer`, và `agent_results` nhằm đảm bảo việc chuyển giao tác vụ (handoff) không bao giờ bị mất ngữ cảnh.

## Guardrails
- **Max iterations:** Giới hạn tối đa 6-10 vòng điều phối tại Supervisor nhằm ngăn chặn đồ thị rơi vào vòng lặp vô hạn gây sập tài khoản.
- **Validation:** Sử dụng tính năng Structured Outputs (`client.beta.chat.completions.parse`) ép Supervisor trả về đúng định dạng Pydantic Schema để bảo vệ tính đóng gói dữ liệu.