from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from penilaian.models import (
    User, MataKuliah, Kelas, Materi, Tugas,
    Pengumpulan, Nilai, Kuis, Ujian, Pengumuman, Diskusi
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
        read_only_fields = ['id_user']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def update(self, instance, validated_data):
        # Jika password ikut diubah saat edit, enkripsi ulang password-nya
        if 'password' in validated_data and validated_data['password']:
            validated_data['password'] = make_password(validated_data['password'])
        return super().update(instance, validated_data)


class MataKuliahSerializer(serializers.ModelSerializer):
    class Meta:
        model = MataKuliah
        fields = '__all__'
        read_only_fields = ['id_mata_kuliah']


class KelasSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kelas
        fields = '__all__'
        read_only_fields = ['id_kelas']


class MateriSerializer(serializers.ModelSerializer):
    class Meta:
        model = Materi
        fields = '__all__'
        read_only_fields = ['id_materi']


class TugasSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tugas
        fields = '__all__'
        read_only_fields = ['id_tugas']


class PengumpulanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pengumpulan
        fields = '__all__'
        read_only_fields = ['id_pengumpulan']


class NilaiSerializer(serializers.ModelSerializer):
    class Meta:
        model = Nilai
        fields = '__all__'
        read_only_fields = ['id_nilai']


class KuisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kuis
        fields = '__all__'
        read_only_fields = ['id_kuis']


class UjianSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ujian
        fields = '__all__'
        read_only_fields = ['id_ujian']


class PengumumanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pengumuman
        fields = '__all__'
        read_only_fields = ['id_pengumuman']


class DiskusiSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diskusi
        fields = '__all__'
        read_only_fields = ['id_diskusi']
