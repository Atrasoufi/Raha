
from django import forms

from .models import UserNotificationSettings, NotificationPreference


class UserNotificationSettingsForm(forms.ModelForm):

    class Meta:
        model = UserNotificationSettings
        fields = ["is_enabled", "timezone"]
        labels = {"is_enabled": "فعال بودن یادآورها", "timezone": "منطقه زمانی"}


class NotificationPreferenceForm(forms.ModelForm):

    class Meta:
        model = NotificationPreference
        fields = ["is_enabled", "notification_time"]
        labels = {"is_enabled": "این یادآور فعال باشد", "notification_time": "زمان یادآوری"}
        widgets = {
            "notification_time": forms.TimeInput(
                attrs={"type": "time"}
            ),
        }
