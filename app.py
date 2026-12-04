import cv2
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
from PIL import Image

st.set_page_config(page_title="NightVision DSP", page_icon="🌙", layout="wide")
st.title("🌙 NightVision DSP")
st.caption("ระบบปรับปรุงภาพกลางคืนด้วย Digital Signal Processing")

def to_bgr(pil_img):
    rgb = np.array(pil_img.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

def to_rgb(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

def gamma_correct(img, gamma):
    lut = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)]).clip(0, 255).astype(np.uint8)
    return cv2.LUT(img, lut)

def clahe_enhance(img, clip_limit, tile):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=float(clip_limit), tileGridSize=(int(tile), int(tile)))
    out = cv2.merge((clahe.apply(l), a, b))
    return cv2.cvtColor(out, cv2.COLOR_LAB2BGR)

def denoise(img, method, kernel):
    if method == "ไม่กรอง":
        return img
    if method == "Gaussian":
        return cv2.GaussianBlur(img, (kernel, kernel), 0)
    if method == "Median":
        return cv2.medianBlur(img, kernel)
    if method == "Bilateral":
        return cv2.bilateralFilter(img, 7, 25 * kernel / 5, 25 * kernel / 5)
    return img

def histogram(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    fig, ax = plt.subplots(figsize=(7, 2.6))
    ax.hist(gray.ravel(), bins=256, range=(0, 256))
    ax.set(xlim=(0, 255), xlabel="Pixel intensity", ylabel="Pixel count", title="Grayscale Histogram")
    fig.tight_layout()
    return fig

def fft_spectrum(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    fft = np.fft.fftshift(np.fft.fft2(gray))
    mag = 20 * np.log(np.abs(fft) + 1)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.imshow(mag, cmap="gray")
    ax.set_title("2D FFT Magnitude Spectrum")
    ax.axis("off")
    fig.tight_layout()
    return fig

with st.sidebar:
    st.header("ตั้งค่าการประมวลผล")
    gamma = st.slider("Gamma Correction", 0.20, 2.00, 0.65, 0.05)
    use_clahe = st.checkbox("เปิดใช้ CLAHE", True)
    clip = st.slider("CLAHE Clip Limit", 1.0, 5.0, 2.0, 0.5)
    tile = st.select_slider("CLAHE Tile Size", [4, 8, 12, 16], value=8)
    method = st.selectbox("ตัวกรองลด Noise", ["ไม่กรอง", "Gaussian", "Median", "Bilateral"])
    kernel = st.select_slider("ขนาด/ความแรงตัวกรอง", [3, 5, 7, 9], value=5)

uploaded = st.file_uploader("อัปโหลดภาพกลางคืน (JPG, JPEG, PNG)", type=["jpg", "jpeg", "png"])
if uploaded is None:
    st.info("อัปโหลดภาพเพื่อเริ่มทดลองปรับปรุงภาพ")
    st.markdown("""
    **กระบวนการ DSP:** Gamma Correction → CLAHE (เลือกเปิด/ปิด) → Noise Filtering
    จากนั้นวิเคราะห์ผลด้วย Histogram และ 2D FFT
    """)
else:
    try:
        original = to_bgr(Image.open(uploaded))
        h, w = original.shape[:2]
        scale = min(1.0, 1600 / max(h, w))
        if scale < 1:
            original = cv2.resize(original, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        result = gamma_correct(original, gamma)
        if use_clahe:
            result = clahe_enhance(result, clip, tile)
        result = denoise(result, method, kernel)

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("ภาพต้นฉบับ")
            st.image(to_rgb(original), use_container_width=True)
        with c2:
            st.subheader("ภาพหลังประมวลผล")
            st.image(to_rgb(result), use_container_width=True)

        gray_before = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
        gray_after = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        m1, m2, m3 = st.columns(3)
        m1.metric("ความสว่างเฉลี่ยก่อน", f"{gray_before.mean():.2f}")
        m2.metric("ความสว่างเฉลี่ยหลัง", f"{gray_after.mean():.2f}", f"{gray_after.mean()-gray_before.mean():+.2f}")
        m3.metric("ขนาดภาพ", f"{original.shape[1]} × {original.shape[0]}")
        st.caption("ค่าเฉลี่ยความสว่างที่เพิ่มขึ้นไม่ได้ยืนยันว่าคุณภาพดีขึ้นเสมอ ต้องพิจารณารายละเอียดและ Noise ร่วมด้วย")

        st.subheader("Histogram เปรียบเทียบ")
        c1, c2 = st.columns(2)
        with c1:
            st.pyplot(histogram(original), clear_figure=True)
        with c2:
            st.pyplot(histogram(result), clear_figure=True)

        with st.expander("วิเคราะห์ภาพใน Frequency Domain ด้วย 2D FFT"):
            c1, c2 = st.columns(2)
            with c1:
                st.pyplot(fft_spectrum(original), clear_figure=True)
            with c2:
                st.pyplot(fft_spectrum(result), clear_figure=True)

        ok, encoded = cv2.imencode(".png", result)
        if ok:
            st.download_button("ดาวน์โหลดภาพที่ปรับปรุงแล้ว", encoded.tobytes(),
                               "nightvision_enhanced.png", "image/png")
    except Exception as e:
        st.error(f"ไม่สามารถอ่านหรือประมวลผลภาพได้: {e}")

st.divider()
st.caption("NightVision DSP | โครงงานเพื่อการศึกษา — การปรับภาพไม่สามารถกู้คืนรายละเอียดที่ไม่เคยถูกบันทึกได้")
