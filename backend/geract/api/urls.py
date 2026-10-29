from django.urls import path

from geract.api import views

urlpatterns = [
    path("casos-de-uso/", views.casos_de_uso),
    path("casos-de-uso/<str:codigo>/", views.caso_de_uso),
    path("casos-de-uso/<str:codigo>/casos/", views.casos_gerados),
    path("casos-de-uso/<str:codigo>/documento/", views.documento),
]
