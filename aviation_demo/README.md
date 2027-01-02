# Aviation Operations Intelligence — Portfolio demo v2

A read-only, independent demo using the existing aggregate CSV. It does not change the live dashboard, PostgreSQL, Prefect, or Docker services.

From the repository root:

```bash
python -m streamlit run aviation_demo/app.py --server.port 8503
```

If dependencies are missing, use `python -m pip install -r aviation_demo/requirements.txt`.
To deploy on Streamlit Community Cloud, use `main` and `aviation_demo/app.py`. Review the ADS-B data provider's redistribution terms before publishing the CSV. Do not include private configuration, environment files or credentials.

The bundled CSV is unchanged from the original demonstration. Keep a newer local export if you have one. Replace it using the same five-column schema; no code change is needed. The last 24/12-hour filters are relative to the newest capture in the CSV. The custom date filter uses Sydney dates. The data-quality tab reports observed timing irregularities, not verified workflow failures.

## Data Attribution and License

Data source: https://www.adsb.lol/

The aggregated CSV dataset is distributed under
the Open Database License (ODbL) 1.0:
https://opendatacommons.org/licenses/odbl/1-0/