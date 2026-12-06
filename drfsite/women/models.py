from django.db import models


class Category(models.Model):
    name = models.CharField('Категория', max_length=100, db_index=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Women(models.Model):
    title = models.CharField('Заголовок', max_length=255)
    content = models.TextField('Текст', blank=True)
    time_create = models.DateTimeField('Дата добавления', auto_now_add=True)
    time_update = models.DateTimeField('Дата изменения', auto_now=True)
    is_published = models.BooleanField('Опубликовано', default=True)
    cat = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name='Категория',
    )

    class Meta:
        verbose_name = 'Женщина'
        verbose_name_plural = 'Женщины'

    def __str__(self):
        return self.title