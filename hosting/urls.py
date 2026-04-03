from django.urls import path
from . import views

app_name = 'hosting'

urlpatterns = [
    path('', views.hosting_list, name='list'),
    path('provision-test/', views.provision_test_instance, name='provision_test'),
    path('<uuid:hosting_id>/', views.hosting_detail, name='detail'),
]
