from django.urls import path
from .views import (
    UserLoginView,
    UserLogoutView,
    UserCreateView,
    email_verification,
    UserProfileUpdateView,
    UserPasswordResetView,
    UserPasswordResetDoneView,
    UserPasswordResetConfirmView,
    UserPasswordResetCompleteView,
    UserListView,      # ← добавить
    block_user,        # ← добавить
    unblock_user,      # ← добавить
)

app_name = "users"

urlpatterns = [
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("register/", UserCreateView.as_view(), name="register"),
    path("email_confirm/<str:token>/", email_verification, name="email_confirm"),
    path("profile/", UserProfileUpdateView.as_view(), name="profile"),
    path("password_reset/", UserPasswordResetView.as_view(), name="password_reset"),
    path("password_reset/done/", UserPasswordResetDoneView.as_view(), name="password_reset_done"),
    path("password_reset/<uidb64>/<token>/", UserPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("password_reset/complete/", UserPasswordResetCompleteView.as_view(), name="password_reset_complete"),

    # ← эти три строки обязательно должны быть
    path("list/", UserListView.as_view(), name="user_list"),
    path("<int:pk>/block/", block_user, name="block_user"),
    path("<int:pk>/unblock/", unblock_user, name="unblock_user"),
]