from django.shortcuts import render, redirect, get_object_or_404
from election.models import Accredated, Election

from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import CustomUserCreationForm
from django.urls import conf
from django.db.models import Q
from .forms import ProfileForm, AdminForm, ReceiptForm, AcceptForm
from sug.forms import VotingItemForm, VicePresidentForm, SecgenForm, AsstSecgenForm, FinsecForm, SocialForm, TreasurerForm, WelfareForm, ProForm, ProvostForm, ElectForm
from .models import Profile
from .utils import *
from ppv.models import PaidElection

def index(request):
    elections = PaidElection.objects.all().order_by('-created')

    return render(request, 'index.html', {
        'elections': elections
    })


def loginUser(request):
    page = 'login'
    next_url = request.POST.get('next') or request.GET.get('next', '')

    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, 'Username does not exist')


        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect('index')

        else:
            messages.error(request, 'Username OR password is incorrect')

    return render(request, 'login_register.html', {'page': page, 'next': next_url})

    
def logoutUser(request):
    logout(request)
    messages.info(request, 'User was logged out!')
    return redirect('login')


def registerUser(request):
    page = 'register'
    form = CustomUserCreationForm()
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()

            messages.success(request, 'User account was created!')

            login(request, user)
            return redirect('edit-account')

        else:
            messages.success(request, 'An error occurred during registration')

    context = {'page':page, 'form':form}
    return render(request, 'login_register.html', context)


def profiles(request):
    profiles, search_query = searchProfiles(request)
    custom_range, profiles = paginateProfiles(request, profiles, 3)
        
    context = {'profiles':profiles, 'search_query':search_query, 'custom_range':custom_range}
    return render(request, 'index.html', context)


def userProfile(request, pk):
    profile = Profile.objects.get(id=pk)

    context = {'profile':profile}
    return render(request, 'user-profile.html', context)


@login_required(login_url='login')
def editAccount(request):
    profile = request.user.profile
    form = ProfileForm(instance=profile)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile )
        if form.is_valid():
            form.save()

            return redirect('account')
    context = {'form':form}
    return render(request, 'profile_form.html', context)



@login_required(login_url='login')
def receipt(request):
    page = 'receipt'
    profile = request.user.profile
    form = ReceiptForm(instance=profile)
    if request.method == 'POST':
        form = ReceiptForm(request.POST, request.FILES, instance=profile )
        if form.is_valid():
            form.save()

            return redirect('account')
    context = {'form':form}
    return render(request, 'profile_form.html', context)


@login_required(login_url='login')
def userAccount(request):
    profile = request.user.profile

    if profile.name and profile.election_id:
        accreditations = Accredated.objects.filter(
            name__iexact=profile.name,
            election_id__iexact=profile.election_id
        )
    else:
        accreditations = Accredated.objects.none()
    elections = [accreditation.owner for accreditation in accreditations]

    created_elections = Election.objects.filter(owner=profile)

    context = {
        'profile': profile,
        'elections': elections,
        'created_elections': created_elections
    }

    return render(request, 'account.html', context)

def userProfile(request, pk):
    profile = Profile.objects.get(id=pk)
    
    context = {'profile':profile}
    return render(request, 'user-profile.html', context)


@login_required(login_url='login')
def subadmin(request):
    if request.user.profile.is_admin:
        profiles, search_query = searchProfiles(request)
        custom_range, profiles = paginateProfiles(request, profiles, 8)
    else:
        return redirect('index')

    context = {
        'profiles': profiles,
        'search_query': search_query,
        'custom_range': custom_range,
    }
    return render(request, 'subadmin.html', context)

def adminEdit(request, pk):
    profile = get_object_or_404(Profile, id=pk)
    form = AdminForm(instance=profile)
    if request.method == 'POST':
        form = AdminForm(request.POST, request.FILES, instance=profile )
        if form.is_valid():
            form.save()

            return redirect('subadmin')
    context = {'form':form, 'profile':profile}
    return render(request, 'adminform.html', context)


def accredate(request):
    ask = Profile.objects.all()
    context = {'ask':ask}
    return render(request, 'request.html', context)

def adminProfile(request, pk):
    profile = Profile.objects.get(id=pk)
    receipt = AcceptForm(instance=profile)
    if request.method == 'POST':
        receipt = AcceptForm(request.POST, request.FILES, instance=profile )
        if receipt.is_valid():
            receipt.save()

            return redirect('subadmin')
    
    context = {'profile':profile, 'receipt':receipt}
    return render(request, 'admin-profile.html', context)


@login_required(login_url='login')
def pollforms(request):
    if request.user.profile.is_admin:
            form = VotingItemForm()
            vice = VicePresidentForm()
            secgen = SecgenForm()
            asst = AsstSecgenForm()
            fin = FinsecForm()
            social = SocialForm()
            treasure =TreasurerForm()
            wel = WelfareForm()
            pro = ProForm()
            prov = ProvostForm()

    else:
        return redirect('index')

    if request.method == 'POST':
        form = VotingItemForm(request.POST)
        if form.is_valid():
            form.save()
            
            return redirect('pollforms')

    
    
    if request.method == 'POST':
        vice = VicePresidentForm(request.POST)
        if vice.is_valid():
            vice.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        sec = SecgenForm(request.POST)
        if sec.is_valid():
            sec.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        asst = AsstSecgen(request.POST)
        if asst.is_valid():
            asst.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        fin = FinsecForm(request.POST)
        if fin.is_valid():
            fin.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        social = SocialForm(request.POST)
        if social.is_valid():
            social.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        treasure = TreasurerForm(request.POST)
        if treasure.is_valid():
            treasure.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        wel = WelfareForm(request.POST)
        if wel.is_valid():
            wel.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        pro = ProForm(request.POST)
        if pro.is_valid():
            pro.save()
            
            return redirect('pollforms')


    if request.method == 'POST':
        prov = ProvostForm(request.POST)
        if prov.is_valid():
            prov.save()
            
            return redirect('pollforms')
    context = {
        'form':form, 'vice':vice, 'secgen':secgen, 'asst':asst, 'fin':fin, 
        'social':social, 'treasure':treasure, 'wel':wel, 'pro':pro, 'prov':prov,
        }
    return render(request, 'pollforms.html', context)


def select(request):
    page = 'electype'
    elect = ElectForm()

    if request.method == 'POST':
        if elect.is_valid():
            elect.save()

        return redirect('pollforms')
    context = {'elect': elect}
    return render(request, 'elect.html', context)
