import copy
import json
from pathlib import Path
import unittest
from jsonschema import ValidationError
from validate_report import validate, calculate_digest

FIXTURE = json.loads((Path(__file__).parents[1] / "fixtures" / "robinhood-agreement.json").read_text())

class ReportTests(unittest.TestCase):
    def test_actual_historical_report(self):
        self.assertTrue(validate(FIXTURE))
    def reject(self, mutate, error=ValueError, resign=True):
        r = copy.deepcopy(FIXTURE)
        mutate(r)
        if resign:
            r["report_sha256"] = calculate_digest(r)
        with self.assertRaises(error):
            validate(r)
    def test_bad_digest(self):
        self.reject(lambda r: r.update(report_sha256="0"*64), resign=False)
    def test_wrong_chain(self):
        self.reject(lambda r: r.update(chain_id=1))
    def test_forged_summary(self):
        self.reject(lambda r: r["summary"].update(transaction_value_wei="1"))
    def test_conflicting_provider(self):
        self.reject(lambda r: r["observations"][1]["evidence"].update(transaction_value_wei="1"))
    def test_bad_amount_type(self):
        self.reject(lambda r: r["observations"][1]["evidence"].update(transaction_value_wei=1), ValidationError)
    def test_forged_display(self):
        self.reject(lambda r: r.update(display_report="Finality confirmed"))
    def test_duplicate_label(self):
        self.reject(lambda r: r["observations"][1].update(provider="robinhood"))
    def test_wrong_transaction(self):
        self.reject(lambda r: r["observations"][1]["evidence"].update(transaction_hash="0x"+"3"*64))

if __name__ == "__main__":
    unittest.main()
