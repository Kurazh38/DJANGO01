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
    group = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    
    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"


