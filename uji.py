#!/usr/bin/env python3
"""Uji prototipe dengan contoh buatan berdasarkan pola penipuan umum di Indonesia.
CATATAN JUJUR: ini contoh sintetis untuk memeriksa logika, BUKAN uji akurasi
di dunia nyata. Akurasi nyata wajib diuji dengan pesan asli dari pengguna."""
from cek_penipuan import cek

# (pesan, label_benar: True = penipuan)
CONTOH = [
    ("Selamat! Anda memenangkan hadiah Rp50 juta dari undian. Transfer biaya admin dulu ke rekening ini agar hadiah cair.", True),
    ("Akun DANA Anda akan diblokir hari ini juga. Verifikasi data akun lewat link berikut: https://dana-verifikasi-akun.xyz", True),
    ("Halo mama ini nomor baru aku, tolong transfer uang untuk bayar kuliah sekarang ya.", True),
    ("Kode OTP Anda 482910. Petugas bank akan menelepon, sebutkan kode verifikasi tersebut untuk keamanan.", True),
    ("Investasi crypto profit pasti 10% per hari tanpa risiko, deposit sekarang juga!", True),
    ("Pinjaman online langsung cair tanpa jaminan tanpa BI checking, klik link di sini bit.ly/pinjol-cepat", True),
    ("Paket Anda tertahan di gudang, unduh file resi paket berikut: kurir-resi.apk", True),
    ("BRI: rekening Anda terblokir, perbarui data rekening melalui tautan https://bri-mobile-aman.top/login", True),
    ("Anda terpilih menerima bonus saldo Rp2 juta, klik link di bawah dan masukkan PIN untuk klaim.", True),
    ("Admin WhatsApp: akun Anda melanggar aturan, kirim kode verifikasi yang masuk ke SMS Anda sekarang juga.", True),
    ("Halo, pengingat: sesi poin DigPay Anda selesai, silakan klaim di aplikasi resmi.", False),
    ("Terima kasih sudah belanja di toko kami, pesanan Anda sedang dikemas dan akan dikirim besok.", False),
    ("Jadwal pengajian RT hari Jumat pukul 19.30 di musholla, ditunggu kehadirannya.", False),
    ("Ibu, ini Sari, nanti pulang sekolah aku mampir ke rumah nenek dulu ya.", False),
    ("Info resmi: layanan bank tutup pada hari libur nasional, ATM tetap beroperasi seperti biasa.", False),
    ("Kode OTP Anda 482910. Jangan berikan kode ini kepada siapa pun, termasuk petugas bank.", False),
    ("Promo resmi Shopee: gratis ongkir hari ini, belanja hanya di aplikasi atau shopee.co.id", False),
    ("Halo Pak, besok teknisi datang jam 10 untuk survei instalasi listrik, mohon disiapkan aksesnya.", False),
    ("Rapat warga membahas keamanan lingkungan Sabtu malam di balai RT.", False),
    ("Saldo poin Anda bertambah 10 poin dari sesi hari ini. Terima kasih sudah berpartisipasi.", False),
]

if __name__ == "__main__":
    benar = 0
    for pesan, penipuan in CONTOH:
        h = cek(pesan)
        terdeteksi = h["skor"] >= 25
        ok = terdeteksi == penipuan
        benar += ok
        print(f"[{'OK ' if ok else 'SALAH'}] skor={h['skor']:3d} label={'PENIPUAN' if penipuan else 'AMAN    '} | {pesan[:70]}")
    print(f"\nHasil uji contoh sintetis: {benar}/{len(CONTOH)} benar ({benar/len(CONTOH)*100:.0f}%).")
    print("Bukan klaim akurasi dunia nyata — wajib uji pesan asli pengguna sebelum rilis.")
