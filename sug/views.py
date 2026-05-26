from django.shortcuts import render, redirect
from .models import *
from django.contrib.auth.decorators import login_required

#@login_required
def vote(request):
#    items = VotingItem.objects.all()
#    voted = Vote.objects.filter(user=request.user)
#    vice = VicePresident.objects.all()
#    sec = Secgen.objects.all()
    
#    if request.method == 'POST':
#        selected_item_id = request.POST.get('selected_item')
#        selected_item = VotingItem.objects.get(pk=selected_item_id)
#        selected_vice_id = request.POST.get('selected_vice')
#        selected_vice = VicePresident.objects.get(pk=selected_vice_id)
#        selected_sec_id = request.POST.get('selected_sec')
#        selected_sec = VicePresident.objects.get(pk=selected_sec_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
#        existing_vote = Vote.objects.filter(user=request.user, item=selected_item, vice=selected_vice).first()
#        if not existing_vote:
#            Vote.objects.create(user=request.user, item=selected_item, vice=selected_vice, sec=selected_sec)

    #context = {'items': items, 'voted': voted, 'vice': vice, 'sec': sec}     
    return render(request, 'voting.html' )

def presidentVote(request):
    page = 'presidentVoting'
    items = VotingItem.objects.all()
    
    exist = False

    if request.method == 'POST':
        selected_item_id = request.POST.get('selected_item')
        selected_item = VotingItem.objects.get(pk=selected_item_id)
        
        # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, item=selected_item).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, item=selected_item)
            return redirect('voting')

    existing_vote_for_page = Vote.objects.filter(user=request.user, item__in=items).first()
    if existing_vote_for_page:
        exist = True

    return render(request, 'voting.html', {'items': items, 'page':page, 'exist': exist})


def vpVote(request):
    page = 'vpVoting'
    vice = VicePresident.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_vice_id = request.POST.get('selected_vice')
        selected_vice = VicePresident.objects.get(pk=selected_vice_id)
        
        existing_vote = Vote.objects.filter(user=request.user, vice=selected_vice).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, vice=selected_vice)
            return redirect('voting')

    
    existing_vote_for_page = Vote.objects.filter(user=request.user, vice__in=vice).first()
    if existing_vote_for_page:
        exist = True
    return render(request, 'voting.html', {'vice': vice, 'page':page, 'exist': exist})


@login_required
def secgen(request):
    page = 'secgen'
    sec = Secgen.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_sec_id = request.POST.get('selected_sec')
        selected_sec = Secgen.objects.get(pk=selected_sec_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, sec=selected_sec).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, sec=selected_sec)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, sec__in=sec).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'sec': sec, 'page':page, 'exist': exist})


@login_required
def astsecgen(request):
    page = 'astsecgen'
    asst = AsstSecgen.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_asst_id = request.POST.get('selected_asst')
        selected_asst = AsstSecgen.objects.get(pk=selected_asst_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, asst=selected_asst).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, asst=selected_asst)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, asst__in=asst).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'asst': asst, 'page':page, 'exist': exist})


@login_required
def finsec(request):
    page = 'finsec'
    fin = FinSec.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_fin_id = request.POST.get('selected_fin')
        selected_fin = FinSec.objects.get(pk=selected_fin_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, fin=selected_fin).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, fin=selected_fin)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, fin__in=fin).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'fin': fin, 'page':page, 'exist': exist})


@login_required
def social(request):
    page = 'social'
    social = Social.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_social_id = request.POST.get('selected_social')
        selected_social = Social.objects.get(pk=selected_social_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, social=selected_social).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, social=selected_social)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, social__in=social).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'social': social, 'page':page, 'exist': exist})


@login_required
def treasurer(request):
    page = 'treasurer'
    treasurer = Treasurer.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_trasurer_id = request.POST.get('selected_treasurer')
        selected_treasurer = Treasurer.objects.get(pk=selected_treasurer_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, treasurer=selected_treasurer).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, treasurer=selected_treasurer)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, treasurer__in=treasurer).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'treasurer': treasurer, 'page':page, 'exist': exist})


@login_required
def welfare(request):
    page = 'welfare'
    wel = Welfare.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_wel_id = request.POST.get('selected_wel')
        selected_wel = Welfare.objects.get(pk=selected_wel_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, wel=selected_wel).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, wel=selected_wel)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, wel__in=wel).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'wel': wel, 'page':page, 'exist': exist})


@login_required
def pro(request):
    page = 'pro'
    pro = Pro.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_pro_id = request.POST.get('selected_pro')
        selected_pro = Pro.objects.get(pk=selected_pro_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, pro=selected_pro).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, pro=selected_pro)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, pro__in=pro).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'pro': pro, 'page':page, 'exist': exist})


@login_required
def provost(request):
    page = 'provost'
    prov = Provost.objects.all()
    exist = False
    
    if request.method == 'POST':
        selected_prov_id = request.POST.get('selected_prov')
        selected_prov = Provost.objects.get(pk=selected_prov_id)
        # You probably want to do something with the selected_item here
                # Check if the user has already voted for this item
        existing_vote = Vote.objects.filter(user=request.user, prov=selected_prov).first()
        if not existing_vote:
            Vote.objects.create(user=request.user, prov=selected_prov)
            return redirect('logout')

    existing_vote_for_page = Vote.objects.filter(user=request.user, prov__in=prov).first()
    if existing_vote_for_page:
        exist = True    
    return render(request, 'voting.html', {'prov': prov, 'page':page, 'exist': exist})


def results(request):
    items = VotingItem.objects.all()
    vice = VicePresident.objects.all()
    sec = Secgen.objects.all()
    asst = AsstSecgen.objects.all()
    fin = FinSec.objects.all()
    social = Social.objects.all()
    treasurer = Treasurer.objects.all()
    wel = Welfare.objects.all()
    pro = Pro.objects.all()
    prov = Provost.objects.all()

    context = {
        'items': items, 'vice': vice, 'sec': sec, 'asst': asst, 'fin': fin, 
        'social': social, 'treasurer': treasurer, 'wel': wel, 'pro': pro, 'prov': prov
    }
    return render(request, 'result.html', context)

def votingPage(request):
    return render(request, 'voting.html')
