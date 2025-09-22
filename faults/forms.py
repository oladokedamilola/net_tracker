# forms.py
from django import forms
from .models import Fault

class FaultCreateForm(forms.ModelForm):
    class Meta:
        model = Fault
        fields = ["site", "task", "description", "status"]
        widgets = {
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "site": forms.Select(attrs={"class": "form-select"}),
            "task": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
        }

from django import forms
from .models import Fault

class FaultUpdateForm(forms.ModelForm):
    site_display = forms.CharField(
        label="Site",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "readonly": True})
    )
    task_display = forms.CharField(
        label="Task",
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "readonly": True})
    )

    class Meta:
        model = Fault
        fields = ["description", "status", "site", "task"]
        widgets = {
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "site": forms.HiddenInput(),
            "task": forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance:
            self.fields["site_display"].initial = str(self.instance.site)
            self.fields["task_display"].initial = str(self.instance.task)
