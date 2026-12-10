from django import forms

from .models import Specialty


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