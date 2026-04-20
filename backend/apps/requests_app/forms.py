from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from apps.contractors.models import Contractor
from apps.references.models import RequestCategory, RequestPriority, RequestStatus
from apps.requests_app.models import Request, RequestComment

User = get_user_model()


class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = [
            "contractor",
            "category",
            "priority",
            "status",
            "title",
            "description",
            "assigned_to",
            "deadline",
        ]
        widgets = {
            "contractor": forms.Select(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "priority": forms.Select(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-control"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "assigned_to": forms.Select(attrs={"class": "form-control"}),
            "deadline": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["contractor"].queryset = Contractor.objects.filter(is_active=True).order_by("company_name")
        self.fields["category"].queryset = RequestCategory.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["priority"].queryset = RequestPriority.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["status"].queryset = RequestStatus.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["assigned_to"].queryset = User.objects.filter(is_active=True).order_by("username")

        self.fields["assigned_to"].required = False
        self.fields["deadline"].required = False
        self.fields["deadline"].input_formats = ("%Y-%m-%dT%H:%M",)

        if self.instance and self.instance.pk and self.instance.deadline:
            self.initial["deadline"] = self.instance.deadline.strftime("%Y-%m-%dT%H:%M")

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if not value:
            raise forms.ValidationError("Заголовок заявки не может быть пустым.")
        return value

    def clean_description(self):
        value = self.cleaned_data["description"].strip()
        if not value:
            raise forms.ValidationError("Описание заявки не может быть пустым.")
        return value


class RequestStatusChangeForm(forms.Form):
    status = forms.ModelChoiceField(
        queryset=RequestStatus.objects.none(),
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Новый статус",
    )
    comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        label="Комментарий",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].queryset = RequestStatus.objects.filter(is_active=True).order_by("sort_order", "name")


class RequestAssignForm(forms.Form):
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        widget=forms.Select(attrs={"class": "form-control"}),
        label="Исполнитель",
    )
    comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        label="Комментарий",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = User.objects.filter(is_active=True).order_by("username")


class RequestCommentForm(forms.ModelForm):
    class Meta:
        model = RequestComment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }
        labels = {
            "text": "Комментарий",
        }

    def clean_text(self):
        value = self.cleaned_data["text"].strip()
        if not value:
            raise forms.ValidationError("Комментарий не может быть пустым.")
        return value

class RequestFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Номер, заголовок, описание, контрагент",
            }
        ),
    )

    status = forms.ModelChoiceField(
        queryset=RequestStatus.objects.all(),
        required=False,
        empty_label="Все статусы",
        label="Статус",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    priority = forms.ModelChoiceField(
        queryset=RequestPriority.objects.all(),
        required=False,
        empty_label="Все приоритеты",
        label="Приоритет",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    contractor = forms.ModelChoiceField(
        queryset=Contractor.objects.all(),
        required=False,
        empty_label="Все контрагенты",
        label="Контрагент",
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