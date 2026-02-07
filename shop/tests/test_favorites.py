from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit,
    Favorite
)


class FavoriteTests(TestCase):

    def setUp(self):
        # utilisateur
        self.user = User.objects.create_user(
            username="client",
            password="password123"
        )

        # catégories
        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="Desc"
        )

        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food",
            description="Desc",
            categorie=self.cat_etab
        )

        # établissement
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

        # produit
        self.produit = Produit.objects.create(
            nom="Burger",
            description="Desc",
            description_deal="Promo",
            prix=2000,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

    # FAV-01 — ajout favori
    def test_add_favorite(self):
        self.client.login(username="client", password="password123")

        response = self.client.get(
            f"/deals/toggle_favorite/{self.produit.id}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Favorite.objects.filter(
                user=self.user,
                produit=self.produit
            ).exists()
        )

    # FAV-02 — suppression favori
    def test_remove_favorite(self):
        Favorite.objects.create(
            user=self.user,
            produit=self.produit
        )

        self.client.login(username="client", password="password123")

        self.client.get(f"/deals/toggle_favorite/{self.produit.id}/")

        self.assertFalse(
            Favorite.objects.filter(
                user=self.user,
                produit=self.produit
            ).exists()
        )

    # FAV-03 — doublon interdit
    def test_favorite_unique_constraint(self):
        Favorite.objects.create(
            user=self.user,
            produit=self.produit
        )

        self.client.login(username="client", password="password123")

        self.client.get(f"/deals/toggle_favorite/{self.produit.id}/")

        self.assertEqual(
            Favorite.objects.filter(
                user=self.user,
                produit=self.produit
            ).count(),
            0
        )

    # FAV-04 — accès sans connexion
    def test_favorite_requires_login(self):
        response = self.client.get(
            f"/deals/toggle_favorite/{self.produit.id}/"
        )

        self.assertEqual(response.status_code, 302)
