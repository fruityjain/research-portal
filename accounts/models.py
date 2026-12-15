from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    """Extends the built-in User with a role (Admin / User)."""

    ADMIN = "ADMIN"
    USER = "USER"
    ROLE_CHOICES = [(ADMIN, "Admin"), (USER, "User (Author)")]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=USER)
    institution = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile(sender, instance, created, **kwargs):
    if created:
        role = Profile.ADMIN if instance.is_superuser else Profile.USER
        Profile.objects.create(user=instance, role=role)
