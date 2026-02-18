from django.urls import path
from . import views  # ← Только так! Относительный импорт

urlpatterns = [
    # Главная
    path('', views.index, name='index'),

    # Аутентификация
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Личный кабинет
    path('dashboard/', views.dashboard, name='dashboard'),

    # Заказы
    path('orders/', views.orders_list, name='orders_list'),
    path('orders/create/', views.order_create, name='order_create'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/edit/', views.order_edit, name='order_edit'),
    path('orders/<int:order_id>/delete/', views.order_delete, name='order_delete'),
    path('orders/<int:order_id>/take/', views.order_take, name='order_take'),
    path('orders/<int:order_id>/submit/', views.order_submit_work, name='order_submit_work'),

    # Отклики
    path('orders/<int:order_id>/proposal/', views.order_proposal, name='order_proposal'),
    path('proposals/<int:proposal_id>/accept/', views.proposal_accept, name='proposal_accept'),
    path('proposals/<int:proposal_id>/reject/', views.proposal_reject, name='proposal_reject'),

    # Чат
    path('orders/<int:order_id>/chat/', views.order_chat, name='order_chat'),

    # Финансы
    path('finance/', views.finance, name='finance'),
    path('finance/deposit/', views.deposit, name='deposit'),
    path('finance/withdraw/', views.withdraw, name='withdraw'),

    # Отчеты
    path('reports/generate/', views.generate_report_pdf, name='generate_report_pdf'),

    # АДМИН-ПАНЕЛЬ
    path('admin/', views.admin_index, name='admin_index'),
    path('admin/orders/', views.admin_orders, name='admin_orders'),
    path('admin/orders/<int:order_id>/', views.admin_order_detail, name='admin_order_detail'),
    path('admin/orders/<int:order_id>/edit/', views.admin_order_edit, name='admin_order_edit'),
    path('admin/orders/<int:order_id>/delete/', views.admin_order_delete, name='admin_order_delete'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/finance/', views.admin_finance, name='admin_finance'),
    path('admin/proposals/', views.admin_proposals, name='admin_proposals'),
    path('admin/messages/', views.admin_messages, name='admin_messages'),
    path('admin/db-test/', views.admin_db_test, name='admin_db_test'),

    # Отзывы
    path('orders/<int:order_id>/review/', views.order_leave_review, name='order_leave_review'),
]