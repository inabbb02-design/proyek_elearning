from django.urls import path

from penilaian.api.views import (
    UserList, UserDetail,
    MataKuliahList, MataKuliahDetail,
    KelasList, KelasDetail,
    MateriList, MateriDetail,
    TugasList, TugasDetail,
    PengumpulanList, PengumpulanDetail,
    NilaiList, NilaiDetail,
    KuisList, KuisDetail,
    UjianList, UjianDetail,
    PengumumanList, PengumumanDetail,
    DiskusiList, DiskusiDetail,
    RegisterView, LoginView, LogoutView, ChangePasswordView,
)

urlpatterns = [
    path('user/', UserList.as_view()),
    path('user/<int:id>/', UserDetail.as_view()),

    path('matakuliah/', MataKuliahList.as_view()),
    path('matakuliah/<int:id>/', MataKuliahDetail.as_view()),

    path('kelas/', KelasList.as_view()),
    path('kelas/<int:id>/', KelasDetail.as_view()),

    path('materi/', MateriList.as_view()),
    path('materi/<int:id>/', MateriDetail.as_view()),

    path('tugas/', TugasList.as_view()),
    path('tugas/<int:id>/', TugasDetail.as_view()),

    path('pengumpulan/', PengumpulanList.as_view()),
    path('pengumpulan/<int:id>/', PengumpulanDetail.as_view()),

    path('nilai/', NilaiList.as_view()),
    path('nilai/<int:id>/', NilaiDetail.as_view()),

    path('kuis/', KuisList.as_view()),
    path('kuis/<int:id>/', KuisDetail.as_view()),

    path('ujian/', UjianList.as_view()),
    path('ujian/<int:id>/', UjianDetail.as_view()),

    path('pengumuman/', PengumumanList.as_view()),
    path('pengumuman/<int:id>/', PengumumanDetail.as_view()),

    path('diskusi/', DiskusiList.as_view()),
    path('diskusi/<int:id>/', DiskusiDetail.as_view()),

    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('change-password/', ChangePasswordView.as_view()),

]
