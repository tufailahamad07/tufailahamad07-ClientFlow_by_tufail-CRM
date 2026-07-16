from django import forms

from .models import Contact, Client,Project,Payment


class ContactForm(forms.ModelForm):

    class Meta:

        model = Contact

        fields = "__all__"

        widgets = {

            "full_name": forms.TextInput(

                attrs={

                    "class":"form-control",

                    "placeholder":"Full Name"

                }

            ),

            "email": forms.EmailInput(

                attrs={

                    "class":"form-control",

                    "placeholder":"Email Address"

                }

            ),

            "subject": forms.TextInput(

                attrs={

                    "class":"form-control",

                    "placeholder":"Subject"

                }

            ),

            "message": forms.Textarea(

                attrs={

                    "class":"form-control",

                    "placeholder":"Your Message",

                    "rows":5

                }

            )

        }


class ClientForm(forms.ModelForm):

    class Meta:

        model = Client

        fields = [

            "client_name",

            "email",

            "phone",

            "status",

            "assigned_to",

        ]

        widgets = {

            "client_name": forms.TextInput(

                attrs={

                    "placeholder": "Client Name"

                }

            ),

            "email": forms.EmailInput(

                attrs={

                    "placeholder": "Email"

                }

            ),

            "phone": forms.TextInput(

                attrs={

                    "placeholder": "Phone Number"

                }

            ),

        }

    def __init__(self, *args, **kwargs):

        user = kwargs.pop("user", None)

        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

        if user and user.role == "sales":

            self.fields.pop("assigned_to")

class ProjectForm(forms.ModelForm):

    class Meta:

        model = Project

        fields = [

            "project_name",

            "client",

            "description",

            "package_amount",

            "start_date",

            "deadline",

            "status",

        ]

        widgets = {

            "project_name": forms.TextInput(

                attrs={

                    "placeholder":"Project Name"

                }

            ),

            "description": forms.Textarea(

                attrs={

                    "rows":5,

                    "placeholder":"Project Description"

                }

            ),

            "package_amount": forms.NumberInput(

                attrs={

                    "placeholder":"Package Amount"

                }

            ),

            "start_date": forms.DateInput(

                attrs={

                    "type":"date"

                }

            ),

            "deadline": forms.DateInput(

                attrs={

                    "type":"date"

                }

            ),

        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
             field.widget.attrs["class"] = "form-control"
# ==========================================
# Payment Form
# ==========================================

class PaymentForm(forms.ModelForm):

    class Meta:

        model = Payment

        fields = [

            "project",

            "amount",

            "payment_date",

            "payment_method",

            "status",

            "remarks",

        ]

        widgets = {

            "project": forms.Select(

                attrs={

                    "class": "form-control"

                }

            ),

            "amount": forms.NumberInput(

                attrs={

                    "class": "form-control",

                    "placeholder": "Enter Amount"

                }

            ),

            "payment_date": forms.DateInput(

                attrs={

                    "type": "date",

                    "class": "form-control"

                }

            ),

            "payment_method": forms.Select(

                choices=[

                    ("Cash", "Cash"),

                    ("UPI", "UPI"),

                    ("Bank Transfer", "Bank Transfer"),

                    ("Cheque", "Cheque"),

                    ("Card", "Card"),

                ],

                attrs={

                    "class": "form-control"

                }

            ),

            "status": forms.Select(

                attrs={

                    "class": "form-control"

                }

            ),

            "remarks": forms.Textarea(

                attrs={

                    "class": "form-control",

                    "rows": 4,

                    "placeholder": "Remarks (Optional)"

                }

            ),

        }
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for field in self.fields.values():
                field.widget.attrs["class"] = "form-control"