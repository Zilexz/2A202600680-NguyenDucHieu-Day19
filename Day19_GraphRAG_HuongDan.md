# Hướng dẫn hoàn thành bài tập Day 19: Xây dựng hệ thống GraphRAG

## 1. Tổng quan yêu cầu
Bài tập yêu cầu xây dựng một pipeline GraphRAG cho tập dữ liệu Tech Company Corpus. Nội dung chính gồm:
- Trích xuất thực thể và quan hệ từ văn bản thô.
- Xây dựng đồ thị tri thức (Graph).
- Thực hiện truy vấn đa bước (Multi-hop query) trên đồ thị.
- So sánh GraphRAG với Flat RAG về độ chính xác và hiện tượng ảo giác.

## 2. Mục tiêu của bài
- Hiểu cách một LLM xác định node (thực thể) và edge (quan hệ).
- Hiểu vai trò của deduplication trong đồ thị.
- Hiểu khác biệt giữa truy vấn đồ thị và truy vấn vector.
- Làm quen với NetworkX, Neo4j, NodeRAG.

## 3. Chuẩn bị môi trường (Environment setup)
### 3.1. Cài thư viện cần thiết
Chạy các lệnh sau trong terminal:

```powershell
pip install networkx matplotlib neo4j openai pandas
pip install noderag
pip install langchain langchain-openai
```

### 3.2. Mục đích bước này
- `networkx`: tạo và thao tác đồ thị offline.
- `matplotlib`: vẽ đồ thị để kiểm tra.
- `neo4j`: nếu muốn lưu đồ thị bằng cơ sở dữ liệu đồ thị và trực quan hóa.
- `openai`: tích hợp LLM để trích xuất thực thể và trả lời.
- `pandas`: xử lý dữ liệu văn bản bảng.
- `noderag`: framework hỗ trợ GraphRAG.
- `langchain`: nếu sử dụng pipeline truy vấn và định dạng prompt.

## 4. Phần 1: Nghiên cứu và chuẩn bị dữ liệu
### 4.1. Hiểu quy trình xử lý dữ liệu đồ thị
- Entity Extraction: phân biệt được node với thuộc tính. Node thường là thực thể chính như công ty, người sáng lập, năm. Thuộc tính là thông tin bổ sung như địa điểm, ngành nghề.
- Relation Extraction: rút ra mối quan hệ giữa các thực thể, ví dụ `FOUNDED_BY`, `FOUNDED_IN`.
- Deduplication: loại trùng lặp giúp đồ thị sạch, không tạo nhiều node giống nhau cho cùng một thực thể.

### 4.2. So sánh truy vấn
- BFS trên đồ thị: tìm kiếm các node liên quan theo cấu trúc quan hệ và độ lân cận.
- Tìm kiếm vector: dựa trên độ tương đồng embedding, không theo cấu trúc quan hệ.

## 5. Phần 2: Triển khai từng bước
### Bước 1: Trích xuất thực thể và quan hệ (Indexing)
Mục đích: chuyển văn bản thô thành các triple (subject, predicate, object).

Ví dụ:
- Input: "OpenAI được thành lập bởi Sam Altman và Elon Musk vào năm 2015."
- Output:
  - (OpenAI, FOUNDED_BY, Sam Altman)
  - (OpenAI, FOUNDED_BY, Elon Musk)
  - (OpenAI, FOUNDED_IN, 2015)

#### Cách thực hiện:
1. Dùng LLM để tách câu thành thực thể và quan hệ.
2. Chuẩn hóa tên thực thể (ví dụ: `OpenAI` luôn viết nhất quán).
3. Loại bỏ trùng lặp triple.

#### Mục đích:
- Có dữ liệu cấu trúc để tạo đồ thị.
- Giảm ảo giác khi LLM trực tiếp trả lời bằng văn bản thô.

### Bước 2: Xây dựng đồ thị (Construction)
Có 3 lựa chọn:
- NetworkX: dễ dùng, phù hợp prototyping.
- Neo4j: lưu trữ đồ thị chuyên nghiệp, trực quan.
- NodeRAG: giải pháp all-in-one hỗ trợ GraphRAG.

#### Với NetworkX:
- Tạo graph với `nx.MultiDiGraph()` hoặc `nx.DiGraph()`.
- Thêm node cho từng thực thể.
- Thêm edge với label cho từng quan hệ.

Ví dụ mã Python:
```python
import networkx as nx

g = nx.DiGraph()
triples = [
    ("OpenAI", "FOUNDED_BY", "Sam Altman"),
    ("OpenAI", "FOUNDED_BY", "Elon Musk"),
    ("OpenAI", "FOUNDED_IN", "2015"),
]
for subj, rel, obj in triples:
    g.add_node(subj, type="entity")
    g.add_node(obj, type="entity")
    g.add_edge(subj, obj, relation=rel)
```

#### Mục đích:
- Dữ liệu trở thành đồ thị để truy vấn theo quan hệ.
- Giúp câu trả lời dựa trên cấu trúc tri thức, không chỉ embedding.

### Bước 3: Thực thi truy vấn (Querying)
Mục đích: nhận câu hỏi từ người dùng, tìm thực thể trong đồ thị, duyệt 2-hop, tổng hợp thông tin.

#### Quy trình:
1. Nhận câu hỏi.
2. Tách thực thể chính ra bằng LLM hoặc quy tắc đơn giản.
3. Tìm node tương ứng trong đồ thị.
4. Duyệt lân cận trong phạm vi 2-hop.
5. Gom các câu trả lời từ node/edge thành một đoạn văn.
6. Gửi đoạn văn này cho LLM để tinh chỉnh câu trả lời.

#### Ví dụ mã:
```python
def find_main_entity(question):
    # Dùng LLM để trả về thực thể chính hoặc heuristic đơn giản
    return "OpenAI"

entity = find_main_entity("Ai đã thành lập OpenAI?")
if entity in g:
    neighbors = list(g.neighbors(entity))
    # Duyệt 2-hop
    two_hop = set(neighbors)
    for n in neighbors:
        two_hop.update(g.neighbors(n))

    facts = []
    for n in two_hop:
        for _, obj, data in g.out_edges(n, data=True):
            facts.append(f"{n} {data['relation']} {obj}")

    context = "\n".join(facts)
    # Gửi context này cho LLM để tạo câu trả lời tự nhiên
```

#### Mục đích:
- Truy vấn dựa trên đồ thị giúp giữ nguyên quan hệ logic.
- Hạn chế lỗi ảo giác khi LLM có bằng chứng từ cấu trúc.

### Bước 4: So sánh và đánh giá (Evaluation)
- Thiết kế 5 câu hỏi phức tạp.
- Chạy trên Flat RAG (chỉ vector search) và GraphRAG.
- Ghi lại mỗi câu hỏi:
  - Flat RAG trả lời ra sao.
  - GraphRAG trả lời ra sao.
  - Trường hợp Flat RAG bị ảo giác và GraphRAG đúng.

#### Mục đích:
- Đánh giá hiệu quả GraphRAG so với Flat RAG.
- Chứng minh đồ thị giúp giảm sai lệch thông tin.

## 6. Gợi ý cấu trúc báo cáo nộp bài
1. Giới thiệu mục tiêu.
2. Mô tả pipeline GraphRAG.
3. Trình bày cách trích xuất và xây dựng đồ thị.
4. Minh họa truy vấn mẫu.
5. Bảng so sánh Flat RAG vs GraphRAG.
6. Phân tích chi phí token và thời gian.
7. Kết luận ngắn gọn.

## 7. Chú ý thêm
- Nếu dùng Neo4j, hãy chạy Neo4j Desktop hoặc Docker.
- Nếu dùng NodeRAG, tham khảo tài liệu để biết cách tạo index và truy vấn.
- Lưu giữ ảnh chụp màn hình đồ thị nếu cần nộp.

---

## 8. Tóm tắt chi tiết các bước và tác dụng
- Bước 1: Indexing
  - Tác dụng: tạo triple từ văn bản, chuẩn bị dữ liệu cấu trúc.
- Bước 2: Construction
  - Tác dụng: chuyển triple thành đồ thị để truy vấn quan hệ.
- Bước 3: Querying
  - Tác dụng: tìm thông tin liên quan bằng duyệt đồ thị và tổng hợp câu trả lời.
- Bước 4: Evaluation
  - Tác dụng: so sánh độ chính xác và phát hiện hallucination.
