<<<<<<< HEAD

# NYCHealthWatch

=======

# NYC HealthWatch

Tracking Healthcare Through Policy and Data. Independent educational Dash app.

## Run locally

From this folder, run `python -m pip install -r requirements.txt`, then `python app.py`. Open http://127.0.0.1:8050.

## Publish to Plotly Cloud

Install `python -m pip install "dash[cloud]"`, run `python app.py`, then use the Plotly Cloud integration in Dash Dev Tools to sign in and publish. Keep app.py, both CSVs, requirements.txt and assets/ in the project. See https://dash.plotly.com/installation and https://dash.plotly.com/devtools.

## Data

Static FY2022–26 snapshot transcribed from the official NYC Health + Hospitals FY2026 MMR (source URL in CSV). Policy announcements are separate. FY26 is July 2025–June 2026, straddling the January 1, 2026 inauguration. No causal attribution, citywide health outcomes, or automatic update is claimed. Missing values are blank. To update, verify new report values and append rows, then expand the year control and redeploy. The app uses aggregate public data only.

## Appointment access and findings (updated)

The Explore tab starts with a two-service appointment availability trend, a five-year comparison table, FY 2026 KPI cards and an explicit missing-data note for booking success. A findings section at the end summarizes reported annual changes and limitations. Appointment availability is the third next available new appointment, not actual patient wait or successful booking rate.

## Story edition

The Explore tab follows five chapters: the question, appointment access, reach, policy response and findings. The story is illustrative, not patient testimony. The policy announcements shown follow the FY 2026 reporting period and cannot explain that period’s changes. Existing source snapshot retained; no live data refresh.

## Medical storytelling update

The main story uses unnumbered question headings. Added emergency department departures, continuity of care, maternal screening, financial assistance and patient satisfaction, with charts and comparison tables. Five additional indicators were transcribed from the FY 2026 NYC Health + Hospitals MMR (printed pp. 219–220); satisfaction history before FY25 was not transcribed and remains missing. Appointment targets are 14 days for adult medicine and 5 for pediatrics (p. 219). Links for chronic disease and hospital quality are provided as future research, not integrated datasets. The fiscal-year transition is not a causal policy evaluation.

## Final summary and cloud deployment

The story ends with a narrative conclusion and next research steps. Extract the ZIP, open https://cloud.plotly.com/, sign in, choose Publish, and upload the entire extracted project folder. Select app.py as entry point. For an existing app use Settings > Actions > Update. Configure public sharing if desired. Alternatively install dash[cloud] and run with debug=True locally to use Dash Dev Tools publishing. The included data is unchanged from the previous edition.

> > > > > > > 7bfbd29 (Upload project folder)
