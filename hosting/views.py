import json
from urllib import error, request as urllib_request

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST


def hosting_list(request):
    """List all hosting solutions"""
    return render(request, 'hosting/list.html')


def hosting_detail(request, hosting_id):
    """Hosting solution detail view"""
    return render(request, 'hosting/detail.html', {'hosting_id': hosting_id})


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
