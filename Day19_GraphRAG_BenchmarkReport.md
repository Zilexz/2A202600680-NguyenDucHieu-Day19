# Day 19 GraphRAG Benchmark Report

## Summary
- Benchmark questions: 20
- Flat RAG correct: 20/20
- GraphRAG correct: 20/20
- Flat RAG total retrieval time: 1.354 ms
- GraphRAG total retrieval time: 1.510 ms
- Flat RAG estimated tokens: 1164
- GraphRAG estimated tokens: 598

Token usage is estimated from prompt/answer text length because this offline implementation does not call an external LLM API.

## Benchmark Table
| # | Question | Expected | Flat Correct | Graph Correct | Flat ms | Graph ms |
|---|---|---|---|---|---:|---:|
| 1 | Ai là người sáng lập OpenAI? | Sam Altman, Elon Musk | True | True | 0.096 | 0.188 |
| 2 | OpenAI được thành lập vào năm nào? | 2015 | True | True | 0.076 | 0.077 |
| 3 | Công ty nào có trụ sở tại Seattle? | Amazon | True | True | 0.073 | 0.080 |
| 4 | Tesla sản xuất sản phẩm gì? | xe điện, pin năng lượng | True | True | 0.072 | 0.079 |
| 5 | Công ty nào phát triển Android? | Google | True | True | 0.069 | 0.070 |
| 6 | Google có trụ sở ở đâu? | Mountain View | True | True | 0.066 | 0.072 |
| 7 | Microsoft được thành lập bởi ai? | Bill Gates, Paul Allen | True | True | 0.066 | 0.075 |
| 8 | Apple được thành lập vào năm nào? | 1976 | True | True | 0.066 | 0.082 |
| 9 | Amazon được thành lập bởi ai? | Jeff Bezos | True | True | 0.066 | 0.067 |
| 10 | Facebook có những người sáng lập nào? | Mark Zuckerberg, Eduardo Saverin | True | True | 0.067 | 0.081 |
| 11 | Công ty nào có trụ sở tại Cupertino? | Apple | True | True | 0.065 | 0.065 |
| 12 | Công ty nào phát triển Windows? | Microsoft | True | True | 0.063 | 0.062 |
| 13 | Công ty nào cung cấp AWS? | Amazon | True | True | 0.062 | 0.061 |
| 14 | Tesla được thành lập vào năm nào? | 2003 | True | True | 0.067 | 0.067 |
| 15 | Công ty nào có trụ sở tại Menlo Park? | Facebook | True | True | 0.065 | 0.063 |
| 16 | Apple phát triển sản phẩm gì? | iPhone, MacBook | True | True | 0.064 | 0.069 |
| 17 | Google được thành lập vào năm nào? | 1998 | True | True | 0.062 | 0.064 |
| 18 | Công ty nào được thành lập bởi Elon Musk? | OpenAI, Tesla | True | True | 0.063 | 0.064 |
| 19 | Công ty nào được thành lập bởi Steve Jobs? | Apple | True | True | 0.063 | 0.063 |
| 20 | Công ty nào có trụ sở tại Redmond? | Microsoft | True | True | 0.063 | 0.061 |

## Notes
- GraphRAG uses extracted triples and graph traversal, so it preserves entity relations better than plain token matching.
- Flat RAG may return the right sentence plus unrelated sentences, which is the main hallucination risk in this lab.
- The implementation uses deterministic rule-based extraction for offline reproducibility.
