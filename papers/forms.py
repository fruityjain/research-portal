from django import forms

from .models import Category, Paper, Review

MAX_PDF_MB = 5


class PaperForm(forms.ModelForm):
    class Meta:
        model = Paper
        fields = ["title", "authors", "category", "keywords", "abstract", "file"]
        widgets = {"abstract": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # PDF is mandatory when submitting, optional when editing.
        self.fields["file"].required = not self.instance.pk
        for f in self.fields.values():
            css = "form-select" if isinstance(f.widget, forms.Select) else "form-control"
            f.widget.attrs.setdefault("class", css)

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 5:
            raise forms.ValidationError("Title must be at least 5 characters long.")
        return title

    def clean_abstract(self):
        abstract = self.cleaned_data["abstract"].strip()
        if len(abstract) < 50:
            raise forms.ValidationError("Abstract must be at least 50 characters long.")
        return abstract

    def clean_file(self):
        f = self.cleaned_data.get("file")
        if f and hasattr(f, "size") and f.size > MAX_PDF_MB * 1024 * 1024:
            raise forms.ValidationError(f"File too large. Maximum size is {MAX_PDF_MB} MB.")
        return f


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "decision", "comments"]
        widgets = {
            "rating": forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 10}),
            "decision": forms.Select(attrs={"class": "form-select"}),
            "comments": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }
