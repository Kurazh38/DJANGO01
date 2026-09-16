from django.contrib import admin

from coffehouse.models import Category, CoffeHouse, Order, OrderItem

# Register your models here.
@admin.register(CoffeHouse)
class CoffeHouseAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "group__id"]

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "phone", "status"]

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["id", "order__id", "product__name", "quantity"]