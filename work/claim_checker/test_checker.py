import unittest
from checker import check

REFERENCE = "Customers may return unopened items within 30 days. Refunds are issued to the original payment method."

class CheckerExamples(unittest.TestCase):
    def test_supported(self):
        result = check(REFERENCE, "Customers may return unopened items within 30 days.")[0]
        self.assertEqual(result.verdict, "supported")

    def test_unsupported_and_uncertain(self):
        result = check(REFERENCE, "Customers receive a free gift with every purchase. Refunds arrive within 2 days.")
        self.assertEqual([item.verdict for item in result], ["unsupported", "uncertain"])

if __name__ == "__main__":
    unittest.main()
