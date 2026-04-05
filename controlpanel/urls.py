from django.urls import path

from . import views

app_name = 'controlpanel'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('plans/', views.plan_list, name='plan_list'),
    path('plans/new/', views.plan_create, name='plan_create'),
    path('plans/<uuid:plan_id>/edit/', views.plan_edit, name='plan_edit'),
    path('plans/<uuid:plan_id>/toggle-active/', views.plan_toggle_active, name='plan_toggle_active'),

    path('instances/', views.instance_list, name='instance_list'),
    path('instances/<uuid:instance_id>/edit/', views.instance_edit, name='instance_edit'),
    path('instances/<uuid:instance_id>/set-status/', views.instance_set_status, name='instance_set_status'),

    path('users/', views.user_list, name='user_list'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
]
