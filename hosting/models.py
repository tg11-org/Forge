from django.db import models
from django.contrib.auth.models import User
from forge.models import BaseModel


class HostingPlan(BaseModel):
    """
    Model for hosting plans and solutions.
    Uses UUID as primary key via BaseModel inheritance.
    """
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    cpu = models.CharField(max_length=100)
    ram = models.CharField(max_length=100)
    storage = models.CharField(max_length=100)
    bandwidth = models.CharField(max_length=100)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-is_featured', 'name']


class Instance(BaseModel):
    """
    User-owned hosting instances (containers/VMs).
    Tracks instance details, IP addresses, usage metrics, and status.
    Uses UUID as primary key via BaseModel inheritance.
    """
    STATUS_CHOICES = [
        ('provisioning', 'Provisioning'),
        ('running', 'Running'),
        ('stopped', 'Stopped'),
        ('rebooting', 'Rebooting'),
        ('terminating', 'Terminating'),
        ('terminated', 'Terminated'),
        ('error', 'Error'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='instances')
    plan = models.ForeignKey(HostingPlan, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Instance identification
    name = models.CharField(max_length=200, unique=True)
    core_instance_id = models.CharField(max_length=100, blank=True, help_text="Reference to Core API instance ID")
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='provisioning')
    
    # Network details
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    public_ip = models.GenericIPAddressField(null=True, blank=True)
    hostname = models.CharField(max_length=200, blank=True)
    
    # Resource specifications
    cpu_cores = models.IntegerField(default=2)
    memory_gb = models.IntegerField(default=2)
    storage_gb = models.IntegerField(default=20)
    
    # Usage metrics (updated periodically)
    cpu_usage_percent = models.FloatField(default=0.0)
    memory_usage_percent = models.FloatField(default=0.0)
    storage_used_gb = models.FloatField(default=0.0)
    bandwidth_used_gb = models.FloatField(default=0.0)
    
    # Metadata
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"
    
    class Meta:
        ordering = ['-created_at']
        unique_together = [['user', 'name']]

