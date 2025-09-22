from django import forms
from .models import Task

class TaskForm(forms.ModelForm):
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    class Meta:
        model = Task
        fields = ["site", "technician", "title", "description", "status", "priority", "due_date"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply Bootstrap classes automatically
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

from django import forms
from .models import TaskReport

class TaskReportForm(forms.ModelForm):
    class Meta:
        model = TaskReport
        fields = ["details"]
        widgets = {
            "details": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Describe the work done..."}),
        }
