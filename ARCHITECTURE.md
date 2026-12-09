# System Architecture: engineering-hub-v2

## Overview
ระบบบริหารจัดการงานวิศวกรรม จัดซื้อจัดจ้าง และอนุมัติเอกสารอิเล็กทรอนิกส์ (ส่วนวิศวกรรมและบริหารโครงข่าย - วขตป. บมจ.โทรคมนาคมแห่งชาติ)

## Directory Structure
- `frontend/` — React + Vite Application
  - `src/api.js` — Axios Configuration (Dev: `localhost:8000`, Prod: Relative `/api/`)
  - `src/pages/ProcurementDetailPage.jsx` — หน้าอนุมัติเอกสาร, PDF Viewer, และปุ่ม AI Summary
  - `src/pages/ProcurementAnalyticsPage.jsx` — หน้า Dashboard วิเคราะห์ข้อมูล
  - `dist/` — ไฟล์ Build สำหรับ Deploy ขึ้น IIS
- `backend/` — Django + DRF Application (`C:\www\engineering-hub-v2\backend`)
  - `.env` — ไฟล์เก็บ Environment Variables (`GEMINI_API_KEY`) *ห้าม Commit ลง Git*
  - `db.sqlite3` — ฐานข้อมูลหลัก
  - `core/settings.py` — การตั้งค่า Django, CORS, CSRF, และการโหลด `.env`
  - `procurement/models.py` — โครงสร้างข้อมูล `WorkflowTemplate`, `Step`, `ProcurementRequest`, `RequestHistory`, `ProcurementAttachment`
  - `procurement/views.py` — Business Logic หลัก (`advance-step`, `send-back`, `summarize`, `analytics`)
  - `procurement/utils.py` — ฟังก์ชันสร้างเอกสาร PDF อัตโนมัติ

## Routing & Proxy (IIS)
- ผู้ใช้งานเข้าผ่าน `https://tasktracker-bot.com` (IIS Web Server)
- IIS ใช้ `web.config` ทำ URL Rewrite ส่ง `/api/*` และ `/admin/*` ไปยัง Django Backend (`http://localhost:8000`)
