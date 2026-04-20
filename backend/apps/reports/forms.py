from django import forms
from django.contrib.auth import get_user_model

from apps.contractors.models import Contractor
from apps.references.models import RequestPriority, RequestStatus

User = get_user_model()


class ReportFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    start_date = forms.DateField(
        required=False,
        label="Дата с",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    end_date = forms.DateField(
        required=False,
        label="Дата по",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    status = forms.ModelChoiceField(
        required=False,
        queryset=RequestStatus.objects.none(),
        label="Статус",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    priority = forms.ModelChoiceField(
        required=False,
        queryset=RequestPriority.objects.none(),
        label="Приоритет",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    contractor = forms.ModelChoiceField(
        required=False,
        queryset=Contractor.objects.none(),
        label="Контрагент",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    assigned_to = forms.ModelChoiceField(
        required=False,
        queryset=User.objects.none(),
        label="Исполнитель",
        widget=forms.Select(attrs={"class": "form-control"}),
    )
    only_overdue = forms.BooleanField(
        required=False,
        label="Только просроченные",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
    only_closed = forms.BooleanField(
        required=False,
        label="Только закрытые",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["status"].queryset = RequestStatus.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["priority"].queryset = RequestPriority.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["contractor"].queryset = Contractor.objects.filter(is_active=True).order_by("company_name")
        self.fields["assigned_to"].queryset = User.objects.filter(is_active=True).order_by("username")

    def clean(self):
        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date and end_date < start_date:
            raise forms.ValidationError("Дата окончания периода не может быть меньше даты начала.")

        return cleaned_data