import os
import sys
import customtkinter as ctk
from PIL import Image
import requests
import threading
import time
import pydirectinput
import pygetwindow as gw

pydirectinput.PAUSE = 0.005

def resource_path(relative_path):
    """Mengambil path file agar tetap terbaca saat sudah dibuild jadi .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Konfigurasi Tema Premium Dark
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_COLOR = "#0B0F19"
CARD_COLOR = "#131B2E"
ACCENT_COLOR = "#6366F1"      # Indigo Neon
ACCENT_HOVER = "#4F46E5"
TEXT_MUTED = "#94A3B8"

cache_database = {}
kata_terpakai = set()
daftar_hasil_sekarang = []

# Memori untuk fitur Auto-Backspace & Ganti Kata
prefix_terakhir = ""
panjang_ketik_terakhir = 0
sisa_cadangan = []

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

HURUF_MEMATIKAN = set("xqzvwf")
HURUF_SUSAH = set("yjcuo")

def skor_serang(kata):
    akhir = kata[-1]
    if akhir in HURUF_MEMATIKAN:
        return (0, len(kata))
    elif akhir in HURUF_SUSAH:
        return (1, len(kata))
    return (2, len(kata))

def ambil_kata(huruf):
    huruf = huruf.lower()
    if huruf in cache_database:
        return cache_database[huruf], None

    urls = [
        f"https://www.contek-sambungkata.web.id/kamus/database/{huruf}.json",
        f"https://contek-sambung-kata.vercel.app/kamus/database/{huruf}.json",
    ]

    last_err = "Gagal mengambil data"
    for url in urls:
        try:
            res = requests.get(url, headers=HEADERS, timeout=5)
            if res.status_code == 200:
                json_data = res.json()
                data = json_data.get("kata", []) if isinstance(json_data, dict) else json_data
                if data:
                    cache_database[huruf] = data
                    return data, None
            else:
                last_err = f"HTTP {res.status_code}"
        except Exception as e:
            last_err = str(e)

    return [], last_err

def bersihkan_daftar():
    for widget in scroll_frame.winfo_children():
        widget.destroy()

def cari_kata(event=None, mode_override=None):
    if event and event.keysym == "Return":
        return

    prefix = entry_kata.get().strip().lower()
    if not prefix or not prefix[0].isalpha():
        bersihkan_daftar()
        daftar_hasil_sekarang.clear()
        status_label.configure(text="Siap digunakan", text_color=TEXT_MUTED)
        return

    huruf_awal = prefix[0]
    mode = mode_override if mode_override else segmented_mode.get()
    status_label.configure(text=f"Mencari '{prefix}'...", text_color=TEXT_MUTED)

    def proses():
        semua_kata, err = ambil_kata(huruf_awal)
        if err:
            root.after(0, lambda: status_label.configure(text=f"Error: {err}", text_color="#EF4444"))
            return

        hasil = [
            k for k in semua_kata
            if k.startswith(prefix) and len(k) > len(prefix) and k not in kata_terpakai
        ]

        if mode == "Serang":
            hasil.sort(key=skor_serang)
        elif mode == "Pendek":
            hasil.sort(key=len)
        elif mode == "Panjang":
            hasil.sort(key=len, reverse=True)

        def update_ui():
            if entry_kata.get().strip().lower() != prefix:
                return

            bersihkan_daftar()
            daftar_hasil_sekarang.clear()
            daftar_hasil_sekarang.extend(hasil[:30])

            for idx, kata in enumerate(daftar_hasil_sekarang):
                is_top = (idx == 0)
                btn = ctk.CTkButton(
                    scroll_frame,
                    text=f"⚡ {kata}" if is_top else kata,
                    anchor="w",
                    height=32,
                    corner_radius=8,
                    font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold" if is_top else "normal"),
                    fg_color=ACCENT_COLOR if is_top else "#1E293B",
                    hover_color=ACCENT_HOVER if is_top else "#334155",
                    text_color="#FFFFFF",
                    command=lambda k=kata: kirim_ke_roblox(k)
                )
                btn.pack(fill="x", pady=2, padx=2)

            status_label.configure(
                text=f"{len(hasil)} kata ditemukan • Tekan Enter",
                text_color="#38BDF8" if hasil else TEXT_MUTED
            )

        root.after(0, update_ui)

    threading.Thread(target=proses, daemon=True).start()

def kirim_ke_roblox(kata, is_retry=False):
    global prefix_terakhir, panjang_ketik_terakhir, sisa_cadangan

    if not is_retry:
        prefix = entry_kata.get().strip().lower()
        prefix_terakhir = prefix
        sisa_cadangan = [k for k in daftar_hasil_sekarang if k != kata]
        entry_kata.delete(0, "end")
        bersihkan_daftar()
        daftar_hasil_sekarang.clear()
    else:
        prefix = prefix_terakhir

    kata_terpakai.add(kata)
    teks_ketik = kata[len(prefix):]
    jumlah_hapus = panjang_ketik_terakhir if is_retry else 0
    panjang_ketik_terakhir = len(teks_ketik)

    delay_detik = slider_kecepatan.get() / 1000.0
    status_label.configure(
        text=f"{'Ganti -> ' if is_retry else 'Mengetik: '}{teks_ketik}",
        text_color="#F59E0B" if is_retry else "#22C55E"
    )

    def jalankan_ketik():
        roblox_wins = gw.getWindowsWithTitle("Roblox")
        if roblox_wins:
            try:
                roblox_wins[0].activate()
            except Exception:
                pass

        time.sleep(0.15)

        if jumlah_hapus > 0:
            for _ in range(jumlah_hapus):
                pydirectinput.press("backspace")
                time.sleep(0.015)
            time.sleep(0.05)

        for huruf in teks_ketik:
            pydirectinput.press(huruf)
            time.sleep(delay_detik)

        pydirectinput.press("enter")

    threading.Thread(target=jalankan_ketik, daemon=True).start()

def ganti_kata_otomatis():
    global sisa_cadangan
    sisa_cadangan = [k for k in sisa_cadangan if k not in kata_terpakai]
    if not sisa_cadangan:
        status_label.configure(text="Kata cadangan habis!", text_color="#EF4444")
        return

    kata_baru = sisa_cadangan.pop(0)
    kirim_ke_roblox(kata_baru, is_retry=True)

def ketik_hasil_teratas(event=None):
    if not daftar_hasil_sekarang:
        return
    kirim_ke_roblox(daftar_hasil_sekarang[0])

def reset_riwayat():
    global prefix_terakhir, panjang_ketik_terakhir, sisa_cadangan
    kata_terpakai.clear()
    prefix_terakhir = ""
    panjang_ketik_terakhir = 0
    sisa_cadangan = []
    cari_kata()
    status_label.configure(text="Riwayat ronde direset", text_color="#F59E0B")

def update_label_kecepatan(val):
    ms = int(float(val))
    if ms <= 25:
        ket = "Cepat"
    elif ms <= 80:
        ket = "Normal"
    else:
        ket = "Santai"
    label_kecepatan.configure(text=f"Jeda Ketik: {ms} ms ({ket})")

# ================= SETUP UI =================
root = ctk.CTk()
root.title("Built by Rasen Mpruy")
root.geometry("320x560")
root.configure(fg_color=BG_COLOR)
root.attributes("-topmost", True)
root.resizable(False, False)

# Header + Logo
header_frame = ctk.CTkFrame(root, fg_color="transparent")
header_frame.pack(fill="x", padx=16, pady=(14, 6))

# Muat logo.png (ganti namanya jika file kamu .jpg)
logo_image = None
try:
    img_path = resource_path("logo.jpg")
    pil_img = Image.open(img_path)
    logo_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(32, 32))
except Exception:
    pass  # Kalau file logo belum ada, aplikasi tetap jalan normal tanpa crash

if logo_image:
    ctk.CTkLabel(header_frame, image=logo_image, text="").pack(side="left", padx=(0, 10))

ctk.CTkLabel(
    header_frame,
    text="Built by Rasen Mpruyyy",
    font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
    text_color="#F8FAFC"
).pack(side="left")

# Input Pencarian
entry_kata = ctk.CTkEntry(
    root,
    placeholder_text="Ketik awalan kata lalu Enter...",
    height=40,
    corner_radius=10,
    font=ctk.CTkFont(family="Segoe UI", size=14),
    fg_color=CARD_COLOR,
    border_color="#334155",
    border_width=1
)
entry_kata.pack(fill="x", padx=16, pady=(4, 10))
entry_kata.bind("<KeyRelease>", cari_kata)
entry_kata.bind("<Return>", ketik_hasil_teratas)

# Panel Pengaturan (Card)
control_card = ctk.CTkFrame(root, fg_color=CARD_COLOR, corner_radius=12)
control_card.pack(fill="x", padx=16, pady=(0, 10))

segmented_mode = ctk.CTkSegmentedButton(
    control_card,
    values=["Normal", "Serang", "Pendek", "Panjang"],
    command=lambda val: cari_kata(mode_override=val),
    selected_color=ACCENT_COLOR,
    selected_hover_color=ACCENT_HOVER,
    unselected_color="#1E293B",
    unselected_hover_color="#334155",
    font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold")
)
segmented_mode.set("Serang")
segmented_mode.pack(fill="x", padx=10, pady=(10, 10))

label_kecepatan = ctk.CTkLabel(
    control_card,
    text="Jeda Ketik: 30 ms (Normal)",
    font=ctk.CTkFont(family="Segoe UI", size=11),
    text_color=TEXT_MUTED
)
label_kecepatan.pack(anchor="w", padx=12)

slider_kecepatan = ctk.CTkSlider(
    control_card,
    from_=10,
    to=200,
    number_of_steps=38,
    progress_color=ACCENT_COLOR,
    button_color="#F8FAFC",
    button_hover_color="#CBD5E1",
    command=update_label_kecepatan
)
slider_kecepatan.set(30)
slider_kecepatan.pack(fill="x", padx=12, pady=(2, 12))

# Status Bar
status_label = ctk.CTkLabel(
    root,
    text="Siap digunakan",
    font=ctk.CTkFont(family="Segoe UI", size=11),
    text_color=TEXT_MUTED
)
status_label.pack(anchor="w", padx=18, pady=(0, 4))

# Daftar Kata (Scrollable)
scroll_frame = ctk.CTkScrollableFrame(
    root,
    fg_color=CARD_COLOR,
    corner_radius=12,
    scrollbar_button_color="#334155",
    scrollbar_button_hover_color="#475569"
)
scroll_frame.pack(fill="both", expand=True, padx=16, pady=(0, 8))

# Tombol Ganti Kata (Auto-Backspace)
btn_ganti = ctk.CTkButton(
    root,
    text="🔄 Ganti Kata (Auto Backspace)",
    command=ganti_kata_otomatis,
    height=34,
    corner_radius=8,
    fg_color="#D97706",
    hover_color="#B45309",
    font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold")
)
btn_ganti.pack(fill="x", padx=16, pady=(0, 6))

# Tombol Reset
btn_reset = ctk.CTkButton(
    root,
    text="Reset Riwayat Ronde",
    command=reset_riwayat,
    height=30,
    corner_radius=8,
    fg_color="#1E293B",
    hover_color="#334155",
    font=ctk.CTkFont(family="Segoe UI", size=11)
)
btn_reset.pack(fill="x", padx=16, pady=(0, 8))

# Footer Credit
ctk.CTkLabel(
    root,
    text="Dibuat oleh Rasen",
    font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
    text_color="#64748B"
).pack(pady=(0, 10))

entry_kata.focus()
root.mainloop()