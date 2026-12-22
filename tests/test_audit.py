import unittest
from audit import validate_ticket, audit_tickets, ROOT


class TicketAuditTests(unittest.TestCase):
    good = '{"category":"transfer","summary":"Delayed transfer","urgency":"medium"}'

    def test_valid_ticket(self):
        result = validate_ticket(self.good, "transfer")
        self.assertTrue(result["schema_valid"])
        self.assertTrue(result["category_matches_reference"])

    def test_schema_not_accuracy(self):
        result = validate_ticket(self.good, "fees")
        self.assertTrue(result["schema_valid"])
        self.assertFalse(result["category_matches_reference"])

    def test_fenced_json(self):
        result = validate_ticket("```json\n" + self.good + "\n```")
        self.assertFalse(result["raw_json_valid"])
        self.assertTrue(result["schema_valid"])

    def test_invalid_values(self):
        self.assertFalse(validate_ticket(self.good.replace("medium", "critical"))["schema_valid"])
        self.assertFalse(validate_ticket(self.good.replace('"Delayed transfer"', '""'))["schema_valid"])
        self.assertFalse(validate_ticket(self.good.replace('"transfer"', '[]'))["schema_valid"])

    def test_strict_keys(self):
        self.assertFalse(validate_ticket(self.good[:-1] + ',"extra":1}')["schema_valid"])
        self.assertFalse(validate_ticket(self.good[:-1] + ',"category":"fees"}')["schema_valid"])
        self.assertFalse(validate_ticket("null")["schema_valid"])

    def test_recorded_ticket(self):
        row = audit_tickets(ROOT / "records" / "recorded_ticket.jsonl")[0]
        self.assertTrue(row["schema_valid"])
        self.assertFalse(row["category_matches_reference"])


if __name__ == "__main__":
    unittest.main()
