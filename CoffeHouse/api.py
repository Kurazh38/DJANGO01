from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets

from coffehouse.models import CoffeHouse, Category, Order, OrderItem, Picture
from coffehouse.serializers import CoffeCreateHouseSerializer, CoffeHouseSerializer, CategorySerializer, OrderSerializer, OrderItemSerializer, PictureSerializer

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
        if self.action in ('create', 'update', 'partial_update'):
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

class PictureViewSet(viewsets.ModelViewSet):    
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer