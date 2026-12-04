# ⚡ Auto Sambung Kata Roblox

Aplikasi desktop *overlay* (Always on Top) untuk membantu mencari kata KBBI dan mengetikkannya secara otomatis di game **Sambung Kata Roblox (PC)**.

---

## ✨ Fitur Utama
* **4 Mode Strategi:**
  * **Normal:** Urutan standar kamus.
  * **Serang:** Memprioritaskan kata dengan akhiran huruf sulit/mematikan (`x, q, z, v, w, f`, dll).
  * **Pendek:** Kata terpendek untuk ketikan super cepat.
  * **Panjang:** Kata terpanjang.
* **Auto-Ketik Sisa Huruf:** Otomatis hanya mengetikkan sisa huruf dari awalan yang kamu masukkan, lalu langsung menekan **Enter**.
* **Slider Kecepatan Ketik:** Atur jeda ketik (`10 ms – 200 ms`) dari mode super cepat sampai mode santai seperti ketikan manusia.
* **Ganti Kata (Auto-Backspace):** Jika kata ditolak atau sudah terpakai di ronde tersebut, klik tombol **Ganti Kata** — aplikasi otomatis menghapus ketikan sebelumnya dan mengetikkan kata cadangan berikutnya.
* **Tampilan Dark Mode & Always on Top:** Tetap tampil di atas layar Roblox tanpa mengganggu permainan.

---

## 📥 Cara Download & Pakai (Tanpa Install Python)

1. Buka menu **Releases** di sebelah kanan (atau klik [di sini](https://github.com/RASENNN16/auto-sambung-kata-roblox/releases/latest)).
2. Di bagian **Assets**, download file **`Sambung_Kata.exe`**.
3. **Wajib Jalankan sebagai Administrator:**
   * Klik kanan `Sambung_Kata.exe` → pilih **Run as administrator**.
   * *(Opsional agar tidak perlu klik kanan terus: Klik kanan → **Properties** → tab **Compatibility** → centang **Run this program as an administrator** → **Apply** → **OK**).*
4. Jika muncul peringatan biru *Windows protected your PC* (SmartScreen), klik **More info** → **Run anyway**.

---

## 🎮 Cara Menggunakan Saat Main
1. Buka game **Sambung Kata** di Roblox (PC).
2. Saat giliranmu tiba, ketik awalan huruf yang diminta di kotak pencarian aplikasi, lalu tekan **Enter** (atau klik salah satu kata di daftar).
3. Aplikasi akan otomatis berpindah ke jendela Roblox, mengetikkan sisa hurufnya, dan menekan **Enter**.
4. Jika kata ternyata sudah terpakai/ditolak, klik tombol oranye **🔄 Ganti Kata (Auto Backspace)**.
5. Klik **Reset Riwayat Ronde** setiap kali mulai ronde/game baru.

---

## 🛠️ Menjalankan dari Source Code (Opsional)
Jika ingin menjalankan langsung dari file Python:
```bash
pip install customtkinter requests pydirectinput pygetwindow pillow
python sambungkata.py
