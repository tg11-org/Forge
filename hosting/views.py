import json
from urllib import error, request as urllib_request

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.views.decorators.http import require_POST
from .models import Instance, HostingPlan


def hosting_list(request):
    """List all hosting solutions"""
    return render(request, 'hosting/list.html')


def hosting_detail(request, hosting_id):
    """Hosting solution detail view"""
    return render(request, 'hosting/detail.html', {'hosting_id': hosting_id})


@login_required
def instance_list(request):
    """List all user instances"""
    instances = Instance.objects.filter(user=request.user)
    return render(request, 'hosting/instances.html', {
        'instances': instances,
    })


@login_required
def instance_detail(request, instance_id):
    """View detailed information about an instance"""
    instance = get_object_or_404(Instance, id=instance_id, user=request.user)
    return render(request, 'hosting/instance_detail.html', {
        'instance': instance,
    })


@login_required
@require_POST
def instance_action(request, instance_id):
    """Perform an action on an instance (start/stop/reboot/delete)"""
    instance = get_object_or_404(Instance, id=instance_id, user=request.user)
    action = (request.POST.get('action') or '').strip().lower()
    
    allowed_actions = ['start', 'stop', 'reboot', 'delete']
    if action not in allowed_actions:
        messages.error(request, f"Invalid action. Allowed: {', '.join(allowed_actions)}")
        return redirect('hosting:instance_detail', instance_id=instance_id)
    
    # Update instance status
    if action == 'delete':
        instance.status = 'terminating'
    elif action == 'reboot':
        instance.status = 'rebooting'
    elif action in ['start', 'stop']:
        instance.status = 'running' if action == 'start' else 'stopped'
    
    instance.save()
    messages.success(request, f"Instance {action} request sent.")
    return redirect('hosting:instance_detail', instance_id=instance_id)


@require_POST
def provision_test_instance(request):
    """Create a test instance through Core for local vertical-slice validation."""
    plan_id = (request.POST.get("plan_id") or "").strip()
    hostname = (request.POST.get("hostname") or "").strip()

    if not plan_id or not hostname:
        messages.error(request, "plan_id and hostname are required")
        return redirect("hosting:list")

    core_url = settings.CORE_API_BASE_URL.rstrip("/") + "/instances"
    payload = json.dumps({"plan_id": plan_id, "hostname": hostname}).encode("utf-8")
    req = urllib_request.Request(
        core_url,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json"},
    )

    if settings.CORE_API_BEARER_TOKEN:
        req.add_header("Authorization", f"Bearer {settings.CORE_API_BEARER_TOKEN}")

    try:
        with urllib_request.urlopen(req, timeout=settings.CORE_API_TIMEOUT_SECONDS) as response:
            body = json.loads(response.read().decode("utf-8"))
            instance_id = body.get("instance", {}).get("id")
            job_id = body.get("job", {}).get("id")
            
            # Create local Instance record
            if request.user.is_authenticated:
                Instance.objects.create(
                    user=request.user,
                    plan_id=plan_id,
                    name=hostname,
                    core_instance_id=instance_id,
                    status='provisioning',
                )
            
            messages.success(
                request,
                f"Provision request accepted. instance_id={instance_id} job_id={job_id}",
            )
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8")
        messages.error(request, f"Core request failed ({exc.code}): {detail}")
    except Exception as exc:
        messages.error(request, f"Failed to reach Core: {exc}")

    return redirect("hosting:list")

