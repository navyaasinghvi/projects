# VisionAI
Search twelve original product illustrations by description or uploaded image. Each product links to its nearest neighbors. In CLIP mode the service encodes catalog images once per process with CLIP ViT-B/32, normalizes text and image projections with PyTorch, and orders candidates by cosine similarity. Related-product queries exclude the seed item.

From this directory, in a Python 3.11+ virtual environment:

    pip install -r requirements.txt
    uvicorn app:app --port 8003

Visit http://localhost:8003. The default Pillow engine runs offline. Set VISION_ENGINE=clip to enable CLIP. In that mode the first search downloads the pretrained Hugging Face checkpoint. React loads from a pinned CDN release. Try “a ceramic coffee cup in navy”, upload a catalog image, or choose Find similar.

    python evaluate.py

The evaluation reports exact-item Recall@1 and mean reciprocal rank over twelve color-and-category prompts. This small synthetic benchmark checks retrieval behavior. Real-world fashion relevance would require a labeled photographic catalog.

Offline text search matches color and category terms and synonyms. Offline image search compares background-subtracted thumbnail pixels. The evaluation prints metrics for the selected engine.
