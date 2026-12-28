
from django.db import models


# 1. USER
class User(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('dosen', 'Dosen'),
        ('mahasiswa', 'Mahasiswa'),
    ]

    id_user = models.AutoField(primary_key=True)
    nama = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return self.nama


# 2. MATA KULIAH
class MataKuliah(models.Model):
    id_mata_kuliah = models.AutoField(primary_key=True)
    kode_mata_kuliah = models.CharField(max_length=20, blank=True)
    nama_mata_kuliah = models.CharField(max_length=100)
    sks = models.IntegerField(default=0)
    deskripsi = models.TextField(blank=True)

    def __str__(self):
        return self.nama_mata_kuliah


# 3. KELAS
class Kelas(models.Model):
    id_kelas = models.AutoField(primary_key=True)

    id_mata_kuliah = models.ForeignKey(
        MataKuliah,
        on_delete=models.CASCADE,
        db_column='id_mata_kuliah',
        related_name='kelas'
    )

    id_dosen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_dosen',
        related_name='kelas_dosen',
        limit_choices_to={'role': 'dosen'}
    )

    kode_kelas = models.CharField(max_length=20)
    nama_kelas = models.CharField(max_length=100)
    tahun_ajaran = models.CharField(max_length=20)

    def __str__(self):
        return self.nama_kelas


# 4. MATERI
class Materi(models.Model):
    id_materi = models.AutoField(primary_key=True)

    id_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_user',
        related_name='materi'
    )

    id_mata_kuliah = models.ForeignKey(
        MataKuliah,
        on_delete=models.CASCADE,
        db_column='id_mata_kuliah',
        related_name='materi'
    )

    judul_materi = models.CharField(max_length=150, blank=True)
    materi_pembelajaran = models.TextField()
    file_materi = models.CharField(max_length=255, blank=True)
    tanggal_upload = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.judul_materi or str(self.id_materi)


# 5. TUGAS
class Tugas(models.Model):
    id_tugas = models.AutoField(primary_key=True)

    id_materi = models.ForeignKey(
        Materi,
        on_delete=models.CASCADE,
        db_column='id_materi',
        related_name='tugas'
    )

    judul_tugas = models.CharField(max_length=150, blank=True)
    deskripsi_tugas = models.TextField(blank=True)
    file_tugas = models.CharField(max_length=255, blank=True)
    tanggal_mulai = models.DateTimeField(null=True, blank=True)
    tanggal_deadline = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.judul_tugas or str(self.id_tugas)


# 6. PENGUMPULAN
class Pengumpulan(models.Model):
    STATUS_CHOICES = [
        ('dikumpulkan', 'Dikumpulkan'),
        ('terlambat', 'Terlambat'),
        ('revisi', 'Perlu Revisi'),
    ]

    id_pengumpulan = models.AutoField(primary_key=True)

    id_tugas = models.ForeignKey(
        Tugas,
        on_delete=models.CASCADE,
        db_column='id_tugas',
        related_name='pengumpulan'
    )

    id_mahasiswa = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_mahasiswa',
        related_name='pengumpulan_mahasiswa',
        limit_choices_to={'role': 'mahasiswa'}
    )

    file_jawaban = models.CharField(max_length=255, blank=True)
    catatan_mahasiswa = models.TextField(blank=True)
    tanggal_pengumpulan = models.DateTimeField(null=True, blank=True)

    status_pengumpulan = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='dikumpulkan'
    )

    def __str__(self):
        return str(self.id_pengumpulan)


# 7. NILAI
class Nilai(models.Model):
    id_nilai = models.AutoField(primary_key=True)

    id_pengumpulan = models.OneToOneField(
        Pengumpulan,
        on_delete=models.CASCADE,
        db_column='id_pengumpulan',
        related_name='nilai'
    )

    nilai_mahasiswa = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    feedback_dosen = models.TextField(blank=True)
    tanggal_dinilai = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return str(self.nilai_mahasiswa)


# 8. KUIS
class Kuis(models.Model):
    id_kuis = models.AutoField(primary_key=True)

    id_kelas = models.ForeignKey(
        Kelas,
        on_delete=models.CASCADE,
        db_column='id_kelas',
        related_name='kuis'
    )

    id_dosen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_dosen',
        related_name='kuis_dosen',
        limit_choices_to={'role': 'dosen'}
    )

    judul_kuis = models.CharField(max_length=150)
    deskripsi_kuis = models.TextField(blank=True)
    tanggal_pelaksanaan = models.DateTimeField(null=True, blank=True)
    durasi = models.IntegerField(default=0)
    nilai_maksimal = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100
    )

    def __str__(self):
        return self.judul_kuis


# 9. UJIAN
class Ujian(models.Model):
    id_ujian = models.AutoField(primary_key=True)

    id_kelas = models.ForeignKey(
        Kelas,
        on_delete=models.CASCADE,
        db_column='id_kelas',
        related_name='ujian'
    )

    id_dosen = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_dosen',
        related_name='ujian_dosen',
        limit_choices_to={'role': 'dosen'}
    )

    judul_ujian = models.CharField(max_length=150)
    deskripsi_ujian = models.TextField(blank=True)
    tanggal_pelaksanaan = models.DateTimeField(null=True, blank=True)
    durasi = models.IntegerField(default=0)
    nilai_maksimal = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100
    )

    def __str__(self):
        return self.judul_ujian


# 10. PENGUMUMAN
class Pengumuman(models.Model):
    id_pengumuman = models.AutoField(primary_key=True)
    id_kelas = models.ForeignKey(
        Kelas,
        on_delete=models.CASCADE,
        db_column='id_kelas',
        related_name='pengumuman',
        null=True,   # <-- Tambahkan ini (boleh kosong untuk pengumuman Admin)
        blank=True,  # <-- Tambahkan ini
    )
    id_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_user',
        related_name='pengumuman'
    )
    judul_pengumuman = models.CharField(max_length=150)
    isi_pengumuman = models.TextField()
    tanggal_posting = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.judul_pengumuman



# 11. DISKUSI
class Diskusi(models.Model):
    id_diskusi = models.AutoField(primary_key=True)

    id_kelas = models.ForeignKey(
        Kelas,
        on_delete=models.CASCADE,
        db_column='id_kelas',
        related_name='diskusi'
    )

    id_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        db_column='id_user',
        related_name='diskusi'
    )

    topik_diskusi = models.CharField(max_length=150)
    isi_diskusi = models.TextField()
    tanggal_posting = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.topik_diskusi
