import numpy as np
import pandas as pd
import os
import pickle
import json
from datetime import datetime, timedelta


def load_and_preprocess(filepath, date_col, target_col):
    """Load CSV and return cleaned dataframe."""
    df = pd.read_csv(filepath)
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.sort_values(date_col).reset_index(drop=True)
    df = df[[date_col, target_col]].dropna()
    return df


def create_sequences(data, seq_length):
    """Create input/output sequences for LSTM."""
    X, y = [], []
    for i in range(seq_length, len(data)):
        X.append(data[i - seq_length:i, 0])
        y.append(data[i, 0])
    return np.array(X), np.array(y)


def train_lstm_model(dataset_path, date_col, target_col, model_save_path,
                     scaler_save_path, sequence_length=60, lstm_units=50,
                     epochs=20, batch_size=32, progress_callback=None):
    """
    Train an LSTM model and save it.
    Returns dict with metrics.
    """
    try:
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout
        from tensorflow.keras.callbacks import EarlyStopping
        from sklearn.preprocessing import MinMaxScaler
        from sklearn.metrics import mean_squared_error, mean_absolute_error
    except ImportError:
        raise ImportError("TensorFlow and scikit-learn are required. Run: pip install tensorflow scikit-learn")

    # Load data
    df = load_and_preprocess(dataset_path, date_col, target_col)
    values = df[target_col].values.reshape(-1, 1)

    # Scale
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled = scaler.fit_transform(values)

    # Train/test split (80/20)
    train_size = int(len(scaled) * 0.8)
    train_data = scaled[:train_size]
    test_data = scaled[train_size - sequence_length:]

    X_train, y_train = create_sequences(train_data, sequence_length)
    X_test, y_test = create_sequences(test_data, sequence_length)

    # Reshape for LSTM [samples, timesteps, features]
    X_train = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
    X_test = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)

    # Build model
    model = Sequential([
        LSTM(lstm_units, return_sequences=True, input_shape=(sequence_length, 1)),
        Dropout(0.2),
        LSTM(lstm_units, return_sequences=False),
        Dropout(0.2),
        Dense(25),
        Dense(1)
    ])
    model.compile(optimizer='adam', loss='mean_squared_error')

    early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)

    history = model.fit(
        X_train, y_train,
        epochs=epochs,
        batch_size=batch_size,
        validation_split=0.1,
        callbacks=[early_stop],
        verbose=0
    )

    # Evaluate
    predictions = model.predict(X_test)
    predictions_inv = scaler.inverse_transform(predictions)
    y_test_inv = scaler.inverse_transform(y_test.reshape(-1, 1))

    rmse = float(np.sqrt(mean_squared_error(y_test_inv, predictions_inv)))
    mae = float(mean_absolute_error(y_test_inv, predictions_inv))
    mape = float(np.mean(np.abs((y_test_inv - predictions_inv) / y_test_inv)) * 100)

    # Save model and scaler
    model.save(model_save_path)
    with open(scaler_save_path, 'wb') as f:
        pickle.dump(scaler, f)

    return {
        'train_loss': float(history.history['loss'][-1]),
        'val_loss': float(history.history['val_loss'][-1]),
        'rmse': rmse,
        'mae': mae,
        'mape': mape,
    }


def predict_future(dataset_path, date_col, target_col, model_path,
                   scaler_path, sequence_length=60, prediction_days=30):
    """
    Load trained model and predict future values.
    Returns dict with historical + future data for charting.
    """
    try:
        from tensorflow.keras.models import load_model
    except ImportError:
        raise ImportError("TensorFlow is required.")

    import pickle

    df = load_and_preprocess(dataset_path, date_col, target_col)
    values = df[target_col].values.reshape(-1, 1)

    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)

    model = load_model(model_path)
    scaled = scaler.transform(values)

    # Use last sequence_length points as seed
    last_sequence = scaled[-sequence_length:].reshape(1, sequence_length, 1)

    future_preds = []
    current_seq = last_sequence.copy()

    for _ in range(prediction_days):
        pred = model.predict(current_seq, verbose=0)
        future_preds.append(pred[0, 0])
        current_seq = np.append(current_seq[:, 1:, :], pred.reshape(1, 1, 1), axis=1)

    future_preds = scaler.inverse_transform(np.array(future_preds).reshape(-1, 1)).flatten().tolist()

    # Historical last 120 points for chart context
    hist_len = min(120, len(df))
    historical = df[target_col].values[-hist_len:].tolist()
    hist_dates = df[date_col].dt.strftime('%Y-%m-%d').values[-hist_len:].tolist()

    # Future dates
    last_date = df[date_col].values[-1]
    last_dt = pd.Timestamp(last_date)
    future_dates = []
    current_dt = last_dt
    for _ in range(prediction_days):
        current_dt += timedelta(days=1)
        # Skip weekends for market data
        while current_dt.weekday() >= 5:
            current_dt += timedelta(days=1)
        future_dates.append(current_dt.strftime('%Y-%m-%d'))

    return {
        'historical': [round(v, 4) for v in historical],
        'historical_dates': hist_dates,
        'future': [round(v, 4) for v in future_preds],
        'future_dates': future_dates,
    }
