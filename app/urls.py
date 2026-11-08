"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from tutorial import settings
from debug_toolbar.toolbar import debug_toolbar_urls

from coffehouse.api import CoffeHouseViewSet, CategoryViewSet, OrderViewSet, OrderItemViewSet, PictureViewSet, ProfileViewSet, ClientsViewSet
from coffehouse import views
from django.conf import settings

router = DefaultRouter()
router.register('coffehouse', CoffeHouseViewSet, 'coffehouse')
router.register('category', CategoryViewSet, 'category')
router.register('order', OrderViewSet, 'order')
router.register('orderitem', OrderItemViewSet, 'orderitem')
router.register('picture', PictureViewSet, 'picture')
router.register('profile', ProfileViewSet, 'profile')
router.register('clients', ClientsViewSet, 'clients')

urlpatterns = [
    path('', views.ShowCoffeHouseView.as_view()),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) \
+ debug_toolbar_urls()    
