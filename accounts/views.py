from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import EmailMessage
from django.conf import settings
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator

from .forms import RegistrationForm
from django.contrib.auth import get_user_model


User = get_user_model()


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # create inactive user until email confirmation
            user = form.save(commit=False)
            user.is_active = False
            user.save()

            # build activation link
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            activation_path = reverse('activate', kwargs={'uidb64': uid, 'token': token})
            activation_url = request.build_absolute_uri(activation_path)

            subject = 'Activa tu cuenta'
            body = f'Hola {user.username},\n\nGracias por registrarte. Por favor activa tu cuenta visitando el siguiente enlace:\n{activation_url}\n\nSi no solicitaste esto, ignora este email.'

            email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [user.email])
            email.send()

            return render(request, 'accounts/activation_sent.html')
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return render(request, 'accounts/activation_complete.html')
    else:
        return render(request, 'accounts/activation_invalid.html')
