from django.urls import path
from . import views

app_name = 'hosting'

urlpatterns = [
    path('', views.hosting_list, name='list'),
    path('provision-test/', views.provision_test_instance, name='provision_test'),
    path('instances/', views.instance_list, name='instances'),
    path('instances/<uuid:instance_id>/', views.instance_detail, name='instance_detail'),
    path('instances/<uuid:instance_id>/action/', views.instance_action, name='instance_action'),
    path('<uuid:hosting_id>/', views.hosting_detail, name='detail'),
]
