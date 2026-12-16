from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock, TestCase

import pandas as pd

from processors.generator import Generator
from processors.utils import Config


class TestIntaker(TestCase):

    def setUp(self):
        self.config = Config()

    def test_load_hud_county_zip(self):
        year_count_pairs = [(2022, 54260), (2023, 54446), (2024, 54564), (2025, 54574)]
        with self.assertLogs("processors.generator", level="INFO"):
            for year, expected_count in year_count_pairs:
                generator = Generator(self.config, year)
                self.assertEqual(
                    expected_count, generator.load_hud_county_zip().shape[0]
                )

    def test_load_methods_raise_when_data_cannot_be_loaded(self):
        load_methods = [
            ("load_qpp_euc_counties", "Failed to load QPP EUC counties"),
            ("load_census_counties", "Failed to load Census.gov counties"),
            ("load_hud_county_zip", "Failed to load HUD county ZIP crosswalk"),
        ]
        generator = Generator(self.config, 2022)
        for method_name, error in load_methods:
            with self.subTest(method=method_name):
                with mock.patch.object(generator, "load_df", return_value=None):
                    with self.assertRaisesRegex(ValueError, error):
                        getattr(generator, method_name)()

    def test_canonicalize_state_code(self):
        """
        Ensure that state names are canonicalized properly.
        :return:
        """
        generator = Generator(self.config, 332022)
        self.assertEqual('PA', generator.canonicalize_state_code("PA"))
        self.assertEqual('PA', generator.canonicalize_state_code("pa"))
        self.assertEqual('PA', generator.canonicalize_state_code("Pa"))

    def test_canonicalize_county_name(self):
        """
        Ensure that county names are canonicalized properly.
        :return:
        """
        generator = Generator(self.config, 2022)
        self.assertEqual('fairfax', generator.canonicalize_county_name("Fairfax County"))
        self.assertEqual('culebra', generator.canonicalize_county_name("Culebra Municipio"))
        self.assertEqual('san sebastian', generator.canonicalize_county_name("San Sebastián Municipio"))
        self.assertEqual('anchorage', generator.canonicalize_county_name("Anchorage Municipality"))

    def test_load_df(self):
        """
        Ensure that the hardcoded euc counties is not accidentally modified.
        :return:
        """
        year_count_pairs = [
            (2022, 220),
            (2023, 108),
            (2024, 338),
            (2025, 23),
            (2026, 57),
        ]
        with self.assertLogs("processors.generator", level="INFO"):
            for year, expected_count in year_count_pairs:
                with self.subTest(year=year):
                    generator = Generator(self.config, year)
                    df = generator.load_df("qpp_euc_counties")
                    if df is None:
                        self.fail(f"DataFrame for year {year} is None")

                    cnt = df.shape[0]
                    self.assertEqual(
                        expected_count,
                        cnt,
                        f"the count must be same ({expected_count}, {cnt})",
                    )
                    self.assertEqual(
                        2, df.shape[1], f"the columns must be same (2,{df.shape[1]})"
                    )
        year_count_pairs = [(2022, 220), (2023, 108), (2024, 338)]
        with self.assertLogs("processors.generator", level="INFO"):
            for year, expected_count in year_count_pairs:
                generator = Generator(self.config, year)
                df = generator.load_df("qpp_euc_counties")
                cnt = df.shape[0]
                self.assertEqual(
                    expected_count,
                    cnt,
                    f"the count must be same ({expected_count}, {cnt})",
                )
                self.assertEqual(
                    2, df.shape[1], f"the columns must be same (2,{df.shape[1]})"
                )

    def test_publish(self):
        generator = Generator(self.config, 2022)
        expected = pd.DataFrame(
            {"state_code": ["PA"], "county_name": ["Adams"], "zipcode": ["17325"]}
        )
        with TemporaryDirectory() as tmp_dir:
            data_config = {
                "data.folder": "data",
                "data.filename": "crosswalk.csv",
            }
            with mock.patch(
                "processors.generator.FileUtils.get_root",
                return_value=Path(tmp_dir),
            ), mock.patch.object(
                self.config,
                "get",
                side_effect=data_config.get,
            ):
                with self.assertLogs("processors.generator", level="INFO") as logs:
                    generator.publish(expected)

            output_file = Path(tmp_dir) / "data" / "2022" / "crosswalk.csv"
            pd.testing.assert_frame_equal(
                pd.read_csv(output_file, dtype=str), expected
            )
            self.assertIn("Writing 1 crosswalk rows", "\n".join(logs.output))
            self.assertIn("Published crosswalk to", "\n".join(logs.output))

    def test_generate(self):
        config_values = {
            "staging.folder": "staging",
            "data.folder": "data",
            "data.filename": "crosswalk.csv",
            "generator.2022.qpp_euc_counties": {
                "filename": "euc.csv",
                "format": "csv",
                "fields": ["state_code", "county_name"],
                "rename_columns": None,
            },
            "generator.2022.census_gov_counties": {
                "filename": "census.csv",
                "format": "csv",
                "fields": ["USPS", "GEOID", "NAME"],
                "rename_columns": {
                    "USPS": "state_code",
                    "GEOID": "county_fips",
                    "NAME": "county_name",
                },
            },
            "generator.2022.udh_county_zip_crosswalk": {
                "filename": "hud.csv",
                "format": "csv",
                "fields": ["zip", "county", "usps_zip_pref_state"],
                "rename_columns": {
                    "zip": "zipcode",
                    "county": "county_fips",
                    "usps_zip_pref_state": "hud_state_code",
                },
            },
        }
        config = mock.Mock()
        config.get.side_effect = config_values.get
        expected = pd.DataFrame(
            {"state_code": ["PA"], "county_name": ["adams"], "zipcode": ["17325"]}
        )

        with TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_dir = root / "staging" / "2022"
            input_dir.mkdir(parents=True)
            (input_dir / "euc.csv").write_text(
                "state_code,county_name\npa,Adams County\n"
            )
            (input_dir / "census.csv").write_text(
                "USPS,GEOID,NAME\nPA,42001,Adams County\n"
            )
            (input_dir / "hud.csv").write_text(
                "zip,county,usps_zip_pref_state\n17325,42001,PA\n"
            )

            generator = Generator(config, 2022)
            with mock.patch(
                "processors.generator.FileUtils.get_root", return_value=root
            ), self.assertLogs("processors.generator", level="INFO"):
                generator.generate()

            output_file = root / "data" / "2022" / "crosswalk.csv"
            pd.testing.assert_frame_equal(
                pd.read_csv(output_file, dtype=str), expected
            )
