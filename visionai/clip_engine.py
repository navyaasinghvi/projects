from functools import lru_cache
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import CLIPModel, CLIPProcessor
from catalog import ROOT, build

@lru_cache(maxsize=1)
def index():
    items = build()
    name = "openai/clip-vit-base-patch32"
    model = CLIPModel.from_pretrained(name).eval()
    processor = CLIPProcessor.from_pretrained(name)
    images = [Image.open(ROOT / (item["id"]+".png")).convert("RGB") for item in items]
    with torch.inference_mode():
        pixels = processor(images=images,return_tensors="pt").pixel_values
        vectors = model.visual_projection(model.vision_model(pixel_values=pixels).pooler_output)
    return items,model,processor,F.normalize(vectors)

@torch.inference_mode()
def rank(text=None,image=None,related=None):
    items,model,processor,vectors = index()
    if related:
        idx = next(i for i,item in enumerate(items) if item["id"]==related)
        query = vectors[idx:idx+1]
    elif image is not None:
        pixels = processor(images=image,return_tensors="pt").pixel_values
        query = model.visual_projection(model.vision_model(pixel_values=pixels).pooler_output)
    else:
        tokens = processor(text=[text],return_tensors="pt",truncation=True)
        query = model.text_projection(model.text_model(**tokens).pooler_output)
    scores = (vectors @ F.normalize(query).T).flatten()
    return [dict(items[i],score=round(scores[i].item(),4)) for i in scores.argsort(descending=True).tolist() if items[i]["id"]!=related]
