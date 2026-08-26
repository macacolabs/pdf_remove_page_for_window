import unittest

from page_parser import PageSelectionError, parse_pages


class PageParserTests(unittest.TestCase):
    def test_single_ranges_and_duplicates(self):
        self.assertEqual(parse_pages("2, 5-7, 7", 10), [1, 4, 5, 6])

    def test_rejects_out_of_range(self):
        with self.assertRaises(PageSelectionError):
            parse_pages("11", 10)

    def test_rejects_reverse_range(self):
        with self.assertRaises(PageSelectionError):
            parse_pages("7-5", 10)

    def test_rejects_removing_every_page(self):
        with self.assertRaises(PageSelectionError):
            parse_pages("1-3", 3)


if __name__ == "__main__":
    unittest.main()
