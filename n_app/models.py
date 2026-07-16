from django.db import models
from django.contrib.auth.models import AbstractUser


# ===========================
# User Model
# ===========================

class User(AbstractUser):

    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("sales", "Sales Person"),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="sales"
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.username


# ===========================
# Client Model
# ===========================

class Client(models.Model):

    STATUS = (
        ("New", "New"),
        ("Contacted", "Contacted"),
        ("Qualified", "Qualified"),
        ("Proposal Sent", "Proposal Sent"),
        ("Won", "Won"),
        ("Lost", "Lost"),
    )

    client_name = models.CharField(max_length=100)

    email = models.EmailField(unique=True)

    phone = models.CharField(max_length=15)

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="New"
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_clients"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_clients"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.client_name
    
# ===========================
# Project Model
# ===========================

class Project(models.Model):

    STATUS = (
        ("Pending", "Pending"),
        ("Running", "Running"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    )

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name="projects"
    )

    project_name = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    package_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    start_date = models.DateField()

    deadline = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_projects"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )
    @property
    def total_paid(self):

      return sum(
        payment.amount for payment in self.payments.all()
    )


    @property
    def remaining_amount(self):

        return self.package_amount - self.total_paid
    

    def __str__(self):

        return self.project_name
# ===========================
# Payment Model
# ===========================

class Payment(models.Model):

    PAYMENT_STATUS = (
        ("Pending", "Pending"),
        ("Paid", "Paid"),
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_date = models.DateField()

    payment_method = models.CharField(
        max_length=50,
        default="Cash"
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="Pending"
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return f"{self.project.project_name} - ₹{self.amount}"
    # ===========================
# Contact Model
# ===========================

class Contact(models.Model):

    full_name = models.CharField(max_length=100)

    email = models.EmailField()

    subject = models.CharField(max_length=200)

    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.full_name