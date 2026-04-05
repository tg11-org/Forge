from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from hosting.models import HostingPlan, Instance
from .forms import HostingPlanForm, InstanceAdminForm, UserModerationForm


ALLOWED_INSTANCE_STATUS = {
    'provisioning',
    'running',
    'stopped',
    'rebooting',
    'terminating',
    'terminated',
    'error',
}


def staff_required(view_func):
    return login_required(user_passes_test(lambda u: u.is_staff or u.is_superuser)(view_func))


@staff_required
def dashboard(request):
    context = {
        'plan_count': HostingPlan.objects.count(),
        'active_plan_count': HostingPlan.objects.filter(is_active=True).count(),
        'instance_count': Instance.objects.count(),
        'active_instance_count': Instance.objects.exclude(status='terminated').count(),
        'user_count': User.objects.count(),
        'active_user_count': User.objects.filter(is_active=True).count(),
        'recent_instances': Instance.objects.select_related('user', 'plan').order_by('-created_at')[:10],
        'recent_users': User.objects.order_by('-date_joined')[:10],
    }
    return render(request, 'controlpanel/dashboard.html', context)


@staff_required
def plan_list(request):
    plans = HostingPlan.objects.all().order_by('-is_featured', 'name')
    return render(request, 'controlpanel/plan_list.html', {'plans': plans})


@staff_required
def plan_create(request):
    if request.method == 'POST':
        form = HostingPlanForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hosting plan created.')
            return redirect('controlpanel:plan_list')
    else:
        form = HostingPlanForm()
    return render(request, 'controlpanel/plan_form.html', {'form': form, 'title': 'Create Hosting Plan'})


@staff_required
def plan_edit(request, plan_id):
    plan = get_object_or_404(HostingPlan, id=plan_id)
    if request.method == 'POST':
        form = HostingPlanForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hosting plan updated.')
            return redirect('controlpanel:plan_list')
    else:
        form = HostingPlanForm(instance=plan)

    return render(request, 'controlpanel/plan_form.html', {'form': form, 'title': f'Edit Plan: {plan.name}', 'plan': plan})


@staff_required
@require_POST
def plan_toggle_active(request, plan_id):
    plan = get_object_or_404(HostingPlan, id=plan_id)
    plan.is_active = not plan.is_active
    plan.save(update_fields=['is_active', 'updated_at'])
    state = 'active' if plan.is_active else 'inactive'
    messages.success(request, f'Plan "{plan.name}" is now {state}.')
    return redirect('controlpanel:plan_list')


@staff_required
def instance_list(request):
    query = (request.GET.get('q') or '').strip()
    status = (request.GET.get('status') or '').strip()

    instances = Instance.objects.select_related('user', 'plan').all().order_by('-created_at')
    if query:
        instances = instances.filter(
            Q(name__icontains=query)
            | Q(hostname__icontains=query)
            | Q(core_instance_id__icontains=query)
            | Q(user__username__icontains=query)
        )
    if status:
        instances = instances.filter(status=status)

    context = {
        'instances': instances,
        'query': query,
        'status': status,
        'status_choices': Instance.STATUS_CHOICES,
    }
    return render(request, 'controlpanel/instance_list.html', context)


@staff_required
def instance_edit(request, instance_id):
    instance = get_object_or_404(Instance.objects.select_related('user', 'plan'), id=instance_id)

    if request.method == 'POST':
        form = InstanceAdminForm(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, f'Instance "{instance.name}" updated.')
            return redirect('controlpanel:instance_list')
    else:
        form = InstanceAdminForm(instance=instance)

    return render(request, 'controlpanel/instance_form.html', {'form': form, 'instance': instance})


@staff_required
@require_POST
def instance_set_status(request, instance_id):
    instance = get_object_or_404(Instance, id=instance_id)
    status = (request.POST.get('status') or '').strip().lower()

    if status not in ALLOWED_INSTANCE_STATUS:
        messages.error(request, 'Invalid status value.')
        return redirect('controlpanel:instance_list')

    instance.status = status
    instance.save(update_fields=['status', 'updated_at'])
    messages.success(request, f'Instance "{instance.name}" status set to {status}.')
    return redirect('controlpanel:instance_list')


@staff_required
def user_list(request):
    query = (request.GET.get('q') or '').strip()
    status = (request.GET.get('active') or '').strip()

    users = User.objects.all().order_by('-date_joined')

    if query:
        users = users.filter(
            Q(username__icontains=query)
            | Q(email__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
        )

    if status == 'yes':
        users = users.filter(is_active=True)
    elif status == 'no':
        users = users.filter(is_active=False)

    return render(request, 'controlpanel/user_list.html', {'users': users, 'query': query, 'active': status})


@staff_required
def user_edit(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = UserModerationForm(request.POST, instance=user_obj)
        if form.is_valid():
            edited_user = form.save(commit=False)

            # Prevent staff users from accidentally removing their own access.
            if request.user.id == edited_user.id and not edited_user.is_staff and not edited_user.is_superuser:
                messages.error(request, 'You cannot remove your own staff/superuser access from this panel.')
            else:
                edited_user.save()
                messages.success(request, f'User "{edited_user.username}" updated.')
                return redirect('controlpanel:user_list')
    else:
        form = UserModerationForm(instance=user_obj)

    return render(request, 'controlpanel/user_form.html', {'form': form, 'user_obj': user_obj})
