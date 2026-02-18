from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def login_required(view_func):
    """
    Декоратор для проверки авторизации пользователя.
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Проверяем, есть ли user_id в сессии
        if not request.session.get('user_id'):
            messages.warning(request, 'Пожалуйста, войдите в систему')
            return redirect('login')

        # Проверяем, существует ли пользователь
        from .models import User
        try:
            user = User.objects.get(id=request.session.get('user_id'))
            if not user.is_active:
                request.session.flush()
                messages.error(request, 'Аккаунт деактивирован')
                return redirect('login')

            # Добавляем пользователя в request для удобства
            request.user = user
        except User.DoesNotExist:
            request.session.flush()
            return redirect('login')

        return view_func(request, *args, **kwargs)

    return wrapper


def admin_required(view_func):
    """
    Декоратор для проверки прав администратора.
    Для будущей админ-панели
    """

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'admin':
            messages.error(request, 'Доступ запрещен. Требуются права администратора')
            return redirect('index')

        return view_func(request, *args, **kwargs)

    return wrapper