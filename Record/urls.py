from django.urls import path, include

urlpatterns = [

 path('ad/', include('Record.admin.admin_urls')), # maps to admin APIs

 path('auth/', include('Record.auth.auth_urls')),  # maps to auth APIs

 path('user/', include('Record.users.users_urls')), # maps to user APIs

]

