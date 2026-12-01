import csv
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
for folder in ("atlas-ai", "quantiq", "visionai", "orbitguard"):
    sys.path.insert(0, str(ROOT / folder))
from engine import BRIEF, evidence, report
from pipeline import build as positions, analyze, asset_returns
from catalog import build as catalog, ROOT as IMAGES
from retrieval import rank
from monitor import classify, generate

class AtlasTests(unittest.TestCase):
    def test_region_aggregation(self):
        self.assertIn("East: $103,000 booked revenue.", evidence(BRIEF,"region","region").values())

    def test_stage_aggregation(self):
        self.assertIn("Pilot: $77,000 booked revenue.", evidence(BRIEF,"stage","stage").values())

    def test_unknown_dimension(self):
        with self.assertRaises(ValueError):
            evidence(BRIEF,"sales","unknown")

    def test_passage_retrieval(self):
        rows = evidence("Apples arrived. Procurement stalled.","procurement","region")
        self.assertEqual(next(iter(rows)), "D2")

    @patch.dict(os.environ, {"OPENAI_API_KEY":""})
    def test_report_citations(self):
        rows = evidence(BRIEF,"stage","stage")
        findings = report("stage",BRIEF)["findings"]
        self.assertEqual({f["source"]:f["text"] for f in findings},rows)

class FinanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = positions()
        cls.returns = asset_returns(cls.data)

    def test_return_records(self):
        self.assertEqual(len(self.returns),1008)
        self.assertFalse(self.returns.duplicated(["symbol","day"]).any())

    def test_daily_return(self):
        rows = self.data.query("symbol=='LUM' and portfolio=='Growth'")
        self.assertAlmostEqual(self.returns.query("symbol=='LUM'").iloc[0].daily_return,
                               rows.iloc[1].close / rows.iloc[0].close - 1)

    def test_portfolio_valuation(self):
        rows = self.data.query("portfolio=='Growth'")
        nav, metrics = analyze(rows)
        first = rows[rows.day==rows.day.min()]
        self.assertAlmostEqual(nav.iloc[0],sum(first.close*first.units))
        self.assertAlmostEqual(metrics["Total return"],nav.iloc[-1]/nav.iloc[0]-1)

    def test_risk_metrics(self):
        import pandas as pd
        _, metrics = analyze(pd.DataFrame({"day":[1,2,3],"value":[100,120,90]}))
        self.assertAlmostEqual(metrics["Maximum drawdown"],-.25)
        self.assertAlmostEqual(metrics["Annualized volatility"],.45/(2**.5)*252**.5)

    def test_export_matches_pipeline(self):
        with (ROOT/"quantiq/reports/asset_returns.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows),len(self.returns))
        self.assertAlmostEqual(float(rows[-1]["daily_return"]),self.returns.iloc[-1].daily_return)

@patch.dict(os.environ, {"VISION_ENGINE":"pillow"})
class VisionTests(unittest.TestCase):
    def test_catalog_size(self):
        self.assertEqual(len({p["id"] for p in catalog()}),12)

    def test_text_search(self):
        self.assertEqual(rank(text="yellow coffee cup")[0]["id"],"gold-mug")

    def test_image_search(self):
        for item in catalog():
            with Image.open(IMAGES/(item["id"]+".png")) as image:
                self.assertEqual(rank(image=image)[0]["id"],item["id"])

    def test_related_ranking(self):
        results = rank(related="sage-shirt")
        self.assertEqual(len(results),11)
        self.assertNotIn("sage-shirt",[p["id"] for p in results])
        scores = [p["score"] for p in results]
        self.assertEqual(scores,sorted(scores,reverse=True))

class MonitorTests(unittest.TestCase):
    def test_event_count(self):
        self.assertEqual(len({e["id"] for e in generate()}),1000)

    def test_burst_threshold(self):
        rows = classify(generate()[:5])
        self.assertEqual([bool(r["alerts"]) for r in rows],[False,False,False,True,True])

    def test_window_expiry(self):
        events = generate()[:4]
        events[-1]["time"]="2025-01-02T01:00:00+00:00"
        self.assertFalse(classify(events)[-1]["alerts"])

    def test_privilege_review(self):
        events = classify(generate())
        self.assertTrue(any(e["action"]=="privilege_change" for e in events))
        self.assertTrue(all("Privilege change for review" in e["alerts"] for e in events if e["action"]=="privilege_change"))
