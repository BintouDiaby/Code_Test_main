from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from customer.models import (
    Customer,
    Panier,
    ProduitPanier,
    Commande
)

from shop.models import (
    CategorieEtablissement,
    CategorieProduit,
    Etablissement,
    Produit
)


class CommandeTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="client",
            password="123456"
        )

        self.customer = Customer.objects.create(
            user=self.user,
            adresse="Abobo",
            contact_1="0700000000",
            pays="CI"
        )

        self.cat_etab = CategorieEtablissement.objects.create(
            nom="Restaurant",
            description="desc"
        )

        self.cat_prod = CategorieProduit.objects.create(
            nom="Fast Food",
            description="desc",
            categorie=self.cat_etab
        )

        self.etablissement = Etablissement.objects.create(
            user=self.user,
            nom="Chez Test",
            description="desc",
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
            description="desc",
            description_deal="promo",
            prix=2000,
            prix_promotionnel=1500,
            categorie=self.cat_prod,
            etablissement=self.etablissement
        )

        self.panier = Panier.objects.create(
            customer=self.customer
        )

        self.produit_panier = ProduitPanier.objects.create(
            produit=self.produit,
            panier=self.panier,
            quantite=2
        )

    # ORDER-01
    def test_create_commande(self):
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=self.panier.total
        )

        self.assertEqual(Commande.objects.count(), 1)
        self.assertEqual(commande.prix_total, 4000)

    # ORDER-02
    def test_attach_products_to_commande(self):
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=self.panier.total
        )

        self.produit_panier.commande = commande
        self.produit_panier.panier = None
        self.produit_panier.save()

        self.assertEqual(
            commande.produit_commande.count(),
            1
        )

    # ORDER-03
    def test_commande_linked_to_customer(self):
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=1000
        )

        self.assertEqual(commande.customer, self.customer)

    # ORDER-04
    def test_commande_default_status(self):
        commande = Commande.objects.create(
            customer=self.customer,
            prix_total=1000
        )

        self.assertTrue(commande.status)
