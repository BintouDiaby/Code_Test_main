import json
from datetime import date, timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from customer.models import Customer, Panier, CodePromotionnel
from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit
)


class CouponTests(TestCase):

    def setUp(self):
        # ======================
        # USER
        # ======================
        self.user = User.objects.create_user(
            username="client",
            password="password123"
        )

        self.customer = Customer.objects.create(
            user=self.user,
            adresse="Abobo",
            contact_1="0700000000"
        )

        # ======================
        # CATEGORIES
        # ======================
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Desc"
        )

        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food",
            description="Desc",
            categorie=self.cat_etab
        )

        # ======================
        # ETABLISSEMENT
        # ======================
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

        # ======================
        # PRODUIT
        # ======================
        self.produit = Produit.objects.create(
            nom="Burger",
            description="Desc",
            description_deal="Promo",
            prix=2000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

        # ======================
        # PANIER
        # ======================
        self.panier = Panier.objects.create(
            customer=self.customer,
            status=True
        )

        # ======================
        # COUPON
        # ======================
        self.coupon = CodePromotionnel.objects.create(
            libelle="Promo 10%",
            code_promo="PROMO10",
            reduction=0.10,
            etat=True,
            date_fin=date.today() + timedelta(days=10),
            nombre_u=100,
            status=True
        )

        self.coupon.forfait.add(self.produit)

    # ======================================================
    # CP-01 — Coupon valide
    # ======================================================
    def test_apply_valid_coupon(self):
        self.client.login(username="client", password="password123")

        response = self.client.post(
            "/customer/cart/apply/coupon",
            data=json.dumps({
                "panier": self.panier.id,
                "code": "PROMO10"
            }),
            content_type="application/json"
        )

        self.panier.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(self.panier.coupon)
        self.assertEqual(self.panier.coupon.code_promo, "PROMO10")

    # ======================================================
    # CP-02 — Code invalide
    # ======================================================
    def test_invalid_coupon_code(self):
        self.client.login(username="client", password="password123")

        response = self.client.post(
            "/customer/cart/apply/coupon",
            data=json.dumps({
                "panier": self.panier.id,
                "code": "INVALID"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 404])

    # ======================================================
    # CP-03 — Coupon désactivé
    # ======================================================
    def test_disabled_coupon(self):
        self.coupon.etat = False
        self.coupon.save()

        self.client.login(username="client", password="password123")

        response = self.client.post(
            "/customer/cart/apply/coupon",
            data=json.dumps({
                "panier": self.panier.id,
                "code": "PROMO10"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 403])

    # ======================================================
    # CP-04 — Coupon expiré
    # ======================================================
    def test_expired_coupon(self):
        self.coupon.date_fin = date.today() - timedelta(days=1)
        self.coupon.save()

        self.client.login(username="client", password="password123")

        response = self.client.post(
            "/customer/cart/apply/coupon",
            data=json.dumps({
                "panier": self.panier.id,
                "code": "PROMO10"
            }),
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 403])

    # ======================================================
    # CP-05 — Retirer coupon
    # ======================================================
    def test_remove_coupon(self):
        self.panier.coupon = self.coupon
        self.panier.save()

        self.client.login(username="client", password="password123")

        response = self.client.post(
            "/customer/cart/remove/coupon",
            data=json.dumps({
                "panier": self.panier.id
            }),
            content_type="application/json"
        )

        self.panier.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(self.panier.coupon)
