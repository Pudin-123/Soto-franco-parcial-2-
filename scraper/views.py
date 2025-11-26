from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
import requests

from .forms import SearchForm


def search_view(request):
    results = []
    if request.method == 'POST':
        form = SearchForm(request.POST)
        if form.is_valid():
            q = form.cleaned_data['keyword']
            # usar Wikipedia REST summary endpoint
            url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{q}'
            try:
                r = requests.get(url, timeout=5)
                if r.status_code == 200:
                    data = r.json()
                    results.append({'title': data.get('title'), 'extract': data.get('extract')})
                else:
                    results.append({'title': 'No encontrado', 'extract': ''})
            except Exception as e:
                results.append({'title': 'Error', 'extract': str(e)})
            request.session['scraper_results'] = results
            return render(request, 'scraper/results.html', {'results': results, 'query': q})
    else:
        form = SearchForm()
    return render(request, 'scraper/search.html', {'form': form})


def send_results_email(request):
    results = request.session.get('scraper_results')
    if not results:
        return redirect('scraper_search')
    body = '\n\n'.join([f"{r.get('title')}: {r.get('extract')}" for r in results])
    send_mail('Resultados de Scraper', body, settings.DEFAULT_FROM_EMAIL, [settings.DEFAULT_FROM_EMAIL])
    return redirect('scraper_search')
