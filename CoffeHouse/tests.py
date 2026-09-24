from django.test import TestCase
from rest_framework.test import APIClient
from model_bakery import baker

from coffehouse.models import CoffeHouse, Category, Order, OrderItem

# Create your tests here.
class CoffeHouseTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        ctg = Category.objects.create(
            name="Авторский кофе",
        )

        coffehouse = CoffeHouse.objects.create(
            name="Американо",
            group=ctg,
        )
        r = self.client.get("/api/coffehouse/")
        data = r.json()
        print(data)

        assert coffehouse.name == data[0]['name']
        assert coffehouse.id == data[0]['id']
        assert coffehouse.group.id == data[0]['group']['id']
        assert len(data) == 1

    def test_create_coffehouse(self):
        ctg = Category.objects.create(
            name="Авторский кофе",
        )

        r = self.client.post("/api/coffehouse/", data={
            "name": "Напиток",
            'group': ctg.id
        })

        new_coffehouse_id = r.json()['id']

        coffehouse = CoffeHouse.objects.all()
        assert len(coffehouse) == 1

        new_coffehouse = CoffeHouse.objects.filter(id = new_coffehouse_id).first()
        assert new_coffehouse.name == "Напиток"
        assert new_coffehouse.group == ctg

    def test_delete_coffehouse(self):
        coffehouse = baker.make("coffehouse", 10)
        r = self.client.get('/api/coffehouse/')
        data = r.json()
        assert len(data) == 10

        coffehouse_id_to_delete = coffehouse[3].id
        self.client.delete(f'/api/coffehouse/{coffehouse_id_to_delete}/')

        r = self.client.get('/api/coffehouse/')
        data = r.json()
        assert len(data) == 9

        assert coffehouse_id_to_delete not in [i['id'] for i in data]

    def test_update_coffehouse(self):
        coffehouse = baker.make("coffehouse", 10)
        coffehouse: CoffeHouse = coffehouse[2]

        r = self.client.get(f'/api/coffehouse/{coffehouse.id}/')
        data = r.json()
        assert data['name'] == coffehouse.name

        r = self.client.put(f'/api/coffehouse/{coffehouse.id}/', {"name": "Напиток"})
        assert r.status_code == 200

        r = self.client.get(f'/api/coffehouse/{coffehouse.id}/')
        data = r.json()
        assert data['name'] == "Напиток"

        coffehouse.refresh_from_db()
        assert data['name'] == coffehouse.name