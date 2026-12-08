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
        fields = ("topic", "duration_months", "experience_level", "hours_per_week")
        widgets = {
            "topic": forms.TextInput(
                attrs={"placeholder": "e.g. Building reliable AI agents", "maxlength": 200}
            ),
            "duration_months": forms.NumberInput(attrs={"min": 1, "max": 12}),
            "hours_per_week": forms.NumberInput(attrs={"min": 1, "max": 40}),
        }

    def clean_topic(self):
        topic = self.cleaned_data["topic"].strip()
        if len(topic) < 2:
            raise forms.ValidationError("Enter a topic with at least 2 characters.")
        return topic

    def clean_duration_months(self):
        duration = self.cleaned_data["duration_months"]
        if not 1 <= duration <= 12:
            raise forms.ValidationError("Choose a duration between 1 and 12 months.")
        return duration

    def clean_hours_per_week(self):
        hours = self.cleaned_data["hours_per_week"]
        if not 1 <= hours <= 40:
            raise forms.ValidationError("Choose between 1 and 40 study hours per week.")
        return hours
