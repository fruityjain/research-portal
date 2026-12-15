from .utils import is_admin


def role(request):
    return {"is_admin_user": is_admin(request.user)}
