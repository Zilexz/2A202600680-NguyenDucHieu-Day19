# Báo cáo hoàn thành Lab Day 19 - GraphRAG

## 1. Nội dung hoàn thành
- Triển khai pipeline GraphRAG cho `TechCompanyCorpus`.
- Trích xuất thực thể và quan hệ thành triple như `FOUNDED_BY`, `FOUNDED_IN`, `HEADQUARTERS`, `DEVELOPS`, `PRODUCES`, `PROVIDES`.
- Xây dựng đồ thị tri thức bằng NetworkX và lưu ảnh bằng Matplotlib.
- Thực hiện truy vấn GraphRAG theo node, edge và reverse-edge.
- So sánh GraphRAG với Flat RAG dùng token matching.
- Chạy benchmark 20 câu cho corpus mẫu theo yêu cầu đề bài.
- Chạy pipeline riêng cho dataset thực tế gồm 70 file `.txt`.
- Ghi lại thời gian truy vấn và ước lượng token cho từng câu hỏi.

## 2. File nộp bài
- `Day19_GraphRAG.py`: mã nguồn chính cho corpus mẫu.
- `Day19_GraphRAG.ipynb`: notebook hướng dẫn/chạy tương tác.
- `Day19_GraphRAG_Dataset.py`: mã nguồn cho dataset thực tế.
- `Day19_UserDatasetParser.py`: parser dataset.
- `Day19_GraphRAG_Graph.png`: ảnh đồ thị corpus mẫu.
- `Day19_GraphRAG_Dataset_Graph.png`: ảnh đồ thị dataset thực tế.
- `Day19_GraphRAG_Evaluation.json`: kết quả benchmark 20 câu cho corpus mẫu.
- `Day19_GraphRAG_Dataset_Evaluation.json`: kết quả benchmark 20 câu cho dataset thực tế.
- `Day19_GraphRAG_BenchmarkReport.md`: bảng so sánh Flat RAG và GraphRAG cho 20 câu corpus mẫu.
- `Day19_GraphRAG_Dataset_BenchmarkReport.md`: bảng so sánh 20 câu cho dataset thực tế.
- `README.md`: hướng dẫn chạy.

## 3. Kết quả chính
- Corpus mẫu tạo được graph gồm các công ty công nghệ, người sáng lập, năm thành lập, trụ sở và sản phẩm/dịch vụ.
- GraphRAG trả lời tốt các câu hỏi cần quan hệ rõ ràng, ví dụ công ty nào có trụ sở tại Seattle hoặc công ty nào được thành lập bởi Elon Musk.
- Flat RAG đôi khi lấy đúng câu đầu tiên nhưng kéo thêm các câu không liên quan, làm tăng rủi ro nhiễu thông tin.
- Dataset thực tế được biểu diễn thành graph document-query-keyword để truy vấn và kiểm tra liên kết tài liệu.

## 4. Chi phí và thời gian
- Pipeline hiện chạy offline, không gọi LLM API nên không phát sinh token thật.
- Token usage trong benchmark report là ước lượng từ độ dài câu hỏi và câu trả lời.
- Thời gian truy vấn được đo bằng `time.perf_counter()` và lưu trong các file JSON/report.

## 5. Cách chạy
```bash
python -m pip install -r requirements.txt
python Day19_GraphRAG.py
python Day19_GraphRAG_Dataset.py
```

## 6. Kết luận
Bài lab đã hoàn thành các deliverables chính: mã nguồn, ảnh đồ thị, benchmark 20 câu, so sánh Flat RAG/GraphRAG, phân tích thời gian và ước lượng token. Phiên bản này ưu tiên khả năng chạy offline ổn định và tái lập được kết quả trên máy local.
