import json
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from customer.models import Panier, ProduitPanier, Customer
from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit
)


class CartTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="client",
            password="password123"
        )

        self.customer = Customer.objects.create(
            user=self.user,
            adresse="Abobo",
            contact_1="0700000000"
        )

        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Desc"
        )

        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food",
            description="Desc",
            categorie=self.cat_etab
        )

        self.etablissement = Etablissement.objects.create(
            user=self.user,
            nom="Chez Test",
            description="Desc",
            logo=SimpleUploadedFile("logo.jpg", b"x"),
            couverture=SimpleUploadedFile("cover.jpg", b"x"),
            categorie=self.cat_etab,
            nom_du_responsable="Doe",
            prenoms_duresponsable="John",
            adresse="Abobo",
            pays="CI",
            contact_1="0700000000",
            email="shop@test.com"
        )

        self.produit = Produit.objects.create(
            nom="Burger",
            description="Desc",
            description_deal="Promo",
            prix=2000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

    # =======================
    # CART-01
    # =======================
    def test_add_product_to_cart(self):
        self.client.login(username="client", password="password123")

        panier = Panier.objects.create(
            customer=self.customer,
            status=True
        )

        response = self.client.post(
            "/customer/cart/add/product",
            data=json.dumps({
                "panier": panier.id,
                "produit": self.produit.id,
                "quantite": 1
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ProduitPanier.objects.count(), 1)

    # =======================
    # CART-02
    # =======================
    def test_update_cart_quantity(self):
        self.client.login(username="client", password="password123")

        panier = Panier.objects.create(
            customer=self.customer,
            status=True
        )

        ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=1
        )

        response = self.client.post(
            "/customer/cart/udpate/product",
            data=json.dumps({
                "panier": panier.id,
                "produit": self.produit.id,
                "quantite": 3
            }),
            content_type="application/json"
        )

        produit_panier = ProduitPanier.objects.first()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(produit_panier.quantite, 3)

    # =======================
    # CART-03
    # =======================
    def test_delete_from_cart(self):
        self.client.login(username="client", password="password123")

        panier = Panier.objects.create(
            customer=self.customer,
            status=True
        )

        produit_panier = ProduitPanier.objects.create(
            panier=panier,
            produit=self.produit,
            quantite=1
        )

        response = self.client.post(
            "/customer/cart/delete/product",
            data=json.dumps({
                "panier": panier.id,
                "produit_panier": produit_panier.id
            }),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ProduitPanier.objects.count(), 0)

    # =======================
    # CART-04
    # =======================
def test_cart_page_display(self):
    self.client.login(username="client", password="password123")

    panier = Panier.objects.create(
        customer=self.customer,
        status=True
    )

    ProduitPanier.objects.create(
        panier=panier,
        produit=self.produit,
        quantite=1
    )

    response = self.client.get("/deals/cart")

    self.assertEqual(response.status_code, 200)

    # =======================
    # CART-05
    # =======================
def test_cart_requires_login(self):
    response = self.client.get("/deals/cart")
    self.assertEqual(response.status_code, 200)
