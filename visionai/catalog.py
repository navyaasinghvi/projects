"""Generate a small original product catalog for reproducible retrieval demos."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent / "catalog"

def build():
    ROOT.mkdir(exist_ok=True)
    items = []
    for color,ink in [("coral","#bc553f"),("navy","#253550"),("sage","#768b6b"),("gold","#bf962d")]:
        for kind in ["tote","mug","shirt"]:
            key = f"{color}-{kind}"
            path = ROOT / f"{key}.png"
            if not path.exists():
                im = Image.new("RGB",(320,320),"#eeeae3")
                d = ImageDraw.Draw(im)
                if kind=="mug":
                    d.ellipse((186,108,269,188),outline=ink,width=16)
                    d.rounded_rectangle((73,97,212,227),20,fill=ink)
                    d.ellipse((75,88,210,110),fill="#4d3830",outline=ink,width=5)
                elif kind=="tote":
                    d.arc((114,45,206,165),180,360,fill=ink,width=12)
                    d.polygon([(75,111),(245,111),(233,257),(87,257)],fill=ink)
                else:
                    d.polygon([(106,75),(134,65),(160,82),(186,65),(214,75),(266,126),(228,157),(205,138),(207,248),(113,248),(115,138),(92,157),(54,126)],fill=ink)
                im.save(path)
            items.append({"id":key,"name":f"{color.title()} {kind}","image":f"/catalog/{key}.png"})
    return items
