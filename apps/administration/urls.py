from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path("dashboard/",                      views.DashboardView.as_view(),            name="admin-dashboard"),

    # Gestion utilisateurs
    path("roles/",                          views.RoleListView.as_view(),           name="admin-roles"),
    path("users/",                          views.UserListView.as_view(),             name="admin-users"),
    path("users/<int:pk>/",                 views.UserDetailAdminView.as_view(),      name="admin-user-detail"),
    path("users/<int:pk>/toggle-block/",    views.ToggleUserBlockView.as_view(),      name="admin-toggle-block"),
    path("doctors/<int:pk>/verify/",        views.VerifyDoctorView.as_view(),         name="admin-verify-doctor"),

    # Modération
    path("reviews/reported/",               views.ReportedReviewListView.as_view(),   name="admin-reported-reviews"),
    path("reviews/<int:pk>/delete/",        views.DeleteReviewView.as_view(),         name="admin-delete-review"),

    # Alertes épidémiques
    path("epidemic-alerts/create/",         views.CreateEpidemicAlertView.as_view(),  name="admin-alert-create"),
    path("epidemic-alerts/<int:pk>/close/", views.CloseEpidemicAlertView.as_view(),   name="admin-alert-close"),

    # Paramètres
    path("settings/",                       views.AppSettingListView.as_view(),       name="admin-settings"),
    path("settings/<int:pk>/",              views.AppSettingDetailView.as_view(),     name="admin-setting-detail"),

    # Logs
    path("logs/system/",                    views.SystemLogListView.as_view(),        name="admin-system-logs"),
    path("logs/actions/",                   views.AdminActionLogView.as_view(),       name="admin-action-logs"),

    # Statistiques
    path("stats/consultations/",            views.ConsultationStatsView.as_view(),    name="admin-stats-consult"),
    path("stats/revenue/",                  views.RevenueStatsView.as_view(),         name="admin-stats-revenue"),
    path("stats/top-doctors/",              views.TopDoctorsView.as_view(),           name="admin-top-doctors"),
    path("stats/user-growth/",              views.UserGrowthView.as_view(),           name="admin-user-growth"),
]
