# NightVision DSP 🌙

ระบบทดลองปรับปรุงภาพกลางคืนด้วย Digital Signal Processing (DSP) พัฒนาด้วย Python, OpenCV และ Streamlit

## ความสามารถ
- อัปโหลดภาพ JPG / JPEG / PNG
- Gamma Correction เพื่อปรับความสว่าง
- CLAHE เพื่อเพิ่ม Contrast เฉพาะบริเวณ
- Gaussian, Median และ Bilateral filtering เพื่อลด Noise
- เปรียบเทียบภาพก่อนและหลังประมวลผล
- แสดง Grayscale Histogram และ 2D FFT Magnitude Spectrum
- ดาวน์โหลดภาพผลลัพธ์เป็น PNG

## ทดลองใช้งานบนเครื่องตัวเอง (Windows)

1. ติดตั้ง Python 3.10 หรือใหม่กว่า
2. เปิด PowerShell ในโฟลเดอร์โปรเจกต์
3. สร้าง Virtual Environment:

   ```powershell
   python -m venv .venv
   ```

4. ติดตั้งไลบรารี:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. เปิดแอป:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

## Deploy ผ่าน Streamlit Community Cloud

1. สร้าง GitHub repository ชื่อ `NightVision-DSP`
2. อัปโหลด `app.py`, `requirements.txt`, `README.md` และ `.gitignore`
3. เข้า https://share.streamlit.io/
4. เลือก **Create app** แล้วเชื่อมบัญชี GitHub
5. เลือก repository, branch `main`, และ Main file path `app.py`
6. กด **Deploy**

## หลักการ DSP
- **Gamma Correction:** ปรับระดับความเข้มของพิกเซลด้วยสมการ `Iout = 255 × (Iin / 255)^gamma` โดย gamma ต่ำกว่า 1 จะทำให้ภาพสว่างขึ้น
- **CLAHE:** แบ่งภาพเป็นบริเวณย่อย ปรับ Contrast และจำกัดการขยาย Histogram เพื่อลดการขยาย Noise มากเกินไป
- **Spatial Filtering:** ใช้ Gaussian, Median หรือ Bilateral filter ลดสัญญาณรบกวน โดยแต่ละวิธีมีผลต่อขอบและรายละเอียดต่างกัน
- **2D FFT:** วิเคราะห์องค์ประกอบความถี่เชิงพื้นที่ของภาพ
- **Histogram:** แสดงการกระจายระดับความเข้มของพิกเซล

## ข้อจำกัด
การเพิ่มความสว่างอาจทำให้ Noise เด่นขึ้น และไม่สามารถกู้คืนรายละเอียดที่เซนเซอร์ไม่ได้บันทึกไว้ได้ ค่าเฉลี่ยความสว่างหรือส่วนเบี่ยงเบนมาตรฐานไม่ใช่คะแนนคุณภาพภาพโดยตรง
