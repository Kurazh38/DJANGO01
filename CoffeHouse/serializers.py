from rest_framework import serializers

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
        fields = ['id', 'name', 'group', 'image', 'pictures']


class CoffeCreateHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoffeHouse
        fields = ['id', 'name', 'group', 'image', 'pictures']


class OrderSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user

        return super().create(validated_data)
    
    class Meta:
        model = Order
        fields = ['id', 'name', 'phone', 'status', 'user']

class OrderItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'product_name', 'quantity']
