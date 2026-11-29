"""Regression tests for explicit Sportappen race mapping; synthetic data only."""
import unittest
from scripts.convert_excel import FormatError, convert_sportappen_export


class ExplicitRaceMappingTests(unittest.TestCase):
    def setUp(self):
        header = ["", "Häst", "Kön", "Ålder", "Kusk/Ryttare", "Spår/Dist.",
                  "Startsumma", "Tränare", "Ägare", "Skor", "Vagn"]
        rows = [header]
        for race in range(1, 13):
            rows += [[f"Lopp {race}. Starttid 15:00"] + [""] * 10,
                     ["", f"1 Testhäst {race}", "h", "4", "Testkusk",
                      "1/2140", "150 000", "Testtränare", "", "", ""]]
        self.sheets = [("Sheet1", rows)]

    def convert(self, **kwargs):
        return convert_sportappen_export(self.sheets, game="V75",
                                         date="2026-11-28", track="Testbana", **kwargs)

    def test_nonconsecutive_mapping(self):
        numbers = [3, 4, 6, 7, 8, 10, 11]
        result = self.convert(race_numbers=numbers)
        self.assertEqual([r["trackRaceNumber"] for r in result["races"]], numbers)
        self.assertEqual([r["starts"][0]["horseName"] for r in result["races"]],
                         [f"Testhäst {n}" for n in numbers])
        self.assertEqual(result["source"]["race_mapping"],
                         {f"V75-{i}": n for i, n in enumerate(numbers, 1)})

    def test_invalid_mappings(self):
        for numbers in ([1, 2], [1, 2, 3, 4, 5, 6, 6],
                        [2, 1, 3, 4, 5, 6, 7], [0, 1, 2, 3, 4, 5, 6],
                        [True, 2, 3, 4, 5, 6, 7]):
            with self.subTest(numbers=numbers), self.assertRaises(FormatError):
                self.convert(race_numbers=numbers)

    def test_missing_race(self):
        with self.assertRaisesRegex(FormatError, "saknar hästar"):
            self.convert(race_numbers=[1, 2, 3, 4, 5, 6, 13])

    def test_requires_exactly_one_mapping(self):
        with self.assertRaises(FormatError):
            self.convert()
        with self.assertRaises(FormatError):
            self.convert(first_race=1, race_numbers=list(range(1, 8)))

    def test_contiguous_mapping_compatibility(self):
        self.assertEqual(self.convert(first_race=3),
                         self.convert(race_numbers=list(range(3, 10))))
