from django.contrib import admin

from coffehouse.models import Category, CoffeHouse, Order, OrderItem, Profile   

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

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False