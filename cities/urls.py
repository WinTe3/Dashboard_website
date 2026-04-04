from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('entry/', views.entry_view, name='entry'),
    path('category/<str:category_name>/', views.category_view, name='category_view'),
    path('complaints/', views.complaints_view, name='complaints'),
    path('complaint/', views.complaint_create_view, name='complaint'),
    path('settings/', views.settings_view, name='settings'),
]