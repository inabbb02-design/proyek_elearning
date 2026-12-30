from rest_framework import generics, status
from rest_framework.views import APIView, exception_handler
from rest_framework.response import Response
from rest_framework.permissions import BasePermission, SAFE_METHODS
from django.contrib.auth.hashers import make_password, check_password
from django.core.signing import TimestampSigner, BadSignature, SignatureExpired
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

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

signer = TimestampSigner()
BLACKLISTED_TOKENS = set()

# ==========================================
# FUNGSI BANTUAN CEK TOKEN & ROLE USER
# ==========================================

def get_user_from_token(request):
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header.split(' ', 1)[1].strip()
    if token in BLACKLISTED_TOKENS:
        return None
    try:
        user_id = signer.unsign(token, max_age=86400)
        return User.objects.filter(id_user=user_id).first()
    except (BadSignature, SignatureExpired):
        return None

class BearerTokenAuthentication(BaseAuthentication):

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization', '')

        if not auth_header:
            return None

        if not auth_header.startswith('Bearer '):
            raise AuthenticationFailed(
                'Format token tidak valid!'
            )

        user = get_user_from_token(request)

        if not user:
            raise AuthenticationFailed(
                'Token tidak valid atau sudah kedaluwarsa. Silakan login kembali!'
            )

        token = auth_header.split(' ', 1)[1].strip()

        return (user, token)

    def authenticate_header(self, request):
        return 'Bearer'


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and response.status_code in (401, 403):
        msg = str(response.data.get('detail', ''))
        if not msg or 'credentials' in msg.lower():
            msg = 'Anda harus login terlebih dahulu untuk mengakses, menambah, mengubah, atau menghapus data!'
        response.data = {
            'status': False,
            'message': msg
        }
    return response


# ==========================================
# KELAS HAK AKSES (ROLE-BASED PERMISSION)
# ==========================================

class IsLoggedIn(BasePermission):
    message = 'Anda harus login terlebih dahulu untuk mengakses data ini!'

    def has_permission(self, request, view):
        user = get_user_from_token(request)
        if not user:
            return False
        request.current_user = user
        return True


class IsAdminOnly(BasePermission):

    message = 'Izin ditolak! Hanya Admin yang dapat mengelola data pengguna.'

    def has_permission(self, request, view):
        user = get_user_from_token(request)

        if not user:
            return False

        request.current_user = user

        if request.method in SAFE_METHODS:
            return True

        return user.role == 'admin'


class IsAdminOrDosenWrite(BasePermission):

    message = 'Izin ditolak! Hanya Admin dan Dosen yang dapat mengelola data ini.'

    def has_permission(self, request, view):
        user = get_user_from_token(request)

        if not user:
            return False

        request.current_user = user

        if request.method in SAFE_METHODS:
            return True

        return user.role in ('admin', 'dosen')


class IsMahasiswaOrAdminPengumpulan(BasePermission):

    message = 'Izin ditolak! Hanya Mahasiswa pemilik tugas atau Admin yang dapat mengelola pengumpulan.'

    def has_permission(self, request, view):
        user = get_user_from_token(request)

        if not user:
            return False

        request.current_user = user

        if request.method in SAFE_METHODS:
            return True

        return user.role in ('admin', 'mahasiswa')

    def has_object_permission(self, request, view, obj):
        user = getattr(request, 'current_user', None)

        if not user:
            return False

        if request.method in SAFE_METHODS or user.role == 'admin':
            return True

        pemilik_id = getattr(obj, 'id_user_id', None)

        return pemilik_id == user.id_user


# ==========================================
# CRUD DASAR (DEFAULT: ADMIN & DOSEN YANG BISA CRUD)
# ==========================================

class BaseListCreate(generics.ListCreateAPIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAdminOrDosenWrite]


class BaseDetail(generics.RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = 'id'
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsAdminOrDosenWrite]

# ==========================================
# 1. USER (HANYA ADMIN YANG BISA EDIT/HAPUS)
# ==========================================

class UserList(BaseListCreate):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminOnly]

class UserDetail(BaseDetail):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminOnly]

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user.role == 'admin':
            return Response(
                {'status': False, 'message': 'Akun Admin utama tidak boleh dihapus!'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

# ==========================================
# 2. MATA KULIAH (ADMIN & DOSEN)
# ==========================================

class MataKuliahList(BaseListCreate):
    queryset = MataKuliah.objects.all()
    serializer_class = MataKuliahSerializer

class MataKuliahDetail(BaseDetail):
    queryset = MataKuliah.objects.all()
    serializer_class = MataKuliahSerializer

# ==========================================
# 3. KELAS (ADMIN & DOSEN)
# ==========================================

class KelasList(BaseListCreate):
    queryset = Kelas.objects.all()
    serializer_class = KelasSerializer

class KelasDetail(BaseDetail):
    queryset = Kelas.objects.all()
    serializer_class = KelasSerializer

# ==========================================
# 4. MATERI (ADMIN & DOSEN)
# ==========================================

class MateriList(BaseListCreate):
    queryset = Materi.objects.all()
    serializer_class = MateriSerializer

class MateriDetail(BaseDetail):
    queryset = Materi.objects.all()
    serializer_class = MateriSerializer

# ==========================================
# 5. TUGAS (ADMIN & DOSEN)
# ==========================================

class TugasList(BaseListCreate):
    queryset = Tugas.objects.all()
    serializer_class = TugasSerializer

class TugasDetail(BaseDetail):
    queryset = Tugas.objects.all()
    serializer_class = TugasSerializer

# ==========================================
# 6. PENGUMPULAN (MAHASISWA & ADMIN YANG BISA KIRIM/EDIT)
# ==========================================

class PengumpulanList(BaseListCreate):
    queryset = Pengumpulan.objects.all()
    serializer_class = PengumpulanSerializer
    permission_classes = [IsMahasiswaOrAdminPengumpulan]

class PengumpulanDetail(BaseDetail):
    queryset = Pengumpulan.objects.all()
    serializer_class = PengumpulanSerializer
    permission_classes = [IsMahasiswaOrAdminPengumpulan]

# ==========================================
# 7. NILAI (ADMIN & DOSEN)
# ==========================================

class NilaiList(BaseListCreate):
    queryset = Nilai.objects.all()
    serializer_class = NilaiSerializer

class NilaiDetail(BaseDetail):
    queryset = Nilai.objects.all()
    serializer_class = NilaiSerializer

# ==========================================
# 8. KUIS (ADMIN & DOSEN)
# ==========================================

class KuisList(BaseListCreate):
    queryset = Kuis.objects.all()
    serializer_class = KuisSerializer

class KuisDetail(BaseDetail):
    queryset = Kuis.objects.all()
    serializer_class = KuisSerializer

# ==========================================
# 9. UJIAN (ADMIN & DOSEN)
# ==========================================

class UjianList(BaseListCreate):
    queryset = Ujian.objects.all()
    serializer_class = UjianSerializer

class UjianDetail(BaseDetail):
    queryset = Ujian.objects.all()
    serializer_class = UjianSerializer

# ==========================================
# 10. PENGUMUMAN (ADMIN & DOSEN)
# ==========================================

class PengumumanList(BaseListCreate):
    queryset = Pengumuman.objects.all()
    serializer_class = PengumumanSerializer

class PengumumanDetail(BaseDetail):
    queryset = Pengumuman.objects.all()
    serializer_class = PengumumanSerializer

# ==========================================
# 11. DISKUSI (SEMUA ROLE YANG LOGIN BISA POST/EDIT/HAPUS)
# ==========================================

class DiskusiList(BaseListCreate):
    queryset = Diskusi.objects.all()
    serializer_class = DiskusiSerializer
    permission_classes = [IsLoggedIn]

class DiskusiDetail(BaseDetail):
    queryset = Diskusi.objects.all()
    serializer_class = DiskusiSerializer
    permission_classes = [IsLoggedIn]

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

        if role != 'mahasiswa':
            return Response(
                {'status': False, 'message': 'Pendaftaran mandiri hanya diperbolehkan untuk role Mahasiswa. Akun Dosen/Admin dibuat oleh Admin!'},
                status=status.HTTP_403_FORBIDDEN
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
            role='mahasiswa'
        )

        return Response({
            'status': True,
            'message': 'Registrasi Mahasiswa berhasil!',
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
                token = signer.sign(str(user.id_user))
                return Response({
                    'status': True,
                    'message': 'Login berhasil!',
                    'token': token,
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
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsLoggedIn]

    def post(self, request):
        user = request.current_user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')

        if not all([old_password, new_password]):
            return Response(
                {'status': False, 'message': 'Password lama dan password baru wajib diisi!'},
                status=status.HTTP_400_BAD_REQUEST
            )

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

class LogoutView(APIView):
    authentication_classes = [BearerTokenAuthentication]
    permission_classes = [IsLoggedIn]

    def post(self, request):
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1].strip()
            BLACKLISTED_TOKENS.add(token)
        return Response({
            'status': True,
            'message': 'Logout berhasil!'
        }, status=status.HTTP_200_OK)

