import json
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_protect
from django.views.decorators.http import require_GET, require_POST

@require_GET
@ensure_csrf_cookie
def session_info(request):
    if request.user.is_authenticated:
        profile = getattr(request.user, "profile", None)
        return JsonResponse({"authenticated": True, "username": request.user.get_username(),
            "role": profile.role if profile else ("ADMIN" if request.user.is_superuser else None),
            "organization": profile.organization.name if profile else None})
    return JsonResponse({"authenticated": False})

@require_POST
@csrf_protect
def login_view(request):
    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"detail":"JSON invalide."}, status=400)
    user = authenticate(request, username=data.get("username",""), password=data.get("password",""))
    if not user:
        return JsonResponse({"detail":"Identifiants incorrects."}, status=400)
    login(request, user)
    return session_info(request)

@require_POST
@csrf_protect
def logout_view(request):
    logout(request)
    return JsonResponse({"authenticated":False})
