from django.http import JsonResponse
from .dynamic_reports import get_all_tables, fetch_combined_report_data, get_all_db_names, get_filtered_report

# ==================== Views ====================

def reports_view(request):
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    batch_name = request.GET.get("batch_name")

    all_data = {}
    for db_name in get_all_db_names():
        all_data[db_name] = get_filtered_report(db_name, from_date, to_date, batch_name)

    return JsonResponse(all_data, safe=False)

def table_list_view(request, db_name):
    tables = get_all_tables(db_name)
    return JsonResponse(tables, safe=False)

def table_data_view(request, db_name, table_name):
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    batch_name = request.GET.get("batch_name")
    data = fetch_combined_report_data(db_name, table_name, from_date, to_date, batch_name)
    return JsonResponse(data)


# New view for /reports/<str:db_name>/
def db_report_view(request, db_name):
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    batch_name = request.GET.get("batch_name")
    data = get_filtered_report(db_name, from_date, to_date, batch_name)
    return JsonResponse(data)