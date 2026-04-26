"""
URL configuration for template6 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from users.views import index, regiser_user, view_user, activate, block
from admins.views import admin_login, admin_login_check, adminhome,userhome,user_login,user_login_check
def train_view(request):
    from users.train import train as _train
    return _train(request)

def predict_view(request):
    from users.predict import predict as _predict
    return _predict(request)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index,name='index'),
    path('register/', regiser_user,name='register'),
    path('view_user/', view_user,name='view_user'),
    path('activate/<int:user_id>', activate,name='activate'),
    path('block/<int:user_id>', block,name='block'),

    path('admin_login/', admin_login,name='admin_login'),
    path('admin_login_check/', admin_login_check,name='admin_login_check'),
    path('adminhome/', adminhome,name='adminhome'),

    path('user_login/', user_login,name='user_login'),
    path('user_login_check/', user_login_check,name='user_login_check'),
    path('userhome/', userhome,name='userhome'),

    path('train/', train_view, name='train'),
    path('predict/', predict_view, name='predict'),
]
