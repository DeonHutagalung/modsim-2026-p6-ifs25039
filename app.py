import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px

# ================================
# CONFIG
# ================================
st.set_page_config(
    page_title="Simulasi Pembagian Lembar Jawaban Ujian",
    layout="wide"
)

# ================================
# CSS CUSTOM (BIAR LEBIH KEREN)
# ================================
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }

    .subtitle {
        text-align: center;
        color: #64748B;
        margin-bottom: 30px;
    }

    .metric-card {
        background: linear-gradient(135deg, #6366F1, #3B82F6);
        padding: 15px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0px 4px 15px rgba(0,0,0,0.1);
    }

    .stButton > button {
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        color: white;
        border-radius: 10px;
        height: 3em;
        width: 100%;
        font-size: 16px;
        border: none;
    }

    .stButton > button:hover {
        transform: scale(1.05);
        transition: 0.2s;
    }
</style>
""", unsafe_allow_html=True)

# ================================
# HEADER
# ================================
st.markdown('<div class="main-title">📊 Simulasi Pembagian Lembar Jawaban Ujian</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Analisis waktu tunggu dan efisiensi distribusi lembar jawaban kepada peserta ujian</div>', unsafe_allow_html=True)

# ================================
# SIDEBAR INPUT
# ================================
st.sidebar.header("⚙️ Parameter Simulasi")

n_sim = st.sidebar.slider("Jumlah Simulasi", 100, 10000, 1000)

arrival_rate = st.sidebar.number_input("Kecepatan Kedatangan Siswa (λ)", value=5.0)
service_rate = st.sidebar.number_input("Kecepatan Pembagian Lembar (μ)", value=7.0)

# ================================
# SIMULATION FUNCTION
# ================================
def run_simulation(n, lam, mu):
    interarrival = np.random.exponential(1/lam, n)
    service = np.random.exponential(1/mu, n)

    arrival_time = np.cumsum(interarrival)
    start_time = np.zeros(n)
    finish_time = np.zeros(n)
    waiting_time = np.zeros(n)

    for i in range(n):
        if i == 0:
            start_time[i] = arrival_time[i]
        else:
            start_time[i] = max(arrival_time[i], finish_time[i-1])

        waiting_time[i] = start_time[i] - arrival_time[i]
        finish_time[i] = start_time[i] + service[i]

    utilization = service / (finish_time - arrival_time + 1e-9)

    df = pd.DataFrame({
        "Waiting_Time": waiting_time,
        "Service_Time": service,
        "Utilization": utilization
    })

    # CLEAN DATA
    df = df.apply(pd.to_numeric, errors='coerce')
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()

    return df

# ================================
# RUN BUTTON
# ================================
if st.button("🚀 Jalankan Simulasi"):
    results = run_simulation(n_sim, arrival_rate, service_rate)

    st.success("Simulasi berhasil dijalankan!")

    # ================================
    # METRICS
    # ================================
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{results['Waiting_Time'].mean():.4f}</h3>
            <p>Rata-rata Waktu Tunggu</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{results['Service_Time'].mean():.4f}</h3>
            <p>Rata-rata Waktu Layanan</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{results['Utilization'].mean():.4f}</h3>
            <p>Tingkat Utilisasi</p>
        </div>
        """, unsafe_allow_html=True)

    # ================================
    # VISUALISASI
    # ================================
    st.subheader("Distribusi Waktu Tunggu")
    fig1 = px.histogram(results, x="Waiting_Time", nbins=30)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Distribusi Waktu Layanan")
    fig2 = px.histogram(results, x="Service_Time", nbins=30)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Distribusi Utilisasi")

    util = results["Utilization"]

    if len(util) == 0:
        st.warning("Data utilization kosong")

    elif util.nunique() <= 1:
        st.info(f"Utilisasi konstan = {util.iloc[0]:.4f}")

    else:
        bins = min(20, util.nunique())
        fig3 = px.histogram(util, nbins=bins)
        st.plotly_chart(fig3, use_container_width=True)

    # ================================
    # DATA
    # ================================
    st.subheader("Data Sampel")
    st.dataframe(results.head(50))