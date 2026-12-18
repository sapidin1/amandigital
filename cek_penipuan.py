#!/usr/bin/env python3
"""AmanDigital — pemeriksa pesan/tautan penipuan berbahasa Indonesia (prototipe DigPay).

Pendekatan jujur: sistem skor berbasis aturan linguistik + analisis tautan.
Ini BUKAN model machine-learning terlatih dan TIDAK mengklaim akurasi produksi.
Tujuan: membantu pengguna awam mengenali tanda bahaya sebelum klik/transfer,
dengan penjelasan alasan dalam bahasa Indonesia sederhana.
"""
import re
from urllib.parse import urlparse

# (pola, bobot, alasan untuk pengguna)
ATURAN_TEKS = [
    (r"\b(otp|kode verifikasi|kode rahasia|pin|password|kata sandi)\b.{0,40}\b(kirim|sebutkan|berikan|bagikan|masukkan)\b", 40,
     "Meminta kode OTP/PIN/password — pihak resmi tidak pernah meminta ini."),
    (r"\b(kirim|sebutkan|berikan)\b.{0,30}\b(otp|kode verifikasi|pin)\b", 40,
     "Meminta kode OTP/PIN — jangan pernah dibagikan ke siapa pun."),
    (r"\b(akun|rekening|saldo|kartu)\b.{0,40}\b(diblokir|terblokir|dibekukan|ditutup|dinonaktifkan)\b", 25,
     "Mengancam akun/rekening diblokir untuk membuat panik."),
    (r"\b(segera|sekarang juga|hari ini juga|dalam \d+ (menit|jam)|batas waktu|terakhir)\b", 12,
     "Tekanan waktu agar Anda tidak sempat berpikir/memeriksa."),
    (r"\b(selamat|anda menang|memenangkan|hadiah|undian|giveaway|bonus)\b.{0,60}\b(rp|rupiah|juta|iphone|motor|mobil|uang tunai)\b", 25,
     "Janji hadiah besar tanpa Anda ikut undian resmi."),
    (r"\b(transfer|kirim uang|bayar|deposit|top ?up)\b.{0,40}\b(dulu|sekarang|segera|biaya admin|pajak hadiah|ongkir)\b", 25,
     "Meminta transfer/bayar dulu — pola klasik penipuan hadiah & pinjaman."),
    (r"\b(pinjaman|kredit|dana cair)\b.{0,50}\b(tanpa (jaminan|bi checking|syarat)|langsung cair|pasti disetujui)\b", 22,
     "Janji pinjaman tanpa syarat — sangat sering penipuan pinjol ilegal."),
    (r"\b(investasi|trading|profit|keuntungan)\b.{0,50}\b(pasti|dijamin|tanpa risiko|per hari|%|lipat)\b", 25,
     "Janji keuntungan investasi pasti/tanpa risiko — tidak ada investasi seperti itu."),
    (r"\b(klik|buka)\b.{0,25}\b(link|tautan|di sini|dibawah|di bawah)\b", 12,
     "Mengarahkan klik tautan dari pesan tak dikenal."),
    (r"\b(verifikasi|konfirmasi|perbarui|update)\b.{0,30}\b(data|akun|rekening|ktp|nik)\b.{0,40}\b(link|tautan|klik|formulir)\b", 22,
     "Meminta verifikasi data lewat tautan — modus phishing."),
    (r"\b(mama|ibu|ayah|anak|kakak|adik)\b.{0,50}\b(ganti nomor|nomor baru|ini nomor)\b.{0,60}\b(transfer|kirim|pinjam|uang|pulsa)\b", 30,
     "Pola 'keluarga ganti nomor minta transfer' — periksa lewat nomor lama."),
    (r"\b(admin|cs|customer service|petugas)\b.{0,40}\b(whatsapp|telegram|nomor ini|chat ini)\b", 10,
     "Mengaku admin/CS lewat chat pribadi — periksa kanal resmi."),
    (r"\b(apk|file|unduh|download|instal)\b.{0,40}\b(undangan|paket|kurir|resi|tagihan|surat tilang)\b", 30,
     "Mengirim file APK berkedok undangan/paket/tagihan — modus pencurian saldo."),
    (r"\.apk\b", 30, "Ada file .APK — jangan instal aplikasi dari kiriman chat."),
]

DOMAIN_RESMI = {
    "bca.co.id", "bri.co.id", "mandiri.co.id", "bni.co.id", "btn.co.id",
    "dana.id", "ovo.id", "gopay.co.id", "shopee.co.id", "tokopedia.com",
    "go.id", "ojk.go.id", "bi.go.id", "digpay.netlify.app",
}
PENYINGKAT = {"bit.ly", "tinyurl.com", "t.co", "s.id", "rebrand.ly", "cutt.ly", "rb.gy"}
KATA_MEREK = ["bca", "bri", "mandiri", "bni", "dana", "ovo", "gopay", "shopee",
              "tokopedia", "ojk", "bankindonesia", "digpay", "whatsapp", "telegram"]


def analisis_tautan(teks):
    skor, alasan = 0, []
    for url in re.findall(r"https?://[^\s]+|www\.[^\s]+|\b(?:bit\.ly|tinyurl\.com|t\.co|s\.id|cutt\.ly|rb\.gy)/[^\s]+", teks.lower()):
        host = urlparse(url if url.startswith("http") else "http://" + url).hostname or ""
        if host in PENYINGKAT:
            skor += 18
            alasan.append(f"Tautan disingkat ({host}) — tujuan aslinya disembunyikan.")
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host):
            skor += 30
            alasan.append("Tautan memakai alamat IP angka, bukan nama resmi.")
        resmi = any(host == d or host.endswith("." + d) for d in DOMAIN_RESMI)
        if not resmi:
            for merek in KATA_MEREK:
                if merek in host.replace("-", ""):
                    skor += 28
                    alasan.append(f"Nama '{merek}' dipakai di domain tidak resmi ({host}) — tiruan situs resmi.")
                    break
        if host.count("-") >= 3:
            skor += 10
            alasan.append(f"Domain banyak tanda hubung ({host}) — pola domain tiruan.")
    return skor, alasan


def cek(teks):
    t = teks.lower()
    skor, alasan = 0, []
    # Pesan resmi biasanya memperingatkan "jangan berikan kode" — itu tanda AMAN,
    # bukan permintaan kode. Netralkan frasa peringatan sebelum aturan OTP jalan.
    t = re.sub(r"(jangan|tidak boleh|dilarang)\s+(pernah\s+)?(berikan|bagikan|sebutkan|kirimkan|memberikan|membagikan)",
               "peringatan_resmi", t)
    for pola, bobot, pesan in ATURAN_TEKS:
        if re.search(pola, t, re.S):
            skor += bobot
            alasan.append(pesan)
    s, a = analisis_tautan(teks)
    skor += s
    alasan += a
    skor = min(skor, 100)
    if skor >= 50:
        level = "BAHAYA — sangat mirip penipuan. Jangan klik, jangan transfer."
    elif skor >= 25:
        level = "WASPADA — ada tanda bahaya. Periksa lewat kanal resmi dulu."
    elif skor > 0:
        level = "HATI-HATI — sedikit tanda mencurigakan, tetap periksa pengirimnya."
    else:
        level = "Tidak ditemukan tanda bahaya yang dikenal. Tetap waspada, alat ini tidak sempurna."
    return {"skor": skor, "level": level, "alasan": alasan}


if __name__ == "__main__":
    import sys
    hasil = cek(" ".join(sys.argv[1:]) or input("Tempel pesan yang ingin diperiksa: "))
    print(f"Skor risiko: {hasil['skor']}/100")
    print(hasil["level"])
    for a in hasil["alasan"]:
        print("-", a)
