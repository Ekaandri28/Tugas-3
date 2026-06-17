import streamlit as st
import time
from collections import OrderedDict

# Konfigurasi Halaman Web
st.set_page_config(page_title="Cache & CDN Simulator", layout="wide", initial_sidebar_state="expanded")

# --- DATABASE & CACHE STATE MANAGEMENT (SESSION STATE) ---
if 'db' not in st.session_state:
    st.session_state.db = {
        "ID_001": "Budi - Paket Basic (Iklan)",
        "ID_002": "Siti - Paket Mobile",
        "ID_003": "Andi - Paket Basic (Iklan)",
        "ID_004": "Deni - Paket Premium 4K"
    }

if 'cache' not in st.session_state:
    st.session_state.cache = OrderedDict()

if 'logs' not in st.session_state:
    st.session_state.logs = []

CAPACITY = 2 # Batas Maksimal RAM Redis dalam simulasi

# Fungsi Pembantu
def log_sistem(tipe, pesan):
    timestamp = time.strftime("%H:%M:%S")
    st.session_state.logs.insert(0, f"[{timestamp}] [{tipe}] {pesan}")

# --- TAMPILAN UTAMA WEB ---
st.title("🎬 Platform Streaming Video: Dashboard Caching & CDN")
st.markdown("Simulasi interaktif strategi *Cache-Aside*, *Redis In-Memory*, *LRU Eviction*, *Invalidation*, dan *CDN*.")
st.write("---")

# Membagi Layar Menjadi 2 Kolom: Kiri (Kontrol) | Kanan (Monitor Sistem)
kolom_kontrol, kolom_monitor = st.columns([1.2, 1])

with kolom_kontrol:
    st.header("🎮 Panel Kontrol Pengujian")
    
    # ------------------------------------------------------
    # TABS SKENARIO
    # ------------------------------------------------------
    tab1, tab2, tab3 = st.tabs(["👤 Skenario User Login (Cache)", "🔄 Upgrade Paket (Invalidation)", "⚡ Nonton Film (CDN)"])
    
    with tab1:
        st.subheader("Strategi Cache-Aside & LRU Eviction")
        st.caption("Pilih user untuk mensimulasikan login/membuka aplikasi. Perhatikan kecepatan waktu eksekusinya!")
        
        user_terpilih = st.selectbox("Pilih Sesi User:", list(st.session_state.db.keys()), format_func=lambda x: f"{x} - {st.session_state.db[x].split(' - ')[0]}")
        
        if st.button("🚀 Kirim Request (Buka Aplikasi)", use_container_width=True):
            start_time = time.time()
            
            # Cek di Cache (Redis)
            if user_terpilih in st.session_state.cache:
                # Cache Hit
                st.session_state.cache.move_to_end(user_terpilih) # Tandai sebagai yang paling baru diakses
                durasi = time.time() - start_time
                st.success(f"⚡ CACHE HIT! Profil diambil dari RAM Redis dalam {durasi:.4f} detik (Instan).")
                log_sistem("REDIS", f"CACHE HIT untuk {user_terpilih}. Data dikirim langsung dari RAM.")
            else:
                # Cache Miss
                st.warning("⚠️ CACHE MISS! Data tidak ditemukan di Redis. Mengambil dari Database Utama...")
                with st.spinner("Mengambil data dari Harddisk Database..."):
                    time.sleep(1.2) # Simulasi DB query lambat
                
                data_from_db = st.session_state.db[user_terpilih]
                
                # Simpan ke Cache Redis
                if user_terpilih in st.session_state.cache:
                    st.session_state.cache.move_to_end(user_terpilih)
                st.session_state.cache[user_terpilih] = data_from_db
                
                durasi = time.time() - start_time
                st.info(f"🐢 Selesai! Data diambil dari Database Utama dalam {durasi:.2f} detik. Data sekarang disimpan di Redis.")
                log_sistem("DATABASE", f"CACHE MISS untuk {user_terpilih}. Terpaksa membaca Harddisk DB.")
                log_sistem("REDIS", f"Menyimpan data {user_terpilih} ke dalam Cache.")
                
                # Cek Eviction jika kapasitas penuh
                if len(st.session_state.cache) > CAPACITY:
                    item_terhapus, _ = st.session_state.cache.popitem(last=False)
                    log_sistem("EVICTION (LRU)", f"RAM Penuh! Sesi terlama [{item_terhapus}] otomatis ditendang dari Redis.")
    
    with tab2:
        st.subheader("Cache Invalidation")
        st.caption("Simulasi jika user melakukan upgrade paket. Cache lama harus dibuang agar data tidak basi.")
        
        user_upgrade = st.selectbox("Pilih User yang Upgrade:", list(st.session_state.db.keys()), key="upgrade_box", format_func=lambda x: f"{x} - {st.session_state.db[x].split(' - ')[0]}")
        
        if st.button("👑 Upgrade ke Paket Premium 4K", use_container_width=True):
            nama_user = st.session_state.db[user_upgrade].split(" - ")[0]
            status_baru = f"{nama_user} - Paket Premium 4K"
            
            # Update Database Utama
            st.session_state.db[user_upgrade] = status_baru
            log_sistem("DATABASE", f"Status {user_upgrade} diperbarui di DB menjadi Premium 4K.")
            
            # Proses Invalidation
            if user_upgrade in st.session_state.cache:
                del st.session_state.cache[user_upgrade]
                log_sistem("INVALIDATION", f"Cache lama untuk {user_upgrade} DIHAPUS agar tidak terjadi data basi.")
                st.error(f"💥 Cache lama {user_upgrade} di-invalidasi (Dihapus dari Redis).")
            else:
                st.info("Data tidak ada di Redis, database berhasil diperbarui.")

    with tab3:
        st.subheader("Content Delivery Network (CDN)")
        st.caption("Aset berat (Gambar/Video) langsung ditarik dari Server Edge CDN terdekat (Jakarta), bukan dari Database pusat.")
        
        aset = st.radio("Pilih File yang Ingin Dimuat:", ["poster_film.jpg (Gambar HD)", "trailer_megalodon.mp4 (Video 1080p)"])
        
        if st.button("🎬 Jalankan / Ambil File Asset", use_container_width=True):
            start_time = time.time()
            time.sleep(0.05) # Jauh lebih cepat dari DB
            durasi = time.time() - start_time
            
            st.video("https://www.w3schools.com/html/mov_bbb.mp4") if "Video" in aset else st.image("https://via.placeholder.com/600x250.png?text=Poster+Film+HD+dari+CDN+Jakarta")
            st.success(f"🚀 Berhasil memuat {aset} melalui Edge Server CDN terdekat dalam {durasi:.4f} detik!")
            log_sistem("CDN", f"Aset {aset.split(' ')[0]} berhasil dikirim dari Edge Node terdekat ke user.")

with kolom_monitor:
    st.header("🖥️ Monitor Status Sistem")
    
    # Visualisasi RAM Redis
    st.subheader(f"🧠 In-Memory Cache (RAM Redis) - [{len(st.session_state.cache)}/{CAPACITY}]")
    if st.session_state.cache:
        for k, v in list(st.session_state.cache.items()):
            st.code(f"🔑 Key: {k} \n   📄 Value: {v}", language="text")
    else:
        st.info("RAM Redis Kosong.")
        
    # Visualisasi Database Utama
    with st.expander("💾 Lihat Isi Database Utama (Harddisk Origin Server)"):
        st.json(st.session_state.db)
        
    # Live Log Terminal
    st.subheader("📜 Live System Log Terminal")
    if st.session_state.logs:
        log_box = "\n".join(st.session_state.logs)
        st.text_area(label="Terminal", value=log_box, height=250, label_visibility="collapsed")
    else:
        st.text("Belum ada aktivitas transaksi data.")