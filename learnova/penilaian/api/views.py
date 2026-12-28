from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.hashers import make_password, check_password


from penilaian.models import (
    User,
    MataKuliah,
    Kelas,
    Materi,
    Tugas,
    Pengumpulan,
    Nilai,
    Kuis,
    Ujian,
    Pengumuman,
    Diskusi
)

from penilaian.serializers import (
    UserSerializer,
    MataKuliahSerializer,
    KelasSerializer,
    MateriSerializer,
    TugasSerializer,
    PengumpulanSerializer,
    NilaiSerializer,
    KuisSerializer,
    UjianSerializer,
    PengumumanSerializer,
    DiskusiSerializer
)


# ==========================================
# CRUD DASAR
# ==========================================

class BaseListCreate(generics.ListCreateAPIView):
    pass


class BaseDetail(generics.RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = 'id'


# ==========================================
# 1. USER
# ==========================================

class UserList(BaseListCreate):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserDetail(BaseDetail):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user.role == 'admin':
            return Response(
                {'status': False, 'message': 'Akun Admin utama tidak boleh dihapus!'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)


# ==========================================
# 2. MATA KULIAH
# ==========================================

class MataKuliahList(BaseListCreate):
    queryset = MataKuliah.objects.all()
    serializer_class = MataKuliahSerializer


class MataKuliahDetail(BaseDetail):
    queryset = MataKuliah.objects.all()
    serializer_class = MataKuliahSerializer


# ==========================================
# 3. KELAS
# ==========================================

class KelasList(BaseListCreate):
    queryset = Kelas.objects.all()
    serializer_class = KelasSerializer


class KelasDetail(BaseDetail):
    queryset = Kelas.objects.all()
    serializer_class = KelasSerializer


# ==========================================
# 4. MATERI
# ==========================================

class MateriList(BaseListCreate):
    queryset = Materi.objects.all()
    serializer_class = MateriSerializer


class MateriDetail(BaseDetail):
    queryset = Materi.objects.all()
    serializer_class = MateriSerializer


# ==========================================
# 5. TUGAS
# ==========================================

class TugasList(BaseListCreate):
    queryset = Tugas.objects.all()
    serializer_class = TugasSerializer


class TugasDetail(BaseDetail):
    queryset = Tugas.objects.all()
    serializer_class = TugasSerializer


# ==========================================
# 6. PENGUMPULAN
# ==========================================

class PengumpulanList(BaseListCreate):
    queryset = Pengumpulan.objects.all()
    serializer_class = PengumpulanSerializer


class PengumpulanDetail(BaseDetail):
    queryset = Pengumpulan.objects.all()
    serializer_class = PengumpulanSerializer


# ==========================================
# 7. NILAI
# ==========================================

class NilaiList(BaseListCreate):
    queryset = Nilai.objects.all()
    serializer_class = NilaiSerializer


class NilaiDetail(BaseDetail):
    queryset = Nilai.objects.all()
    serializer_class = NilaiSerializer


# ==========================================
# 8. KUIS
# ==========================================

class KuisList(BaseListCreate):
    queryset = Kuis.objects.all()
    serializer_class = KuisSerializer


class KuisDetail(BaseDetail):
    queryset = Kuis.objects.all()
    serializer_class = KuisSerializer


# ==========================================
# 9. UJIAN
# ==========================================

class UjianList(BaseListCreate):
    queryset = Ujian.objects.all()
    serializer_class = UjianSerializer


class UjianDetail(BaseDetail):
    queryset = Ujian.objects.all()
    serializer_class = UjianSerializer


# ==========================================
# 10. PENGUMUMAN
# ==========================================

class PengumumanList(BaseListCreate):
    queryset = Pengumuman.objects.all()
    serializer_class = PengumumanSerializer


class PengumumanDetail(BaseDetail):
    queryset = Pengumuman.objects.all()
    serializer_class = PengumumanSerializer


# ==========================================
# 11. DISKUSI
# ==========================================

class DiskusiList(BaseListCreate):
    queryset = Diskusi.objects.all()
    serializer_class = DiskusiSerializer


class DiskusiDetail(BaseDetail):
    queryset = Diskusi.objects.all()
    serializer_class = DiskusiSerializer


# ==========================================
# 12. AUTENTIKASI (REGISTER & LOGIN)
# ==========================================

class RegisterView(APIView):
    def post(self, request):
        nama = request.data.get('nama')
        email = request.data.get('email', '').strip().lower()
        password = request.data.get('password')
        role = request.data.get('role', 'mahasiswa').lower()

        if not all([nama, email, password]):
            return Response(
                {'status': False, 'message': 'Nama, email, dan password wajib diisi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if role == 'admin' and User.objects.filter(role='admin').exists():
            return Response(
                {'status': False, 'message': 'Akun Admin sudah ada dan hanya diperbolehkan satu!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(email__iexact=email).exists():
            return Response(
                {'status': False, 'message': 'Email sudah terdaftar!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = User.objects.create(
            nama=nama,
            email=email,
            password=make_password(password),
            role=role
        )

        return Response({
            'status': True,
            'message': 'Registrasi berhasil!',
            'data': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'status': False, 'message': 'Email dan password wajib diisi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email__iexact=email)
            if check_password(password, user.password):
                return Response({
                    'status': True,
                    'message': 'Login berhasil!',
                    'data': UserSerializer(user).data
                }, status=status.HTTP_200_OK)
            else:
                return Response(
                    {'status': False, 'message': 'Password salah!'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
        except User.DoesNotExist:
            return Response(
                {'status': False, 'message': 'Email tidak ditemukan!'},
                status=status.HTTP_404_NOT_FOUND
            )

class ChangePasswordView(APIView):
    def post(self, request):
        id_user = request.data.get('id_user')
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')

        if not all([id_user, old_password, new_password]):
            return Response(
                {'status': False, 'message': 'Semua field wajib diisi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(id_user=id_user)
            if not check_password(old_password, user.password):
                return Response(
                    {'status': False, 'message': 'Password lama salah!'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            user.password = make_password(new_password)
            user.save()

            return Response(
                {'status': True, 'message': 'Password berhasil diperbarui!'},
                status=status.HTTP_200_OK
            )
        except User.DoesNotExist:
            return Response(
                {'status': False, 'message': 'User tidak ditemukan!'},
                status=status.HTTP_404_NOT_FOUND
            )

