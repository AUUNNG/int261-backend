# Mobile Order REST API

ระบบ REST API จัดการสินค้า ลูกค้า และคำสั่งซื้อด้วย Spring Boot และ H2 In-Memory Database

Base URL: `http://localhost:8080/api/v1/67130500109`

---

## Endpoints

### Products
| Method | Endpoint | คำอธิบาย | Status |
|---|---|---|---|
| `GET` | `/products` | ดึงรายการสินค้าทั้งหมด เรียงตาม `id` จากน้อยไปมาก | `200` |

### Customers
| Method | Endpoint | คำอธิบาย | Status |
|---|---|---|---|
| `GET` | `/customers` | ดึงข้อมูลลูกค้าทั้งหมด เรียงตาม `id` จากน้อยไปมาก | `200` |
| `GET` | `/customers/{id}` | ดึงข้อมูลลูกค้ารายบุคคลตาม `id` | `200` |
| `POST` | `/customers` | สร้างลูกค้าใหม่ พร้อมคืน header `Location` | `201` |
| `PUT` | `/customers/{id}` | แทนที่ข้อมูลลูกค้าทั้งชุดตาม `id` | `200` |
| `DELETE` | `/customers/{id}` | ลบลูกค้าตาม `id` หากไม่มีคำสั่งซื้อค้างอยู่ | `204` |

### Orders
| Method | Endpoint | คำอธิบาย | Status |
|---|---|---|---|
| `GET` | `/orders` | ดึงคำสั่งซื้อทั้งหมด เรียงตาม `id` จากน้อยไปมาก | `200` |
| `GET` | `/orders?customerId=1&minTotal=0&maxTotal=60000` | กรองคำสั่งซื้อด้วยเงื่อนไข `AND` | `200` |
| `GET` | `/orders/{id}` | ดึงรายละเอียดคำสั่งซื้อ ลูกค้า รายการสินค้า และยอดรวม | `200` |
| `POST` | `/orders` | สร้างคำสั่งซื้อใหม่ คำนวณยอดรวมฝั่ง server และคืน header `Location` | `201` |
| `PUT` | `/orders/{id}` | แก้ไขคำสั่งซื้อ แทนที่รายการสินค้าและคำนวณยอดรวมใหม่ | `200` |
| `DELETE` | `/orders/{id}` | ลบคำสั่งซื้อตาม `id` | `204` |

---

## รูปแบบ Request หลัก

### สร้าง / แก้ไข Customer
```json
{
  "name": "Somchai Demo",
  "email": "somchai@example.test",
  "phone": "0812345678",
  "address": "123 ถนนตัวอย่าง กรุงเทพฯ"
}
```
- `name`: string ยาว 1–100 ตัวอักษร หลังตัดช่องว่างหัวท้าย
- `email`: รูปแบบอีเมลถูกต้อง ยาวไม่เกิน 120 ตัวอักษร แปลงเป็นตัวพิมพ์เล็กอัตโนมัติ และห้ามซ้ำ
- `phone`: เบอร์โทร 10 หลัก ขึ้นต้นด้วย `0`
- `address`: string ยาวไม่เกิน 255 ตัวอักษร หรือ `null`

### สร้าง / แก้ไข Order
```json
{
  "customerId": 1,
  "items": [
    { "productId": 1, "quantity": 2 },
    { "productId": 8, "quantity": 3 }
  ]
}
```
- `customerId`: รหัสลูกค้าที่มีอยู่ในระบบ
- `items`: อย่างน้อย 1 รายการ และห้ามมี `productId` ซ้ำกันในใบสั่งซื้อเดียว
- `quantity`: จำนวนเต็มระหว่าง `1` ถึง `20`
- สินค้าที่สั่งซื้อต้องมี `active = true`

---

## Error Responses

ทุก error คืน JSON รูปแบบเดียวกัน คือ `status`, `code`, `message`, `path`, `fieldErrors`

| HTTP | Code | สถานการณ์ |
|---|---|---|
| `400` | `VALIDATION_ERROR` | ชนิดข้อมูลถูกแต่ค่าไม่ผ่านเงื่อนไข validation |
| `400` | `INVALID_REQUEST` | JSON ผิดรูปแบบ ชนิดข้อมูลผิด path id ไม่ถูกต้อง filter ผิด หรือสินค้าซ้ำในออเดอร์ |
| `404` | `CUSTOMER_NOT_FOUND` | ไม่พบลูกค้าตาม `id` |
| `404` | `ORDER_NOT_FOUND` | ไม่พบคำสั่งซื้อตาม `id` |
| `404` | `PRODUCT_NOT_FOUND` | ไม่พบสินค้าตาม `productId` |
| `405` | `METHOD_NOT_ALLOWED` | เรียก HTTP method ที่ endpoint ไม่รองรับ |
| `406` | `NOT_ACCEPTABLE` | header `Accept` ไม่รองรับ JSON |
| `409` | `DUPLICATE_EMAIL` | อีเมลซ้ำกับลูกค้ารายอื่น |
| `409` | `CUSTOMER_HAS_ORDERS` | ลบลูกค้าไม่ได้เพราะยังมีคำสั่งซื้อผูกอยู่ |
| `409` | `PRODUCT_INACTIVE` | สั่งซื้อสินค้าที่ `active = false` |
| `415` | `UNSUPPORTED_MEDIA_TYPE` | `Content-Type` ไม่ใช่ `application/json` |

---

## วิธีรันและทดสอบ

โปรเจกต์กำหนดเป้าหมายเป็น Java 17 ให้ตั้งค่า `JAVA_HOME` เป็น JDK 17 ก่อนรันคำสั่ง

```powershell
$env:JAVA_HOME = "C:\Program Files\Java\jdk-17"
mvn spring-boot:run
```

รัน integration tests:
```powershell
$env:JAVA_HOME = "C:\Program Files\Java\jdk-17"
mvn test
```

รัน smoke tests หลังเริ่มแอปใหม่ทุกครั้งเพื่อให้ seed รีเซ็ต:
```powershell
py test_smoke.py --student-id 67130500109
```
