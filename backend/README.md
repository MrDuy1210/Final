# Drawing App Backend

Backend API cho ung dung Ve Tranh, xay dung bang FastAPI + MySQL.

## Cai dat

### 1. Tao moi truong ao
```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac
```

### 2. Cai dat thu vien
```bash
pip install -r requirements.txt
```

### 3. Cau hinh database
- Tao database MySQL co ten `drawing_app`
- Sua file `.env` voi thong tin ket noi MySQL cua ban
- Hoac chay file `schema.sql` de tao bang:
```bash
mysql -u root -p < schema.sql
```

### 4. Chay server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. API Documentation
Truy cap: http://localhost:8000/docs

## API Endpoints

### Authentication
| Method | Endpoint | Mo ta |
|--------|----------|-------|
| POST | /api/v1/auth/register | Dang ky tai khoan |
| POST | /api/v1/auth/login | Dang nhap |
| GET | /api/v1/auth/me | Lay thong tin user |
| PUT | /api/v1/auth/me | Cap nhat thong tin |
| POST | /api/v1/auth/change-password | Doi mat khau |

### Drawings
| Method | Endpoint | Mo ta |
|--------|----------|-------|
| GET | /api/v1/drawings | Danh sach buc tranh (phan trang, tim kiem, sap xep) |
| POST | /api/v1/drawings | Tao buc tranh moi (kem points + text items) |
| GET | /api/v1/drawings/{id} | Chi tiet buc tranh |
| PUT | /api/v1/drawings/{id} | Cap nhat buc tranh |
| DELETE | /api/v1/drawings/{id} | Xoa buc tranh |
| POST | /api/v1/drawings/{id}/thumbnail | Upload anh thumbnail |
| POST | /api/v1/drawings/{id}/duplicate | Nhan ban buc tranh |
