from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from shop.models import CategorieEtablissement, CategorieProduit, Etablissement, Produit, Favorite
import random
import datetime


class Command(BaseCommand):
    help = "Crée en masse des utilisateurs, établissements, produits et favoris pour tests locaux."

    def add_arguments(self, parser):
        parser.add_argument('--users', type=int, default=10, help='Nombre d\'utilisateurs à créer')
        parser.add_argument('--produits', type=int, default=50, help='Nombre de produits à créer')
        parser.add_argument('--favoris', type=int, default=0, help='Nombre de favoris à créer (aléatoires)')
        parser.add_argument('--clear', action='store_true', help='Supprimer les objets créés précédemment (prudence)')

    def handle(self, *args, **options):
        n_users = options['users']
        n_produits = options['produits']
        n_favoris = options['favoris']
        clear = options['clear']

        self.stdout.write(self.style.MIGRATE_HEADING('Début de la création en masse'))

        if clear:
            Favorite.objects.all().delete()
            Produit.objects.all().delete()
            Etablissement.objects.all().delete()
            User.objects.filter(username__startswith='bulk_').delete()
            self.stdout.write(self.style.WARNING('Suppression des objets précédents terminée'))

        # catégories de base
        cat_etab, _ = CategorieEtablissement.objects.get_or_create(nom='BulkCatE', defaults={'description': 'Catégorie créée pour bulk'})
        cat_prod, _ = CategorieProduit.objects.get_or_create(nom='BulkCatP', defaults={'description': 'Catégorie produit bulk', 'categorie': cat_etab})

        logo = SimpleUploadedFile(name='logo.jpg', content=b'logo', content_type='image/jpeg')
        cov = SimpleUploadedFile(name='cov.jpg', content=b'cov', content_type='image/jpeg')

        users = []
        etabs = []
        for i in range(n_users):
            username = f'bulk_user_{i}'
            user, created = User.objects.get_or_create(username=username, defaults={'email': f'{username}@example.com'})
            if created:
                user.set_password('bulkpass')
                user.save()
            users.append(user)
            # créer un établissement lié
            etab, _ = Etablissement.objects.get_or_create(user=user, defaults={
                'nom': f'BulkEtab_{i}', 'description': 'Etablissement bulk', 'logo': logo, 'couverture': cov, 'categorie': cat_etab, 'nom_du_responsable': 'Resp', 'prenoms_duresponsable': 'Prenom', 'adresse': 'Adresse', 'pays': 'XX', 'contact_1': '000', 'email': user.email
            })
            etabs.append(etab)

        produits = []
        for j in range(n_produits):
            etab = random.choice(etabs)
            p = Produit.objects.create(
                nom=f'bulk_prod_{j}',
                description='Produit bulk',
                description_deal='Deal bulk',
                prix=float(1 + (j % 10)),
                categorie=cat_prod,
                etablissement=etab,
                image='b-1.jpg'
            )
            produits.append(p)

        # favoris aléatoires
        fav_count = 0
        if n_favoris > 0 and produits and users:
            for _ in range(n_favoris):
                u = random.choice(users)
                p = random.choice(produits)
                # ignore les doublons
                if not Favorite.objects.filter(user=u, produit=p).exists():
                    Favorite.objects.create(user=u, produit=p)
                    fav_count += 1

        self.stdout.write(self.style.SUCCESS(f'Utilisateurs créés/présents: {len(users)}'))
        self.stdout.write(self.style.SUCCESS(f'Etablissements créés/présents: {len(etabs)}'))
        self.stdout.write(self.style.SUCCESS(f'Produits créés: {len(produits)}'))
        self.stdout.write(self.style.SUCCESS(f'Favoris créés: {fav_count}'))
        self.stdout.write(self.style.MIGRATE_LABEL('Fin de la création en masse'))
