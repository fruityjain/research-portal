import os
import secrets

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Profile
from papers.models import Category, Paper, Review


class Command(BaseCommand):
    help = "Create demo categories, an admin, a demo author and sample papers."

    def handle(self, *args, **options):
        admin_pw = os.environ.get("ADMIN_PASSWORD") or secrets.token_urlsafe(9)
        user_pw = os.environ.get("DEMO_PASSWORD") or secrets.token_urlsafe(9)

        admin, a_new = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "first_name": "Portal Admin", "is_staff": True, "is_superuser": True},
        )
        if a_new:
            admin.set_password(admin_pw)
            admin.save()
        author, u_new = User.objects.get_or_create(
            username="author1",
            defaults={"email": "author1@example.com", "first_name": "Demo Author"},
        )
        if u_new:
            author.set_password(user_pw)
            author.save()
        Profile.objects.filter(user=admin).update(role=Profile.ADMIN)

        cats = {}
        for name, desc in [
            ("Machine Learning", "Learning algorithms, deep learning and applications."),
            ("Bioinformatics", "Computational biology, genomics and proteomics."),
            ("Data Visualization", "Visual analytics and communication of data."),
            ("Web Technologies", "Web frameworks, security and performance."),
        ]:
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={"description": desc})

        samples = [
            ("Deep Learning for Protein Structure Prediction", "Machine Learning", "Demo Author, A. Rao", "protein, deep learning",
             "We present a convolutional architecture that predicts secondary protein structure from sequences, achieving strong accuracy on benchmark datasets.", Paper.ACCEPTED),
            ("Interactive Dashboards for Genomic Data", "Data Visualization", "Demo Author", "genomics, dashboards",
             "This paper studies interactive dashboards that help biologists explore large genomic variant datasets with filtering and linked views.", Paper.UNDER_REVIEW),
            ("Securing Django Applications Against Common Attacks", "Web Technologies", "Demo Author, S. Iyer", "django, security",
             "We review common web vulnerabilities and show how built-in Django protections and role based access mitigate them in practice.", Paper.SUBMITTED),
        ]
        if not Paper.objects.exists():
            for title, cat, authors, kw, abstract, status in samples:
                p = Paper.objects.create(title=title, category=cats[cat], authors=authors, keywords=kw,
                                         abstract=abstract, submitted_by=author, status=status)
                if status == Paper.ACCEPTED:
                    Review.objects.create(paper=p, reviewer=admin, rating=9, decision=Paper.ACCEPTED,
                                          comments="Solid methodology and clear results. Accepted.")

        self.stdout.write(self.style.SUCCESS("Seed complete."))
        if a_new:
            self.stdout.write(f"  admin   / {admin_pw}")
        if u_new:
            self.stdout.write(f"  author1 / {user_pw}")
