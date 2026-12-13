"""
Definition of forms.
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from .models import Comment, Blog

class BootstrapAuthenticationForm(AuthenticationForm):

    username = forms.CharField(
        label='Имя пользователя',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите имя пользователя',
            'autofocus': True
        })
    )

    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите пароль'
        })
    )

    
class FeedbackForm(forms.Form):

    name = forms.CharField(
        label='Ваше имя',
        min_length=2,
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваше имя'
        })
    )

    email = forms.EmailField(
        label='Электронная почта',
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@mail.com'
        })
    )

    design_score = forms.IntegerField(
        label='Оцените дизайн сайта от 1 до 10',
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={
            'class': 'form-control'
        })
    )

    navigation = forms.ChoiceField(
        label='Удобно ли пользоваться нашим сайтом?',
        choices=[
            ('Да', 'Да, всё удобно'),
            ('Частично', 'Частично'),
            ('Нет', 'Нет, возникли сложности')
        ],
        widget=forms.RadioSelect
    )

    interest = forms.ChoiceField(
        label='Какая услуга вас интересует?',
        choices=[
            ('', 'Выберите услугу'),
            ('Портреты персонажей', 'Портреты персонажей'),
            ('Цифровые иллюстрации', 'Цифровые иллюстрации'),
            ('Дизайн персонажей', 'Дизайн персонажей'),
            ('Референс-листы', 'Референс-листы')
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    improvements = forms.MultipleChoiceField(
        label='Что бы вы хотели улучшить на сайте?',
        choices=[
            ('Дизайн', 'Дизайн'),
            ('Навигация', 'Навигация'),
            ('Каталог услуг', 'Каталог услуг'),
            ('Информация о ценах', 'Информация о ценах')
        ],
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    subscribe = forms.BooleanField(
        label='Хочу получать новости Art Studio',
        required=False
    )

    wishes = forms.CharField(
        label='Ваши пожелания и предложения',
        min_length=10,
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Напишите ваше мнение о сайте'
        })
    )

    
class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment

        fields = ('text',)

        labels = {
            'text': 'Ваш комментарий'
        }

        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Напишите ваш комментарий'
            })
        }


        
class BlogForm(forms.ModelForm):

    class Meta:
        model = Blog

        fields = (
            'title',
            'description',
            'image',
            'content'
        )

        labels = {
            'title': 'Заголовок статьи',
            'description': 'Краткое содержание',
            'image': 'Изображение статьи',
            'content': 'Полное содержание'
        }

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),

            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 8
            })
        }
