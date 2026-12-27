from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

from . import knowledge
from .models import ContactMessage, Diagnosis


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))   # trap for robots

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        labels = {"name": _("Your name"), "email": _("Email"), "subject": _("Subject"), "message": _("Message")}
        widgets = {"message": forms.Textarea(attrs={"rows": 6})}


class SignupForm(UserCreationForm):
    email = forms.EmailField(label=_("Email"), required=False, help_text=_("Optional."))

    class Meta:
        model = User
        fields = ["username", "email"]


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Diagnosis
        fields = ["feedback", "feedback_class", "feedback_note", "may_use"]

    def clean(self):
        data = super().clean()
        if data.get("feedback") != "no":
            data["feedback_class"] = ""
        return data


def crop_choices():
    return [(k, v) for k, v in ((c["key"], c["name"]) for c in knowledge.crops())]
