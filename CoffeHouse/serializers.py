from rest_framework import serializers
from django.contrib.auth.models import User

from coffehouse.models import Category, CoffeHouse, Order, OrderItem, Picture

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'image']

class PictureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Picture
        fields = ['id', 'image']

class CoffeHouseSerializer(serializers.ModelSerializer):
    group = CategorySerializer(read_only=True)
    pictures = PictureSerializer(many=True, read_only=True)

    class Meta:
        model = CoffeHouse
        fields = ['id', 'name', 'price', 'group', 'image', 'pictures']


class CoffeCreateHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoffeHouse
        fields = ['id', 'name', 'price', 'group', 'image', 'pictures']


class OrderSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user

        return super().create(validated_data)
    
    class Meta:
        model = Order
        fields = ['id', 'name', 'phone', 'status', 'user']

class OrderItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(source='product.name', read_only=True)
    product_price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'product_name', 'product_price', 'quantity']

class ClientSerializer(serializers.ModelSerializer):

    role_id = serializers.SerializerMethodField("get_role_id")
    
    class Meta:
        model = User
        fields = ['id', 'first_name', 'last_name', 'username', 'role_id']
        
    def get_role_id(self, instance):
        return instance.profile.role

class OTPSerializer(serializers.Serializer):
    key = serializers.CharField()