import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"src"))
from consultor_equipes.core import demo,diagnose,grafico_svg,parse_input
from consultor_equipes.web import PAGE
class Core(unittest.TestCase):
    def test_demo_bottlenecks(self):
        r=demo(); self.assertEqual(r["summary"]["people"],8); self.assertIn("Carla",r["summary"]["bottlenecks"])
    def test_sorted_by_strain(self):
        s=[i["score"] for i in demo()["items"]]; self.assertEqual(s,sorted(s,reverse=True))
    def test_suggestions_exist(self): self.assertTrue(demo()["summary"]["suggestions"])
    def test_balanced_person_ok(self):
        r=diagnose([{"name":"X","loadPct":60,"meetingsH":4,"focusH":24,"blockers":0,"queue":1}])
        self.assertEqual(r["items"][0]["status"],"ok")
    def test_validation(self):
        with self.assertRaises(ValueError): diagnose([])
        with self.assertRaises(ValueError): diagnose([{"name":"X","loadPct":999,"meetingsH":1,"focusH":1,"blockers":0,"queue":0}])
    def test_parse_wrapper(self): self.assertEqual(parse_input('{"people":[{"name":"X","loadPct":60,"meetingsH":4,"focusH":24,"blockers":0,"queue":1}]}')["summary"]["people"],1)
    def test_grafico_deterministic(self): self.assertEqual(grafico_svg(),grafico_svg()); self.assertIn("Carla",grafico_svg())
    def test_demo_deterministic(self): self.assertEqual(demo(),demo())
class I18n(unittest.TestCase):
    def test_three_dicts_same_keys(self):
        m=re.search(r"const I18N=(\{.*?\});\nconst KEY",PAGE,re.S); d=json.loads(m.group(1))
        self.assertEqual(set(d),{"en","pt","es"})
        self.assertEqual(set(d["en"]),set(d["pt"])); self.assertEqual(set(d["en"]),set(d["es"]))
    def test_selector_localstorage_default_en(self):
        for s in ['data-lang="en"','data-lang="pt"','data-lang="es"','localStorage','ara1266-lang','||"en"']: self.assertIn(s,PAGE)
    def test_readmes_link(self):
        en=(ROOT/"README.md").read_text(); pt=(ROOT/"README.pt-BR.md").read_text(); es=(ROOT/"README.es.md").read_text()
        self.assertIn("README.pt-BR.md",en); self.assertIn("README.es.md",en)
        self.assertIn("README.md",pt); self.assertIn("README.es.md",pt)
        self.assertIn("README.md",es); self.assertIn("README.pt-BR.md",es)
if __name__=="__main__": unittest.main()
