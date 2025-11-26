from django import forms


class SearchForm(forms.Form):
    keyword = forms.CharField(label='Palabra clave', max_length=200)
