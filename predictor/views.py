import os
import json
import threading
import pandas as pd
from datetime import datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from .models import Dataset, TrainedModel, Prediction
from .lstm_engine import train_lstm_model, predict_future


# ── INDEX ──────────────────────────────────────────────────────────────────────
def index(request):
    datasets = Dataset.objects.order_by('-uploaded_at')[:5]
    models = TrainedModel.objects.order_by('-created_at')[:5]
    predictions = Prediction.objects.order_by('-created_at')[:5]
    return render(request, 'predictor/index.html', {
        'datasets': datasets,
        'models': models,
        'predictions': predictions,
    })


# ── UPLOAD DATASET ─────────────────────────────────────────────────────────────
def upload_dataset(request):
    if request.method == 'POST':
        name = request.POST.get('name', 'Unnamed Dataset')
        file = request.FILES.get('file')
        if not file:
            return JsonResponse({'error': 'No file uploaded'}, status=400)

        # Save the file via model
        dataset = Dataset(name=name, file=file)
        dataset.save()

        # Read columns
        try:
            filepath = dataset.file.path
            df = pd.read_csv(filepath, nrows=5)
            columns = df.columns.tolist()
            dataset.columns = json.dumps(columns)
            dataset.rows = len(pd.read_csv(filepath))
            dataset.save()
            return JsonResponse({
                'id': dataset.id,
                'name': dataset.name,
                'columns': columns,
                'rows': dataset.rows,
            })
        except Exception as e:
            dataset.delete()
            return JsonResponse({'error': str(e)}, status=500)

    datasets = Dataset.objects.order_by('-uploaded_at')
    return render(request, 'predictor/upload.html', {'datasets': datasets})


# ── DATASET DETAIL ─────────────────────────────────────────────────────────────
def dataset_detail(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk)
    df = pd.read_csv(dataset.file.path, nrows=10)
    preview = df.to_dict(orient='records')
    return render(request, 'predictor/dataset_detail.html', {
        'dataset': dataset,
        'preview': preview,
        'columns': dataset.get_columns(),
    })


# ── TRAIN MODEL ────────────────────────────────────────────────────────────────
def train_model(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        dataset_id = data.get('dataset_id')
        date_col = data.get('date_column')
        target_col = data.get('target_column')
        model_name = data.get('model_name', f'Model_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
        sequence_length = int(data.get('sequence_length', 60))
        lstm_units = int(data.get('lstm_units', 50))
        epochs = int(data.get('epochs', 20))
        batch_size = int(data.get('batch_size', 32))

        dataset = get_object_or_404(Dataset, pk=dataset_id)
        dataset.date_column = date_col
        dataset.target_column = target_col
        dataset.save()

        trained_model = TrainedModel.objects.create(
            dataset=dataset,
            name=model_name,
            status='training',
            sequence_length=sequence_length,
            lstm_units=lstm_units,
            epochs=epochs,
            batch_size=batch_size,
        )

        # Train in background thread
        def run_training():
            try:
                model_dir = os.path.join(settings.MEDIA_ROOT, 'models')
                os.makedirs(model_dir, exist_ok=True)
                model_path = os.path.join(model_dir, f'model_{trained_model.id}.keras')
                scaler_path = os.path.join(model_dir, f'scaler_{trained_model.id}.pkl')

                metrics = train_lstm_model(
                    dataset_path=dataset.file.path,
                    date_col=date_col,
                    target_col=target_col,
                    model_save_path=model_path,
                    scaler_save_path=scaler_path,
                    sequence_length=sequence_length,
                    lstm_units=lstm_units,
                    epochs=epochs,
                    batch_size=batch_size,
                )

                trained_model.model_file = model_path
                trained_model.scaler_file = scaler_path
                trained_model.status = 'completed'
                trained_model.train_loss = metrics['train_loss']
                trained_model.val_loss = metrics['val_loss']
                trained_model.rmse = metrics['rmse']
                trained_model.mae = metrics['mae']
                trained_model.mape = metrics['mape']
                trained_model.trained_at = datetime.now()
                trained_model.save()
            except Exception as e:
                trained_model.status = 'failed'
                trained_model.error_message = str(e)
                trained_model.save()

        thread = threading.Thread(target=run_training, daemon=True)
        thread.start()

        return JsonResponse({'model_id': trained_model.id, 'status': 'training'})

    datasets = Dataset.objects.filter(rows__gt=0).order_by('-uploaded_at')
    return render(request, 'predictor/train.html', {'datasets': datasets})


# ── MODEL STATUS ───────────────────────────────────────────────────────────────
def model_status(request, pk):
    model = get_object_or_404(TrainedModel, pk=pk)
    return JsonResponse({
        'status': model.status,
        'train_loss': model.train_loss,
        'val_loss': model.val_loss,
        'rmse': model.rmse,
        'mae': model.mae,
        'mape': model.mape,
        'error': model.error_message,
    })


# ── PREDICT ────────────────────────────────────────────────────────────────────
def predict(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        model_id = data.get('model_id')
        prediction_days = int(data.get('prediction_days', 30))

        trained_model = get_object_or_404(TrainedModel, pk=model_id, status='completed')
        dataset = trained_model.dataset

        try:
            result = predict_future(
                dataset_path=dataset.file.path,
                date_col=dataset.date_column,
                target_col=dataset.target_column,
                model_path=trained_model.model_file,
                scaler_path=trained_model.scaler_file,
                sequence_length=trained_model.sequence_length,
                prediction_days=prediction_days,
            )

            prediction = Prediction.objects.create(
                model=trained_model,
                prediction_days=prediction_days,
                predicted_values=json.dumps(result['future']),
                historical_values=json.dumps(result['historical']),
                dates=json.dumps(result['historical_dates']),
                future_dates=json.dumps(result['future_dates']),
            )

            return JsonResponse({'prediction_id': prediction.id, **result})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    completed_models = TrainedModel.objects.filter(status='completed').order_by('-trained_at')
    return render(request, 'predictor/predict.html', {'models': completed_models})


# ── PREDICTION DETAIL ──────────────────────────────────────────────────────────
def prediction_detail(request, pk):
    prediction = get_object_or_404(Prediction, pk=pk)
    return render(request, 'predictor/prediction_detail.html', {'prediction': prediction})


# ── API: LIST MODELS ───────────────────────────────────────────────────────────
def list_models(request):
    models = TrainedModel.objects.filter(status='completed').values(
        'id', 'name', 'dataset__name', 'rmse', 'mape', 'trained_at'
    )
    return JsonResponse({'models': list(models)})
