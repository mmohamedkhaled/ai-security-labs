import unittest
from datetime import date

from bookshelf import loans


class LoanTests(unittest.TestCase):
    def test_late_return(self):
        self.assertEqual(loans.days_late(date(2026, 1, 1), date(2026, 1, 18)), 3)

    def test_early_return_is_not_negative(self):
        self.assertEqual(loans.days_late(date(2026, 1, 1), date(2026, 1, 5)), 0)

    def test_loan_limit(self):
        self.assertFalse(loans.can_borrow(5))
