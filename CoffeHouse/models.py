from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
import pyotp

class Profile(models.Model):
    class Role(models.IntegerChoices):
        undefined = 0
        admin = 1
        client = 2

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE, null=True, blank=True)
    role = models.IntegerField("Роль", choices=Role, default=Role.undefined)
    otp_key = models.CharField("Ключ 2FA", max_length=32, default=pyotp.random_base32, blank=True)

    def __str__(self):
        return self.user.username

@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        Profile.objects.create(user=instance)

class Picture(models.Model):
    image = models.ImageField("Картинка", null=True, upload_to="pictures")

    class Meta:
        verbose_name = "Картинка"
        verbose_name_plural = "Картинки"


class Category(models.Model):
    name = models.TextField("Название")
    image = models.ImageField("Картинка", null=True, upload_to="categories")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self) -> str:
        return self.name

class CoffeHouse(models.Model):
    name = models.TextField("Продукт")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2, default=0)
    group = models.ForeignKey("Category", on_delete=models.CASCADE, null=True)
    image = models.ImageField("Картинка", null=True, upload_to="products")
    pictures = models.ManyToManyField(Picture, blank=True)
    
    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

class Order(models.Model):
    class Status(models.IntegerChoices):
        create = 0, "Создан"
        paid = 1, "Оформлен"
        completed = 2, "Выполнен"

    name = models.TextField("Имя")
    phone = models.TextField("Телефон")
    status = models.SmallIntegerField("Статус", choices=Status.choices, default=Status.create)
    user = models.ForeignKey("auth.User", verbose_name="Пользователь", on_delete=models.CASCADE, null=True)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"     

class OrderItem(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, default=0)
    product = models.ForeignKey("CoffeHouse", on_delete=models.CASCADE)
    quantity = models.SmallIntegerField("Количество", default=1)

    class Meta:
        verbose_name = "Позиция чека"
        verbose_name_plural = "Позиции чека"     


