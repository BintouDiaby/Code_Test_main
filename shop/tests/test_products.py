from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile

from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit
)


class ProductTests(TestCase):

    def setUp(self):
        # utilisateur établissement
        self.user = User.objects.create_user(
            username="shopuser",
            password="test12345"
        )

        # catégorie établissement
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Restaurants"
        )

        # catégorie produit
        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast food",
            description="Burger etc",
            categorie=self.cat_etab
        )

        # établissement
        self.etablissement = Etablissement.objects.create(
            user=self.user,
            nom="Chez Test",
            description="Description",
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


        # produit
        self.produit = Produit.objects.create(
            nom="Burger Test",
            description="Desc",
            description_deal="Promo",
            prix=2000,
            prix_promotionnel=1500,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

    # PROD-01
    def test_product_list_page(self):
        response = self.client.get("/deals/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.produit.nom)

    # PROD-02
    def test_product_detail_valid_slug(self):
        response = self.client.get(f"/deals/produit/{self.produit.slug}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.produit.nom)

    # PROD-03
    def test_product_detail_invalid_slug(self):
        response = self.client.get("/deals/produit/slug-inexistant")
        self.assertEqual(response.status_code, 404)

    # PROD-04
    def test_category_page(self):
        response = self.client.get(f"/deals/{self.cat_prod.slug}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.cat_prod.nom)

    # PROD-05
    def test_multiple_products_display(self):
        Produit.objects.create(
            nom="Pizza",
            description="Desc",
            description_deal="Deal",
            prix=3000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

        response = self.client.get("/deals/")
        self.assertEqual(response.status_code, 200)
