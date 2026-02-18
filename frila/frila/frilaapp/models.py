from django.db import models
from decimal import Decimal
from datetime import datetime


# ============================================
# 1. ПОЛЬЗОВАТЕЛИ (Полностью независимая таблица)
# Не зависит от django.contrib.auth.models.User
# ============================================
class User(models.Model):
    """
    Независимая таблица пользователей.
    Не связана с системой аутентификации Django.
    """
    ROLE_CHOICES = (
        ('customer', 'Заказчик'),
        ('freelancer', 'Исполнитель'),
        ('admin', 'Администратор'),
    )

    username = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Логин"
    )
    email = models.EmailField(
        unique=True,
        verbose_name="Email"
    )
    password_hash = models.CharField(
        max_length=255,
        verbose_name="Хэш пароля"
    )
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='customer',
        verbose_name="Роль"
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активен"
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Телефон"
    )
    balance = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        verbose_name="Баланс"
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        verbose_name="Рейтинг"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации"
    )
    last_login = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Последний вход"
    )

    def __str__(self):
        return f"{self.username} ({self.role})"

    class Meta:
        db_table = 'users'  # Явное имя таблицы
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_active']),
        ]


# ============================================
# 2. КАТЕГОРИИ ЗАКАЗОВ
# ============================================
class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название категории"
    )
    slug = models.SlugField(
        unique=True,
        verbose_name="URL-метка"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'categories'
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
        indexes = [
            models.Index(fields=['slug']),
        ]


# ============================================
# 3. ЗАКАЗЫ
# ============================================
class Order(models.Model):
    STATUS_CHOICES = (
        ('new', 'Новый'),
        ('in_progress', 'В работе'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
    )

    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='customer_orders',
        verbose_name="Заказчик",
        db_column='customer_id'  # Явное имя колонки
    )
    freelancer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='freelancer_orders',
        verbose_name="Исполнитель",
        db_column='freelancer_id'
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
        verbose_name="Категория",
        db_column='category_id'
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Название"
    )
    description = models.TextField(
        verbose_name="Описание"
    )
    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Бюджет"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления"
    )
    deadline = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дедлайн"
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дата завершения"
    )
    work_file = models.CharField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Ссылка на работу"
    )
    work_description = models.TextField(
        blank=True,
        verbose_name="Описание выполненной работы"
    )
    submitted_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дата сдачи работы"
    )

    def __str__(self):
        return f"Заказ #{self.id}: {self.title}"

    class Meta:
        db_table = 'orders'
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['customer_id']),
            models.Index(fields=['freelancer_id']),
            models.Index(fields=['category_id']),
        ]


# ============================================
# 4. ТРАНЗАКЦИИ (Финансы для отчетов)
# ============================================
class Transaction(models.Model):
    TYPE_CHOICES = (
        ('deposit', 'Пополнение'),
        ('payment', 'Оплата заказа'),
        ('withdrawal', 'Вывод средств'),
        ('refund', 'Возврат'),
        ('commission', 'Комиссия сервиса'),
    )

    STATUS_CHOICES = (
        ('success', 'Успешно'),
        ('pending', 'В обработке'),
        ('failed', 'Ошибка'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions',
        verbose_name="Заказ",
        db_column='order_id'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name="Пользователь",
        db_column='user_id'
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма"
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name="Тип транзакции"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='success',
        verbose_name="Статус"
    )
    external_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Внешний ID"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата операции"
    )

    def __str__(self):
        return f"Транзакция #{self.id} - {self.amount} ₽ ({self.transaction_type})"

    class Meta:
        db_table = 'transactions'
        verbose_name = "Транзакция"
        verbose_name_plural = "Транзакции"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_id']),
            models.Index(fields=['transaction_type']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
        ]


# ============================================
# 5. ОТЗЫВЫ
# ============================================
class Review(models.Model):
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name="Заказ",
        db_column='order_id'
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name="Кто оставил",
        db_column='reviewer_id'
    )
    rating = models.IntegerField(
        verbose_name="Оценка (1-5)",
        choices=[(i, i) for i in range(1, 6)]
    )
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата отзыва"
    )

    def __str__(self):
        return f"Отзыв к заказу #{self.order.id} - {self.rating}★"

    class Meta:
        db_table = 'reviews'
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        indexes = [
            models.Index(fields=['order_id']),
            models.Index(fields=['reviewer_id']),
            models.Index(fields=['rating']),
        ]


# ============================================
# 6. ОТЧЕТЫ (История генерации PDF/DOCX)
# ============================================
class Report(models.Model):
    FORMAT_CHOICES = (
        ('pdf', 'PDF'),
        ('docx', 'Word (DOCX)'),
        ('xlsx', 'Excel (XLSX)'),
    )

    STATUS_CHOICES = (
        ('generated', 'Сгенерирован'),
        ('pending', 'В очереди'),
        ('failed', 'Ошибка'),
    )

    TYPE_CHOICES = (
        ('financial', 'Финансовый отчет'),
        ('orders', 'Отчет по заказам'),
        ('users', 'Отчет по пользователям'),
        ('custom', 'Пользовательский'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name="Пользователь",
        db_column='user_id'
    )
    report_type = models.CharField(
        max_length=50,
        choices=TYPE_CHOICES,
        verbose_name="Тип отчета"
    )
    file_path = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Путь к файлу"
    )
    file_format = models.CharField(
        max_length=10,
        choices=FORMAT_CHOICES,
        default='pdf',
        verbose_name="Формат файла"
    )
    date_from = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Период с"
    )
    date_to = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Период по"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='generated',
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    def __str__(self):
        return f"Отчет #{self.id} - {self.get_report_type_display()} ({self.file_format})"

    class Meta:
        db_table = 'reports'
        verbose_name = "Отчет"
        verbose_name_plural = "Отчеты"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_id']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['report_type']),
        ]


# ============================================
# 7. ОТКЛИКИ НА ЗАКАЗЫ
# ============================================
class Proposal(models.Model):
    """Отклик фрилансера на заказ"""

    STATUS_CHOICES = (
        ('pending', 'На рассмотрении'),
        ('accepted', 'Принят'),
        ('rejected', 'Отклонен'),
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='proposals',
        verbose_name="Заказ"
    )
    freelancer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='proposals',
        verbose_name="Фрилансер"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена"
    )
    message = models.TextField(
        verbose_name="Сообщение"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    def __str__(self):
        return f"Отклик #{self.id} на заказ #{self.order.id}"

    class Meta:
        db_table = 'proposals'
        verbose_name = "Отклик"
        verbose_name_plural = "Отклики"
        ordering = ['-created_at']


# ============================================
# 8. СООБЩЕНИЯ (ЧАТ)
# ============================================
class Message(models.Model):
    """Сообщения между заказчиком и исполнителем"""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="Заказ"
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name="Отправитель"
    )
    text = models.TextField(
        verbose_name="Текст сообщения"
    )
    is_read = models.BooleanField(
        default=False,
        verbose_name="Прочитано"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата отправки"
    )

    def __str__(self):
        return f"Сообщение #{self.id} от {self.sender.username}"

    class Meta:
        db_table = 'messages'
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ['created_at']


# ============================================
# 5. ОТЗЫВЫ И РЕЙТИНГИ
# ============================================
class Review(models.Model):
    """Отзыв о выполненном заказе"""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name="Заказ"
    )
    reviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='given_reviews',
        verbose_name="Кто оставил"
    )
    reviewed_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_reviews',
        verbose_name="Кому оставлен"
    )
    rating = models.IntegerField(
        choices=[(i, f'{i} ★') for i in range(1, 6)],
        verbose_name="Оценка"
    )
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата"
    )

    def __str__(self):
        return f"Отзыв {self.rating}★ от {self.reviewer.username}"

    class Meta:
        db_table = 'reviews'
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        unique_together = ['order', 'reviewer']  # Один отзыв на заказ
        ordering = ['-created_at']