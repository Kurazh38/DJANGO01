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


class CategoryTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        ctg = Category.objects.create(
            name="Десерты",
        )
        r = self.client.get("/api/category/")
        data = r.json()

        assert ctg.name == data[0]['name']
        assert ctg.id == data[0]['id']
        assert len(data) == 1

    def test_create_category(self):
        r = self.client.post("/api/category/", data={
            "name": "Чай",
        })

        new_ctg_id = r.json()['id']

        categories = Category.objects.all()
        assert len(categories) == 1

        new_ctg = Category.objects.filter(id=new_ctg_id).first()
        assert new_ctg.name == "Чай"

    def test_delete_category(self):
        categories = baker.make("Category", 10)
        r = self.client.get('/api/category/')
        data = r.json()
        assert len(data) == 10

        ctg_id_to_delete = categories[3].id
        self.client.delete(f'/api/category/{ctg_id_to_delete}/')

        r = self.client.get('/api/category/')
        data = r.json()
        assert len(data) == 9

        assert ctg_id_to_delete not in [i['id'] for i in data]

    def test_update_category(self):
        categories = baker.make("Category", 10)
        ctg: Category = categories[2]

        r = self.client.get(f'/api/category/{ctg.id}/')
        data = r.json()
        assert data['name'] == ctg.name

        r = self.client.put(f'/api/category/{ctg.id}/', {"name": "Выпечка"})
        assert r.status_code == 200

        r = self.client.get(f'/api/category/{ctg.id}/')
        data = r.json()
        assert data['name'] == "Выпечка"

        ctg.refresh_from_db()
        assert data['name'] == ctg.name


class OrderTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        order = Order.objects.create(
            name="Иван",
            phone="+79991234567",
            status=0,
        )
        r = self.client.get("/api/order/")
        data = r.json()

        assert order.name == data[0]['name']
        assert order.id == data[0]['id']
        assert order.phone == data[0]['phone']
        assert order.status == data[0]['status']
        assert len(data) == 1

    def test_create_order(self):
        r = self.client.post("/api/order/", data={
            "name": "Анна",
            "phone": "+79990001122",
            "status": 1,
        })

        new_order_id = r.json()['id']

        orders = Order.objects.all()
        assert len(orders) == 1

        new_order = Order.objects.filter(id=new_order_id).first()
        assert new_order.name == "Анна"
        assert new_order.phone == "+79990001122"
        assert new_order.status == 1

    def test_delete_order(self):
        orders = baker.make("Order", 10)
        r = self.client.get('/api/order/')
        data = r.json()
        assert len(data) == 10

        order_id_to_delete = orders[3].id
        self.client.delete(f'/api/order/{order_id_to_delete}/')

        r = self.client.get('/api/order/')
        data = r.json()
        assert len(data) == 9

        assert order_id_to_delete not in [i['id'] for i in data]

    def test_update_order(self):
        orders = baker.make("Order", 10)
        order: Order = orders[2]

        r = self.client.get(f'/api/order/{order.id}/')
        data = r.json()
        assert data['name'] == order.name

        r = self.client.put(f'/api/order/{order.id}/', {
            "name": "Ольга",
            "phone": order.phone,
            "status": 2,
        })
        assert r.status_code == 200

        r = self.client.get(f'/api/order/{order.id}/')
        data = r.json()
        assert data['name'] == "Ольга"
        assert data['status'] == 2

        order.refresh_from_db()
        assert data['name'] == order.name
        assert data['status'] == order.status


class OrderItemTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_get_list(self):
        order = baker.make("Order")
        product = baker.make("CoffeHouse")
        item = OrderItem.objects.create(
            order=order,
            product=product,
            quantity=2,
        )
        r = self.client.get("/api/orderitem/")
        data = r.json()

        assert item.id == data[0]['id']
        assert item.order.id == data[0]['order']
        assert item.product.id == data[0]['product']
        assert item.quantity == data[0]['quantity']
        assert len(data) == 1

    def test_create_orderitem(self):
        order = baker.make("Order")
        product = baker.make("CoffeHouse")

        r = self.client.post("/api/orderitem/", data={
            "order": order.id,
            "product": product.id,
            "quantity": 3,
        })

        new_item_id = r.json()['id']

        items = OrderItem.objects.all()
        assert len(items) == 1

        new_item = OrderItem.objects.filter(id=new_item_id).first()
        assert new_item.order == order
        assert new_item.product == product
        assert new_item.quantity == 3

    def test_delete_orderitem(self):
        items = baker.make("OrderItem", 10)
        r = self.client.get('/api/orderitem/')
        data = r.json()
        assert len(data) == 10

        item_id_to_delete = items[3].id
        self.client.delete(f'/api/orderitem/{item_id_to_delete}/')

        r = self.client.get('/api/orderitem/')
        data = r.json()
        assert len(data) == 9

        assert item_id_to_delete not in [i['id'] for i in data]

    def test_update_orderitem(self):
        items = baker.make("OrderItem", 10)
        item: OrderItem = items[2]

        r = self.client.get(f'/api/orderitem/{item.id}/')
        data = r.json()
        assert data['quantity'] == item.quantity

        r = self.client.put(f'/api/orderitem/{item.id}/', {
            "order": item.order.id,
            "product": item.product.id,
            "quantity": 5,
        })
        assert r.status_code == 200

        r = self.client.get(f'/api/orderitem/{item.id}/')
        data = r.json()
        assert data['quantity'] == 5

        item.refresh_from_db()
        assert data['quantity'] == item.quantity