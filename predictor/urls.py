from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_dataset, name='upload'),
    path('dataset/<int:pk>/', views.dataset_detail, name='dataset_detail'),
    path('train/', views.train_model, name='train'),
    path('model/<int:pk>/status/', views.model_status, name='model_status'),
    path('predict/', views.predict, name='predict'),
    path('prediction/<int:pk>/', views.prediction_detail, name='prediction_detail'),
    path('api/models/', views.list_models, name='list_models'),
]
