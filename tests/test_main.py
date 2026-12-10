import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from main import analyze

class ProjectTests(unittest.TestCase):
    def test_result_01(self):
        self.assertEqual(analyze({'list_price_cents': 10000, 'quoted_price_cents': 9000, 'max_unapproved_discount_bps': 1000, 'approval_recorded': False}), {'discount_cents': 1000, 'discount_bps_floor': 1000, 'approval_required': False, 'policy_pass': True})

    def test_result_02(self):
        self.assertEqual(analyze({'list_price_cents': 10000, 'quoted_price_cents': 8999, 'max_unapproved_discount_bps': 1000, 'approval_recorded': False}), {'discount_cents': 1001, 'discount_bps_floor': 1001, 'approval_required': True, 'policy_pass': False})

    def test_result_03(self):
        self.assertEqual(analyze({'list_price_cents': 10000, 'quoted_price_cents': 8999, 'max_unapproved_discount_bps': 1000, 'approval_recorded': True}), {'discount_cents': 1001, 'discount_bps_floor': 1001, 'approval_required': True, 'policy_pass': True})

    def test_result_04(self):
        self.assertEqual(analyze({'list_price_cents': 3, 'quoted_price_cents': 2, 'max_unapproved_discount_bps': 3333, 'approval_recorded': False}), {'discount_cents': 1, 'discount_bps_floor': 3333, 'approval_required': True, 'policy_pass': False})

    def test_result_05(self):
        self.assertEqual(analyze({'list_price_cents': 100, 'quoted_price_cents': 100, 'max_unapproved_discount_bps': 0, 'approval_recorded': False}), {'discount_cents': 0, 'discount_bps_floor': 0, 'approval_required': False, 'policy_pass': True})

    def test_result_06(self):
        self.assertEqual(analyze({'list_price_cents': 100, 'quoted_price_cents': 0, 'max_unapproved_discount_bps': 10000, 'approval_recorded': False}), {'discount_cents': 100, 'discount_bps_floor': 10000, 'approval_required': False, 'policy_pass': True})

    def test_invalid_01(self):
        with self.assertRaises(ValueError): analyze({'list_price_cents': 0, 'quoted_price_cents': 0, 'max_unapproved_discount_bps': 1000, 'approval_recorded': False})

    def test_invalid_02(self):
        with self.assertRaises(ValueError): analyze({'list_price_cents': 100, 'quoted_price_cents': 101, 'max_unapproved_discount_bps': 1000, 'approval_recorded': False})

    def test_invalid_03(self):
        with self.assertRaises(ValueError): analyze({'list_price_cents': 100, 'quoted_price_cents': 90, 'max_unapproved_discount_bps': 1000, 'approval_recorded': 1})

    def test_cli_demo(self):
        run=subprocess.run([sys.executable,'main.py','examples/input.json'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(run.stdout),json.loads(Path('examples/output.json').read_text()))

    def test_cli_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.json'; path.write_text('{')
            run=subprocess.run([sys.executable,'main.py',str(path)],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)

    def test_duplicate_json_key(self):
        from main import parse_json
        with self.assertRaises(ValueError): parse_json('{"a":1,"a":2}')
