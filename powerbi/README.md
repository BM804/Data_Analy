# powerbi/

This folder holds the Power BI deliverable.

- **`SalesDashboard.pbix`** — build this yourself following `PowerBI_Build_Guide.md`
  (Power BI Desktop is a Windows GUI app, so a `.pbix` binary isn't something
  that can be generated outside of it). The guide contains every DAX measure,
  visual, and layout choice needed to reproduce the dashboard in
  `dashboard_images/dashboard_overview.png` in a few minutes — point it at
  `dataset/superstore_cleaned.csv` or `sql/superstore.db` and follow along.
- **`PowerBI_Build_Guide.md`** — step-by-step build instructions, DAX
  measures, and layout spec.

Once you've built it, drop `SalesDashboard.pbix` into this folder and it
completes the repo structure below.
