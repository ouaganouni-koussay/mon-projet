from django import forms

from .models import Patient, Specialty


class SpecialtyForm(forms.ModelForm):
    class Meta:
        model = Specialty
        fields = ("name",)
        labels = {"name": "Nom de la spécialité"}
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "autocomplete": "off",
                    "maxlength": "100",
                    "autofocus": True,
                }
            )
        }

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        duplicates = Specialty.objects.filter(name__iexact=name)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError(
                "Une spécialité portant ce nom existe déjà."
            )
        return name


class PatientSearchForm(forms.Form):
    """Filtre la liste sans modifier les dossiers patients."""

    term = forms.CharField(
        label="Rechercher un patient",
        max_length=100,
        required=False,
        widget=forms.SearchInput(
            attrs={
                "placeholder": "Nom, identifiant ou CIN",
                "autocomplete": "off",
            }
        ),
    )
