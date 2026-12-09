import re

from django import forms

from .models import Order

# Characters allowed in an institution name besides letters (any language), digits and spaces.
INST_NAME_SYMBOLS = ".,'’&()-/"
INST_NAME_MAX_LENGTH = 150
INST_NAME_MIN_LETTERS = 2
# Same rule for the browser (HTML pattern attribute, which uses the JavaScript "v" regex flag).
INST_NAME_HTML_PATTERN = r"[\p{L}\p{N} .,'’&\(\)\/\-]+"


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['inst_name', 'amount_requested']
        widgets = {
            'inst_name': forms.TextInput(attrs={
                'class': 'form-control',
                'required': 'true',
                'maxlength': INST_NAME_MAX_LENGTH,
                'pattern': INST_NAME_HTML_PATTERN,
                'title': f"Letters, numbers, spaces and {' '.join(INST_NAME_SYMBOLS)} only",
            }),
            'amount_requested': forms.NumberInput(attrs={'min': '1', 'max': '2000', 'class': 'form-control'}),
            }

    def clean_inst_name(self):
        name = re.sub(r'\s+', ' ', self.cleaned_data['inst_name']).strip()
        if len(name) > INST_NAME_MAX_LENGTH:
            raise forms.ValidationError(f'Institution name must be {INST_NAME_MAX_LENGTH} characters or fewer.')
        if any(not (ch.isalpha() or ch.isdigit() or ch == ' ' or ch in INST_NAME_SYMBOLS) for ch in name):
            raise forms.ValidationError(
                f"Institution name may only contain letters, numbers, spaces and {' '.join(INST_NAME_SYMBOLS)}")
        if sum(ch.isalpha() for ch in name) < INST_NAME_MIN_LETTERS:
            raise forms.ValidationError('Please enter your institution name.')
        return name


class OrderRetrieveForm(forms.Form):
    order_id = forms.CharField(label="Code",
                               max_length=6,
                               widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: HONQLA'}))
