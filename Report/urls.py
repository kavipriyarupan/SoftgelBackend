from django.urls import path
from .views import reports_view, table_list_view, table_data_view,db_report_view

urlpatterns = [
    path('reports/', reports_view, name='reports'),
    path('reports/<str:db_name>/', db_report_view, name='db-report'),  # New pattern
    path('reports/<str:db_name>/tables/', table_list_view, name='table-list'),
    path('reports/<str:db_name>/<str:table_name>/', table_data_view, name='table-data'),
]