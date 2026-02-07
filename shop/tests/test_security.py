import json
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from customer.models import Customer, Panier, ProduitPanier
from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit
)


class SecurityTests(TestCase):

    def setUp(self):
        # USERS
        self.user1 = User.objects.create_user(
            username="user1",
            password="pass123"
        )

        self.user2 = User.objects.create_user(
            username="user2",
            password="pass123"
        )

        # CUSTOMERS
        self.customer1 = Customer.objects.create(
            user=self.user1,
            adresse="Abobo",
            contact_1="0700000000"
        )

        self.customer2 = Customer.objects.create(
            user=self.user2,
            adresse="Cocody",
            contact_1="0101010101"
        )

        # CATEGORIES
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Desc"
        )

        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food",
            description="Desc",
            categorie=self.cat_etab
        )

        # ETABLISSEMENT
        self.etablissement = Etablissement.objects.create(
            user=self.user1,
            nom="Chez Test",
            description="Desc",
            logo=SimpleUploadedFile("logo.jpg", b"x"),
            couverture=SimpleUploadedFile("cover.jpg", b"x"),
            categorie=self.cat_etab,
            adresse="Abobo",
            pays="CI",
            contact_1="0700000000",
            email="shop@test.com"
        )

        # PRODUIT
        self.produit = Produit.objects.create(
            nom="Burger",
            description="Desc",
            description_deal="Promo",
            prix=2000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

        # PANIER USER1
        self.panier = Panier.objects.create(
            customer=self.customer1,
            status=True
        )

        self.item = ProduitPanier.objects.create(
            produit=self.produit,
            panier=self.panier,
            quantite=1
        )

    # 🔐 SEC-01
    def test_cart_requires_authentication(self):
        response = self.client.post(
            "/customer/cart/add/product",
            data=json.dumps({
                "panier": self.panier.id,
                "produit": self.produit.id,
                "quantite": 1
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [302, 401, 403])

    # 🔐 SEC-02
    def test_user_cannot_access_other_user_cart(self):
        self.client.login(username="user2", password="pass123")

        response = self.client.post(
            "/customer/cart/delete/product",
            data=json.dumps({
                "panier": self.panier.id,
                "produit": self.produit.id
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [403, 404])

    # 🔐 SEC-03
    def test_invalid_product_id(self):
        self.client.login(username="user1", password="pass123")

        response = self.client.post(
            "/customer/cart/add/product",
            data=json.dumps({
                "panier": self.panier.id,
                "produit": 999999,
                "quantite": 1
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 404])

    # 🔐 SEC-04
    def test_invalid_quantity_type(self):
        self.client.login(username="user1", password="pass123")

        response = self.client.post(
            "/customer/cart/add/product",
            data=json.dumps({
                "panier": self.panier.id,
                "produit": self.produit.id,
                "quantite": "abc"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])

    # 🔐 SEC-05
    def test_sql_injection_attempt(self):
        self.client.login(username="user1", password="pass123")

        response = self.client.post(
            "/customer/cart/add/product",
            data=json.dumps({
                "panier": "1 OR 1=1",
                "produit": "1; DROP TABLE shop_produit;",
                "quantite": 1
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 404])

    # 🔐 SEC-06
    def test_method_not_allowed(self):
        self.client.login(username="user1", password="pass123")

        response = self.client.get("/customer/cart/add/product")

        self.assertIn(response.status_code, [400, 405])

    # 🔐 SEC-07
    def test_empty_json_body(self):
        self.client.login(username="user1", password="pass123")

        response = self.client.post(
            "/customer/cart/add/product",
            data="{}",
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])
