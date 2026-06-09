from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    """Decorator to restrict access based on user role."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            try:
                user_role = request.user.role.role
                if user_role in roles:
                    return view_func(request, *args, **kwargs)
                else:
                    messages.error(request, "You don't have permission to access this page.")
                    return redirect('dashboard')
            except Exception:
                messages.error(request, "Access denied.")
                return redirect('dashboard')
        return wrapper
    return decorator


def admin_required(view_func):
    return role_required('admin')(view_func)
