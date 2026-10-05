from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins

from coffehouse.models import CoffeHouse, Category, Order, OrderItem
from coffehouse.serializers import CoffeCreateHouseSerializer, CoffeHouseSerializer, CategorySerializer, OrderSerializer, OrderItemSerializer

class CoffeHouseViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet 
):    
    queryset = CoffeHouse.objects.all()
    serializer_class = CoffeHouseSerializer

    def get_serializer_class(self):
        if self.action in ('create', 'update'):
            return CoffeCreateHouseSerializer
        return super().get_serializer_class()

class CategoryViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet 
):    
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet 
):    
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

class OrderItemViewSet(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    mixins.ListModelMixin,
    GenericViewSet 
):    
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer