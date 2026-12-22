from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm,
    PasswordResetForm,
)

from .models import User


class UserRegisterForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].label = "ایمیل"
        self.fields["email"].help_text = "از ایمیلی استفاده کن که به آن دسترسی داری."
        self.fields["email"].widget.attrs.update({"class": "form-control", "placeholder": "name@example.com", "dir": "ltr"})
        self.fields["username"].label = "نام نمایشی (اختیاری)"
        self.fields["username"].help_text = "می‌توانی این بخش را خالی بگذاری."
        self.fields["username"].widget.attrs.update({"class": "form-control", "placeholder": "نامی که دوست داری"})
        self.fields["password1"].label = "رمز عبور"
        self.fields["password1"].help_text = "حداقل ۸ نویسه انتخاب کن؛ از رمزهای رایج یا فقط عددی استفاده نکن."
        self.fields["password2"].label = "تکرار رمز عبور"
        self.fields["password2"].help_text = "برای اطمینان، همان رمز را دوباره وارد کن."
        for name in ("password1", "password2"):
            self.fields[name].widget.attrs.update({"class": "form-control", "autocomplete": "new-password"})

    def clean_username(self):
        username = self.cleaned_data.get("username")
        return username or None


class UserLoginForm(AuthenticationForm):

    username = forms.EmailField(
        label="ایمیل",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "ایمیل خود را وارد کنید",
                "autofocus": True,
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password"].label = "رمز عبور"
        self.fields["password"].widget.attrs.update({"class": "form-control", "placeholder": "رمز عبورت را وارد کن", "autocomplete": "current-password"})


class OTPVerifyForm(forms.Form):

    otp = forms.CharField(
        label="کد تأیید",
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "کد ۶ رقمی را وارد کنید",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
                "autofocus": True,
            }
        ),
    )

    def clean_otp(self):
        otp = self.cleaned_data.get("otp")

        if not otp.isdigit():
            raise forms.ValidationError("کد باید شمال اعداد باشد")

        return otp


class UserResetPassword(PasswordResetForm):
    email = forms.EmailField(
        label="ایمیل",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "name@example.com", "dir": "ltr", "autocomplete": "email"}),
    )
