from django import forms
from django.core.exceptions import ValidationError

from apps.contractors.models import Contractor


class ContractorFilterForm(forms.Form):
    ACTIVE_CHOICES = (
        ("", "Все"),
        ("1", "Только активные"),
        ("0", "Только неактивные"),
    )

    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Название, код, ИНН, email, телефон, контактное лицо",
            }
        ),
    )

    is_active = forms.ChoiceField(
        required=False,
        choices=ACTIVE_CHOICES,
        label="Активность",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    date_from = forms.DateField(
        required=False,
        label="Дата с",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    date_to = forms.DateField(
        required=False,
        label="Дата по",
        widget=forms.DateInput(
            attrs={
                "class": "form-control",
                "type": "date",
            }
        ),
    )

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get("date_from")
        date_to = cleaned_data.get("date_to")

        if date_from and date_to and date_from > date_to:
            raise ValidationError("Дата 'с' не может быть больше даты 'по'.")

        return cleaned_data
    
class ContractorForm(forms.ModelForm):
    class Meta:
        model = Contractor
        fields = [
            "company_name",
            "contractor_code",
            "tax_number",
            "address",
            "phone",
            "email",
            "contact_person",
            "is_active",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "contractor_code": forms.TextInput(attrs={"class": "form-control"}),
            "tax_number": forms.TextInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "contact_person": forms.TextInput(attrs={"class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_company_name(self):
        company_name = self.cleaned_data["company_name"].strip()
        if not company_name:
            raise forms.ValidationError("Название компании не может быть пустым.")
        return company_name

    def clean_contractor_code(self):
        contractor_code = self.cleaned_data["contractor_code"].strip()
        if not contractor_code:
            raise forms.ValidationError("Код контрагента не может быть пустым.")
        return contractor_code