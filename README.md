# Projects
Four AI-assisted portfolio applications. Launch each from its own directory in a separate Python virtual environment.

| Project | Try it | Core implementation |
| --- | --- | --- |
| [Atlas AI](atlas-ai/) | Ask how the pilot performed by region | Document retrieval, LLM tool calling, SQLite aggregation, source validation, React |
| [QuantIQ](quantiq/) | Compare portfolio drawdowns over the same window | Relational positions model, pandas risk analytics, Streamlit dashboard, Power BI measures |
| [VisionAI](visionai/) | Find a product from a description or image | Pillow ranking, optional PyTorch CLIP embeddings, cosine ranking, related items, retrieval evaluation, React |
| [OrbitGuard](orbitguard/) | Review flagged login bursts and privilege changes | Python detection across 1,000 synthetic records and a JavaScript dashboard |

## Local verification
From the repository root run `python -m pip install pandas pillow` followed by `python -m unittest discover -s tests -v`. The 18 tests cover local retrieval, reporting, financial calculations and security monitoring. Optional hosted LLM and pretrained CLIP inference require separate configuration.
