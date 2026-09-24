from rest_framework import serializers

from coffehouse.models import Category, CoffeHouse, Order, OrderItem

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class CoffeHouseSerializer(serializers.ModelSerializer):
    group = CategorySerializer(read_only=True)

    class Meta:
        model = CoffeHouse
        fields = ['id', 'name', 'group']


class CoffeCreateHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoffeHouse
        fields = ['id', 'name', 'group']


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'name', 'phone', 'status']

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = "__all__"