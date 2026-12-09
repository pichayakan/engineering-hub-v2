# Deployment & Troubleshooting Runbook (Git -> Windows Server IIS)

## 1. ขั้นตอนฝั่งเครื่องพัฒนา (Local Development) ก่อน Push ขึ้น Git
1. ตรวจสอบว่าไม่มีไฟล์ `.env` หรือ API Key (`AIzaSy...`) หลุดเข้าไปใน Git Staging (ตรวจสอบ `.gitignore` เสมอ)
2. หากแก้ไขโค้ดฝั่ง Frontend ให้ทดสอบ Build ในเครื่อง (`npm run build`) เพื่อตรวจสอบว่าไม่มี Syntax/Type Error ก่อน Commit

## 2. ขั้นตอนบน Production Server (หลังผู้พัฒนา Remote เข้า Server และ `git pull` แล้ว)

### กรณีมีการแก้ไขฝั่ง Frontend (React):
1. เปิด Terminal/CMD เข้าไปที่โฟลเดอร์ `frontend/` แล้วรันคำสั่ง `npm run build`
2. คัดลอกไฟล์ทั้งหมดใน `frontend/dist/` ไปวางทับในโฟลเดอร์ Web Root ของ IIS
3. **สร้างไฟล์ `web.config` ใหม่ในโฟลเดอร์ Web Root ของ IIS ทุกครั้งหลัง Build** เพื่อรักษาค่า MIME Types (`.mjs`, `.pdf`), Reverse Proxy (`/api`, `/admin`, `/media`, `/static`) และ SPA Fallback โดยมีโครงสร้างมาตรฐานดังนี้:

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.webServer>
     <staticContent>
      	<mimeMap fileExtension=".mjs" mimeType="application/javascript" />
        <remove fileExtension=".pdf" />
        <mimeMap fileExtension=".pdf" mimeType="application/pdf" />
     </staticContent>
    <rewrite>
      <rules>
        <!-- 1. ดักจับ /api -->
        <rule name="ReverseProxyToDjangoAPI" stopProcessing="true">
          <match url="^api/(.*)" />
          <action type="Rewrite" url="http://localhost:8000/api/{R:1}" />
        </rule>

        <!-- 2. ดักจับ /admin -->
        <rule name="ReverseProxyToDjangoAdmin" stopProcessing="true">
          <match url="^admin/(.*)" />
          <action type="Rewrite" url="http://localhost:8000/admin/{R:1}" />
        </rule>

        <!-- 3. ดักจับ /media -->
        <rule name="ReverseProxyToDjangoMedia" stopProcessing="true">
          <match url="^media/(.*)" />
          <action type="Rewrite" url="http://localhost:8000/media/{R:1}" />
        </rule>

        <!-- 4. ดักจับ /static (สำหรับ CSS/JS ของ Django Admin) -->
        <rule name="ReverseProxyToDjangoStatic" stopProcessing="true">
          <match url="^static/(.*)" />
          <action type="Rewrite" url="http://localhost:8000/static/{R:1}" />
        </rule>

        <!-- 5. SPA Fallback -->
        <rule name="SPA Fallback" stopProcessing="true">
          <match url=".*" />
          <conditions>
            <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
            <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
          </conditions>
          <action type="Rewrite" url="index.html" />
        </rule>
      </rules>
    </rewrite>
  </system.webServer>
</configuration>
```
