from django.shortcuts import render,redirect
from users.models import registeruser
from django.contrib import messages

def adminhome(request):
    return render(request, 'admintemplates/adminhome.html')

def admin_login_check(request):
    if request.method == 'POST':
        login_id=request.POST.get('login_id')
        password=request.POST.get('password')
        print(login_id,password)
        if login_id=='admin' and password=='admin':
            return render(request, 'admintemplates/adminhome.html')
        else:
            messages.info(request,'invalid credentials')
            return redirect('admin_login')
    return render(request, 'admintemplates/admin_login.html')

def  admin_login(request):
    return render(request, 'admintemplates/admin_login.html')

def userhome(request):
    return render(request, 'usertemplates/userhome.html')

def user_login(request):
    return render(request, 'usertemplates/userlogin.html')
def user_login_check(request):
    if request.method == 'POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        print(username,password)
        try:
            check=registeruser.objects.get(username=username,password=password)
            print(check.status)
            if check.status=='activated':
                return redirect('userhome')
            else:
                messages.info(request,'user not activated')
                return redirect('user_login')
        except:
            messages.info(request,'invalid credentials')
            return redirect('user_login')
    return render(request, 'admintemplates/userlogin.html')