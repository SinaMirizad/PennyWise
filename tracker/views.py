import json
from decimal import Decimal, InvalidOperation
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from .forms import RegisterForm, LoginForm
from .models import User, Category, Transaction


def default_categories_for(user):
    defaults = [
        ("Food & Groceries", Decimal("350.00"), "#ef4444"),
        ("Housing & Utilities", Decimal("800.00"), "#3b82f6"),
        ("Transportation", Decimal("120.00"), "#f59e0b"),
        ("Entertainment", Decimal("100.00"), "#8b5cf6"),
        ("Salary", Decimal("0.00"), "#10b981"),
    ]
    for name, budget, color in defaults:
        Category.objects.get_or_create(
            user=user,
            name=name,
            defaults={"monthly_budget": budget, "color": color}
        )


@login_required
def index(request):
    categories = Category.objects.filter(user=request.user)
    if not categories.exists():
        default_categories_for(request.user)
        categories = Category.objects.filter(user=request.user)

    now = timezone.now()
    return render(request, "tracker/index.html", {
        "categories": categories,
        "current_year": now.year,
        "current_month": now.month,
    })


@login_required
@require_GET
def api_summary(request):
    now = timezone.now()
    try:
        year = int(request.GET.get("year", now.year))
        month = int(request.GET.get("month", now.month))
    except (ValueError, TypeError):
        year, month = now.year, now.month

    tx_qs = Transaction.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month
    )

    income_sum = tx_qs.filter(
        transaction_type=Transaction.Type.INCOME
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    expense_sum = tx_qs.filter(
        transaction_type=Transaction.Type.EXPENSE
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    net_savings = income_sum - expense_sum

    categories_payload = []
    user_categories = Category.objects.filter(user=request.user)
    for cat in user_categories:
        spent = tx_qs.filter(
            category=cat,
            transaction_type=Transaction.Type.EXPENSE
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

        budget = cat.monthly_budget
        percentage = round(float((spent / budget) * 100), 1) if budget > 0 else 0.0

        categories_payload.append({
            "id": cat.id,
            "name": cat.name,
            "color": cat.color,
            "spent": float(spent),
            "budget": float(budget),
            "percentage": percentage,
        })

    recent_qs = tx_qs[:20]

    return JsonResponse({
        "year": year,
        "month": month,
        "total_income": float(income_sum),
        "total_expense": float(expense_sum),
        "net_savings": float(net_savings),
        "categories": categories_payload,
        "recent_transactions": [t.serialize() for t in recent_qs]
    })


@login_required
@require_http_methods(["GET", "POST"])
def api_transactions(request):
    if request.method == "GET":
        qs = Transaction.objects.filter(user=request.user)
        return JsonResponse([t.serialize() for t in qs], safe=False)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    tx_type = payload.get("type", Transaction.Type.EXPENSE)
    if tx_type not in (Transaction.Type.EXPENSE, Transaction.Type.INCOME):
        return JsonResponse({"error": "Invalid transaction type."}, status=400)

    try:
        amount = Decimal(str(payload.get("amount", "")))
        if amount <= 0:
            return JsonResponse({"error": "Amount must be strictly positive."}, status=400)
    except (InvalidOperation, TypeError):
        return JsonResponse({"error": "A valid decimal amount is required."}, status=400)

    description = str(payload.get("description", "")).strip()
    if not description:
        return JsonResponse({"error": "Description cannot be empty."}, status=400)

    date_str = payload.get("date")
    tx_date = timezone.now().date()
    if date_str:
        try:
            tx_date = timezone.datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return JsonResponse({"error": "Date format must be YYYY-MM-DD."}, status=400)

    category = None
    category_id = payload.get("category_id")
    if category_id:
        try:
            category = Category.objects.get(id=category_id, user=request.user)
        except Category.DoesNotExist:
            return JsonResponse({"error": "Referenced category not found."}, status=404)

    tx = Transaction.objects.create(
        user=request.user,
        category=category,
        transaction_type=tx_type,
        amount=amount,
        description=description,
        date=tx_date
    )
    return JsonResponse({
        "message": "Transaction created successfully.",
        "transaction": tx.serialize()
    }, status=201)


@login_required
@require_http_methods(["GET", "DELETE"])
def api_transaction_detail(request, transaction_id):
    try:
        tx = Transaction.objects.get(id=transaction_id, user=request.user)
    except Transaction.DoesNotExist:
        return JsonResponse({"error": "Transaction not found."}, status=404)

    if request.method == "DELETE":
        tx.delete()
        return JsonResponse({"message": "Transaction deleted successfully."})

    return JsonResponse(tx.serialize())


@login_required
@require_http_methods(["GET", "POST"])
def api_categories(request):
    if request.method == "GET":
        cats = Category.objects.filter(user=request.user)
        return JsonResponse([c.serialize() for c in cats], safe=False)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    name = str(payload.get("name", "")).strip()
    if not name:
        return JsonResponse({"error": "Category name is required."}, status=400)

    try:
        budget = Decimal(str(payload.get("budget", "0")))
        if budget < 0:
            return JsonResponse({"error": "Budget must be zero or positive."}, status=400)
    except (InvalidOperation, TypeError):
        return JsonResponse({"error": "A valid decimal budget is required."}, status=400)

    color = str(payload.get("color", "#3b82f6")).strip()
    if not (len(color) == 7 and color.startswith("#")):
        color = "#3b82f6"

    cat, created = Category.objects.get_or_create(
        user=request.user,
        name=name,
        defaults={"monthly_budget": budget, "color": color}
    )
    if not created:
        cat.monthly_budget = budget
        cat.color = color
        cat.save()

    status_code = 201 if created else 200
    return JsonResponse({
        "message": "Category saved successfully.",
        "category": cat.serialize()
    }, status=status_code)


def login_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect(reverse("index"))

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        form.add_error(None, "Invalid username or password.")

    return render(request, "tracker/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))


def register_view(request):
    if request.user.is_authenticated:
        return HttpResponseRedirect(reverse("index"))

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        default_categories_for(user)
        login(request, user)
        return HttpResponseRedirect(reverse("index"))

    return render(request, "tracker/register.html", {"form": form})
