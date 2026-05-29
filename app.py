import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(page_title="Portal Data Satpel PVP", layout="wide")

# ==========================================
# PENGAMBILAN & PEMBERSIHAN DATA (BACKEND)
# ==========================================
SHEET_ID = "1p4YrnYUHhFLxQMquLhgf-Rvtz-ivyZ6d0EwMe7t2dT4"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(ttl=60)
def load_and_clean_data():
    try:
        df = pd.read_csv(CSV_URL)
        
        # 1. Hapus baris kosong jika ada
        df = df.dropna(how='all')
        
        # 2. FILTER PENTING: Kecualikan peserta yang statusnya "resign" (mengabaikan huruf besar/kecil)
        if 'status_peserta' in df.columns:
            df = df[~df['status_peserta'].astype(str).str.lower().str.contains('resign', na=False)]
            
        return df
    except Exception as e:
        return pd.DataFrame()

df = load_and_clean_data()

# ==========================================
# SIDEBAR: MENU NAVIGASI
# ==========================================
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c3/Kemnaker_Logo.png/600px-Kemnaker_Logo.png", width=150)
st.sidebar.title("📌 Menu Navigasi")

if df.empty:
    st.error("⚠️ Data tidak dapat diakses atau kosong. Pastikan link Google Sheets sudah diset 'Anyone with the link' (Viewer).")
else:
    # Ambil daftar kejuruan unik untuk dijadikan menu
    if 'nama_program' in df.columns:
        daftar_kejuruan = df['nama_program'].dropna().unique().tolist()
        daftar_kejuruan.sort() # Urutkan sesuai abjad
    else:
        daftar_kejuruan = []

    # Buat Opsi Menu
    menu_options = ["Dashboard Utama"] + daftar_kejuruan
    selected_menu = st.sidebar.radio("Pilih Halaman:", menu_options)

    # ==========================================
    # HALAMAN 1: DASHBOARD UTAMA
    # ==========================================
    if selected_menu == "Dashboard Utama":
        st.title("📊 Dashboard Utama Pelatihan Vokasi")
        st.markdown("Ringkasan data seluruh peserta pelatihan aktif (**tidak termasuk peserta yang resign**).")
        
        # --- METRIK UTAMA KESELURUHAN ---
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("👥 Total Peserta Aktif", f"{len(df)} Orang")
        
        if 'usia' in df.columns:
            col2.metric("🎂 Rata-rata Usia", f"{round(df['usia'].mean(), 1)} Tahun")
        if 'spi_assessment_score' in df.columns:
            col3.metric("📈 Rata-rata SPI", f"{round(df['spi_assessment_score'].mean(), 1)}")
        if 'siaplatih_assessment_score' in df.columns:
            col4.metric("🚀 Rata-rata SiapLatih", f"{round(df['siaplatih_assessment_score'].mean(), 1)}")
        
        st.markdown("---")
        
        # --- JUMLAH PENDAFTAR PER KEJURUAN ---
        st.subheader("📈 Jumlah Peserta per Kejuruan")
        if 'nama_program' in df.columns:
            pendaftar_count = df['nama_program'].value_counts().reset_index()
            pendaftar_count.columns = ['Kejuruan', 'Jumlah Peserta']
            
            fig_pendaftar = px.bar(pendaftar_count, x='Jumlah Peserta', y='Kejuruan', orientation='h', 
                                   color='Kejuruan', text_auto=True)
            fig_pendaftar.update_layout(showlegend=False, yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig_pendaftar, use_container_width=True)

        # --- VISUALISASI STATUS ASESMEN & PENDIDIKAN ---
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("🎓 Distribusi Latar Belakang Pendidikan")
            if 'last_education' in df.columns:
                pendidikan_data = df['last_education'].fillna('Tidak Diketahui')
                fig_edu = px.pie(pendidikan_data, names=pendidikan_data, hole=0.4)
                st.plotly_chart(fig_edu, use_container_width=True)

        with col_chart2:
            st.subheader("📝 Status Pengisian SPI Keseluruhan")
            if 'spi_assessment_filled' in df.columns:
                spi_data = df['spi_assessment_filled'].fillna('Belum')
                fig_spi = px.pie(spi_data, names=spi_data, hole=0.4,
                                 color_discrete_map={'Sudah':'#2ecc71', 'Belum':'#e74c3c'})
                st.plotly_chart(fig_spi, use_container_width=True)

    # ==========================================
    # HALAMAN 2: DASHBOARD PER KEJURUAN
    # ==========================================
    else:
        st.title(f"🛠️ Data Kejuruan: {selected_menu}")
        st.markdown(f"Rincian performa dan profil peserta khusus untuk program **{selected_menu}**.")
        
        # Filter dataframe berdasarkan menu/kejuruan yang dipilih
        df_kejuruan = df[df['nama_program'] == selected_menu]
        
        # --- METRIK KHUSUS KEJURUAN ---
        col1, col2, col3 = st.columns(3)
        col1.metric(f"👥 Peserta {selected_menu}", f"{len(df_kejuruan)} Orang")
        if 'spi_assessment_score' in df.columns:
            col2.metric("📈 Rata-rata SPI", f"{round(df_kejuruan['spi_assessment_score'].mean(), 1)}")
        if 'siaplatih_assessment_score' in df.columns:
            col3.metric("🚀 Rata-rata SiapLatih", f"{round(df_kejuruan['siaplatih_assessment_score'].mean(), 1)}")
            
        st.markdown("---")

        # --- VISUALISASI KHUSUS KEJURUAN ---
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.subheader("Pendidikan Peserta (Kejuruan Ini)")
            if 'last_education' in df_kejuruan.columns:
                edu_kej = df_kejuruan['last_education'].fillna('Tidak Diketahui').value_counts().reset_index()
                edu_kej.columns = ['Pendidikan', 'Jumlah']
                fig_edu_kej = px.bar(edu_kej, x='Pendidikan', y='Jumlah', color='Pendidikan', text_auto=True)
                st.plotly_chart(fig_edu_kej, use_container_width=True)

        with col_chart2:
            st.subheader("Skor SPI vs SiapLatih (Kejuruan Ini)")
            if 'spi_assessment_score' in df_kejuruan.columns and 'siaplatih_assessment_score' in df_kejuruan.columns:
                fig_scatter = px.scatter(df_kejuruan, x='spi_assessment_score', y='siaplatih_assessment_score', 
                                         hover_name='peserta' if 'peserta' in df_kejuruan.columns else None,
                                         labels={
                                             'spi_assessment_score': 'Skor SPI', 
                                             'siaplatih_assessment_score': 'Skor SiapLatih'
                                         }, size_max=15)
                fig_scatter.update_traces(marker=dict(size=12, color='#3498db', opacity=0.7))
                st.plotly_chart(fig_scatter, use_container_width=True)

        # --- TABEL DATA LENGKAP ---
        st.markdown("---")
        st.subheader("📋 Tabel Data Peserta")
        
        # Kolom yang relevan untuk ditampilkan di tabel
        kolom_target = ['peserta', 'usia', 'no_hp', 'last_education', 
                        'spi_assessment_filled', 'spi_assessment_score', 
                        'siaplatih_assessment_score', 'status_peserta']
        kolom_tersedia = [col for col in kolom_target if col in df_kejuruan.columns]
        
        st.dataframe(df_kejuruan[kolom_tersedia], use_container_width=True, hide_index=True)