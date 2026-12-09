# E-Commerce Systems — Session 9

## Run locally
Use Python 3.11 or 3.12. Open a terminal in this project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead.

## Data and calculations
`orders.csv` contains 900 synthetic orders (10 per day for the previous 90 complete days). Each row is one order for one category; the demo uses rolling dates based on the German business time zone. This is not real transaction history. `generate_data.py` recreates the CSV with seed 42. The region filter updates every KPI and chart. Yesterday's KPIs use yesterday only; both charts use the previous 30 complete days, excluding today. Revenue = quantity × unit price; AOV = total revenue / number of distinct orders. Prices are stored as integer cents to avoid floating-point accumulation errors.

## Files to explain in the oral assessment
- `app.py`: starts the Streamlit application.
- `dashboard.py`: creates the filter, three KPIs and two charts.
- `sales.py`: loads data, converts relative dates, filters and calculates metrics.
- `generate_data.py`: creates the dummy dataset.
- `orders.csv`: synthetic input data.
- `requirements.txt`: dependencies.
- `.gitignore`: prevents local environments, caches and secrets from being committed.

## Deploy
1. Create a GitHub repository for this project (one repository per task). Upload the **contents** of this folder, not the enclosing folder or ZIP. Include `.gitignore`. Do not upload `.venv`, `__pycache__`, `.env` or an actual secrets file.
2. Go to https://share.streamlit.io/ and sign in with GitHub. Create an app from your repository, select the `main` branch (or your actual branch) and enter `app.py` as the entry point. Choose Python 3.12 in Advanced settings if available.
3. Deploy, test the app, and copy the actual app URL and GitHub repository URL into the worksheet. Ensure the professor has access.

Official deployment instructions: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Task 2 — AI assistant
This project is a clone of Task 1 with `assistant.py` and a chat interface. Groq interprets a question as JSON parameters. Python validates the date range, filters and grouping, then calculates revenue locally from the CSV; the model does not invent the numerical answer. Each question must be self-contained. Previous week means Monday–Sunday of the last calendar week; last 30 days means 30 completed days ending yesterday. The dashboard region selection also limits chat data. Select All regions to compare all regions.

### Configure the API key
1. Sign in at https://console.groq.com/keys and create your own API key.
2. Locally, copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml` and enter the key. Alternatively set the `GROQ_API_KEY` environment variable.
3. On Streamlit Community Cloud, paste the following into the app's Advanced settings / Secrets field (replace only the placeholder, privately):

```toml
GROQ_API_KEY = "YOUR_REAL_KEY"
GROQ_MODEL = "openai/gpt-oss-20b"
```

Do not put the real key in GitHub, screenshots, the worksheet or the chat. The app reads it on the server and sends it only in the HTTPS Authorization header to Groq. It is not sent in the prompt. Restrict deployed app access where feasible and monitor API usage; even a hidden key can be used indirectly by visitors submitting chat requests. Rotate any accidentally exposed key.

### Verify
Run `python -m unittest -v test_sales` after installing the requirements. The tests verify calculations and mock the API; they do not prove live API connectivity. On the deployed app, try:
- What was yesterday's revenue?
- Show revenue by category for the last 30 days.
- Show revenue by region for the previous week.
- What was revenue for Books in North over the last 7 days?
- Show revenue for 200 days ago. (Should reject out-of-range request.)
Change the region and confirm all KPIs/charts and chat scope update. Compare responses with the charts or filtered dataset.

Official references:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
- https://console.groq.com/docs/structured-outputs
- https://console.groq.com/docs/model/openai/gpt-oss-20b
