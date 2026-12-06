import unittest
import tempfile
from pathlib import Path
from core import Monitor, snapshot
class TestMonitor(unittest.TestCase):
    def test_changes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/'a').write_text('a'); (p/'b').write_text('b')
            m=Monitor(p); (p/'a').write_text('changed'); (p/'b').unlink(); (p/'c').write_text('c')
            score,diff=m.scan(); self.assertEqual(score,30); self.assertEqual({x[1] for x in diff},{'CREATED','DELETED','MODIFIED'}); self.assertEqual(len(m.events),3)
            m.scan(); self.assertEqual(len(m.events),3)
    def test_mass_change(self):
        with tempfile.TemporaryDirectory() as d:
            m=Monitor(d)
            for i in range(10): (Path(d)/str(i)).write_text('demo')
            self.assertEqual(m.scan()[0],100)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d: self.assertEqual(snapshot(d),{})
if __name__=='__main__': unittest.main()
