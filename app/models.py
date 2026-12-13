"""
Definition of models.
"""
from django.contrib.auth.models import User
from django.db import models
from django.contrib import admin
from django.utils import timezone


class Blog(models.Model):
    title = models.CharField(
        max_length=100,
        verbose_name='Заголовок'
    )

    description = models.TextField(
        verbose_name='Краткое содержание'
    )

    content = models.TextField(
        verbose_name='Полное содержание'
    )

    posted = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        verbose_name='Опубликована'
    )

    author = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name='Автор'  
        )

    
    image = models.ImageField(
        upload_to='blog/',
        blank=True,
        null=True,
        verbose_name='Изображение статьи'
    )


    def __str__(self):
        return self.title

    class Meta:
        db_table = 'Posts'
        ordering = ['-posted']
        verbose_name = 'Статья блога'
        verbose_name_plural = 'Статьи блога'


admin.site.register(Blog)



class Comment(models.Model):
    text = models.TextField(
        verbose_name='Комментарий'
    )

    date = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        verbose_name='Дата'
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор'
    )

    post = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        verbose_name='Статья'
    )

    def __str__(self):
        return f'Комментарий {self.author} к {self.post}'

    class Meta:
        db_table = 'Comments'
        ordering = ['-date', '-id']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


admin.site.register(Comment)
