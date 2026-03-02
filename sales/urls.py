from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add/', views.add_sale, name='add_sale'),
    path('sales/', views.sales_list, name='sales_list'),
    path('analytics/', views.analytics, name='analytics'),

    # NEW
    path('update/<int:pk>/', views.update_sale, name='update_sale'),
    path('delete/<int:pk>/', views.delete_sale, name='delete_sale'),
    path('export/csv/', views.export_csv, name='export_csv'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),
]

