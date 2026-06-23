# So sánh Flat RAG và GraphRAG

## Flat RAG
- Truy vấn bằng token matching giữa câu hỏi và văn bản thô.
- Dễ triển khai, chạy nhanh, không cần xây dựng cấu trúc graph.
- Dễ kéo thêm câu/tài liệu không liên quan nếu chúng có nhiều token trùng với câu hỏi.

## GraphRAG
- Chuyển văn bản thành node và edge, sau đó truy vấn theo quan hệ.
- Giữ được cấu trúc tri thức như công ty, người sáng lập, năm thành lập, trụ sở, sản phẩm.
- Hỗ trợ truy vấn reverse-edge, ví dụ từ `Seattle` tìm ngược về `Amazon`.

## Kết quả benchmark
- Corpus mẫu có 20 câu benchmark trong `Day19_GraphRAG_BenchmarkReport.md`.
- Dataset thực tế có 20 câu benchmark trong `Day19_GraphRAG_Dataset_BenchmarkReport.md`.
- Kết quả chi tiết được lưu ở `Day19_GraphRAG_Evaluation.json` và `Day19_GraphRAG_Dataset_Evaluation.json`.

## Kết luận
GraphRAG phù hợp hơn khi câu hỏi cần quan hệ rõ ràng giữa thực thể. Flat RAG vẫn hữu ích để lấy ngữ cảnh nhanh, nhưng có nguy cơ đưa thêm thông tin nhiễu nếu chỉ dựa vào trùng token.
