from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import pagination
from django.db.models import Avg, Count, Max, Min, Sum, F, Q, FloatField
from rest_framework import serializers
import openpyxl
from openpyxl.styles import Font
from django.http import HttpResponse
import pyotp

from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate
from django.core.cache import cache
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly, IsAuthenticated, BasePermission

from coffehouse.models import CoffeHouse, Category, Order, OrderItem, Picture, Profile
from coffehouse.serializers import CoffeCreateHouseSerializer, CoffeHouseSerializer, CategorySerializer, OrderSerializer, OrderItemSerializer, PictureSerializer, ClientSerializer, OTPSerializer

class OTPRequired(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and cache.get(f'otp_good_{request.user.id}', False)
        )

class ClientsViewSet(
    mixins.ListModelMixin,
    GenericViewSet
):

    queryset = User.objects.filter(profile__role=2).select_related('profile')
    serializer_class = ClientSerializer
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAdminUser, OTPRequired]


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
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()

        name = self.request.query_params.get('name')
        category = self.request.query_params.get('category')

        if name:
            qs = qs.filter(name__iregex=name)
            
        if category:
            qs = qs.filter(group_id=category)
            
        return qs

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        if self.action == 'create':
            return [IsAdminUser()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return CoffeCreateHouseSerializer
        return super().get_serializer_class()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = CoffeHouse.objects.aggregate(
            count=Count("id"),
            avg=Avg("price"),
            max=Max("price"),
            min=Min("price"),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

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

        return Response()

    @action(detail=True, methods=['POST'], url_path='remove-from-order')
    def remove_from_order(self, request, *args, **kwargs):
        order = Order.objects.filter(user=request.user, status=0).first()
        if not order:
            return Response()

        order_item = OrderItem.objects.filter(order=order, product=self.get_object()).first()
        
        if order_item:
            if order_item.quantity > 1:
                order_item.quantity -= 1
                order_item.save()
            else:
                order_item.delete()
                
        return Response()

    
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
    pagination_class = None

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        if self.action == 'create':
            return [IsAdminUser()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
    
        name = self.request.query_params.get('name')
    
        if name:
            qs = qs.filter(name__iregex=name)
                
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Category.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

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

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        if self.action == 'create':
            return [IsAdminUser()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()

        order_id = self.request.query_params.get('id')
        name = self.request.query_params.get('name')
        phone = self.request.query_params.get('phone')
        status = self.request.query_params.get('status')

        if self.request.user.is_authenticated and not self.request.user.is_superuser:
            qs = qs.filter(user=self.request.user)
        elif not self.request.user.is_authenticated:
            return qs.none()

        if order_id:
            qs = qs.filter(id=order_id)
        if name:
            qs = qs.filter(name__iregex=name)
        if phone:
            qs = qs.filter(phone__iregex=phone)
        if status:
            qs = qs.filter(status=status)

        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        in_cart = serializers.IntegerField()
        processing = serializers.IntegerField()
        done = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Order.objects.aggregate(
            count=Count("id"),
            in_cart=Count("id", filter=Q(status=0)),
            processing=Count("id", filter=Q(status=1)),
            done=Count("id", filter=Q(status=2)),
        )

        serializer = self.StatsSerializer(instance=stats)
        
        return Response(serializer.data)

    '/api/order/last-order'
    @action(detail=False, url_path='last-order', methods=['GET'])
    def get_last_order(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response([])

        order = Order.objects.filter(user=request.user, status=0).first()
        if not order:
            return Response([])
            
        order_items = OrderItem.objects.filter(order=order)
        serializer = OrderItemSerializer(order_items, many=True)
        return Response(serializer.data)

    @action(detail=False, url_path='checkout', methods=['POST'])
    def checkout(self, request, *args, **kwargs):
        order = Order.objects.filter(user=request.user, status=0).first()
        
        if not order:
            return Response()

        order.status = 1
        order.save()

        return Response()

    @action(detail=False, url_path='export-excel', methods=['GET'], permission_classes=[IsAdminUser, OTPRequired])
    def export_excel(self, request, *args, **kwargs):
        orders = self.get_queryset().annotate(
            total_price=Sum(
                F("orderitem__product__price") * F("orderitem__quantity"),
                output_field = FloatField()
            )
        ).order_by('id')

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Отчет по заказам"

        status_map = {
            0: "Создан",
            1: "Оформлен",
            2: "Выполнен"
        }

        headers = ["№ Заказа", "Клиент", "Телефон", "Статус", "Сумма заказа"]
        ws.append(headers)

        for cell in ws[1]:
            cell.font = Font(bold=True)

        total_revenue = 0
        order_count = 0

        for order in orders:
            price = order.total_price or 0
            total_revenue += price
            order_count += 1

            ws.append([
                order.id,
                order.name,
                order.phone or "-",
                status_map.get(order.status, "Неизвестно"),
                round(price, 2)
            ])

        ws.append([])
        avg_check = round(total_revenue / order_count, 2) if order_count > 0 else 0

        ws.append(["Итого заказов:", order_count]) 
        ws.append(["Общая выручка:", round(total_revenue, 2)])
        ws.append(["Средний чек:", avg_check])

        column_widths = {'A': 15, 'B': 15, 'C': 18, 'D': 15, 'E': 11}
        for col, width in column_widths.items():
            ws.column_dimensions[col].width = width

        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=orders_report.xlsx'
        wb.save(response)
        return response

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
    filterset_fields = ['order']

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        if self.action == 'create':
            return [IsAdminUser()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
    
        order_id = self.request.query_params.get('order')
        product_name = self.request.query_params.get('product_name')

        if self.request.user.is_superuser:
            if order_id:
                qs = qs.filter(order_id=order_id)
            if product_name:
                qs = qs.filter(product__name__iregex=product_name)
            return qs

        if self.request.user.is_authenticated:
            qs = qs.filter(order__user=self.request.user)

            if order_id:
                qs = qs.filter(order_id=order_id)
            else:
                qs = qs.filter(order__status=0)

            if product_name:
                qs = qs.filter(product__name__iregex=product_name)

            return qs

        return qs.none()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total_items = serializers.IntegerField()
        total_revenue = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):

        stats = OrderItem.objects.aggregate(
            count=Count("id"),
            total_items=Sum("quantity"),
            total_revenue=Sum(F("product__price") * F("quantity"))
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

class PictureViewSet(viewsets.ModelViewSet):    
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer

    def get_permissions(self):
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAdminUser(), OTPRequired()]
        if self.action == 'create':
            return [IsAdminUser()]
        return super().get_permissions()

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
                "is_superuser": self.request.user.is_superuser,
                "otp_good": cache.get(f'otp_good_{self.request.user.id}', False),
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

    @action(detail=False, url_path='otp-login', methods=['POST'], permission_classes=[IsAuthenticated], serializer_class=OTPSerializer)
    def otp_login(self, request, *args, **kwargs):
        totp = pyotp.TOTP(self.request.user.profile.otp_key)

        serializer = self.get_serializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        success = False
        if totp.now() == serializer.validated_data['key']:
            cache.set(f'otp_good_{self.request.user.id}', True, 60)
            success = True

        return Response({
            'success': success
        })

    @action(detail=False, url_path='otp-status', methods=['GET'], permission_classes=[IsAuthenticated])
    def get_otp_status(self, request, *args, **kwargs):
        otp_good = cache.get(f'otp_good_{self.request.user.id}', False)
        return Response({
            'otp_good': otp_good
        })

    @action(detail=False, url_path='otp-required', methods=['GET'], permission_classes=[OTPRequired])
    def page_with_otp_required(self, request, *args, **kwargs):
        return Response({
            'success': True
        })

    @action(detail=False, url_path='otp-url', methods=['GET'], permission_classes=[IsAuthenticated])
    def get_otp_url(self, request, *args, **kwargs):
        k = pyotp.TOTP(self.request.user.profile.otp_key)
        url = k.provisioning_uri(name=self.request.user.username, issuer_name="MiHart Coffee")
        return Response({
            "url": url
        })