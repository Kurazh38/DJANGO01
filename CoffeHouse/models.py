from django.db import models

class Category(models.Model):
    name = models.TextField("Название")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self) -> str:
        return self.name

class CoffeHouse(models.Model):
    name = models.TextField("Продукт")
    group = models.ForeignKey("Category", on_delete=models.CASCADE, null=True)
    
    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

class Order(models.Model):
    name = models.TextField("Имя")
    phone = models.TextField("Телефон")
    status = models.SmallIntegerField("Статус", default=0)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"     

class OrderItem(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, null=True)
    product = models.ForeignKey("CoffeHouse", on_delete=models.CASCADE, null=True)
    quantity = models.SmallIntegerField("Количество", default=1)

    class Meta:
        verbose_name = "Позиция чека"
        verbose_name_plural = "Позиции чека"     


