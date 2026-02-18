from django import forms
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from .models import User, Order, Category, Transaction, Report, Proposal, Message, Review
import re


# ============================================
# ФОРМА РЕГИСТРАЦИИ
# ============================================
class RegisterForm(forms.Form):
    """Форма регистрации нового пользователя"""

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Придумайте логин',
            'required': True
        }),
        label="Логин"
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your@email.com',
            'required': True
        }),
        label="Email"
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Придумайте пароль',
            'required': True
        }),
        label="Пароль",
        min_length=6
    )

    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Повторите пароль',
            'required': True
        }),
        label="Подтверждение пароля"
    )

    role = forms.ChoiceField(
        choices=[('customer', 'Заказчик'), ('freelancer', 'Исполнитель')],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Я хочу быть"
    )

    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+7 (___) ___-__-__'
        }),
        label="Телефон"
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Пользователь с таким логином уже существует")
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise forms.ValidationError("Логин может содержать только буквы, цифры и подчеркивание")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email уже зарегистрирован")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают")

        return cleaned_data


# ============================================
# ФОРМА ВХОДА
# ============================================
class LoginForm(forms.Form):
    """Форма входа"""

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Логин или Email',
            'required': True
        }),
        label="Логин или Email"
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Пароль',
            'required': True
        }),
        label="Пароль"
    )

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                try:
                    user = User.objects.get(email=username)
                except User.DoesNotExist:
                    raise forms.ValidationError("Пользователь не найден")

            if not check_password(password, user.password_hash):
                raise forms.ValidationError("Неверный пароль")

            if not user.is_active:
                raise forms.ValidationError("Аккаунт деактивирован")

            cleaned_data['user'] = user

        return cleaned_data


# ============================================
# ФОРМА ЗАКАЗА
# ============================================
class OrderForm(forms.ModelForm):
    """Форма создания/редактирования заказа"""

    class Meta:
        model = Order
        fields = ['title', 'description', 'budget', 'category', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Создать лендинг для кофейни'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Подробно опишите задачу, требования и пожелания...'
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '5000',
                'min': '100'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'deadline': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
        }
        labels = {
            'title': 'Название заказа',
            'description': 'Описание задачи',
            'budget': 'Бюджет (₽)',
            'category': 'Категория',
            'deadline': 'Дедлайн'
        }

    def clean_budget(self):
        budget = self.cleaned_data.get('budget')
        if budget and budget < 100:
            raise forms.ValidationError('Минимальный бюджет 100 рублей')
        return budget

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline and deadline < timezone.now():
            raise forms.ValidationError('Дедлайн не может быть в прошлом')
        return deadline


# ============================================
# ФОРМА СДАЧИ РАБОТЫ
# ============================================
class SubmitWorkForm(forms.Form):
    """Форма для сдачи работы фрилансером"""

    work_file = forms.CharField(
        max_length=500,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'https://disk.yandex.ru/... или ссылка на файл'
        }),
        label="Ссылка на работу"
    )

    work_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Опишите что было сделано...'
        }),
        label="Описание выполненной работы"
    )


# ============================================
# ФОРМА ПОПОЛНЕНИЯ БАЛАНСА
# ============================================
class DepositForm(forms.Form):
    """Форма пополнения баланса (муляж)"""

    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=100,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '1000',
            'min': '100'
        }),
        label="Сумма пополнения (₽)"
    )

    payment_method = forms.ChoiceField(
        choices=[
            ('card', 'Банковская карта'),
            ('yoomoney', 'ЮMoney'),
            ('qiwi', 'QIWI'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Способ оплаты"
    )

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount > 100000:
            raise forms.ValidationError('Максимальная сумма 100 000 ₽')
        return amount


# ============================================
# ФОРМА ВЫВОДА СРЕДСТВ
# ============================================
class WithdrawForm(forms.Form):
    """Форма вывода средств (муляж)"""

    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=500,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '500',
            'min': '500'
        }),
        label="Сумма вывода (₽)"
    )

    wallet = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Номер карты или кошелька'
        }),
        label="Реквизиты"
    )

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount < 500:
            raise forms.ValidationError('Минимальная сумма вывода 500 ₽')
        return amount


# ============================================
# ФОРМА ГЕНЕРАЦИИ ОТЧЕТА
# ============================================
class ReportForm(forms.Form):
    """Форма выбора периода для отчета"""

    date_from = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label="Период с",
        required=True
    )

    date_to = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label="Период по",
        required=True
    )

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get('date_from')
        date_to = cleaned_data.get('date_to')

        if date_from and date_to:
            if date_from > date_to:
                raise forms.ValidationError('Дата начала не может быть позже даты окончания')

            # Не даем выбрать период больше 1 года
            if (date_to - date_from).days > 365:
                raise forms.ValidationError('Максимальный период — 1 год')

        return cleaned_data


# ============================================
# ФОРМА ОТКЛИКА НА ЗАКАЗ
# ============================================
class ProposalForm(forms.ModelForm):
    """Форма отклика на заказ"""

    class Meta:
        model = Proposal
        fields = ['price', 'message']
        widgets = {
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '5000',
                'min': '100'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Опишите почему вы подходите для этого заказа...'
            }),
        }
        labels = {
            'price': 'Ваша цена (₽)',
            'message': 'Сопроводительное сообщение'
        }


# ============================================
# ФОРМА ОТЗЫВА
# ============================================
class ReviewForm(forms.ModelForm):
    """Форма оставления отзыва"""

    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Расскажите о сотрудничестве...'
            }),
        }
        labels = {
            'rating': 'Оценка',
            'comment': 'Комментарий'
        }