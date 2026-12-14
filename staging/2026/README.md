
## Metadata Files for Generating euc_county_zipcode_crosswalk.csv

To generate the `euc_county_zipcode_crosswalk.csv` file, you'll need the following metadata files:

- **[euc_counties.csv](./euc_counties.csv): County Names and States**

  Create a file manually by extracting county names and states from the EUC
  policy. Refer to the
  [2026-MIPS-Automatic-EUC-Policy_CMS Review.docx](./2026-MIPS-Automatic-EUC-Policy_CMS%20Review.docx)
  for the 2026 Merit-based Incentive Payment System Automatic Extreme and
  Uncontrollable Circumstances Policy.

- **[National Counties Gazetteer File](./2026_Gaz_counties_national.txt): FIPS Codes**

  Enrich each county with its corresponding FIPS code. Obtain the National
  Counties Gazetteer File for 2026 from [Census.gov](https://www.census.gov).
  Match the county and state to retrieve the FIPS code.

  **Note:**
  Because the Gazetteer files do not contain information about Guam or the
  Northern Mariana Islands, the following manual adjustments were applied
  to this dataset.

  1. Guam was populated identically to how it appeared in the 2023 file.
  2. The Northern Mariana Islands were sourced solely from the 2026 `COUNTY-ZIP`
     file (without cross-joining back with FIPS codes).

- **[HUD USPS ZIP CODE CROSSWALK](./COUNTY-ZIP_062026.xlsx): Zip Codes**
  Enrich each county with zip codes. Obtain the data from the
  [HUD USPS ZIP CODE CROSSWALK](https://www.huduser.gov/portal/datasets/usps_crosswalk.html#data),
  specifically from the 3rd quarter of 2026

    **Note:**
   Between 2025 and 2026 the headers in the HUD's Crosswalk file have changed.
   Below are the changes that impacted this process.

  - `ZIP` was renamed to `geoid`
  - `COUNTY` was downcased to `county`
  - `USPS_ZIP_PREF_STATE` was shortened to `state`

For detailed documentation on how to generate the `euc_county_zipcode_crosswalk.csv`
file, please refer to the [DEVELOPMENT.md](https://github.com/CMSgov/qpp-eu-data/blob/main/DEVELOPMENT.md)
file in the [qpp-eu-data](https://github.com/CMSgov/qpp-eu-data) repository.
