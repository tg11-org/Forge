from django import forms
from django.contrib.auth.models import User

from hosting.models import HostingPlan, Instance


class HostingPlanForm(forms.ModelForm):
    class Meta:
        model = HostingPlan
        fields = [
            'name',
            'slug',
            'description',
            'cpu',
            'ram',
            'storage',
            'bandwidth',
            'price_monthly',
            'is_featured',
            'is_active',
        ]


class InstanceAdminForm(forms.ModelForm):
    class Meta:
        model = Instance
        fields = [
            'user',
            'plan',
            'name',
            'core_instance_id',
            'status',
            'hostname',
            'ip_address',
            'public_ip',
            'cpu_cores',
            'memory_gb',
            'storage_gb',
            'description',
            'notes',
        ]


class UserModerationForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'first_name',
            'last_name',
            'is_active',
            'is_staff',
            'is_superuser',
        ]
