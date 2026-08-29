import csv
import json

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth

from .models import Campaign, Message, Post
from .forms import CampaignForm, MessageForm, PostForm


@login_required
def campaign_list(request):
    campaigns = Campaign.objects.all()

    status = request.GET.get('status')
    if status:
        campaigns = campaigns.filter(status=status)

    query = request.GET.get('q')
    if query:
        campaigns = campaigns.filter(name__icontains=query)

    stats = {
        'total': Campaign.objects.count(),
        'active': Campaign.objects.filter(status='ACTIVE').count(),
        'completed': Campaign.objects.filter(status='COMPLETED').count(),
        'total_budget': Campaign.objects.aggregate(total=Sum('budget'))['total'] or 0,
    }

    status_rows = Campaign.objects.values('status').annotate(count=Count('id'))
    status_dict = dict(Campaign.STATUS_CHOICES)
    status_labels = [status_dict.get(r['status'], r['status']) for r in status_rows]
    status_data = [r['count'] for r in status_rows]

    channel_rows = Campaign.objects.values('channel').annotate(total=Sum('budget'), count=Count('id'))
    channel_dict = dict(Campaign.CHANNEL_CHOICES)
    channel_labels = [channel_dict.get(r['channel'], r['channel']) for r in channel_rows]
    channel_data = [float(r['total'] or 0) for r in channel_rows]

    context = {
        'campaigns': campaigns,
        'status_choices': Campaign.STATUS_CHOICES,
        'selected_status': status or '',
        'query': query or '',
        'stats': stats,
        'status_labels_json': json.dumps(status_labels),
        'status_data_json': json.dumps(status_data),
        'channel_labels_json': json.dumps(channel_labels),
        'channel_data_json': json.dumps(channel_data),
    }
    return render(request, 'campaigns/campaign_list.html', context)


@login_required
def campaign_detail(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    return render(request, 'campaigns/campaign_detail.html', {'campaign': campaign})


@login_required
def campaign_create(request):
    if request.method == 'POST':
        form = CampaignForm(request.POST)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.created_by = request.user
            campaign.save()
            messages.success(request, f'Campaign "{campaign.name}" was created successfully.')
            return redirect('campaign_detail', pk=campaign.pk)
    else:
        form = CampaignForm()

    return render(request, 'campaigns/campaign_form.html', {'form': form, 'title': 'Create Campaign'})


@login_required
def campaign_update(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)

    if request.method == 'POST':
        form = CampaignForm(request.POST, instance=campaign)
        if form.is_valid():
            form.save()
            messages.success(request, f'Campaign "{campaign.name}" was updated successfully.')
            return redirect('campaign_detail', pk=campaign.pk)
    else:
        form = CampaignForm(instance=campaign)

    return render(request, 'campaigns/campaign_form.html', {'form': form, 'title': 'Update Campaign'})


@login_required
def campaign_delete(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)

    if request.method == 'POST':
        name = campaign.name
        campaign.delete()
        messages.success(request, f'Campaign "{name}" was deleted.')
        return redirect('campaign_list')

    return render(request, 'campaigns/campaign_confirm_delete.html', {'campaign': campaign})


@login_required
def messages_view(request):
    if request.method == 'POST':
        form = MessageForm(request.POST, user=request.user)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.sender = request.user
            msg.save()
            messages.success(request, f'Message sent to {msg.recipient.username}.')
            return redirect('messages')
    else:
        form = MessageForm(user=request.user)

    inbox = Message.objects.filter(recipient=request.user)
    sent = Message.objects.filter(sender=request.user)

    return render(request, 'campaigns/messages.html', {'form': form, 'inbox': inbox, 'sent': sent})


@login_required
def analytics_view(request):
    monthly_rows = (
        Campaign.objects.annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    month_labels = [r['month'].strftime('%b %Y') for r in monthly_rows if r['month']]
    month_data = [r['count'] for r in monthly_rows if r['month']]

    channel_rows = Campaign.objects.values('channel').annotate(total=Sum('budget'), count=Count('id'))
    channel_dict = dict(Campaign.CHANNEL_CHOICES)
    channel_labels = [channel_dict.get(r['channel'], r['channel']) for r in channel_rows]
    channel_data = [float(r['total'] or 0) for r in channel_rows]

    top_campaigns = Campaign.objects.order_by('-budget')[:5]

    context = {
        'month_labels_json': json.dumps(month_labels),
        'month_data_json': json.dumps(month_data),
        'channel_labels_json': json.dumps(channel_labels),
        'channel_data_json': json.dumps(channel_data),
        'top_campaigns': top_campaigns,
    }
    return render(request, 'campaigns/analytics.html', context)


@login_required
def reports_view(request):
    channel_dict = dict(Campaign.CHANNEL_CHOICES)
    status_dict = dict(Campaign.STATUS_CHOICES)

    channel_rows = Campaign.objects.values('channel').annotate(total=Sum('budget'), count=Count('id'))
    channel_summary = [
        {'name': channel_dict.get(r['channel'], r['channel']), 'count': r['count'], 'total': r['total'] or 0}
        for r in channel_rows
    ]

    status_rows = Campaign.objects.values('status').annotate(total=Sum('budget'), count=Count('id'))
    status_summary = [
        {'name': status_dict.get(r['status'], r['status']), 'count': r['count'], 'total': r['total'] or 0}
        for r in status_rows
    ]

    campaigns = Campaign.objects.all()

    return render(request, 'campaigns/reports.html', {
        'channel_summary': channel_summary,
        'status_summary': status_summary,
        'campaigns': campaigns,
    })


@login_required
def reports_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="campaign_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Name', 'Channel', 'Status', 'Budget', 'Start Date', 'End Date'])
    for c in Campaign.objects.all():
        writer.writerow([c.name, c.get_channel_display(), c.get_status_display(), c.budget, c.start_date, c.end_date])
    return response


@login_required
def settings_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was updated successfully.')
            return redirect('settings')
    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'campaigns/settings.html', {'form': form})


@login_required
def posts_list(request):
    posts = Post.objects.select_related('campaign').all()
    return render(request, 'campaigns/posts_list.html', {'posts': posts})


@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.created_by = request.user
            post.save()
            messages.success(request, 'Post created successfully.')
            return redirect('posts')
    else:
        form = PostForm()
    return render(request, 'campaigns/post_form.html', {'form': form, 'title': 'Create Post'})


@login_required
def post_update(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated successfully.')
            return redirect('posts')
    else:
        form = PostForm(instance=post)
    return render(request, 'campaigns/post_form.html', {'form': form, 'title': 'Update Post'})


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
        return redirect('posts')
    return render(request, 'campaigns/post_confirm_delete.html', {'post': post})


@login_required
def placeholder(request, title):
    return render(request, 'campaigns/placeholder.html', {'title': title})