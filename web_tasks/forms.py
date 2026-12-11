from django import forms


class TaskForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        strip=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "What needs to get done?",
                "autocomplete": "off",
            }
        ),
    )
