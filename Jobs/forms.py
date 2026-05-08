from django import forms
from .models import Job, Candidate


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ["title", "required_skills"]


class CandidateApplyForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    skills = forms.CharField(widget=forms.Textarea)