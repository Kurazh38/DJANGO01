from django.http import HttpResponse
from django.shortcuts import render
from django.views import View

from coffehouse.models import CoffeHouse
from django.views.generic import TemplateView

# Create your views here.
class ShowCoffeHouseView(TemplateView):
    template_name = "coffehouse/show_coffehouse.html"

    def get_context_data(self, **kwargs: any) -> dict[str, any]:
        context = super().get_context_data(**kwargs)
        context["coffehouse"] = CoffeHouse.objects.all()

        return context
    
#def show_coffehouse(request):
