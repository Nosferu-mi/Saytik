
"""
Представления веб-сайта Art Studio.
"""

import re
from pathlib import Path
from django.http import HttpRequest, FileResponse, StreamingHttpResponse, HttpResponse, Http404
from .models import Blog, Comment
from django.shortcuts import render, redirect, get_object_or_404
from .forms import FeedbackForm, CommentForm, BlogForm
from datetime import datetime
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.conf import settings



def home(request):
    """Отображение главной страницы."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/index.html',
        {
            'title': 'Главная',
            'year': datetime.now().year,
        }
    )


def contact(request):
    """Отображение страницы контактов."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/contact.html',
        {
            'title': 'Контакты',
            'message': 'Свяжитесь с нами для заказа рисунков и иллюстраций.',
            'year': datetime.now().year,
        }
    )


def about(request):
    """Отображение страницы информации о студии."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/about.html',
        {
            'title': 'О нас',
            'message': 'Art Studio – студия цифрового искусства и рисунков на заказ.',
            'year': datetime.now().year,
        }
    )

def links(request):
    """Отображение страницы полезных ресурсов."""
    assert isinstance(request, HttpRequest)
    return render(
        request,
        'app/links.html',
        {
            'title': 'Полезные ресурсы',
            'year': datetime.now().year,
        }
    )


def pool(request):
    """Отображение и обработка формы обратной связи."""

    data = None

    if request.method == 'POST':
        form = FeedbackForm(request.POST)

        if form.is_valid():
            cleaned = form.cleaned_data

            data = dict(
                name=cleaned['name'],
                email=cleaned['email'] or 'Не указана',
                design_score=cleaned['design_score'],
                navigation=dict(
                    FeedbackForm.base_fields['navigation'].choices
                )[cleaned['navigation']],
                interest=cleaned['interest'],
                improvements=', '.join(cleaned['improvements'])
                if cleaned['improvements'] else 'Не выбраны',
                subscribe='Да' if cleaned['subscribe'] else 'Нет',
                wishes=cleaned['wishes'] or 'Нет пожеланий'
            )

            form = None
    else:
        form = FeedbackForm()

    return render(
        request,
        'app/pool.html',
        {
            'title': 'Обратная связь',
            'form': form,
            'data': data,
            'year': datetime.now().year,
        }
    )



def registration(request):
    """Регистрация нового пользователя Art Studio."""

    if request.method == 'POST':
        regform = UserCreationForm(request.POST)

        if regform.is_valid():
            new_user = regform.save(commit=False)

            new_user.is_staff = False
            new_user.is_superuser = False
            new_user.is_active = True

            new_user.save()

            return redirect('home')

    else:
        regform = UserCreationForm()

    return render(
        request,
        'app/registration.html',
        {
            'title': 'Регистрация',
            'regform': regform,
            'year': datetime.now().year,
        }
    )


def blog(request):
    posts = Blog.objects.all().order_by('-posted')

    return render(
        request,
        'app/blog.html',
        {
            'title': 'Блог',
            'posts': posts,
            'year': datetime.now().year,
        }
    )



def blogpost(request, parametr):
    post_1 = get_object_or_404(Blog, id=parametr)

    if request.method == 'POST':

        if not request.user.is_authenticated:
            return redirect('login')

        form = CommentForm(request.POST)

        if form.is_valid():
            comment_f = form.save(commit=False)

            comment_f.author = request.user
            comment_f.post = post_1

            comment_f.save()

            return redirect(
                'blogpost',
                parametr=post_1.id
            )

    else:
        form = CommentForm()

    comments = Comment.objects.filter(
        post=post_1
    ).order_by('-date', '-id')

    return render(
        request,
        'app/blogpost.html',
        {
            'title': post_1.title,
            'post_1': post_1,
            'comments': comments,
            'form': form,
            'year': datetime.now().year,
        }
    )




@login_required(login_url='login')
def newpost(request):

    if not request.user.is_superuser:
        raise PermissionDenied(
            'Добавление статей доступно только администратору.'
        )

    if request.method == 'POST':
        form = BlogForm(request.POST, request.FILES)

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()

            return redirect('blog')

    else:
        form = BlogForm()

    return render(
        request,
        'app/newpost.html',
        {
            'title': 'Добавить статью',
            'form': form,
            'year': datetime.now().year,
        }
    )


def videopost(request):

    return render(
        request,
        'app/videopost.html',
        {
            'title': 'Видео',
            'media_url': settings.MEDIA_URL,
            'year': datetime.now().year,
        }
    )


def serve_video(request, filename):
    if filename not in ('video1.mp4', 'video2.mp4'):
        raise Http404

    file_path = Path(settings.MEDIA_ROOT) / filename

    if not file_path.is_file():
        raise Http404

    size = file_path.stat().st_size
    range_header = request.headers.get('Range', '')

    if not range_header:
        response = FileResponse(
            open(file_path, 'rb'),
            content_type='video/mp4'
        )
        response['Accept-Ranges'] = 'bytes'
        return response

    match = re.fullmatch(
        r'bytes=(\d*)-(\d*)',
        range_header.strip()
    )

    if not match or not any(match.groups()):
        return HttpResponse(status=416)

    first, last = match.groups()

    if first:
        start = int(first)
        end = int(last) if last else size - 1
    else:
        suffix = int(last)
        start = max(0, size - suffix)
        end = size - 1

    if start >= size or start > end:
        response = HttpResponse(status=416)
        response['Content-Range'] = f'bytes */{size}'
        return response

    end = min(end, size - 1)

    def chunks():
        with open(file_path, 'rb') as video:
            video.seek(start)
            remaining = end - start + 1

            while remaining > 0:
                data = video.read(min(65536, remaining))
                if not data:
                    break
                remaining -= len(data)
                yield data

    response = StreamingHttpResponse(
        chunks(),
        status=206,
        content_type='video/mp4'
    )

    response['Accept-Ranges'] = 'bytes'
    response['Content-Range'] = f'bytes {start}-{end}/{size}'
    response['Content-Length'] = str(end - start + 1)

    return response
