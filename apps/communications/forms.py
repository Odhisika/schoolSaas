from django import forms

from apps.classes.models import Class

from .models import Announcement


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'message', 'audience', 'class_assigned', 'delivery_channel', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'message': forms.Textarea(attrs={'class': 'w-full px-4 py-2 border rounded-lg', 'rows': 4}),
            'audience': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'class_assigned': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'delivery_channel': forms.Select(attrs={'class': 'w-full px-4 py-2 border rounded-lg'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'rounded border-gray-300'}),
        }

    def __init__(self, *args, **kwargs):
        school = kwargs.pop('school', None)
        super().__init__(*args, **kwargs)
        self.fields['class_assigned'].required = False
        if school:
            self.fields['class_assigned'].queryset = Class.objects.filter(school=school, is_active=True)
