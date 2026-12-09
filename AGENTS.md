# AI Agent Operational Rules & Guardrails (engineering-hub-v2)

## 1. Golden Rules (กฎเหล็กห้ามละเมิดเด็ดขาด)
1. **ห้ามแก้ไขไฟล์ Production Config โดยพลการ:** ห้ามแก้ไข `web.config`, `backend/core/settings.py` (ในส่วน `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASES`) หรือ `frontend/src/api.js` เว้นแต่จะได้รับคำสั่งโดยตรงและมีการอธิบายผลกระทบก่อน
2. **ห้าม Hardcode ความลับ (Zero Secrets Policy):** ห้ามใส่ API Key (`AIzaSy...`), Password, หรือ Token ลงในโค้ดเด็ดขาด ให้ดึงผ่าน `os.getenv()` หรือ `settings` จากไฟล์ `backend/.env` เท่านั้น
3. **ห้ามนำ Library เก่ามาปน:** ในส่วนของ AI ต้องใช้ `from google import genai` เท่านั้น ห้าม import `google.generativeai` เด็ดขาด
4. **รักษาโครงสร้างเดิม (Non-Destructive Edits):** ห้ามลบ Logic การตรวจสอบสิทธิ์ (`get_queryset` แยกตามแผนก วขตป.), ระบบ Audit Log (`RequestHistory`), หรือเงื่อนไขประจำ Step (`advance_step`) ออกโดยไม่ได้รับอนุญาต
5. **บทบาทการ Deploy (Human-in-the-Loop):** เนื่องจากผู้พัฒนาเป็นผู้ `git push` และ Remote เข้าไป `git pull` บน Production Server ด้วยตนเอง **ห้าม Agent พยายามรันคำสั่ง Deploy, สร้างไฟล์ในโฟลเดอร์ IIS Web Root หรือแก้ไขไฟล์ Server Config โดยพลการ**

## 2. Standard Operating Procedure (ขั้นตอนการทำงานของ Agent)
ทุกครั้งที่ได้รับมอบหมายงาน ให้ปฏิบัติตาม 4 ขั้นตอนนี้เสมอ:
- **Step 1: Pre-Flight Check & Analyze** — อ่านไฟล์ `AGENTS.md`, `ARCHITECTURE.md` และ `RUNBOOK.md` ก่อนเสมอ ระบุรายชื่อไฟล์ที่จะแก้ไข และอธิบายแนวทางแก้ไขสั้นๆ พร้อมยืนยันว่าไม่ละเมิด Golden Rules ข้อใด
- **Step 2: Check Dependencies** — ตรวจสอบว่ากระทบกับ DRF Pagination (`.results`), IIS Reverse Proxy (`/api/`), หรือ Database Migration หรือไม่
- **Step 3: Code Execution** — เขียนโค้ดให้สะอาด คง Comment สำคัญไว้ และแสดง Path ของไฟล์ชัดเจน
- **Step 4: Post-Deploy Checklist (สำหรับผู้พัฒนาไปทำต่อบน Server)** — ทุกครั้งที่แก้โค้ดเสร็จ ให้สรุป **"สิ่งที่ต้องทำหลัง `git pull` บน Server"** อ้างอิงตาม `RUNBOOK.md` โดยระบุเฉพาะข้อที่เกี่ยวข้องกับไฟล์ที่เพิ่งแก้ไขไป:
  - *หากแก้ Frontend:* เตือนให้รัน `npm run build`, นำไฟล์ไปวางทับใน IIS Web Root และ **สร้างไฟล์ `web.config` ใหม่ทุกครั้ง**
  - *หากแก้ Backend (Models):* เตือนให้ Backup `db.sqlite3` ก่อน และรัน `makemigrations` / `migrate`
  - *หากแก้ Backend (Views/Logic/.env):* เตือนให้ Recycle IIS Application Pool (หรือ Restart Service Port 8000)

## 3. Codebase Specific Guardrails (จุดระวังเฉพาะของโปรเจกต์นี้)
- **Frontend API Calls:** ต้องเรียกผ่าน instance ใน `frontend/src/api.js` และต้องรองรับ `response.data.results` เสมอเมื่อดึงข้อมูลแบบ List
- **PDF Viewer (React):** หากต้องแก้ไขการแสดงผล PDF ห้ามปรับแค่ `opacity: 1` อย่างเดียว เพราะจะทำให้ Text Layer ซ้อนทับกัน ต้องใช้คู่กับ `color: transparent`
- **Gemini AI Integration (`procurement/views.py`):**
  - รองรับทั้ง Text PDF และ Scanned PDF (ตัด 5 หน้าแรกด้วย `pypdf` ใส่ `tempfile` แล้วลบออกทันทีหลัง Upload)
  - ต้องสั่ง `client.files.delete(name=uploaded_file.name)` ทุกครั้งหลังประมวลผลเสร็จ
  - ใช้โมเดลในลิสต์ `['gemini-2.5-flash', 'gemini-1.5-flash', 'gemini-2.5-flash-lite']`
