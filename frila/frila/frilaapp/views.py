from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import datetime

from .models import User, Order, Category, Transaction, Report, Proposal, Message, Review
from .forms import RegisterForm, LoginForm, OrderForm, SubmitWorkForm, DepositForm, WithdrawForm, ReportForm, \
    ProposalForm, ReviewForm
from .decorators import login_required, admin_required


# ============================================
# ГЛАВНАЯ СТРАНИЦА
# ============================================
def index(request):
    """Главная страница биржи"""

    # Получаем последние заказы для главной
    recent_orders = Order.objects.filter(status='new').select_related(
        'customer', 'category'
    ).order_by('-created_at')[:6]

    # Статистика для главной
    stats = {
        'orders_count': Order.objects.count(),
        'freelancers_count': User.objects.filter(role='freelancer').count(),
        'customers_count': User.objects.filter(role='customer').count(),
        'completed_orders': Order.objects.filter(status='completed').count(),
    }

    # Категории
    categories = Category.objects.all()

    context = {
        'recent_orders': recent_orders,
        'stats': stats,
        'categories': categories,
        'page_title': 'Frila - Биржа фриланса'
    }

    return render(request, 'frilaapp/index.html', context)


# ============================================
# РЕГИСТРАЦИЯ
# ============================================
def register(request):
    """Страница регистрации нового пользователя"""

    # Если пользователь уже авторизован - редирект
    if request.session.get('user_id'):
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            # Создаем пользователя
            user = User.objects.create(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password_hash=make_password(form.cleaned_data['password']),
                role=form.cleaned_data['role'],
                phone=form.cleaned_data.get('phone', ''),
                is_active=True
            )

            # Автоматический вход после регистрации
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            request.session['user_role'] = user.role

            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('dashboard')
    else:
        form = RegisterForm()

    context = {
        'form': form,
        'page_title': 'Регистрация - Frila'
    }

    return render(request, 'frilaapp/register.html', context)


# ============================================
# АВТОРИЗАЦИЯ (ВХОД)
# ============================================
def login_view(request):
    """Страница входа в систему"""

    # Если уже авторизован - редирект
    if request.session.get('user_id'):
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            user = form.cleaned_data['user']

            # Записываем данные в сессию
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            request.session['user_role'] = user.role
            request.session.save()

            # Обновляем last_login
            from datetime import datetime
            user.last_login = datetime.now()
            user.save(update_fields=['last_login'])

            messages.success(request, f'С возвращением, {user.username}!')

            # Редирект в зависимости от роли
            if user.role == 'admin':
                return redirect('admin_index')
            return redirect('dashboard')
    else:
        form = LoginForm()

    context = {
        'form': form,
        'page_title': 'Вход - Frila'
    }

    return render(request, 'frilaapp/login.html', context)


# ============================================
# ВЫХОД ИЗ СИСТЕМЫ
# ============================================
def logout_view(request):
    """Выход из системы"""
    request.session.flush()
    messages.info(request, 'Вы вышли из системы')
    return redirect('index')


# ============================================
# ЛИЧНЫЙ КАБИНЕТ (DASHBOARD)
# ============================================
@login_required
def dashboard(request):
    """Личный кабинет пользователя"""

    user = request.user

    # Статистика пользователя
    if user.role == 'customer':
        orders_count = Order.objects.filter(customer=user).count()
        active_orders = Order.objects.filter(customer=user, status='in_progress').count()
    else:
        orders_count = Order.objects.filter(freelancer=user).count()
        active_orders = Order.objects.filter(freelancer=user, status='in_progress').count()

    # Последние заказы пользователя
    if user.role == 'customer':
        user_orders = Order.objects.filter(customer=user).select_related(
            'freelancer', 'category'
        ).order_by('-created_at')[:5]
    else:
        user_orders = Order.objects.filter(freelancer=user).select_related(
            'customer', 'category'
        ).order_by('-created_at')[:5]

    context = {
        'user': user,
        'orders_count': orders_count,
        'active_orders': active_orders,
        'user_orders': user_orders,
        'page_title': 'Личный кабинет - Frila'
    }

    return render(request, 'frilaapp/dashboard.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ (ГЛАВНАЯ) - для будущего
# ============================================
@admin_required
def admin_index(request):
    """Главная страница админ-панели"""

    # Общая статистика
    stats = {
        'total_users': User.objects.count(),
        'total_orders': Order.objects.count(),
        'customers': User.objects.filter(role='customer').count(),
        'freelancers': User.objects.filter(role='freelancer').count(),
    }

    # Последние пользователи
    recent_users = User.objects.order_by('-created_at')[:5]

    context = {
        'stats': stats,
        'recent_users': recent_users,
        'page_title': 'Админ-панель - Frila'
    }

    return render(request, 'frilaapp/admin/index.html', context)


# ============================================
# СОЗДАНИЕ ЗАКАЗА
# ============================================
@login_required
def order_create(request):
    """Создание нового заказа (только для заказчиков)"""

    # Проверка роли
    if request.user.role != 'customer':
        messages.error(request, 'Только заказчики могут создавать заказы')
        return redirect('dashboard')

    from .forms import OrderForm

    if request.method == 'POST':
        form = OrderForm(request.POST)

        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user
            order.status = 'new'
            order.save()

            messages.success(request, f'Заказ "{order.title}" успешно создан!')
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderForm()

    context = {
        'form': form,
        'page_title': 'Создать заказ - Frila'
    }

    return render(request, 'frilaapp/orders/create.html', context)


# ============================================
# СПИСОК ВСЕХ ЗАКАЗОВ
# ============================================
def orders_list(request):
    """Страница со всеми заказами"""

    # Фильтры
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    search = request.GET.get('search', '')

    orders = Order.objects.select_related('customer', 'category', 'freelancer')

    # Применение фильтров
    if status_filter:
        orders = orders.filter(status=status_filter)

    if category_filter:
        orders = orders.filter(category_id=category_filter)

    if search:
        orders = orders.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    # Только новые заказы показываем всем, остальные - по статусу
    if not request.session.get('user_id'):
        orders = orders.filter(status='new')

    orders = orders.order_by('-created_at')

    # Для пагинации
    categories = Category.objects.all()

    context = {
        'orders': orders,
        'categories': categories,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'search': search,
        'page_title': 'Все заказы - Frila'
    }

    return render(request, 'frilaapp/orders/list.html', context)



# ============================================
# РЕДАКТИРОВАНИЕ ЗАКАЗА
# ============================================
@login_required
def order_edit(request, order_id):
    """Редактирование заказа (только заказчик)"""

    order = get_object_or_404(Order, id=order_id)

    # Проверка прав
    if request.user.id != order.customer.id:
        messages.error(request, 'Вы можете редактировать только свои заказы')
        return redirect('order_detail', order_id=order_id)

    if order.status != 'new':
        messages.error(request, 'Нельзя редактировать заказ, который уже в работе')
        return redirect('order_detail', order_id=order_id)

    from .forms import OrderForm

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)

        if form.is_valid():
            form.save()
            messages.success(request, 'Заказ успешно обновлен!')
            return redirect('order_detail', order_id=order.id)
    else:
        form = OrderForm(instance=order)

    context = {
        'form': form,
        'order': order,
        'page_title': f'Редактирование заказа #{order.id} - Frila'
    }

    return render(request, 'frilaapp/orders/edit.html', context)


# ============================================
# УДАЛЕНИЕ ЗАКАЗА
# ============================================
@login_required
def order_delete(request, order_id):
    """Удаление заказа (только заказчик)"""

    order = get_object_or_404(Order, id=order_id)

    # Проверка прав
    if request.user.id != order.customer.id:
        messages.error(request, 'Вы можете удалять только свои заказы')
        return redirect('order_detail', order_id=order_id)

    if request.method == 'POST':
        order_title = order.title
        order.delete()
        messages.success(request, f'Заказ "{order_title}" удален!')
        return redirect('dashboard')

    context = {
        'order': order,
        'page_title': f'Удаление заказа #{order.id} - Frila'
    }

    return render(request, 'frilaapp/orders/delete.html', context)


# ============================================
# ВЗЯТЬ ЗАКАЗ В РАБОТУ (для фрилансера)
# ============================================
@login_required
def order_take(request, order_id):
    """Фрилансер берет заказ в работу"""

    order = get_object_or_404(Order, id=order_id)

    # Проверки
    if request.user.role != 'freelancer':
        messages.error(request, 'Только фрилансеры могут брать заказы')
        return redirect('order_detail', order_id=order_id)

    if order.status != 'new':
        messages.error(request, 'Этот заказ уже не доступен')
        return redirect('order_detail', order_id=order_id)

    if order.freelancer:
        messages.error(request, 'Этот заказ уже взят другим фрилансером')
        return redirect('order_detail', order_id=order_id)

    # Берем заказ
    order.freelancer = request.user
    order.status = 'in_progress'
    order.save()

    messages.success(request, f'Вы взяли заказ "{order.title}" в работу!')
    return redirect('dashboard')


# ============================================
# СДАЧА РАБОТЫ (Фрилансер)
# ============================================
@login_required
def order_submit_work(request, order_id):
    """Фрилансер сдает работу по заказу"""

    from decimal import Decimal

    order = get_object_or_404(Order.objects.select_related('customer', 'freelancer'), id=order_id)

    # ===== ПРОВЕРКИ =====
    if request.user.role != 'freelancer':
        messages.error(request, 'Только фрилансеры могут сдавать работу')
        return redirect('order_detail', order_id=order_id)

    if not order.freelancer or order.freelancer.id != request.user.id:
        messages.error(request, 'Вы не исполняете этот заказ')
        return redirect('order_detail', order_id=order_id)

    if order.status != 'in_progress':
        messages.error(request, 'Заказ не в работе')
        return redirect('order_detail', order_id=order_id)

    # ===== ОБРАБОТКА ФОРМЫ =====
    if request.method == 'POST':
        form = SubmitWorkForm(request.POST)

        if form.is_valid():
            # Сохраняем работу
            order.work_file = form.cleaned_data['work_file']
            order.work_description = form.cleaned_data['work_description']
            order.submitted_at = datetime.now()
            order.status = 'completed'
            order.save()

            # ===== ФИНАНСОВЫЕ ОПЕРАЦИИ =====
            budget = order.budget
            freelancer_amount = budget * Decimal('0.9')  # 90% фрилансеру
            commission_amount = budget * Decimal('0.1')  # 10% комиссия

            # 1. Списываем у заказчика (полная сумма)
            Transaction.objects.create(
                order=order,
                user=order.customer,
                amount=-budget,
                transaction_type='payment',
                status='success',
                description=f'Оплата заказа #{order.id}'
            )

            # 2. Начисляем фрилансеру (90%)
            Transaction.objects.create(
                order=order,
                user=order.freelancer,
                amount=+freelancer_amount,
                transaction_type='payment',
                status='success',
                description=f'Выплата за заказ #{order.id} (90%)'
            )

            # 3. Списываем комиссию сервиса (10%)
            Transaction.objects.create(
                order=order,
                user=order.freelancer,
                amount=-commission_amount,
                transaction_type='commission',
                status='success',
                description=f'Комиссия сервиса за заказ #{order.id} (10%)'
            )

            # ===== ОБНОВЛЯЕМ БАЛАНСЫ =====
            # У заказчика отнимаем полную сумму
            order.customer.balance = order.customer.balance - budget
            order.customer.save(update_fields=['balance'])

            # У фрилансера прибавляем 90% (комиссия уже списана отдельной транзакцией)
            order.freelancer.balance = order.freelancer.balance + freelancer_amount
            order.freelancer.save(update_fields=['balance'])

            messages.success(
                request,
                f'Работа сдана! Заказчику списано {budget} ₽, вам начислено {freelancer_amount} ₽'
            )
            return redirect('order_detail', order_id=order.id)
    else:
        form = SubmitWorkForm()

    context = {
        'form': form,
        'order': order,
        'page_title': f'Сдать работу - Заказ #{order.id}'
    }

    return render(request, 'frilaapp/orders/submit_work.html', context)


# ============================================
# ПОПОЛНЕНИЕ БАЛАНСА
# ============================================
@login_required
def deposit(request):
    """Пополнение баланса (муляж)"""

    if request.method == 'POST':
        form = DepositForm(request.POST)

        if form.is_valid():
            amount = form.cleaned_data['amount']
            payment_method = form.cleaned_data['payment_method']

            # Создаем транзакцию
            Transaction.objects.create(
                user=request.user,
                amount=amount,
                transaction_type='deposit',
                status='success',
                description=f'Пополнение через {payment_method}'
            )

            # Обновляем баланс
            request.user.balance += amount
            request.user.save(update_fields=['balance'])

            messages.success(request, f'Баланс пополнен на {amount} ₽!')
            return redirect('finance')
    else:
        form = DepositForm()

    context = {
        'form': form,
        'page_title': 'Пополнение баланса - Frila'
    }

    return render(request, 'frilaapp/finance/deposit.html', context)


# ============================================
# ВЫВОД СРЕДСТВ
# ============================================
@login_required
def withdraw(request):
    """Вывод средств (муляж)"""

    if request.method == 'POST':
        form = WithdrawForm(request.POST)

        if form.is_valid():
            amount = form.cleaned_data['amount']
            wallet = form.cleaned_data['wallet']

            # Проверка баланса
            if request.user.balance < amount:
                messages.error(request, 'Недостаточно средств на балансе')
                return redirect('finance')

            # Создаем транзакцию
            Transaction.objects.create(
                user=request.user,
                amount=-amount,
                transaction_type='withdrawal',
                status='success',
                description=f'Вывод на {wallet}'
            )

            # Обновляем баланс
            request.user.balance -= amount
            request.user.save(update_fields=['balance'])

            messages.success(request, f'Заявка на вывод {amount} ₽ создана!')
            return redirect('finance')
    else:
        form = WithdrawForm()

    context = {
        'form': form,
        'page_title': 'Вывод средств - Frila'
    }

    return render(request, 'frilaapp/finance/withdraw.html', context)


# ============================================
# ФИНАНСЫ (ИСТОРИЯ ТРАНЗАКЦИЙ)
# ============================================
@login_required
def finance(request):
    """Страница финансов пользователя"""

    # Все транзакции пользователя
    transactions = Transaction.objects.filter(
        user=request.user
    ).select_related('order').order_by('-created_at')

    # Статистика
    total_income = Transaction.objects.filter(
        user=request.user,
        transaction_type__in=['deposit', 'payment'],
        status='success',
        amount__gt=0
    ).aggregate(total=Count('id'))['total'] or 0

    total_expense_raw = Transaction.objects.filter(
        transaction_type__in=['withdrawal', 'commission'],
        status='success',
        amount__lt=0
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Конвертируем в положительное число для отображения
    total_expense = abs(total_expense_raw) if total_expense_raw else 0

    context = {
        'transactions': transactions,
        'total_income': total_income,
        'total_expense': total_expense,
        'page_title': 'Финансы - Frila'
    }

    return render(request, 'frilaapp/finance/finance.html', context)


# ============================================
# ОТКЛИК НА ЗАКАЗ (Фрилансер)
# ============================================
@login_required
def order_detail(request, order_id):
    """Страница просмотра деталей заказа"""

    # ✅ 1. Сначала получаем текущего пользователя из сессии
    user = None
    if request.session.get('user_id'):
        try:
            user = User.objects.get(id=request.session.get('user_id'))
        except User.DoesNotExist:
            pass

    # ✅ 2. Получаем заказ
    order = get_object_or_404(
        Order.objects.select_related('customer', 'category', 'freelancer'),
        id=order_id
    )

    # ✅ 3. Проверка доступа
    can_view = (
            order.status == 'new' or
            (user and (user.id == order.customer.id or (order.freelancer and user.id == order.freelancer.id))) or
            (user and user.role == 'admin')
    )

    if not can_view:
        messages.error(request, 'Доступ к этому заказу запрещен')
        return redirect('orders_list')

    # ✅ 4. Вычисляем переменные для шаблона

    # 4.1. Проверяем, оставлял ли фрилансер уже отклик
    has_proposal = False
    if user and user.role == 'freelancer':
        has_proposal = Proposal.objects.filter(order=order, freelancer=user).exists()

    # 4.2. Считаем непрочитанные сообщения в чате
    unread_chat_count = 0
    if user and order.freelancer and order.status == 'in_progress':
        if user.id in [order.customer.id, order.freelancer.id]:
            unread_chat_count = Message.objects.filter(
                order=order,
                is_read=False
            ).exclude(sender=user).count()

    # 4.3. ✅ НОВОЕ: Проверяем, оставлял ли заказчик уже отзыв
    has_review = False
    if user and order.status == 'completed' and user.id == order.customer.id:
        has_review = Review.objects.filter(order=order, reviewer=user).exists()

    # ✅ 5. Контекст
    context = {
        'order': order,
        'user': user,  # ← Обязательно передаем user в шаблон!
        'can_edit': user and user.id == order.customer.id and order.status == 'new',
        'can_take': user and user.role == 'freelancer' and order.status == 'new' and not order.freelancer,
        'has_proposal': has_proposal,
        'unread_chat_count': unread_chat_count,
        'has_review': has_review,
        'page_title': f'{order.title} - Frila'
    }

    return render(request, 'frilaapp/orders/detail.html', context)

# ============================================
# АДМИН-ПАНЕЛЬ: ГЛАВНАЯ
# ============================================
@admin_required
def admin_index(request):
    """Главная страница админ-панели"""

    # Общая статистика
    stats = {
        'total_users': User.objects.count(),
        'total_orders': Order.objects.count(),
        'total_transactions': Transaction.objects.count(),
        'total_revenue': Transaction.objects.filter(
            transaction_type='commission',
            status='success'
        ).aggregate(total=Sum('amount'))['total'] or 0,
    }

    # Пользователи по ролям
    stats['customers'] = User.objects.filter(role='customer').count()
    stats['freelancers'] = User.objects.filter(role='freelancer').count()

    # Заказы по статусам
    stats['orders_by_status'] = Order.objects.values('status').annotate(
        count=Count('id')
    )

    # Последние пользователи
    recent_users = User.objects.order_by('-created_at')[:5]

    # Последние заказы
    recent_orders = Order.objects.select_related(
        'customer', 'freelancer'
    ).order_by('-created_at')[:5]

    context = {
        'stats': stats,
        'recent_users': recent_users,
        'recent_orders': recent_orders,
        'page_title': 'Админ-панель - Frila'
    }

    return render(request, 'frilaapp/admin/index.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ЗАКАЗЫ (СПИСОК)
# ============================================
@admin_required
def admin_orders(request):
    """Управление заказами - список"""

    # Фильтры
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')

    orders = Order.objects.select_related('customer', 'freelancer', 'category')

    if status_filter:
        orders = orders.filter(status=status_filter)

    if search:
        orders = orders.filter(
            Q(title__icontains=search) |
            Q(customer__username__icontains=search) |
            Q(freelancer__username__icontains=search)
        )

    orders = orders.order_by('-created_at')

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search': search,
        'page_title': 'Заказы - Админ-панель'
    }

    return render(request, 'frilaapp/admin/orders.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ЗАКАЗ (ПРОСМОТР)
# ============================================
@admin_required
def admin_order_detail(request, order_id):
    """Просмотр деталей заказа"""

    order = get_object_or_404(
        Order.objects.select_related('customer', 'freelancer', 'category'),
        id=order_id
    )

    # Транзакции по заказу
    transactions = Transaction.objects.filter(order=order).order_by('-created_at')

    context = {
        'order': order,
        'transactions': transactions,
        'page_title': f'Заказ #{order.id} - Админ-панель'
    }

    return render(request, 'frilaapp/admin/order_detail.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ЗАКАЗ (РЕДАКТИРОВАНИЕ)
# ============================================
@admin_required
def admin_order_edit(request, order_id):
    """Редактирование заказа администратором"""

    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        # Получаем данные из формы
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')
        category_id = request.POST.get('category')
        status = request.POST.get('status')
        deadline = request.POST.get('deadline')

        # Обновляем заказ
        order.title = title
        order.description = description
        order.budget = budget
        order.category_id = category_id
        order.status = status
        order.deadline = deadline if deadline else None
        order.save()

        messages.success(request, f'Заказ #{order.id} успешно обновлен!')
        return redirect('admin_order_detail', order_id=order.id)

    categories = Category.objects.all()

    context = {
        'order': order,
        'categories': categories,
        'page_title': f'Редактирование заказа #{order.id} - Админ-панель'
    }

    return render(request, 'frilaapp/admin/order_edit.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ЗАКАЗ (УДАЛЕНИЕ)
# ============================================
@admin_required
def admin_order_delete(request, order_id):
    """Удаление заказа администратором"""

    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        order_title = order.title
        order_id = order.id
        order.delete()

        messages.success(request, f'Заказ #{order_id} "{order_title}" удален!')
        return redirect('admin_orders')

    context = {
        'order': order,
        'page_title': f'Удаление заказа #{order.id} - Админ-панель'
    }

    return render(request, 'frilaapp/admin/order_delete.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ПОЛЬЗОВАТЕЛИ
# ============================================
@admin_required
def admin_users(request):
    """Управление пользователями"""

    # Фильтры
    role_filter = request.GET.get('role', '')
    search = request.GET.get('search', '')

    users = User.objects.all()

    if role_filter:
        users = users.filter(role=role_filter)

    if search:
        users = users.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search)
        )

    users = users.order_by('-created_at')

    context = {
        'users': users,
        'role_filter': role_filter,
        'search': search,
        'page_title': 'Пользователи - Админ-панель'
    }

    return render(request, 'frilaapp/admin/users.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ФИНАНСЫ
# ============================================
@admin_required
def admin_finance(request):
    """Финансовая статистика"""

    # Общая статистика
    total_income = Transaction.objects.filter(
        transaction_type__in=['deposit', 'payment'],
        status='success',
        amount__gt=0
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_expense = Transaction.objects.filter(
        transaction_type__in=['withdrawal', 'commission'],
        status='success',
        amount__lt=0
    ).aggregate(total=Sum('amount'))['total'] or 0

    # Последние транзакции
    transactions = Transaction.objects.select_related(
        'user', 'order'
    ).order_by('-created_at')[:50]

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'transactions': transactions,
        'page_title': 'Финансы - Админ-панель'
    }

    return render(request, 'frilaapp/admin/finance.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ОТКЛИКИ
# ============================================
@admin_required
def admin_proposals(request):
    """Управление откликами"""

    # Фильтры
    status_filter = request.GET.get('status', '')

    proposals = Proposal.objects.select_related('order', 'freelancer')

    if status_filter:
        proposals = proposals.filter(status=status_filter)

    proposals = proposals.order_by('-created_at')

    context = {
        'proposals': proposals,
        'status_filter': status_filter,
        'page_title': 'Отклики - Админ-панель'
    }

    return render(request, 'frilaapp/admin/proposals.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: СООБЩЕНИЯ
# ============================================
@admin_required
def admin_messages(request):
    """Управление сообщениями"""

    # Фильтры
    search = request.GET.get('search', '')

    messages = Message.objects.select_related('order', 'sender')

    if search:
        messages = messages.filter(
            Q(text__icontains=search) |
            Q(sender__username__icontains=search) |
            Q(order__title__icontains=search)
        )

    messages = messages.order_by('-created_at')

    context = {
        'messages': messages,
        'search': search,
        'page_title': 'Сообщения - Админ-панель'
    }

    return render(request, 'frilaapp/admin/messages.html', context)


# ============================================
# АДМИН-ПАНЕЛЬ: ТЕСТ БД (процедуры и триггеры)
# ============================================
@admin_required
def admin_db_test(request):
    """Страница для демонстрации процедур и триггеров"""

    # Статистика
    stats = {
        'total_tables': 8,
        'total_procedures': 5,
        'total_triggers': 4,
    }

    context = {
        'stats': stats,
        'page_title': 'База данных - Админ-панель'
    }

    return render(request, 'frilaapp/admin/db_test.html', context)


# ============================================
# ГЕНЕРАЦИЯ PDF ОТЧЕТА
# ============================================
@login_required
def generate_report_pdf(request):
    """Генерация финансового отчета в PDF"""

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from io import BytesIO
    from datetime import datetime
    import os

    if request.method == 'POST':
        form = ReportForm(request.POST)

        if form.is_valid():
            date_from = form.cleaned_data['date_from']
            date_to = form.cleaned_data['date_to']

            # Получаем транзакции за период
            transactions = Transaction.objects.filter(
                user=request.user,
                created_at__date__range=[date_from, date_to],
                status='success'
            ).order_by('created_at')

            # Считаем суммы
            total_income = transactions.filter(
                amount__gt=0
            ).aggregate(total=Sum('amount'))['total'] or 0

            total_expense = transactions.filter(
                amount__lt=0
            ).aggregate(total=Sum('amount'))['total'] or 0

            # Баланс на начало периода
            balance_start = request.user.balance - total_income + abs(total_expense)

            # ✅ РЕГИСТРИРУЕМ ШРИФТ С ПОДДЕРЖКОЙ КИРИЛЛИЦЫ
            # Пробуем найти стандартные шрифты Windows
            font_paths = [
                r'C:\Windows\Fonts\arial.ttf',
                r'C:\Windows\Fonts\times.ttf',
                r'C:\Windows\Fonts\cour.ttf',
            ]

            font_found = False
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('Arial', font_path))
                        font_found = True
                        break
                    except:
                        continue

            # Если шрифт не найден, используем встроенный (но без кириллицы)
            if not font_found:
                # Для Linux/Mac
                try:
                    pdfmetrics.registerFont(TTFont('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
                except:
                    pass

            # Создаем PDF в памяти
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=2 * cm,
                leftMargin=2 * cm,
                topMargin=2 * cm,
                bottomMargin=2 * cm
            )

            # ✅ СТИЛИ С КИРИЛЛИЦЕЙ
            styles = getSampleStyleSheet()

            # Регистрируем шрифт для стилей
            if font_found or 'Arial' in pdfmetrics.getRegisteredFontNames():
                font_name = 'Arial'
            else:
                font_name = 'Helvetica'  # Fallback

            style_title = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName=font_name,
                fontSize=18,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=20,
                alignment=TA_CENTER
            )

            style_normal = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                spaceAfter=10
            )

            style_heading2 = ParagraphStyle(
                'CustomHeading2',
                parent=styles['Heading2'],
                fontName=font_name,
                fontSize=14,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=10
            )

            # Контент
            content = []

            # Заголовок
            content.append(Paragraph('Frila - Финансовый отчет', style_title))

            # Информация о пользователе
            content.append(Paragraph(f'<b>Пользователь:</b> {request.user.username}', style_normal))
            content.append(Paragraph(f'<b>Роль:</b> {request.user.get_role_display()}', style_normal))
            content.append(
                Paragraph(f'<b>Период:</b> {date_from.strftime("%d.%m.%Y")} - {date_to.strftime("%d.%m.%Y")}',
                          style_normal))
            content.append(Spacer(1, 0.5 * cm))

            # Сводная таблица
            summary_data = [
                ['Показатель', 'Сумма'],
                ['Баланс на начало периода', f'{balance_start:.2f} ₽'],
                ['Пополнения (доход)', f'+{total_income:.2f} ₽'],
                ['Траты (расход)', f'{total_expense:.2f} ₽'],
                ['Баланс на конец периода', f'{request.user.balance:.2f} ₽'],
            ]

            summary_table = Table(summary_data, colWidths=[6 * cm, 4 * cm])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), font_name),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 1), (-1, -1), font_name),
            ]))

            content.append(summary_table)
            content.append(Spacer(1, 1 * cm))

            # Таблица транзакций
            content.append(Paragraph('<b>Детализация операций</b>', style_heading2))
            content.append(Spacer(1, 0.3 * cm))

            if transactions:
                trans_data = [['Дата', 'Тип операции', 'Описание', 'Сумма', 'Статус']]

                for t in transactions:
                    # Тип операции
                    type_display = t.get_transaction_type_display()

                    # Описание
                    description = t.description
                    if t.order:
                        description = f'Заказ #{t.order.id}'

                    # Сумма
                    amount = f'{t.amount:.2f} ₽' if t.amount < 0 else f'+{t.amount:.2f} ₽'

                    trans_data.append([
                        t.created_at.strftime('%d.%m.%Y'),
                        type_display,
                        description[:30],
                        amount,
                        'Успешно'
                    ])

                trans_table = Table(trans_data, colWidths=[2.5 * cm, 3 * cm, 5 * cm, 3 * cm, 1.5 * cm])
                trans_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), font_name),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                    ('FONTNAME', (0, 1), (-1, -1), font_name),
                ]))

                content.append(trans_table)
            else:
                content.append(Paragraph('<i>За выбранный период операций не найдено</i>', style_normal))

            # Подвал
            content.append(Spacer(1, 2 * cm))
            content.append(
                Paragraph(f'<b>Дата формирования:</b> {datetime.now().strftime("%d.%m.%Y %H:%M")}', style_normal))
            content.append(Paragraph('<i>Отчет сгенерирован автоматически системой Frila</i>', style_normal))

            # Генерируем PDF
            doc.build(content)

            # Сохраняем запись в таблицу reports
            Report.objects.create(
                user=request.user,
                report_type='financial',
                file_format='pdf',
                date_from=date_from,
                date_to=date_to,
                status='generated'
            )

            # Отдаем файл пользователю
            buffer.seek(0)
            from django.http import FileResponse
            response = FileResponse(
                buffer,
                as_attachment=True,
                filename=f'financial_report_{date_from.strftime("%Y%m%d")}_{date_to.strftime("%Y%m%d")}.pdf'
            )

            return response
    else:
        form = ReportForm()

    context = {
        'form': form,
        'page_title': 'Генерация отчета - Frila'
    }

    return render(request, 'frilaapp/reports/generate.html', context)


# ============================================
# ПРИНЯТИЕ/ОТКЛОНЕНИЕ ОТКЛИКА (Заказчик)
# ============================================
@login_required
def proposal_accept(request, proposal_id):
    """Заказчик принимает отклик фрилансера"""

    proposal = get_object_or_404(
        Proposal.objects.select_related('order', 'freelancer'),
        id=proposal_id
    )

    # Проверка: только заказчик этого заказа
    if request.user.id != proposal.order.customer.id:
        messages.error(request, 'Вы не можете управлять этим откликом')
        return redirect('order_detail', order_id=proposal.order.id)

    # Проверка: заказ ещё не назначен
    if proposal.order.freelancer:
        messages.error(request, 'На этот заказ уже назначен исполнитель')
        return redirect('order_detail', order_id=proposal.order.id)

    # Принимаем отклик
    proposal.status = 'accepted'
    proposal.save()

    # Назначаем фрилансера на заказ
    proposal.order.freelancer = proposal.freelancer
    proposal.order.status = 'in_progress'
    proposal.order.budget = proposal.price  # Обновляем бюджет на цену отклика
    proposal.order.save()

    # Отклоняем остальные отклики
    Proposal.objects.filter(order=proposal.order).exclude(id=proposal.id).update(status='rejected')

    messages.success(request, f'Вы приняли отклик от {proposal.freelancer.username}! Заказ передан в работу.')
    return redirect('order_detail', order_id=proposal.order.id)


@login_required
def proposal_reject(request, proposal_id):
    """Заказчик отклоняет отклик фрилансера"""

    proposal = get_object_or_404(Proposal, id=proposal_id)

    # Проверка: только заказчик
    if request.user.id != proposal.order.customer.id:
        messages.error(request, 'Вы не можете управлять этим откликом')
        return redirect('order_detail', order_id=proposal.order.id)

    proposal.status = 'rejected'
    proposal.save()

    messages.info(request, 'Отклик отклонен')
    return redirect('order_detail', order_id=proposal.order.id)


# ============================================
# ОТКЛИК НА ЗАКАЗ (Фрилансер)
# ============================================
@login_required
def order_proposal(request, order_id):
    """Фрилансер оставляет отклик на заказ"""

    order = get_object_or_404(Order, id=order_id)

    # Проверки
    if request.user.role != 'freelancer':
        messages.error(request, 'Только фрилансеры могут оставлять отклики')
        return redirect('order_detail', order_id=order_id)

    if order.freelancer:
        messages.error(request, 'На этот заказ уже назначен исполнитель')
        return redirect('order_detail', order_id=order_id)

    # Проверка, не оставлял ли уже отклик
    if Proposal.objects.filter(order=order, freelancer=request.user).exists():
        messages.warning(request, 'Вы уже оставляли отклик на этот заказ')
        return redirect('order_detail', order_id=order_id)

    if request.method == 'POST':
        form = ProposalForm(request.POST)

        if form.is_valid():
            proposal = form.save(commit=False)
            proposal.order = order
            proposal.freelancer = request.user
            proposal.status = 'pending'
            proposal.save()

            messages.success(request, 'Ваш отклик отправлен заказчику!')
            return redirect('dashboard')
    else:
        form = ProposalForm()

    context = {
        'form': form,
        'order': order,
        'page_title': f'Отклик на заказ #{order.id}'
    }

    return render(request, 'frilaapp/orders/proposal.html', context)


# ============================================
# ЧАТ ПО ЗАКАЗУ
# ============================================
@login_required
def order_chat(request, order_id):
    """Чат между заказчиком и исполнителем"""

    order = get_object_or_404(
        Order.objects.select_related('customer', 'freelancer'),
        id=order_id
    )

    # Доступ только для участников заказа
    if request.user.id not in [order.customer.id, order.freelancer_id]:
        messages.error(request, 'Доступ к чату запрещен')
        return redirect('dashboard')

    # Отправка сообщения
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()

        if text:
            Message.objects.create(
                order=order,
                sender=request.user,
                text=text
            )
            return redirect('order_chat', order_id=order_id)

    # Получение сообщений
    messages_list = Message.objects.filter(
        order=order
    ).select_related('sender').order_by('created_at')

    # Помечаем прочитанными сообщения не от текущего пользователя
    Message.objects.filter(
        order=order,
        is_read=False
    ).exclude(sender=request.user).update(is_read=True)

    context = {
        'order': order,
        'messages': messages_list,
        'page_title': f'Чат - Заказ #{order.id}'
    }

    return render(request, 'frilaapp/orders/chat.html', context)


# ============================================
# ОСТАВИТЬ ОТЗЫВ
# ============================================
@login_required
def order_leave_review(request, order_id):
    """Заказчик оставляет отзыв о фрилансере"""

    order = get_object_or_404(
        Order.objects.select_related('freelancer'),
        id=order_id
    )

    # Проверка: только заказчик может оставить отзыв
    if request.user.id != order.customer.id:
        messages.error(request, 'Только заказчик может оставить отзыв')
        return redirect('order_detail', order_id=order_id)

    # Проверка: заказ должен быть завершен
    if order.status != 'completed':
        messages.error(request, 'Нельзя оставить отзыв до завершения заказа')
        return redirect('order_detail', order_id=order_id)

    # Проверка: отзыв ещё не оставлен
    if Review.objects.filter(order=order, reviewer=request.user).exists():
        messages.warning(request, 'Вы уже оставляли отзыв на этот заказ')
        return redirect('order_detail', order_id=order_id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.order = order
            review.reviewer = request.user
            review.reviewed_user = order.freelancer
            review.save()

            messages.success(request, 'Спасибо за отзыв!')
            return redirect('order_detail', order_id=order_id)
    else:
        form = ReviewForm()

    context = {
        'form': form,
        'order': order,
        'page_title': f'Отзыв на заказ #{order.id}'
    }

    return render(request, 'frilaapp/orders/leave_review.html', context)