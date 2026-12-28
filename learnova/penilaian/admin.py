from django.contrib import admin
from .models import (
    User, MataKuliah, Kelas, Materi, Tugas, 
    Pengumpulan, Nilai, Kuis, Ujian, Pengumuman, Diskusi
)
from django.contrib.auth.hashers import make_password
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id_user', 'nama', 'email', 'role')

    def save_model(self, request, obj, form, change):
        # Otomatis enkripsi password jika menambah user baru atau mengganti password
        if not change or 'password' in form.changed_data:
            obj.password = make_password(obj.password)
        super().save_model(request, obj, form, change)

admin.site.register(MataKuliah)
admin.site.register(Kelas)
admin.site.register(Materi)
admin.site.register(Tugas)
admin.site.register(Pengumpulan)
admin.site.register(Nilai)
admin.site.register(Kuis)
admin.site.register(Ujian)
admin.site.register(Pengumuman)
admin.site.register(Diskusi)
