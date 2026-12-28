from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import CustomUserCreationForm
from .models import Campaign, Membership


def home(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')
    return redirect('core:login')


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('core:dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/register.html', {'form': form})


@login_required
def dashboard(request):
    memberships = (
        Membership.objects.filter(user=request.user)
    ).select_related(
        'campaign',
        'campaign__master'
    ).order_by('-campaign__created_at')
    return render(
        request,
        'core/dashboard.html',
        {'memberships': memberships}
    )


@login_required
def campaign_create(request):
    if request.method == 'POST':
        name = (request.POST.get('name') or '').strip()
        if not name:
            return render(
                request,
                'core/campaign_create.html',
                {'error': 'Введите название'}
            )
        with transaction.atomic():
            campaign = Campaign.objects.create(
                name=name,
                master=request.user
            )
            Membership.objects.create(
                campaign=campaign,
                user=request.user,
                role=Membership.Role.MASTER
            )
        return redirect('core:campaign_detail', pk=campaign.pk)
    return render(request, 'core/campaign_create.html')


@login_required
def campaign_detail(request, pk):
    campaign = get_object_or_404(
        Campaign.objects.filter(memberships__user=request.user).distinct(),
        pk=pk,
    )
    membership = Membership.objects.get(campaign=campaign, user=request.user)
    return render(
        request,
        'core/campaign_detail.html',
        {'campaign': campaign, 'membership': membership},
    )
