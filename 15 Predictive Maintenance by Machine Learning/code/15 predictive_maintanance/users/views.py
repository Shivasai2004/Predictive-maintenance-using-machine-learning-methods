from django.shortcuts import render

from users.models import registeruser
from users.forms import RegisterUserForm

def index(request):
    return render(request, 'index.html')

def regiser_user(request):
    if request.method == 'POST':
        form = RegisterUserForm(request.POST)
        if form.is_valid():
            form.save()
            form = RegisterUserForm()
            return render(request, 'register.html', {'form': form})
    else:
        form = RegisterUserForm()
    return render(request, 'register.html', {'form': form})

def view_user(request):
    users = registeruser.objects.all()
    return render(request, 'view_user.html', {'users': users})

def activate(request, user_id):
    check_user = registeruser.objects.get(id=user_id)
    check_user.status = "activated"
    check_user.save()
    return view_user(request)

def block(request, user_id):
    check_user = registeruser.objects.get(id=user_id)
    check_user.status = "waiting"
    check_user.save()
    return view_user(request)