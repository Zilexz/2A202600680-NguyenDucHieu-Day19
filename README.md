# Day19 GraphRAG Lab

## Mục tiêu
Hoàn thành pipeline GraphRAG cho Tech Company Corpus và dataset thực tế gồm 70 file văn bản.

## File chính
- `Day19_GraphRAG.py`: pipeline GraphRAG mẫu với Tech Company Corpus.
- `Day19_GraphRAG.ipynb`: notebook chạy pipeline mẫu từng bước.
- `Day19_GraphRAG_Dataset.py`: pipeline GraphRAG cho dataset thực tế.
- `Day19_UserDatasetParser.py`: parser dataset và tạo `user_dataset_summary.json`.
- `Day19_GraphRAG_FinalReport.md`: báo cáo tổng hợp để nộp bài.
- `Day19_GraphRAG_BenchmarkReport.md`: bảng benchmark 20 câu cho corpus mẫu.
- `Day19_GraphRAG_Dataset_BenchmarkReport.md`: bảng benchmark 20 câu cho dataset thực tế.

## Dataset
- `user_dataset_download`: file ZIP đã tải về.
- `user_dataset/dataset`: thư mục giải nén gồm 70 file `.txt`.
- `user_dataset_summary.json`: dữ liệu đã parse từ 70 file.

## Cài đặt
```bash
python -m pip install -r requirements.txt
```

## Chạy bài lab
```bash
python Day19_GraphRAG.py
python Day19_GraphRAG_Dataset.py
```

Nếu cần parse lại dataset từ thư mục gốc:
```bash
python Day19_UserDatasetParser.py
```

## Kết quả tạo ra
- `TechCompanyCorpus.json`
- `Day19_GraphRAG_Graph.png`
- `Day19_GraphRAG_Evaluation.json`
- `Day19_GraphRAG_BenchmarkReport.md`
- `Day19_GraphRAG_Dataset_Graph.png`
- `Day19_GraphRAG_Dataset_Evaluation.json`
- `Day19_GraphRAG_Dataset_BenchmarkReport.md`

## Nội dung đã hoàn thành
1. Trích xuất triple từ văn bản.
2. Xây dựng knowledge graph bằng NetworkX.
3. Truy vấn GraphRAG theo node/edge và reverse-edge.
4. So sánh Flat RAG với GraphRAG.
5. Benchmark 20 câu theo yêu cầu đề bài.
6. Lưu ảnh đồ thị, JSON evaluation, benchmark report, thời gian chạy và ước lượng token.

## Ghi chú
Pipeline chạy offline, không gọi OpenAI API hoặc LLM bên ngoài. Vì vậy token usage trong report là ước lượng dựa trên độ dài câu hỏi và câu trả lời.
