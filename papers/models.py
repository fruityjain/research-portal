from django.conf import settings
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Paper(models.Model):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    STATUS_CHOICES = [
        (SUBMITTED, "Submitted"),
        (UNDER_REVIEW, "Under Review"),
        (ACCEPTED, "Accepted"),
        (REJECTED, "Rejected"),
    ]

    title = models.CharField(max_length=200)
    abstract = models.TextField()
    authors = models.CharField(max_length=250, help_text="Comma-separated author names")
    keywords = models.CharField(max_length=200, blank=True, help_text="Comma-separated keywords")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="papers")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="papers"
    )
    file = models.FileField(
        upload_to="papers/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
        help_text="PDF only, max 5 MB",
    )
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=SUBMITTED)
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("paper_detail", args=[self.pk])

    def status_badge(self):
        return {
            self.SUBMITTED: "secondary",
            self.UNDER_REVIEW: "warning",
            self.ACCEPTED: "success",
            self.REJECTED: "danger",
        }[self.status]


class Review(models.Model):
    paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)], help_text="1 (poor) to 10 (excellent)"
    )
    comments = models.TextField()
    decision = models.CharField(max_length=15, choices=Paper.STATUS_CHOICES[1:])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Review of {self.paper} by {self.reviewer}"
