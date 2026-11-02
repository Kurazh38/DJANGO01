from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate


from coffehouse.models import CoffeHouse, Category, Order, OrderItem, Picture, Profile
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

    '/api/coffehouse/123/add-to-order/'
    @action(detail=True, methods=['POST'], url_path='add-to-order')
    def add_to_order(self, request, *args, **kwargs):

        order, created = Order.objects.get_or_create(
            user=request.user, 
            status=0, 
            defaults={'name': request.user.username, 'phone': ''}
        )

        order_item, item_created = OrderItem.objects.get_or_create(
            order=order,  
            product=self.get_object(),
            defaults={'quantity': 1} 
        )

        if not item_created:
            order_item.quantity += 1
            order_item.save()

        return Response({"status": "added", "quantity": order_item.quantity})

    @action(detail=True, methods=['POST'], url_path='remove-from-order')
    def remove_from_order(self, request, *args, **kwargs):
        order = Order.objects.filter(user=request.user, status=0).first()
        if not order:
            return Response({"error": "Корзина пуста"}, status=400)

        order_item = OrderItem.objects.filter(order=order, product=self.get_object()).first()
        
        if order_item:
            if order_item.quantity > 1:
                order_item.quantity -= 1
                order_item.save()
            else:
                order_item.delete()
                
        return Response({"status": "removed"})

    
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

    '/api/order/last-order'
    @action(detail=False, url_path='last-order', methods=['GET'])
    def get_last_order(self, request, *args, **kwargs):
        order = Order.objects.filter(user=request.user, status=0).first()
        if not order:
            return Response([])
            
        order_items = OrderItem.objects.filter(order=order)
        serializer = OrderItemSerializer(order_items, many=True)
        return Response(serializer.data)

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

class ProfileViewSet(GenericViewSet):
    queryset = Profile.objects.all()

    @action(detail=False, url_path='me', methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role,
            })

        return Response(data=data)

    @action(detail=False, url_path='logout', methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response(data={"status": "logged out"})

    @action(detail=False, url_path='login', methods=['POST'])
    def login(self, request, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status_code)