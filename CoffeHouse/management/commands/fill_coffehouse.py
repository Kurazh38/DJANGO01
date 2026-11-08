from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from transliterate import translit
from faker import Faker
import random
import re
from tqdm import tqdm

from coffehouse.models import Category, CoffeHouse, Profile, Order, OrderItem 

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker('ru_RU')
        
        category_titles = ['Кофе', 'Авторские напитки', 'Десерты', 'Сэндвичи', 'Выпечка']
        categories = []
        for title in category_titles:
            cat, _ = Category.objects.get_or_create(name=title)
            categories.append(cat)

            
        products = []
        for _ in tqdm(list(range(100))):
            product = CoffeHouse.objects.create(
                name=fake.catch_phrase(),
                group=random.choice(categories)
            )
            products.append(product)


        clients = []
        for _ in tqdm(list(range(1000))):
            fio = fake.name()
            fio_translited = translit(fio,  'ru', reversed=True).lower()
            fio_translited = re.sub("['-]", "", fio_translited)
            fio_translited = fio_translited.replace(" ", "_")
            
            username = f"client_{fio_translited}"
            splitted_name = fio.split(" ")
            if len(splitted_name) != 3:
                continue
            first_name, last_name, _ = fio.split(" ")
                
            user = User.objects.create_user(
                username=username,
                email=f"{username}@yandex.ru",
                first_name=first_name,
                last_name=last_name,
                password="123"
            )
            user.profile.role = Profile.Role.client 
            user.profile.save()
            clients.append(user)


        for _ in tqdm(list(range(1000))):

            client = random.choice(clients)
            
            order = Order.objects.create(
                name=client.first_name if client else fake.first_name(),
                phone=fake.phone_number(),
                status=random.choice([0, 1, 2]), 
                user=client
            )
            
            for _ in range(random.randint(1, 3)):
                OrderItem.objects.create(
                    order=order,
                    product=random.choice(products),
                    quantity=random.randint(1, 4)
                )
                