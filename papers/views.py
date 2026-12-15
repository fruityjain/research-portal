from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.utils import admin_required, is_admin

from .forms import CategoryForm, PaperForm, ReviewForm
from .models import Category, Paper


def permission_denied(request, exception=None):
    return render(request, "403.html", status=403)


# ---------- helpers ----------
def visible_papers(user):
    """Admin sees everything. Users see their own papers + accepted papers."""
    qs = Paper.objects.select_related("category", "submitted_by")
    if is_admin(user):
        return qs
    return qs.filter(Q(submitted_by=user) | Q(status=Paper.ACCEPTED))


def can_modify(user, paper):
    """Admin can always modify. Authors only their own paper, while still 'Submitted'."""
    if is_admin(user):
        return True
    return paper.submitted_by_id == user.id and paper.status == Paper.SUBMITTED


# ---------- dashboard ----------
@login_required
def home(request):
    papers = Paper.objects.all() if is_admin(request.user) else Paper.objects.filter(submitted_by=request.user)
    counts = {row["status"]: row["n"] for row in papers.values("status").annotate(n=Count("id"))}
    stats = [
        ("Total", papers.count(), "primary"),
        ("Submitted", counts.get(Paper.SUBMITTED, 0), "secondary"),
        ("Under Review", counts.get(Paper.UNDER_REVIEW, 0), "warning"),
        ("Accepted", counts.get(Paper.ACCEPTED, 0), "success"),
        ("Rejected", counts.get(Paper.REJECTED, 0), "danger"),
    ]
    recent = papers.select_related("category", "submitted_by")[:5]
    return render(request, "home.html", {"stats": stats, "recent": recent, "category_count": Category.objects.count()})


# ---------- papers: read ----------
@login_required
def paper_list(request):
    papers = visible_papers(request.user)
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    sort = request.GET.get("sort", "-submitted_at")

    if q:
        papers = papers.filter(
            Q(title__icontains=q) | Q(authors__icontains=q) | Q(keywords__icontains=q) | Q(abstract__icontains=q)
        )
    if category.isdigit():
        papers = papers.filter(category_id=category)
    if status in dict(Paper.STATUS_CHOICES):
        papers = papers.filter(status=status)
    if sort in ("title", "-title", "submitted_at", "-submitted_at"):
        papers = papers.order_by(sort)

    return render(
        request,
        "papers/paper_list.html",
        {
            "papers": papers,
            "categories": Category.objects.all(),
            "statuses": Paper.STATUS_CHOICES,
            "q": q,
            "sel_category": category,
            "sel_status": status,
            "sort": sort,
        },
    )


@login_required
def my_papers(request):
    papers = Paper.objects.filter(submitted_by=request.user).select_related("category")
    return render(request, "papers/my_papers.html", {"papers": papers})


@login_required
def paper_detail(request, pk):
    paper = get_object_or_404(visible_papers(request.user), pk=pk)
    return render(
        request,
        "papers/paper_detail.html",
        {
            "paper": paper,
            "reviews": paper.reviews.select_related("reviewer"),
            "can_modify": can_modify(request.user, paper),
            "review_form": ReviewForm() if is_admin(request.user) else None,
        },
    )


# ---------- papers: create / update / delete ----------
@login_required
def paper_create(request):
    form = PaperForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        paper = form.save(commit=False)
        paper.submitted_by = request.user
        paper.save()
        messages.success(request, "Paper submitted successfully.")
        return redirect(paper)
    return render(request, "papers/paper_form.html", {"form": form, "title": "Submit a Paper"})


@login_required
def paper_update(request, pk):
    paper = get_object_or_404(Paper, pk=pk)
    if not can_modify(request.user, paper):
        raise PermissionDenied
    form = PaperForm(request.POST or None, request.FILES or None, instance=paper)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Paper updated.")
        return redirect(paper)
    return render(request, "papers/paper_form.html", {"form": form, "title": "Edit Paper"})


@login_required
def paper_delete(request, pk):
    paper = get_object_or_404(Paper, pk=pk)
    if not can_modify(request.user, paper):
        raise PermissionDenied
    if request.method == "POST":
        paper.delete()
        messages.success(request, "Paper deleted.")
        return redirect("paper_list")
    return render(request, "papers/paper_confirm_delete.html", {"paper": paper})


# ---------- reviews (admin only) ----------
@admin_required
@require_POST
def review_create(request, pk):
    paper = get_object_or_404(Paper, pk=pk)
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.paper = paper
        review.reviewer = request.user
        review.save()
        paper.status = review.decision
        paper.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Review saved. Paper marked as {paper.get_status_display()}.")
    else:
        messages.error(request, "Review not saved: " + "; ".join(sum(form.errors.values(), [])))
    return redirect(paper)


# ---------- categories (admin only CRUD) ----------
@admin_required
def category_list(request):
    cats = Category.objects.annotate(n=Count("papers"))
    return render(request, "categories/category_list.html", {"categories": cats})


@admin_required
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category added.")
        return redirect("category_list")
    return render(request, "categories/category_form.html", {"form": form, "title": "Add Category"})


@admin_required
def category_update(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, instance=cat)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect("category_list")
    return render(request, "categories/category_form.html", {"form": form, "title": "Edit Category"})


@admin_required
@require_POST
def category_delete(request, pk):
    cat = get_object_or_404(Category, pk=pk)
    if cat.papers.exists():
        messages.error(request, "Cannot delete a category that still has papers.")
    else:
        cat.delete()
        messages.success(request, "Category deleted.")
    return redirect("category_list")
