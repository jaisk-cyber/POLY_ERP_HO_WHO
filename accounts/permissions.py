from functools import wraps
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect


def _get_profile(user):
    return getattr(user, "profile", None)


def role_required(*roles):
    """Allow access only to users whose profile.role is in `roles`."""
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            profile = _get_profile(request.user)
            if profile is None or profile.role not in roles:
                messages.error(request, "You do not have permission for this action.")
                return redirect("purchase_management:dashboard")
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def warehouse_access_required(view_func):
    """Allow HO admin + warehouse roles only; block pure viewers."""
    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        profile = _get_profile(request.user)
        if profile is None or not (
            profile.is_ho_admin or profile.is_warehouse_role or profile.can_manage_po
        ):
            messages.error(request, "Warehouse access denied.")
            return redirect("purchase_management:dashboard")
        return view_func(request, *args, **kwargs)
    return _wrapped


# ---- Named permission constants (kept for compatibility with your imports) ----

CAN_MANAGE_SUPPLIERS = "CAN_MANAGE_SUPPLIERS"
CAN_MANAGE_PO = "CAN_MANAGE_PO"
CAN_CREATE_GRN = "CAN_CREATE_GRN"
CAN_POST_GRN = "CAN_POST_GRN"
CAN_UPDATE_QUALITY = "CAN_UPDATE_QUALITY"
CAN_UPDATE_BILLING = "CAN_UPDATE_BILLING"
CAN_VIEW_BILLING = "CAN_VIEW_BILLING"
CAN_VIEW_DASHBOARD = "CAN_VIEW_DASHBOARD"