"""Offline catalog retrieval with optional pretrained CLIP embeddings."""
import math
import os
import re
from functools import lru_cache
from PIL import Image, ImageChops
from catalog import build, ROOT

ALIASES = {"bag":"tote", "shopping":"tote", "cup":"mug", "coffee":"mug", "tee":"shirt",
           "green":"sage", "blue":"navy", "yellow":"gold", "pink":"coral"}

def descriptor(image):
    thumbnail = image.convert("RGB").resize((24, 24))
    background = Image.new("RGB", thumbnail.size, thumbnail.getpixel((0, 0)))
    pixels = ImageChops.difference(thumbnail, background).getdata()
    return tuple(channel / 255 for pixel in pixels for channel in pixel)

@lru_cache(maxsize=1)
def catalog_vectors():
    vectors = {}
    for item in build():
        with Image.open(ROOT / (item["id"] + ".png")) as image:
            vectors[item["id"]] = descriptor(image)
    return vectors

def rank(text=None, image=None, related=None):
    if os.getenv("VISION_ENGINE", "pillow") == "clip":
        from clip_engine import rank as clip_rank
        return clip_rank(text=text, image=image, related=related)
    items = build()
    if image is not None or related:
        vectors = catalog_vectors()
        query = vectors[related] if related else descriptor(image)
        def score(item):
            vector = vectors[item["id"]]
            return 1 - math.sqrt(sum((x-y)**2 for x,y in zip(query,vector)) / len(query))
    else:
        tokens = re.findall(r"[a-z]+", (text or "").lower())
        terms = {ALIASES.get(token, token) for token in tokens}
        def score(item):
            return len(terms.intersection(item["id"].split("-"))) / 2
    results = [dict(item, score=round(score(item), 6)) for item in items if item["id"] != related]
    return sorted(results, key=lambda item: -item["score"])
