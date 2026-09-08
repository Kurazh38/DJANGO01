from django.contrib import admin

from CoffeHouse.models import Category, CoffeHouse

# Register your models here.
@admin.register(CoffeHouse)
class CoffeHouseAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "group__id"]

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]