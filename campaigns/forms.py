from django import forms
from django.contrib.auth.models import User
from .models import Campaign, Message, Post


class CampaignForm(forms.ModelForm):
    class Meta:
        model = Campaign
        fields = [
            'name', 'description', 'channel', 'status',
            'budget', 'target_audience', 'start_date', 'end_date',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')
        if start and end and end < start:
            raise forms.ValidationError("End date cannot be before start date.")
        return cleaned_data


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['recipient', 'body']
        widgets = {'body': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Type your message...'})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['recipient'].queryset = User.objects.exclude(pk=user.pk)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['campaign', 'caption', 'platform', 'scheduled_date', 'status']
        widgets = {
            'caption': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write the post caption...'}),
            'scheduled_date': forms.DateInput(attrs={'type': 'date'}),
        }