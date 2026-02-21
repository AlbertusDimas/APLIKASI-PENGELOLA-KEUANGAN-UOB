import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

# ================== KONFIG ==================
st.set_page_config(
    page_title="Pengelola Keuangan",
    layout="wide",
    page_icon="💰"
)

DATA_FILE = "keuangan.csv"
COLUMNS = ["Tanggal", "Deskripsi", "Jumlah", "Kategori", "Tipe", "Catatan"]

# ================== DATA ==================
def load_data():
    try:
        df = pd.read_csv(DATA_FILE)
        df["Tanggal"] = pd.to_datetime(df["Tanggal"])
        return df
    except:
        return pd.DataFrame(columns=COLUMNS)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

df = load_data()

st.title("💰 Pengelola Keuangan Pribadi")

tab1, tab2, tab3, tab4 = st.tabs([
    "Dashboard",
    "Input Transaksi",
    "Edit Data",
    "Grafik"
])

# ================== DASHBOARD ==================
with tab1:
    st.subheader("Ringkasan")

    if df.empty:
        st.info("Belum ada data transaksi.")
    else:
        saldo = df["Jumlah"].sum()
        pendapatan = df[df["Tipe"] == "Pendapatan"]["Jumlah"].sum()
        pengeluaran = -df[df["Tipe"] == "Pengeluaran"]["Jumlah"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Saldo", f"Rp {saldo:,.0f}")
        c2.metric("Pendapatan", f"Rp {pendapatan:,.0f}")
        c3.metric("Pengeluaran", f"Rp {pengeluaran:,.0f}")

        st.subheader("5 Transaksi Terakhir")
        st.dataframe(
            df.tail(5).style.format({"Jumlah": "Rp {:,.0f}"}),
            use_container_width=True
        )

# ================== INPUT ==================
with tab2:
    st.subheader("Tambah Transaksi")

    tanggal = st.date_input("Tanggal", date.today())
    deskripsi = st.text_input("Deskripsi")
    jumlah = st.number_input("Jumlah (Rp)", min_value=0.0, step=1000.0)
    tipe = st.radio("Tipe", ["Pendapatan", "Pengeluaran"])
    kategori = st.selectbox(
        "Kategori",
        ["Gaji", "Makan", "Transport", "Belanja", "Hiburan", "Lainnya"]
    )
    catatan = st.text_area("Catatan")

    if st.button("Tambah Transaksi"):
        if deskripsi and jumlah > 0:
            nilai = jumlah if tipe == "Pendapatan" else -jumlah
            df.loc[len(df)] = [
                tanggal, deskripsi, nilai, kategori, tipe, catatan
            ]
            save_data(df)
            st.success("Transaksi berhasil ditambahkan")
            st.rerun()
        else:
            st.error("Deskripsi dan jumlah wajib diisi")

# ================== EDIT ==================
with tab3:
    st.subheader("Edit Data")

    if df.empty:
        st.info("Belum ada data.")
    else:
        edited_df = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True
        )

        if not edited_df.equals(df):
            save_data(edited_df)
            st.success("Perubahan disimpan")
            st.rerun()

        if st.button("Hapus Semua Data"):
            df = pd.DataFrame(columns=COLUMNS)
            save_data(df)
            st.warning("Semua data dihapus")
            st.rerun()

# ================== GRAFIK ==================
with tab4:
    st.subheader("Visualisasi")

    if df.empty:
        st.info("Belum ada data untuk divisualisasikan.")
    else:
        df_plot = df.copy()
        df_plot["Ukuran"] = df_plot["Jumlah"].abs()

        fig = px.scatter(
            df_plot,
            x="Tanggal",
            y="Jumlah",
            color="Tipe",
            size="Ukuran",
            hover_data=["Deskripsi", "Kategori"],
            title="Scatter Transaksi per Tanggal"
        )

        st.plotly_chart(fig, use_container_width=True)