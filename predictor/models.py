from django.db import models
import json


class Dataset(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='datasets/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    rows = models.IntegerField(default=0)
    columns = models.TextField(default='[]')  # JSON list of column names
    date_column = models.CharField(max_length=100, blank=True)
    target_column = models.CharField(max_length=100, blank=True)

    def get_columns(self):
        return json.loads(self.columns)

    def __str__(self):
        return self.name


class TrainedModel(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('training', 'Training'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='models')
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    model_file = models.CharField(max_length=500, blank=True)
    scaler_file = models.CharField(max_length=500, blank=True)

    # Hyperparameters
    sequence_length = models.IntegerField(default=60)
    lstm_units = models.IntegerField(default=50)
    epochs = models.IntegerField(default=20)
    batch_size = models.IntegerField(default=32)

    # Metrics
    train_loss = models.FloatField(null=True, blank=True)
    val_loss = models.FloatField(null=True, blank=True)
    rmse = models.FloatField(null=True, blank=True)
    mae = models.FloatField(null=True, blank=True)
    mape = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    trained_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.status})"


class Prediction(models.Model):
    model = models.ForeignKey(TrainedModel, on_delete=models.CASCADE, related_name='predictions')
    prediction_days = models.IntegerField(default=30)
    predicted_values = models.TextField(default='[]')  # JSON
    historical_values = models.TextField(default='[]')  # JSON
    dates = models.TextField(default='[]')  # JSON
    future_dates = models.TextField(default='[]')  # JSON
    created_at = models.DateTimeField(auto_now_add=True)

    def get_predicted(self):
        return json.loads(self.predicted_values)

    def get_historical(self):
        return json.loads(self.historical_values)

    def get_dates(self):
        return json.loads(self.dates)

    def get_future_dates(self):
        return json.loads(self.future_dates)
