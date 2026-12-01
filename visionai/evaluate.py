from retrieval import rank
from catalog import build
def evaluate():
    queries = {"tote":"a shopping bag with handles","shirt":"a short sleeved t-shirt","mug":"a ceramic coffee cup"}
    ranks = []
    for item in build():
        color,kind = item["id"].split("-")
        results = rank(text=f"{queries[kind]} in {color}")
        ranks.append(1+next(i for i,r in enumerate(results) if r["id"]==item["id"]))
    print(f"{len(ranks)} catalog queries | Recall@1 {ranks.count(1)/len(ranks):.3f} | MRR {sum(1/r for r in ranks)/len(ranks):.3f}")
if __name__=="__main__":
    evaluate()
