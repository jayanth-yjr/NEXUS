from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import RoadmapRun


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)


class RoadmapRequestForm(forms.ModelForm):
    class Meta:
        model = RoadmapRun
        fields = ("topic", "duration_months")
        widgets = {
            "topic": forms.TextInput(
                attrs={"placeholder": "e.g. Building reliable AI agents", "maxlength": 200}
            ),
            "duration_months": forms.NumberInput(attrs={"min": 1, "max": 12}),
        }

    def clean_duration_months(self):
        duration = self.cleaned_data["duration_months"]
        if not 1 <= duration <= 12:
            raise forms.ValidationError("Choose a duration between 1 and 12 months.")
        return duration
