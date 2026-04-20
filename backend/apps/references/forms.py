from django import forms

from apps.references.models import RequestCategory, RequestPriority, RequestStatus


class BaseReferenceForm(forms.ModelForm):
    class Meta:
        fields = ["name", "description", "sort_order", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "sort_order": forms.NumberInput(attrs={"class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_name(self):
        value = self.cleaned_data["name"].strip()
        if not value:
            raise forms.ValidationError("Наименование не может быть пустым.")
        return value


class RequestCategoryForm(BaseReferenceForm):
    class Meta(BaseReferenceForm.Meta):
        model = RequestCategory


class RequestPriorityForm(BaseReferenceForm):
    class Meta(BaseReferenceForm.Meta):
        model = RequestPriority


class RequestStatusForm(BaseReferenceForm):
    class Meta(BaseReferenceForm.Meta):
        model = RequestStatus