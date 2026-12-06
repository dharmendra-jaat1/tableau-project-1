# Retail Profit & Customer Growth Dashboard — Tableau Project Pack

## What is included

- `Retail_Profit_Customer_Growth_Dashboard_Project_Guide.docx` — full business brief, data preparation, calculated-field documentation, dashboard/story wireframes, chart build steps, insights, recommendations, a 60-second talk track, and interview Q&A.
- `Tableau_Calculated_Fields.txt` — copy/paste library of Tableau calculated fields and parameter notes.
- `data_prep_check.py` — optional local validation/preparation script for the CSV. Requires `pandas`.

## Get the dataset

Use Tableau's official Sample Data page: https://public.tableau.com/app/resources/sample-data

Download **Superstore Sales** as CSV or Excel. Tableau Desktop may also include a built-in `Sample - Superstore` source. The project assumes the 21 requested fields and order-line grain.

## Quick start

1. Open Tableau Desktop → Connect → Text File / Microsoft Excel → select the downloaded Superstore data.
2. Review the Data Source page. Confirm the 21 expected fields and correct types. Treat each row as an order line.
3. Optionally run `python data_prep_check.py "Sample - Superstore.csv"` to produce a QA report and a Tableau-ready CSV. By default, exact duplicates are flagged, not removed. Run with `--dedupe-exact` only after validating them.
4. Create the calculated fields from `Tableau_Calculated_Fields.txt` in the listed order, then follow the dashboard instructions in the DOCX.
5. Save the workbook as `Retail_Profit_Customer_Growth_Dashboard.twbx` to package the workbook with its local extract.

## Important delivery note

This project pack is a Tableau-ready implementation specification and calculation library, not a rendered `.twb/.twbx` workbook. Tableau Desktop is not available in this environment, and the raw Superstore file was not attached; therefore a workbook could not be authored and opened here for validation. The dashboard/story build steps are explicit and designed to be implemented directly in Tableau. Benchmark findings are clearly identified as external checks and must be revalidated against the exact dataset version used.
