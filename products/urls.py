from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("export/", views.export_csv, name="export_csv"),
    path("recommend/", views.recommend_form, name="recommend_form"),
    path("recommend/result/", views.recommend_result, name="recommend_result"),
]