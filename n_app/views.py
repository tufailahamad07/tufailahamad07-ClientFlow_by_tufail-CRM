from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.db.models import Sum, Q
from django.core.paginator import Paginator
from django.utils import timezone
from functools import wraps

from .models import (
    User,
    Client,
    Project,
    Payment,
    Contact
)

from .forms import (
    ContactForm,
    ClientForm,
    ProjectForm,
    PaymentForm
)


# =====================================================
# ROLE BASED DECORATORS
# =====================================================

def admin_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect("login")

        if request.user.role != "admin":

            return HttpResponseForbidden(
                "Access Denied"
            )

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper


def sales_required(view_func):

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:

            return redirect("login")

        if request.user.role != "sales":

            return HttpResponseForbidden(
                "Access Denied"
            )

        return view_func(
            request,
            *args,
            **kwargs
        )

    return wrapper


# =====================================================
# AUTHENTICATION
# =====================================================


def login_view(request):

    if request.user.is_authenticated:

        if request.user.role == "admin":

            return redirect("admin_dashboard")

        return redirect("sales_dashboard")

    if request.method == "POST":

        username = request.POST.get("username")

        password = request.POST.get("password")

        user = authenticate(

            request,

            username=username,

            password=password

        )

        if user is not None:

            login(request, user)

            messages.success(

                request,

                f"Welcome {user.username}"

            )

            if user.role == "admin":

                return redirect("admin_dashboard")

            return redirect("sales_dashboard")

        messages.error(

            request,

            "Invalid Username or Password."

        )

    return render(

        request,

        "login.html"

    )

@admin_required
def settings_view(request):

    return render(

        request,

        "settings/settings.html"

    )


def signup_view(request):

    role = request.GET.get("role", "sales")

    if request.method == "POST":

        role = request.POST.get("role", role)

        username = request.POST.get("username")

        email = request.POST.get("email")

        phone = request.POST.get("phone")

        password = request.POST.get("password")

        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:

            messages.error(
                request,
                "Passwords do not match."
            )

            return redirect(f"/signup/?role={role}")

        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                "Username already exists."
            )

            return redirect(f"/signup/?role={role}")

        if User.objects.filter(email=email).exists():

            messages.error(
                request,
                "Email already exists."
            )

            return redirect(f"/signup/?role={role}")

        User.objects.create_user(

            username=username,

            email=email,

            phone=phone,

            password=password,

            role=role

        )

        messages.success(

            request,

            f"{role.title()} account created successfully."

        )

        return redirect("settings")

    return render(

        request,

        "signup.html",

        {

            "role": role

        }

    )


def logout_view(request):

    logout(request)

    return redirect("login")
# =====================================================
# ROLE DECORATORS
# ====================================================


def contact(request):

    if request.method == "POST":

        form = ContactForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your message has been sent successfully."
            )

            return redirect("contact")

    else:

        form = ContactForm()

    return render(
        request,
        "contact.html",
        {
            "form": form
        }
    )
# ==========================================
# Contact Messages (Admin)
# ==========================================

@admin_required
def contact_list(request):

    search = request.GET.get("search", "")

    contacts = Contact.objects.order_by("-created_at")

    if search:

        contacts = contacts.filter(

            full_name__icontains=search

        )

    return render(

        request,

        "contact_list.html",

        {

            "contacts": contacts,

            "search": search

        }

    )
# =====================================================
# PUBLIC PAGES
# =====================================================

def landing(request):

    return render(

        request,

        "landing.html"

    )


def about(request):

    return render(

        request,

        "about.html"

    )


def contact(request):

    if request.method == "POST":

        form = ContactForm(

            request.POST

        )

        if form.is_valid():

            form.save()

            messages.success(

                request,

                "Your message has been sent successfully."

            )

            return redirect(

                "contact"

            )

    else:

        form = ContactForm()

    return render(

        request,

        "contact.html",

        {

            "form": form

        }

    )


# =====================================================
# DASHBOARDS
# =====================================================

@admin_required
def admin_dashboard(request):

    total_clients = Client.objects.count()

    total_projects = Project.objects.count()

    total_payments = Payment.objects.count()

    total_contacts = Contact.objects.count()

    total_revenue = Payment.objects.filter(

        status="Paid"

    ).aggregate(

        total=Sum("amount")

    )["total"] or 0

    running_projects = Project.objects.filter(

        status="Running"

    ).count()

    completed_projects = Project.objects.filter(

        status="Completed"

    ).count()

    pending_projects = Project.objects.filter(

        status="Pending"

    ).count()

    cancelled_projects = Project.objects.filter(

        status="Cancelled"

    ).count()

    pending_payments = Payment.objects.filter(

        status="Pending"

    ).count()

    recent_clients = Client.objects.order_by(

        "-created_at"

    )[:5]

    recent_projects = Project.objects.select_related(

        "client"

    ).order_by(

        "-created_at"

    )[:5]

    recent_payments = Payment.objects.select_related(

        "project"

    ).order_by(

        "-payment_date"

    )[:5]

    recent_messages = Contact.objects.order_by(

        "-created_at"

    )[:5]

    today = timezone.now().date()

    upcoming_projects = Project.objects.filter(

        deadline__gte=today

    ).order_by(

        "deadline"

    )[:5]

    context = {

        "total_clients": total_clients,

        "total_projects": total_projects,

        "total_payments": total_payments,

        "total_contacts": total_contacts,

        "total_revenue": total_revenue,

        "running_projects": running_projects,

        "completed_projects": completed_projects,

        "pending_projects": pending_projects,

        "cancelled_projects": cancelled_projects,

        "pending_payments": pending_payments,

        "recent_clients": recent_clients,

        "recent_projects": recent_projects,

        "recent_payments": recent_payments,

        "recent_messages": recent_messages,

        "upcoming_projects": upcoming_projects,

    }

    return render(

        request,

        "admin_dashboard.html",

        context

    )


from django.db.models import Count



# def sales_dashboard(request):

#     # total_clients = Client.objects.filter(
#     #     assigned_to=request.user
#     # ).count()
#     total_clients = Client.objects.count()

#     running_projects = Project.objects.filter(
#         # created_by=request.user,
#         status="Running"
#     ).count()

#     completed_projects = Project.objects.filter(
#         # created_by=request.user,
#         status="Completed"
#     ).count()
    

#     pending_projects = Project.objects.filter(
#         # created_by=request.user,
#         status="Pending"
#     ).count()

#     recent_clients = Client.objects.filter(
#         # assigned_to=request.user
#     ).order_by("-created_at")[:5]

#     recent_projects = Project.objects.filter(
#         # created_by=request.user
#     ).select_related(
#         "client"
#     ).order_by("-created_at")[:5]

#     context = {

#         "total_clients": total_clients,

#         "running_projects": running_projects,

#         "completed_projects": completed_projects,

#         "pending_projects": pending_projects,

#         "recent_clients": recent_clients,

#         "recent_projects": recent_projects,

#     }

#     return render(

#         request,

#         "sales_dashboard.html",

#         context

#     )



@sales_required
def sales_dashboard(request):

    total_clients = Client.objects.filter(
        assigned_to=request.user
    ).count()

    running_projects = Project.objects.filter(
        client__assigned_to=request.user,
         status="Running"
    ).count()

    completed_projects = Project.objects.filter(
        client__assigned_to=request.user,
        status="Completed"
    ).count()

    pending_projects = Project.objects.filter(
        client__assigned_to=request.user,
        status="Pending"
    ).count()

    recent_clients = Client.objects.filter(
        assigned_to=request.user
    ).order_by("-created_at")[:5]

    recent_projects = Project.objects.filter(
        client__assigned_to=request.user
    ).select_related(
        "client"
    ).order_by("-created_at")[:5]

    context = {

        "total_clients": total_clients,

        "running_projects": running_projects,

        "completed_projects": completed_projects,

        "pending_projects": pending_projects,

        "recent_clients": recent_clients,

        "recent_projects": recent_projects,

    }

    return render(
        request,
        "sales_dashboard.html",
        context
    )

# ==========================================
# Contact Detail
# ==========================================

# @admin_required
def contact_detail(request, id):

    contact = get_object_or_404(

        Contact,

        id=id

    )

    if not contact.is_read:

        contact.is_read = True

        contact.save()

    return render(

        request,

        "contact_detail.html",

        {

            "contact": contact

        }

    )


# ==========================================
# Delete Contact
# ==========================================

@admin_required
def delete_contact(request, id):

    contact = get_object_or_404(

        Contact,

        id=id

    )

    if request.method == "POST":

        contact.delete()

        messages.success(

            request,

            "Message deleted successfully."

        )

        return redirect("contact_list")

    return render(

        request,

        "delete_contact.html",

        {

            "contact": contact

        }

    )








from django.db.models import Sum




# def client_list(request):

#     search = request.GET.get("search", "")

#     clients = Client.objects.all().order_by("-created_at")

#     if search:

#         clients = clients.filter(

#             Q(client_name__icontains=search) |

#             Q(email__icontains=search) |

#             Q(phone__icontains=search)

#         )

#     paginator = Paginator(clients, 10)

#     page = request.GET.get("page")

#     clients = paginator.get_page(page)

#     context = {

#         "clients": clients,

#         "search": search,

#     }

#     return render(
#         request,
#         "client_list.html",
#         context
#     )

def client_list(request):

    if not request.user.is_authenticated:

        return redirect("login")

    search = request.GET.get("search", "")

    if request.user.role == "admin":

        clients = Client.objects.all()

    else:

        clients = Client.objects.filter(

            assigned_to=request.user

        )

    clients = clients.order_by("-created_at")

    if search:

        clients = clients.filter(

            Q(client_name__icontains=search) |

            Q(email__icontains=search) |

            Q(phone__icontains=search)

        )

    paginator = Paginator(

        clients,

        10

    )

    page = request.GET.get("page")

    clients = paginator.get_page(page)

    return render(

        request,

        "client_list.html",

        {

            "clients": clients,

            "search": search

        }

    )


# @admin_required
def add_client(request):

    if not request.user.is_authenticated:

        return redirect("login")

    if request.method == "POST":

        form = ClientForm(

            request.POST,

            user=request.user

        )

        if form.is_valid():

            client = form.save(commit=False)

            client.created_by = request.user

            if request.user.role == "sales":

                client.assigned_to = request.user

            client.save()

            messages.success(

                request,

                "Client added successfully."

            )

            return redirect("client_list")

    else:

        form = ClientForm(

            user=request.user

        )

    return render(

        request,

        "add_client.html",

        {

            "form": form

        }

    )
@admin_required
def edit_client(request, id):

    client = get_object_or_404(Client, id=id)

    if request.method == "POST":

        form = ClientForm(

            request.POST,

            instance=client

        )

        if form.is_valid():

            form.save()

            messages.success(

                request,

                "Client updated successfully."

            )

            return redirect("client_list")

    else:

        form = ClientForm(

            instance=client

        )

    return render(

        request,

        "edit_client.html",

        {

            "form": form,

            "client": client

        }

    )




def delete_client(request, id):

    client = get_object_or_404(
        Client,
        id=id
    )

    if request.method == "POST":

        client.delete()

        messages.success(
            request,
            "Client deleted successfully."
        )

        return redirect("client_list")

    return render(  request, "delete_client.html", {"client": client } )


# ==========================================
# Project List
# ==========================================

# @admin_required
# def project_list(request):

#     search = request.GET.get("search") or ""

#     projects = Project.objects.select_related(
#         "client",
#         "created_by"
#     ).order_by("-created_at")

#     if search:

#         projects = projects.filter(
#             project_name__icontains=search
#         )

#     context = {

#         "projects": projects,

#         "search": search

#     }

#     return render(
#         request,
#         "project/project_list.html",
#         context
#     )
def project_list(request):

    if not request.user.is_authenticated:

        return redirect("login")

    search = request.GET.get("search", "")

    if request.user.role == "admin":

        projects = Project.objects.select_related(

            "client",

            "created_by"
    
        )

    else:

        projects = Project.objects.filter(

            client__assigned_to=request.user

        ).select_related(

            "client"

        )

    projects = projects.order_by(

        "-created_at"

    )

    if search:

        projects = projects.filter(

            project_name__icontains=search

        )

    return render(

        request,

        "project/project_list.html",

        {

            "projects": projects,

            "search": search

        }

    )

# ==========================================
# Add Project
# ==========================================

@admin_required
def add_project(request):

    if request.method == "POST":

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)

            project.created_by = request.user

            project.save()

            messages.success(
                request,
                "Project added successfully."
            )

            return redirect("project_list")

    else:

        form = ProjectForm()

    return render(

        request,

        "project/add_project.html",

        {

            "form": form

        }

    )


# ==========================================
# Edit Project
# ==========================================

@admin_required
def edit_project(request, id):

    project = get_object_or_404(

        Project,

        id=id

    )

    if request.method == "POST":

        form = ProjectForm(

            request.POST,

            instance=project

        )

        if form.is_valid():

            form.save()

            messages.success(

                request,

                "Project updated successfully."

            )

            return redirect("project_list")

    else:

        form = ProjectForm(

            instance=project

        )

    return render(

        request,

        "project/edit_project.html",

        {

            "form": form,

            "project": project

        }

    )


# ==========================================
# Delete Project
# ==========================================

@admin_required
def delete_project(request, id):

    project = get_object_or_404(

        Project,

        id=id

    )

    if request.method == "POST":

        project.delete()

        messages.success(

            request,

            "Project deleted successfully."

        )

        return redirect("project_list")

    return render(

        request,

        "project/delete_project.html",

        {

            "project": project

        }

    )
    # views.py

# ==========================================
# Payment List
# ==========================================

# @admin_required
def payment_list(request):

    search = request.GET.get("search", "")

    payments = Payment.objects.select_related(
        "project"
    ).order_by("-payment_date")

    if search:

        payments = payments.filter(

            project__project_name__icontains=search

        )

    return render(

        request,

        "payments/payment_list.html",

        {

            "payments": payments,

            "search": search

        }

    )


# ==========================================
# Add Payment
# ==========================================

@admin_required
def add_payment(request):

    if request.method == "POST":

        form = PaymentForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(

                request,

                "Payment added successfully."

            )

            return redirect("payment_list")

    else:

        form = PaymentForm()

    return render(

        request,

        "payments/add_payment.html",

        {

            "form": form

        }

    )


# ==========================================
# Delete Payment
# ==========================================

@admin_required
def delete_payment(request, id):

    payment = get_object_or_404(

        Payment,

        id=id

    )

    if request.method == "POST":

        payment.delete()

        messages.success(

            request,

            "Payment deleted successfully."

        )

        return redirect("payment_list")

    return render(

        request,

        "payments/delete_payment.html",

        {

            "payment": payment

        }

    )