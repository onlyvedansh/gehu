# LSTM Market Predictor

A Django web application for market forecasting using LSTM (Long Short-Term Memory) neural networks.

## Features

- **Upload CSV datasets** — historical market data (stocks, indices, crypto, etc.)
- **Train LSTM models** — configurable sequence length, units, epochs, batch size
- **Predict future values** — up to 90 trading days ahead
- **Interactive charts** — Chart.js visualizations with historical + forecast overlay
- **Export results** — download predictions as CSV
- **SQLite database** — all datasets and models stored persistently

---

## Quick Start

### Linux / macOS

```bash
cd lstm_predictor
chmod +x setup_and_run.sh
./setup_and_run.sh
```

### Windows

```
cd lstm_predictor
setup_and_run.bat
```

Open your browser at **http://127.0.0.1:8000**

---

## Manual Setup

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate       # Linux/Mac
# venv\Scripts\activate.bat    # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create media directories
mkdir -p media/datasets media/models

# 4. Run database migrations
python manage.py makemigrations predictor
python manage.py migrate

# 5. Start the server
python manage.py runserver
```

---

## CSV Dataset Format

Your CSV must have at minimum:

| Column     | Type     | Example        |
|------------|----------|----------------|
| `date`     | Date     | `2023-01-02`   |
| `close`    | Float    | `142.65`       |

Additional columns (open, high, low, volume) are allowed and ignored during training.

**Minimum recommended rows:** 200+  
**Ideal:** 2–5 years of daily data (500–1300 rows)

### Generate Sample Data

```bash
python generate_sample_data.py
# Creates: sample_stock_data.csv (≈1,700 rows, 2018–2024)
```

---

## Model Architecture

```
Input  →  LSTM(N units, return_sequences=True)
       →  Dropout(0.2)
       →  LSTM(N units)
       →  Dropout(0.2)
       →  Dense(25)
       →  Dense(1)  ← predicted value
```

- **Optimizer:** Adam
- **Loss:** Mean Squared Error
- **Early Stopping:** patience=5, monitors val_loss
- **Train/Val/Test split:** 80% / 8% / 12%
- **Scaling:** MinMaxScaler (0–1)

---

## Hyperparameters

| Parameter         | Default | Range      | Description                         |
|-------------------|---------|------------|-------------------------------------|
| Sequence Length   | 60      | 20–120     | Lookback window in trading days     |
| LSTM Units        | 50      | 25–200     | Neurons per LSTM layer              |
| Epochs            | 20      | 5–100      | Max training iterations             |
| Batch Size        | 32      | 16–128     | Samples per gradient update         |

---

## Project Structure

```
lstm_predictor/
├── manage.py
├── requirements.txt
├── setup_and_run.sh         ← Linux/Mac launcher
├── setup_and_run.bat        ← Windows launcher
├── generate_sample_data.py  ← Test data generator
├── media/
│   ├── datasets/            ← Uploaded CSVs
│   └── models/              ← Saved .keras models + scalers
├── lstm_predictor/
│   ├── settings.py
│   └── urls.py
└── predictor/
    ├── models.py            ← Dataset, TrainedModel, Prediction
    ├── views.py             ← All Django views
    ├── urls.py
    ├── lstm_engine.py       ← Core LSTM training + prediction logic
    └── templates/predictor/
        ├── base.html        ← Shared layout + design system
        ├── index.html       ← Dashboard
        ├── upload.html      ← Dataset upload
        ├── train.html       ← Model training
        ├── predict.html     ← Run predictions
        └── prediction_detail.html
```

---

## Dependencies

| Package        | Purpose                          |
|----------------|----------------------------------|
| Django 4.2     | Web framework                    |
| TensorFlow 2   | LSTM model (Keras API)           |
| pandas         | CSV parsing, data manipulation   |
| numpy          | Numerical operations             |
| scikit-learn   | MinMaxScaler, RMSE/MAE metrics   |

---

## Notes

- Training runs in a **background thread** — the UI polls `/model/<id>/status/` every 3 seconds
- Models are saved as `.keras` files; scalers as `.pkl` files in `media/models/`
- Predictions skip weekends to simulate trading day calendars
- For production use: switch SQLite → PostgreSQL, add authentication, use Celery for background jobs

---

## License

MIT — free to use and modify.
