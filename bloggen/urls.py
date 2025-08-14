from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns=[
    path('',views.homescreen, name="home"),
    path('bloghistory/', views.bloghistory, name="bloghistory"),
    path('blogdetails/', views.blogdetails, name="blogdetails"),   
    
    path('generate-blog/', views.generate_blog, name="generate-blog"),
    
    path('login/', views.userlogin, name="login"),
    path('register/', views.userregister, name="register"),
    path('logout/', views.userlogout, name="logout")
]

urlpatterns += static(settings.MEDIA_URL , document_root= settings.MEDIA_ROOT)