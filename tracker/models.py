from decimal import Decimal
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    pass


class Category(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=64)
    monthly_budget = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    color = models.CharField(max_length=7, default="#3b82f6")

    class Meta:
        verbose_name_plural = "Categories"
        unique_together = ("user", "name")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "monthly_budget": float(self.monthly_budget),
            "color": self.color,
        }


class Transaction(models.Model):
    class Type(models.TextChoices):
        EXPENSE = "EXPENSE", "Expense"
        INCOME = "INCOME", "Income"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions"
    )
    transaction_type = models.CharField(
        max_length=7,
        choices=Type.choices,
        default=Type.EXPENSE
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )
    description = models.CharField(max_length=255)
    date = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.transaction_type} ${self.amount}: {self.description}"

    def serialize(self):
        return {
            "id": self.id,
            "type": self.transaction_type,
            "amount": float(self.amount),
            "description": self.description,
            "date": self.date.strftime("%Y-%m-%d"),
            "category_id": self.category.id if self.category else None,
            "category_name": self.category.name if self.category else "Uncategorized",
            "category_color": self.category.color if self.category else "#6b7280",
        }
