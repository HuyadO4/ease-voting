from django import forms
from .models import PaidElection, Position, Candidate


class PaidElectionForm(forms.ModelForm):
    class Meta:
        model = PaidElection
        fields = [
            'name',
            'amount_per_vote',
            'bank_code',
            'account_number'
        ]


class PositionForm(forms.ModelForm):
    class Meta:
        model = Position
        fields = ['title']


class CandidateForm(forms.ModelForm):
    class Meta:
        model = Candidate
        fields = ['name']