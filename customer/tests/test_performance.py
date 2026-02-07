"""Tests de performance (micro-benchmarks) pour l'application `customer`.

Ces tests mesurent des opérations en bloc et des accès base de données
sur des scénarios courts et reproductibles. Les seuils sont indicatifs et
peuvent être ajustés selon la machine d'exécution.
"""

import time
from django.test import TestCase
from django.contrib.auth.models import User
from cities_light.models import Country, City
from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit, Favorite
from django.core.files.uploadedfile import SimpleUploadedFile


class PerformanceTests(TestCase):
    """Tests de performance simples et reproductibles.

    Ces tests mesurent des opérations en bloc et vérifient qu'elles restent
    dans des seuils raisonnables sur une machine de développement.
    Les messages d'assertion sont en français.
    """

    @classmethod
    def setUpTestData(cls):
        country = Country.objects.create(name="PerfLand", code2="PL")
        cls.city = City.objects.create(name="PerfCity", country=country)
        cls.cat_etab = CategorieEtablissement.objects.create(nom="PerfCatE", description="DescE")
        cls.cat_prod = CategorieProduit.objects.create(nom="PerfCatP", description="DescP", categorie=cls.cat_etab)
        cls.user = User.objects.create_user(username="perfuser", password="perfpass")
        logo = SimpleUploadedFile(name='logo.jpg', content=b'logo', content_type='image/jpeg')
        cov = SimpleUploadedFile(name='cov.jpg', content=b'cov', content_type='image/jpeg')
        cls.etab = Etablissement.objects.create(user=cls.user, nom="PerfEtab", description="D", logo=logo, couverture=cov, categorie=cls.cat_etab, nom_du_responsable="R", prenoms_duresponsable="P", ville=cls.city, adresse="Addr", pays="PL", contact_1="0700", email="perf@example.com")

    def test_creation_produits_en_bloc(self):
        """Mesure le temps de création de 100 produits."""
        n = 100
        start = time.perf_counter()
        for i in range(n):
            Produit.objects.create(nom=f"PerfProd{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        duration = time.perf_counter() - start
        self.assertEqual(Produit.objects.filter(etablissement=self.etab).count(), n, "Tous les produits doivent être créés")
        self.assertLess(duration, 15.0, f"Création de {n} produits trop lente: {duration:.2f}s")

    def test_creation_utilisateurs_en_bloc(self):
        """Mesure le temps de création de 50 utilisateurs."""
        n = 50
        start = time.perf_counter()
        for i in range(n):
            User.objects.create_user(username=f"u_perf_{i}", password="x")
        duration = time.perf_counter() - start
        self.assertEqual(User.objects.filter(username__startswith="u_perf_").count(), n, "Tous les utilisateurs perf_ doivent avoir été créés")
        self.assertLess(duration, 20.0, f"Création de {n} utilisateurs trop lente: {duration:.2f}s")

    def test_creation_favoris_en_bloc(self):
        """Mesure le temps de création de 60 favoris (après création des produits)."""
        prods = []
        for i in range(60):
            prods.append(Produit.objects.create(nom=f"Fprod{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab))
        start = time.perf_counter()
        for p in prods:
            Favorite.objects.create(user=self.user, produit=p)
        duration = time.perf_counter() - start
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 60, "Les 60 favoris doivent être créés")
        self.assertLess(duration, 12.0, f"Création de 60 favoris trop lente: {duration:.2f}s")

    def test_requete_produits_performance(self):
        """Mesure le temps d'une requête listant les produits d'un établissement."""
        for i in range(80):
            Produit.objects.create(nom=f"Qprod{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        start = time.perf_counter()
        list(Produit.objects.filter(etablissement=self.etab).values_list('pk', flat=True))
        duration = time.perf_counter() - start
        self.assertLess(duration, 3.0, f"Requête produits trop lente: {duration:.2f}s")

    def test_performance_connexion(self):
        """Mesure le temps de connexion d'un utilisateur via le client de test."""
        u = User.objects.create_user(username="perf_login", password="plogin")
        start = time.perf_counter()
        ok = self.client.login(username="perf_login", password="plogin")
        duration = time.perf_counter() - start
        self.assertTrue(ok, "La connexion via client doit réussir")
        self.assertLess(duration, 1.0, f"Connexion trop lente: {duration:.2f}s")


class PerformanceSupplementTests(TestCase):
    """Tests de performance supplémentaires légers."""

    @classmethod
    def setUpTestData(cls):
        country = Country.objects.create(name="P2", code2="P2")
        cls.city = City.objects.create(name="PCity", country=country)
        cls.cat_etab = CategorieEtablissement.objects.create(nom="PCatE", description="D")
        cls.cat_prod = CategorieProduit.objects.create(nom="PCatP", description="D", categorie=cls.cat_etab)
        cls.user = User.objects.create_user(username="puser_main", password="p")
        logo = SimpleUploadedFile(name='logo.jpg', content=b'logo', content_type='image/jpeg')
        cov = SimpleUploadedFile(name='cov.jpg', content=b'cov', content_type='image/jpeg')
        cls.etab = Etablissement.objects.create(user=cls.user, nom="Petab", description="D", logo=logo, couverture=cov, categorie=cls.cat_etab, nom_du_responsable="R", prenoms_duresponsable="P", ville=cls.city, adresse="Addr", pays="P2", contact_1="0700", email="p@example.com")

    def test_temps_creation_10_produits(self):
        n = 10
        start = time.perf_counter()
        for i in range(n):
            Produit.objects.create(nom=f"tp{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        duration = time.perf_counter() - start
        self.assertLess(duration, 5.0)

    def test_temps_creation_10_utilisateurs(self):
        n = 10
        start = time.perf_counter()
        for i in range(n):
            User.objects.create_user(username=f"tpuser{i}", password="p")
        duration = time.perf_counter() - start
        self.assertLess(duration, 6.0)

    def test_temps_creation_20_favoris(self):
        prods = [Produit.objects.create(nom=f"pf{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab) for i in range(20)]
        start = time.perf_counter()
        for p in prods:
            Favorite.objects.create(user=self.user, produit=p)
        duration = time.perf_counter() - start
        self.assertLess(duration, 8.0)

    def test_requete_pks_rapide(self):
        for i in range(30):
            Produit.objects.create(nom=f"rq{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        start = time.perf_counter()
        _ = list(Produit.objects.filter(etablissement=self.etab).values_list('pk', flat=True))
        duration = time.perf_counter() - start
        self.assertLess(duration, 2.5)

    def test_connexions_repetees_performance(self):
        u = User.objects.create_user(username="p_login_perf", password="p")
        start = time.perf_counter()
        for _ in range(5):
            ok = self.client.login(username="p_login_perf", password="p")
            self.assertTrue(ok)
            self.client.logout()
        duration = time.perf_counter() - start
        self.assertLess(duration, 2.0)

    def test_creation_et_suppression_rapide(self):
        start = time.perf_counter()
        p = Produit.objects.create(nom="tmp", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        p.delete()
        duration = time.perf_counter() - start
        self.assertLess(duration, 1.0)

    def test_multiple_requetes_legere(self):
        for i in range(15):
            Produit.objects.create(nom=f"m{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        start = time.perf_counter()
        for _ in range(5):
            _ = Produit.objects.filter(etablissement=self.etab).count()
        duration = time.perf_counter() - start
        self.assertLess(duration, 2.0)

    def test_transaction_simulee_creation_5(self):
        start = time.perf_counter()
        for i in range(5):
            Produit.objects.create(nom=f"tx{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        duration = time.perf_counter() - start
        self.assertLess(duration, 3.0)

    def test_creation_rapide_images(self):
        start = time.perf_counter()
        for i in range(5):
            SimpleUploadedFile(name=f"img{i}.jpg", content=b"x")
        duration = time.perf_counter() - start
        self.assertLess(duration, 1.0)

    def test_lecture_et_ecriture_db_legere(self):
        p = Produit.objects.create(nom="rw", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        start = time.perf_counter()
        p.nom = "rw2"
        p.save()
        _ = Produit.objects.get(pk=p.pk)
        duration = time.perf_counter() - start
        self.assertLess(duration, 1.0)

    def test_select_related_query_performance(self):
        # crée des produits liés et compare access time
        for i in range(30):
            Produit.objects.create(nom=f"sr{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab)
        start = time.perf_counter()
        list(Produit.objects.select_related('categorie', 'etablissement').filter(etablissement=self.etab))
        duration = time.perf_counter() - start
        self.assertLess(duration, 2.0)

    def test_bulk_create_products_performance(self):
        objs = [Produit(nom=f"bc{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab) for i in range(200)]
        initial = Produit.objects.filter(etablissement=self.etab).count()
        start = time.perf_counter()
        Produit.objects.bulk_create(objs)
        duration = time.perf_counter() - start
        self.assertEqual(Produit.objects.filter(etablissement=self.etab).count(), initial + 200)
        self.assertLess(duration, 10.0)

    def test_regression_bulk_create_count_small(self):
        """Vérifie qu'un `bulk_create` de petite taille augmente correctement le nombre d'objets."""
        initial = Produit.objects.filter(etablissement=self.etab).count()
        objs = [Produit(nom=f"rbc{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab) for i in range(5)]
        Produit.objects.bulk_create(objs)
        self.assertEqual(Produit.objects.filter(etablissement=self.etab).count(), initial + 5)

    def test_favorite_bulk_create_performance(self):
        prods = [Produit.objects.create(nom=f"fb{i}", description="d", description_deal="dd", prix=1.0 + i, categorie=self.cat_prod, etablissement=self.etab) for i in range(100)]
        favs = [Favorite(user=self.user, produit=p) for p in prods]
        start = time.perf_counter()
        Favorite.objects.bulk_create(favs)
        duration = time.perf_counter() - start
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 100)
        self.assertLess(duration, 8.0)

    def test_single_write_latency(self):
        start = time.perf_counter()
        p = Produit.objects.create(nom="singlewrite", description="d", description_deal="dd", prix=1.0, categorie=self.cat_prod, etablissement=self.etab)
        duration = time.perf_counter() - start
        self.assertLess(duration, 1.0)
