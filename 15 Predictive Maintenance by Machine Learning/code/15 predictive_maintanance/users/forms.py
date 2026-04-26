from django import forms
from .models import registeruser
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError

class RegisterUserForm(forms.ModelForm):
    # Validators
    username_validator = RegexValidator(
        regex=r'^[a-zA-Z0-9_]{4,50}$',
        message="Username must be 4-50 characters long and contain only letters, numbers, and underscores."
    )
    phone_validator = RegexValidator(
        regex=r'^\d{10}$',
        message="Phone number must be exactly 10 digits."
    )
    email_validator = RegexValidator(
        regex=r'^[\w\.-]+@[\w\.-]+\.\w{2,4}$',
        message="Enter a valid email address."
    )
    password_validator = RegexValidator(
        regex=r'^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$',
        message="Password must contain at least 8 characters, one letter, one number, and one special character."
    )

    # Form Fields
    name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name'}),
        label="Full Name"
    )
    username = forms.CharField(
        max_length=50,
        required=True,
        validators=[username_validator],
        widget=forms.TextInput(attrs={'placeholder': 'Enter a unique username'}),
        label="Username"
    )
    password = forms.CharField(
        max_length=50,
        required=True,
        validators=[password_validator],
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter a secure password'}),
        label="Password"
    )
    conformpassword = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm your password'}),
        label="Confirm Password"
    )
    phoneno = forms.CharField(
        max_length=10,
        required=True,
        validators=[phone_validator],
        widget=forms.TextInput(attrs={'placeholder': 'Enter your 10-digit phone number'}),
        label="Phone Number"
    )
    email = forms.EmailField(
        max_length=50,
        required=True,
        validators=[email_validator],
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your email address'}),
        label="Email"
    )
    address = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your address'}),
        label="Address"
    )
    status = forms.CharField(
        max_length=50,
        required=False,
        initial="waiting",
        widget=forms.HiddenInput(),
        label="Status"
    )

    class Meta:
        model = registeruser
        fields = ['name', 'username', 'password', 'conformpassword', 'phoneno', 'email', 'address', 'status']

    # Custom Validation for Matching Passwords
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        conformpassword = cleaned_data.get("conformpassword")

        if password and conformpassword and password != conformpassword:
            raise ValidationError("Passwords do not match.")

        return cleaned_data
