from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Transaction

admin.site.register(User, UserAdmin)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "monthly_budget", "color")
    list_filter = ("user",)
    search_fields = ("name", "user__username")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "user", "transaction_type", "amount", "category", "description")
    list_filter = ("transaction_type", "date", "category")
    search_fields = ("description", "user__username")
