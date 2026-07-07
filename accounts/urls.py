from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import register
from .views import profile
from .views import Agentfile
from .views import Agentupdate
from .views import agent_list
from .views import agent_dashboard
from .views import public_agent_profile
urlpatterns = [
    path("public-agent-profile/<int:id>/",public_agent_profile, name='public_agent_profile'),
    path("agent-dashboard/",agent_dashboard, name="agent_dashboard"),
    path('agents/', agent_list, name='agent_list'),
    path('agentupdate/', Agentupdate, name='Agentupdate'),
    path('agentprofile/', Agentfile, name='Agentfile'),
    path('profile/', profile, name='profile'),
    path('register/', register, name='register'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
]