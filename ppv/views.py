from django.shortcuts import render

# Create your views here.
import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.contrib import messages

from .models import *
from election.models import *
from user.models import *
from .forms import *
from django.contrib.auth.models import User


# ================================
# PAYSTACK SUBACCOUNT
# ================================
def create_subaccount(election):
    url = "https://api.paystack.co/subaccount"

    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    data = {
        "business_name": election.name,
        "settlement_bank": election.bank_code,
        "account_number": election.account_number,
        "percentage_charge": 10
    }

    res = requests.post(url, json=data, headers=headers)
    return res.json()


# ================================
# CREATE PAID ELECTION
# ================================
@login_required
def create_paid_election(request):
    form = PaidElectionForm()

    if request.method == 'POST':
        form = PaidElectionForm(request.POST)
        if form.is_valid():
            election = form.save(commit=False)
            election.owner = request.user.profile
            election.save()

            # create subaccount AFTER saving
            result = create_subaccount(election)
            election.subaccount_code = result['data']['subaccount_code']
            election.save()

            return redirect('paid-election', pk=election.id)

    return render(request, 'create.html', {'form': form})


# ================================
# ELECTION DETAIL (VIEW + ADD)
# ================================
@login_required
def paid_election_detail(request, pk):
    election = get_object_or_404(PaidElection, id=pk)
    is_owner = request.user.profile == election.owner

    position_form = PositionForm()

    if request.method == 'POST' and is_owner:
        position_form = PositionForm(request.POST)
        if position_form.is_valid():
            pos = position_form.save(commit=False)
            pos.election = election
            pos.save()
            return redirect('paid-election', pk=pk)

    return render(request, 'detail.html', {
        'election': election,
        'positions': election.positions.all(),
        'position_form': position_form,
        'is_owner': is_owner
    })


# ================================
# ADD CANDIDATE (SEPARATE ROUTE)
# ================================
@login_required
def add_candidate(request, position_id):
    position = get_object_or_404(Position, id=position_id)
    election = position.election

    if request.user.profile != election.owner:
        messages.error(request, "Unauthorized")
        return redirect('paid-election', pk=election.id)

    form = CandidateForm()

    if request.method == 'POST':
        form = CandidateForm(request.POST)
        if form.is_valid():
            candidate = form.save(commit=False)
            candidate.position = position
            candidate.save()
            return redirect('paid-election', pk=election.id)

    return render(request, 'add_candidate.html', {
        'form': form,
        'position': position
    })

# ================================
# INITIALIZE PAYMENT
# ================================
@login_required
def initialize_payment(request, candidate_id):
    candidate = get_object_or_404(Candidate, id=candidate_id)
    election = candidate.position.election

    votes = int(request.POST.get('votes', 1))
    amount = election.amount_per_vote * votes * 100

    data = {
        "email": request.user.email,
        "amount": amount,
        "subaccount": election.subaccount_code,
        "bearer": "subaccount",
        "callback_url": "http://127.0.0.1:8000/ppv/verify/",
        "metadata": {
            "votes": votes,
            "candidate_id": str(candidate.id),
            "user_id": request.user.id
        }
    }

    res = requests.post(
        "https://api.paystack.co/transaction/initialize",
        json=data,
        headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}
    )

    return redirect(res.json()['data']['authorization_url'])


# ================================
# VERIFY PAYMENT
# ================================
def verify_payment(request):
    reference = request.GET.get('reference')

    res = requests.get(
        f"https://api.paystack.co/transaction/verify/{reference}",
        headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}
    )

    data = res.json()

    if data['data']['status'] == 'success':
        metadata = data['data']['metadata']

        candidate = Candidate.objects.get(id=metadata['candidate_id'])
        user = User.objects.get(id=metadata['user_id'])

        PaidVote.objects.create(
            user=user,
            candidate=candidate,
            votes=int(metadata['votes'])
        )

        # 🔥 REDIRECT TO LIVE RESULTS
        return redirect('election-results', pk=candidate.position.election.id)

    return render(request, 'failed.html')


def election_results(request, pk):
    election = get_object_or_404(PaidElection, id=pk)

    return render(request, 'results.html', {
        'election': election,
        'positions': election.positions.all()
    })