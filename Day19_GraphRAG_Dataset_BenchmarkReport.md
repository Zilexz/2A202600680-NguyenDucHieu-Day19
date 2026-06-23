# Day 19 Dataset GraphRAG Benchmark Report

## Summary
- Benchmark questions: 20
- Flat RAG total retrieval time: 2955.867 ms
- GraphRAG total retrieval time: 90.955 ms
- Flat RAG estimated tokens: 4327
- GraphRAG estimated tokens: 2282

Token usage is estimated from prompt/answer text length because this offline implementation does not call an external LLM API.

## Benchmark Table
| # | Question | Flat ms | Graph ms | GraphRAG Top Evidence |
|---|---|---:|---:|---|
| 1 | US electric vehicle sector sentiment analysis | 147.761 | 4.391 | Tài liệu: U.S. Electric Vehicle Investments Have Grown to $188 Billion ... |
| 2 | Financial performance of US electric vehicle companies | 145.588 | 4.018 | Tài liệu: NVIDIA Announces Financial Results for First Quarter Fiscal 2025 ... |
| 3 | Investor sentiment towards electric vehicle sector in the US | 148.752 | 4.839 | Tài liệu: China's EV sector to test offshore markets after Zeekr's strong US IPO |
| 4 | EV sales growth and market share | 145.313 | 4.224 | Tài liệu: EV Sales Growth Slows; Market Leader Tesla Stalls - Cox ... |
| 5 | Electric vehicle policy and regulations in the US | 145.092 | 4.086 | Các tài liệu liên quan đến 'policy': |
| 6 | Tesla sales performance in the electric vehicle market | 145.665 | 4.476 | Tài liệu: EV Sales Growth Slows; Market Leader Tesla Stalls - Cox ... |
| 7 | Lucid Motors financial results and market outlook | 147.836 | 4.982 | Tài liệu: NVIDIA Announces Financial Results for First Quarter Fiscal 2025 ... |
| 8 | Rivian quarterly financial performance | 151.458 | 4.529 | Tài liệu: NVIDIA Announces Financial Results for First Quarter Fiscal 2025 ... |
| 9 | Polestar electric vehicle financial results | 150.607 | 4.063 | Tài liệu: Polestar releases third quarter 2023 financial results \| Polestar |
| 10 | VinFast financial results electric vehicle market | 152.225 | 4.258 | Tài liệu: VinFast Reports Unaudited Third Quarter 2024 Financial Results |
| 11 | Zeekr electric vehicle IPO and financial results | 148.228 | 4.727 | Tài liệu: ZEEKR Reports First Quarter 2024 Unaudited Financial Results ... |
| 12 | US dealer sentiment electric vehicle market | 149.133 | 3.911 | Tài liệu: U.S. Automobile Dealer Sentiment Index: As Market Uncertainty ... |
| 13 | Global EV Outlook 2024 market trends | 146.023 | 5.095 | Tài liệu: Multi-Asset Mid-Year Outlook: Global Growth Picture Supports Risk ... |
| 14 | Electric vehicle adoption across US cities | 146.652 | 4.774 | Tài liệu: Evaluating electric vehicle market growth across U.S. cities ... |
| 15 | EV charging infrastructure and market growth | 146.909 | 4.654 | Tài liệu: US electric vehicle charging market growth: PwC |
| 16 | Battery electric vehicle competition in the US | 147.319 | 4.541 | Các tài liệu liên quan đến 'battery': |
| 17 | China EV companies entering offshore markets | 147.989 | 5.290 | Tài liệu: China's EV sector to test offshore markets after Zeekr's strong US IPO |
| 18 | Mercedes-Benz electric vehicle annual results | 147.204 | 4.836 | Tài liệu: Full Year Results and Annual Report 2023 \| Mercedes-Benz Group ... |
| 19 | NVIDIA automotive financial results electric vehicles | 148.800 | 4.577 | Tài liệu: NVIDIA Announces Financial Results for First Quarter Fiscal 2025 ... |
| 20 | US-China tensions electric vehicle sector | 147.313 | 4.684 | Tài liệu: US-China tensions: are EVs next in the firing line? - Economist ... |

## Notes
- The dataset graph links documents to query nodes and keyword nodes extracted from title, snippet, query, and content.
- Flat RAG ranks documents by token overlap across the raw text fields.
- GraphRAG retrieves through graph nodes, which makes related document clusters easier to inspect.
