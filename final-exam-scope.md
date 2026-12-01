# INT261 Final Exam Scope & Requirements

## 1. ภาพรวมการสอบ (Exam Overview)

### ภาคทฤษฎี (Multiple Choice Question)
- **จำนวน:** 64 ข้อ
- **คะแนน:** 60 คะแนน
- **เวลา:** 1 ชั่วโมง (เวลาคือ Challenge สำคัญ)
- **หัวข้อที่ออกสอบ:**
  - Pagination
  - Data Filtering
  - JPA Specification
  - Authentication
  - Authorization
  - Spring Security

### ภาคปฏิบัติ (Practical)
- **หัวข้อที่ออกสอบ:**
  - Authentication & Authorization
  - Data Filtering

---

## 2. ข้อกำหนดเพิ่มเติมส่วน Practical (คำชี้แจงจากอาจารย์)

- **ไม่ต้องทำ Auth Server** (พัฒนาเฉพาะฝั่ง Resource Server)
- ตัว Test จะส่ง **Access Token (RSA256 / RS256)** มาให้
- อาจารย์จะ **provide Public Key** ให้สำหรับใช้ตรวจสอบ (Verify) Token
