from django.urls import path
from . import views

urlpatterns = [

    path('', views.landing, name='landing'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('sales-dashboard/', views.sales_dashboard, name='sales_dashboard'),
    
    path( "clients/",views.client_list,name="client_list"),
        
    path("clients/add/",views.add_client,name="add_client"),

    path("clients/edit/<int:id>/",views.edit_client,name="edit_client"),

    path("clients/delete/<int:id>/",views.delete_client,name="delete_client"),

 
# ================= Project =================

    path(
        "projects/",
        views.project_list,
        name="project_list"
    ),

    path(
        "projects/add/",
        views.add_project,
        name="add_project"
    ),

    path(
        "projects/edit/<int:id>/",
        views.edit_project,
        name="edit_project"
    ),

    path(
        "projects/delete/<int:id>/",
        views.delete_project,
        name="delete_project"
    ),
# ================= Contact Messages =================

path(
    "messages/",
    views.contact_list,
    name="contact_list"
),

path(
    "messages/<int:id>/",
    views.contact_detail,
    name="contact_detail"
),

path(
    "messages/delete/<int:id>/",
    views.delete_contact,
    name="delete_contact"
),
# ================= Payment =================

path(
    "payments/",
    views.payment_list,
    name="payment_list"
),

path(
    "payments/add/",
    views.add_payment,
    name="add_payment"
),

path(
    "payments/delete/<int:id>/",
    views.delete_payment,
    name="delete_payment"
),
path(
    "logout/",
    views.logout_view,
    name="logout"
),

path(
    "settings/",
    views.settings_view,
    name="settings"
)


]
