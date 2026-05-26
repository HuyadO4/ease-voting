from django.contrib import admin
from . models import *
from import_export.admin import ImportExportModelAdmin

class Office(ImportExportModelAdmin, admin.ModelAdmin):
    ...


class Offices(ImportExportModelAdmin, admin.ModelAdmin):
    ...




# Register your models here.
admin.site.register(Accredated, Office)
admin.site.register(AccredatedEmail, Offices)
admin.site.register(ImportedEmail)
admin.site.register(Election),
admin.site.register(ElectionItem),
admin.site.register(Choose),


@admin.register(Vote)
class LegacyVoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user')
    fields = ('id', 'user')
    readonly_fields = ('id', 'user')

    def has_module_permission(self, request):
        # Legacy votes link user identity to choices, so keep them out of normal admin navigation.
        return request.user.is_superuser


@admin.register(Ballot)
class BallotAdmin(admin.ModelAdmin):
    list_display = ('election', 'candidate', 'created', 'receipt_code')
    list_filter = ('election', 'created')
    readonly_fields = ('election', 'candidate', 'created', 'receipt_code')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('election', 'action', 'actor', 'ip_address', 'created')
    list_filter = ('action', 'created')
    readonly_fields = ('election', 'actor', 'action', 'description', 'ip_address', 'metadata', 'created')
