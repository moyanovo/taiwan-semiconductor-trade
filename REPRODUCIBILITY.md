# Taiwan electronic integrated circuit export explorer

The downloadable annual CSV records current U.S. dollars in thousands. Each source is the December edition of Taiwan Ministry of Finance Table 8, using the cumulative January–December figure for the electronic integrated circuits column. The world total is the reported total for that year, not the sum of any selected subset. Blank fields preserve source dashes; they are not turned into reported zeros. “Other Countries” is a grouped residual and is not a named destination.

## Rebuild without dependencies

```sh
python3 build_explorer.py source-transcription.csv explore.html
```

Keep `build_explorer.py` and `explorer-template.html` in the same folder. This builds the HTML and a normalized download CSV. Source URLs are retained at the row level. The data are self-contained in the HTML, so the filter works without loading external JavaScript or querying an API.
 To regenerate the transcription itself, run `python3 transcribe.py` next to `source-2024-2025.csv`. The script preserves the earlier archived rows and checks exact destination reconciliation for all seven years.

Checks: validate one row per year and destination, contiguous years, an official source URL for every row, a reported world total and U.S. row for each year, and numeric range constraints. Source-level verification additionally compares destination plus grouped residual values against each official world total. The explorer recomputes shares; it does not treat dashes or omitted destinations as numeric values.

The series describes recorded trade destinations, not end customers, upstream dependencies, chip unit volume, or production location. Annual source data are from the [Taiwan Ministry of Finance](https://www.mof.gov.tw/Eng/singlehtml/1471?cntId=70037), Open Government Data License, Taiwan v1.0.

The [2024–2025 Zenodo release](https://doi.org/10.5281/zenodo.25351871) is a separate, versioned deposit and does not include the longer series. The [original paper](https://doi.org/10.1051/shsconf/202522504026) discusses the history of Taiwan's semiconductor industry and changes in supply chains; these trade data are a follow-on, not its underlying data.
