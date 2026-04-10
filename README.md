# Real-Time User Click Analytics & Demand Forecasting

An end-to-end data pipeline that ingests live user click events, detects behavioral anomalies, forecasts demand using Machine Learning, and visualizes everything in an interactive real-time dashboard.

---

## Dashboard Preview

> Run `python dashboard.py` and open [http://127.0.0.1:8050](http://127.0.0.1:8050)

![Dashboard](https://via.placeholder.com/900x400?text=Add+your+dashboard+screenshot+here)

---

## Project Architecture

```
simulate_clicks.py  →  clicks.csv  →  pipeline.py  →  clicks.db
                                                           │
                                              ┌────────────┼────────────┐
                                          analyze.py   model.py   dashboard.py
```

| Component | Description |
|---|---|
| `simulate_clicks.py` | Generates real-time fake click events → saves to CSV |
| `pipeline.py` | Reads CSV and stores new rows into SQLite database |
| `analyze.py` | Prints top products, page stats, anomaly detection |
| `model.py` | Trains Linear Regression model, forecasts next 5 minutes |
| `dashboard.py` | Interactive Plotly/Dash dashboard, auto-refreshes every 5s |

---

## Tech Stack

| Layer | Tools |
|---|---|
| Language | Python 3.x |
| Data processing | pandas |
| Machine Learning | scikit-learn (Linear Regression) |
| Database | SQLite |
| Visualization | Plotly, Dash |

---

## Features

- **Real-time data ingestion** — click events streamed into local database
- **Top product ranking** — identifies most popular items by click volume
- **Anomaly detection** — flags unusual traffic spikes (2-sigma threshold)
- **Demand forecasting** — predicts click volume for the next 10 minutes
- **Live dashboard** — 4 KPI cards + 4 interactive charts, refreshes every 5 seconds

---

## Quick Start

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/click-analytics.git
cd click-analytics
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Start the click simulator** (Terminal 1)
```bash
python simulate_clicks.py
```

**4. Start the data pipeline** (Terminal 2)
```bash
python pipeline.py
```

**5. Open the dashboard** (Terminal 3)
```bash
python dashboard.py
```
Then go to **http://127.0.0.1:8050** in your browser.

**6. Run analysis and forecast** (after ~2 minutes of data)
```bash
python analyze.py
python model.py
```

---

## Sample Output

```
========================================
TOP 5 MOST CLICKED PRODUCTS
========================================
  Laptop            48 clicks  ########################
  Smartphone        42 clicks  #####################
  Headphones        19 clicks  #########
  Monitor           18 clicks  #########
  Keyboard          13 clicks  ######

========================================
DEMAND FORECASTING MODEL
========================================
  Training samples : 8 minutes
  MAE              : 3.21 clicks/min

  Forecast for next 5 minutes:
    13:01  ->  54 clicks predicted
    13:02  ->  57 clicks predicted
    13:03  ->  61 clicks predicted
    13:04  ->  64 clicks predicted
    13:05  ->  68 clicks predicted

  Trend: INCREASING (+3.40 clicks/min)
```

---

## Business Value

- Helps companies **plan production and marketing** ahead of demand spikes
- Enables **real-time reaction** to shifts in user interest
- Demonstrates **end-to-end data engineering and ML** on live data

---

## Author

**Your Name**  
[LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)
