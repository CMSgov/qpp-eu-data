This page outlines the development guidelines for updating and publishing data files.

## System Requirements

- Python 3.11.x

## Installation

Install the dependencies

```sh
pipenv install --dev --ignore-pipfile
```

Execute the tests with coverage reports

```sh
pipenv run pytest \
  --junitxml=coverage/test-report.xml \
  --cov-report html \
  --cov-report xml \
  --cov=processors \
  tests/
```

## Generating Crosswalk

Generating the EUC zipcode [crosswalk file](https://en.wikipedia.org/wiki/Schema_crosswalk) is the process of aggregating several source files
together in order to map a collection of FEMA designated counties to their
postal code.

<!-- There are 4 primary stages to this process:

1. Manually create a file containing county names and state from EUC policy (`euc_counties.csv`).
2. Enrich each county with FIPS code. This information is obtained from National Counties from [Census.gov](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html) and by matching the county and state.
3. Enrich each county with zipcodes. This information is obtained from the [HUD USPS ZIP CODE CROSSWALK](https://www.huduser.gov/portal/datasets/usps_crosswalk.html#data)
4. Publish the EUC-zipcode crosswalk. This information will be stored in `data/<year>/euc_county_zipcode_crosswalk.csv` file. -->
<!--
The scripts that automate parts of the above workflow will reside in `processors` package. The lookup files we use while processing and intermediate files generated gets stored in `staging` folder for later references and quality checks. -->

### Steps

#### 1. Gather Source Files

There are 3 source files that need to be gathered in order to perform this process.

|File Name|Purpose|
|:--|:--|
|[MIPS Automatic EUC Policy Fact Sheet](#mips-automatic-euc-policy-fact-sheetpdf)|Lists the FEMA Public counties that received Public Assistance and are thus eligible for|
|[Census.gov Counties file](#censusgov-counties-file)|Adds a FIPS code to the counties data|
|[HUD County Zip Crosswalk file](#hud-county-zip-crosswalk-file)|Maps FIPS codes to postal codes|

Once these files have been acquired they should be version controlled in the `staging` directory, in a subdirectory for the target year.

[See below](#source-file-details) for details on where to retrieve each of these files

**Example**

```sh
├── staging
│   ├── 2023
│   │   ├── 2023_Gaz_counties_national.txt
│   │   ├── 2023MIPSAutoEUCPolicyFactSheet.pdf
│   │   ├── COUNTY_ZIP_092023.xlsx
│   │   ├── euc_counties.csv
│   │   └── README.md
```

The names and formats of these files are configured in [`config.yaml`](./config.yml)

#### 2. Manually Preprocess Fact Sheet

It is cumbersome to programatically parse the fact sheet PDF file. So instead,
we begin with manually creating a CSV file that mirrors that state/county pairs
identified in the FactSheet

**Example**

```csv
state_code,county_name
KY,clay
KY,clay
KY,clay
KY,clay
```

This file is then placed in the `staging/{year}/` directory alongside the other
source files.

> [!CAUTION]
>
> - The fact sheet is often riddled with leading and trailing whitespace. These
> need to be stripped in the final `euc_counties.csv` file.
> - Watch out for line endings on your files. They probably don't matter, but
> some `CRLF`s have crept in.
> - Louisiana calls their county equivalents a `parish`.  The fact sheet may
> report just the parish name, but the Census data marks the areas as parishes.
> So you must manually add `parish` to any Louisiana 'counties', eg
> `allen -> allen parish`.
> - Tribal lands have not been matched to a zip code in the past (2022 and 2024).
> Our process is to check that the counties intersecting the tribal lands are
> included in the EUC fact sheet. This will prevent missing clinicians on tribal
> lands.

#### 3. Update `config.yml`

`config.yml` contains all of the information about which files to target for
a given year, what their expected formats are, and headers need to be translated
between files.

You will need to add a new entry to this files `generator` object before
executing the `main.py` script.

#### 4. Run python script

Finally, we execute the script that handles merging all of these mappings
together.

```sh
pipenv run python main.py -y <year>
```

This will emit a file at `/data/{year}/euc_counties_zip_crosswalk.csv` (unless
configured for a different output path).

---

### Source File Details

#### MIPS Automatic EUC Policy Fact Sheet.pdf

This is the actual policy file. Often this may be provided via JIRA or Email,
but can otherwise be found by querying the [QPP Resource Library](https://qpp.cms.gov/resources/resource-library).

Though this file is not directly used by this automation, we checked it in for later references and for QA team to validate the crosswalk data.

#### Census.gov - Counties File

This file contains the a mapping from a state/county to its Federal Information
Processing Standard (FIPS) code.

The file is available under "Counties" section
within [Gazetteer Files](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html).

Example: [`2021_Gaz_counties_national.txt`](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2021_Gazetteer/2021_Gaz_counties_national.zip)

The fields of interest to us in that file are:

| Column | Details |
| :-- | :-- |
| `USPS` | This is the 2 character State |
| `GEOID` | This is the FIPS county code |
| `NAME` | This is the county name. Note the name is suffixed with "County", which has to be omitted while joining with EUC policy. |

#### HUD County Zip Crosswalk file

This file maps county FIPS code and the zipcodes in the county.

Example, `COUNTY_ZIP_122021.xlsx` is available from [HUD USPS ZIP CODE CROSSWALK](https://www.huduser.gov/portal/datasets/usps_crosswalk.html#data) (crosswalk type COUNTY-ZIP).

The column definitions are:

| Column | Header | Notes |
| :-- | :-- | :-- |
| A | `county` | FIPS code of the county |
| B | `zip` | zipcode within the county |
| D | `usps_zip_pref_state` | two character state code |

---

## Pre-commit Hooks

This project uses [pre-commit](https://pre-commit.com/) to enforce code quality checks before each commit.

### Setup

Install pre-commit and register the hooks with git:

```sh
pip install pre-commit
pre-commit install
```

### Run manually against all files

```sh
pre-commit run --all-files
```
