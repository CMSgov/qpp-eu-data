from unittest import TestCase

from processors.utils import Utils


class TestUtils(TestCase):

    def test_format_date(self):
        d = Utils.now()
        self.assertIsNotNone(Utils.format_date(d))
        self.assertIsNone(None)
