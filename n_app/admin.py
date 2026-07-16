from django.contrib import admin
from .models import User, Client,Project,Payment,Contact

admin.site.register(User)
admin.site.register(Client)
admin.site.register(Project)
admin.site.register(Payment)
admin.site.register(Contact)