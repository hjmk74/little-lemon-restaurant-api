import json
import os
import secrets

from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


@csrf_exempt
@require_POST
def bootstrap_admin(request):
    expected_token = os.environ.get("ADMIN_BOOTSTRAP_TOKEN", "")
    supplied_token = request.headers.get("X-Admin-Bootstrap-Token", "")

    if not expected_token or not secrets.compare_digest(supplied_token, expected_token):
        return JsonResponse({"detail": "Not found."}, status=404)

    User = get_user_model()
    username = os.environ.get("ADMIN_BOOTSTRAP_USERNAME", "lemonstaff")

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return JsonResponse({"detail": "Configured user does not exist."}, status=404)

    if user.is_superuser:
        return JsonResponse({"detail": "This account is already a superuser."}, status=409)

    user.is_staff = True
    user.is_superuser = True
    user.save(update_fields=["is_staff", "is_superuser"])

    return JsonResponse({
        "detail": "Superuser privileges enabled.",
        "username": user.get_username(),
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
    })
