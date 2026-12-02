# Vocab Studio — MVP v0.1

Web desktop học từ vựng Anh–Việt: ảnh vở → AI trích xuất → duyệt → lưu bộ từ → flashcard/quiz. Code độc lập; không fork/copy các repo GPL/AGPL đã tham khảo.

## A. Chạy thử trên Mac (chỉ cần Gemini key cho AI)

Yêu cầu: Python 3.11+ và Node.js 20.9+ (khuyến nghị 22), npm, Internet để cài dependencies. Không cần Docker, Supabase hay VPS để thử local.

```bash
cd vocab-learning
cp backend/.env.example backend/.env
# Mở backend/.env, điền GEMINI_API_KEY=... (Google AI Studio)
./start-local.sh
```

Nếu quyền thực thi bị mất khi giải nén, chạy `bash start-local.sh`. Mở http://localhost:43127. Swagger: http://localhost:43128/docs. Ctrl+C để dừng. Script không ghi đè .env đã có. Nếu không có key, vẫn dùng được CRUD, flashcard và quiz với từ nhập tay. Local demo không có đăng nhập và chỉ nên bind loopback (không public ra Internet).

Gemini key: https://aistudio.google.com/apikey. Model mặc định `gemini-3.8-flash`, có thể đổi `GEMINI_MODEL` sang model text/vision hỗ trợ structured output mà project của bạn được cấp quyền. Kiểm tra quota tại AI Studio. Không đưa key vào frontend, git hoặc gửi trong chat. Dữ liệu ảnh gửi cho AI provider, nên loại bỏ thông tin cá nhân không cần thiết.

### Chạy thủ công (2 terminal)

Terminal 1:
```bash
cd backend
cp -n .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 43128 --reload
```
Terminal 2:
```bash
cd frontend
cp -n .env.example .env.local
npm install
npm run dev -- --hostname 127.0.0.1
```

Tạo dữ liệu test nhanh khi backend đang chạy (terminal khác):
```bash
cd backend
.venv/bin/python seed_demo.py
```
Tải lại trang để thấy bộ Demo. Script seed chỉ dùng local, mỗi lần chạy tạo một bộ mới.

## B. Deploy cloud không VPS (Vercel + Supabase)

Đây là hướng dẫn cấu hình, chưa thực hiện deployment thật. Free tier có giới hạn và có thể thay đổi. Không dùng DEMO_MODE=true trên production.

### 1. Supabase
- Tạo project tại https://supabase.com/dashboard. Lấy Project URL, publishable key, secret key (hoặc legacy anon/service_role tương ứng).
- Authentication → Users → tạo tài khoản email/password cho người dùng, xác nhận email theo cấu hình. Tắt public signup nếu không cần.
- Storage → tạo private bucket tên `vocabulary-images`. Không cần policy cho browser vì chỉ backend truy cập. Không bật public bucket.
- Connect → Transaction pooler: copy connection string, thay mật khẩu thật đã URL-encode nếu có ký tự đặc biệt, thêm `?sslmode=require` (hoặc `&sslmode=require` nếu đã có query). Backend dùng psycopg, NullPool và disable prepared statements.
- Khởi tạo database một lần bằng session pooler (khuyến nghị cho DDL) trên máy local. Dùng URL riêng cho lệnh sau, không commit nó:
```bash
cd backend
source .venv/bin/activate
DEMO_MODE=false DATABASE_URL='postgresql://...session-pooler.../postgres?sslmode=require' python -m app.init_db
```
  Bảng nằm trong schema `vocab_app`, không thêm schema này vào Exposed Schemas của Supabase Data API. Script chỉ khởi tạo schema/bảng mới, **không phải migration engine**; thay đổi schema sau này cần Alembic/migration có kiểm soát. Backend production không tự create tables.

### 2. GitHub
Tạo repo cá nhân, push thư mục này (không push `.env`, `.env.local`, SQLite hoặc local_uploads). Không cần fork repo khác.

### 3. Vercel backend project
- Import GitHub repo, Root Directory = `backend`, Framework Preset = FastAPI, entrypoint `app/main.py`.
- Environment Variables (Production):
```
DEMO_MODE=false
APP_ENV=production
DATABASE_URL=postgresql://...transaction-pooler.../postgres?sslmode=require
SUPABASE_URL=https://<ref>.supabase.co
SUPABASE_PUBLISHABLE_KEY=<publishable or anon key>
SUPABASE_SECRET_KEY=<secret or service_role key>
SUPABASE_BUCKET=vocabulary-images
GEMINI_API_KEY=<your key>
GEMINI_MODEL=gemini-3.8-flash
FRONTEND_ORIGINS=https://<frontend>.vercel.app,https://vocab.example.com
```
- Đặt function max duration 120s hoặc cao hơn nếu plan hỗ trợ. Deploy; test `https://<backend>.vercel.app/health` (demo phải false). Health là liveness check, không kiểm tra DB. Test DB thật qua đăng nhập frontend và tạo bộ từ. Swagger ở `/docs`.

### 4. Vercel frontend project
Import cùng repo lần nữa. Root Directory = `frontend`, Framework = Next.js. Environment Variables:
```
NEXT_PUBLIC_DEMO_MODE=false
NEXT_PUBLIC_API_URL=https://<backend>.vercel.app
NEXT_PUBLIC_SUPABASE_URL=https://<ref>.supabase.co
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=<publishable or anon key>
```
Không dùng secret/service_role key ở frontend. Sau khi deploy, cập nhật `FRONTEND_ORIGINS` backend bằng URL frontend chính xác và redeploy. Vercel tự build khi push main. Preview cần CORS/env riêng; không tự mở wildcard.

### 5. Domain mượn
Vercel frontend project → Settings → Domains → add subdomain `vocab.example.com`. Nhờ chủ domain thêm CNAME theo giá trị Vercel cung cấp; HTTPS được cấp khi xác minh. Thêm URL mới vào `FRONTEND_ORIGINS`. Không cần domain riêng cho API. Supabase Auth Site URL nên đặt bằng URL frontend production.

## C. Chức năng
- Tạo/sửa/xóa bộ từ; thêm nhiều dòng, sửa/xóa từ; bỏ qua trùng chính xác theo từ/loại từ/nghĩa chuẩn hóa.
- Import nhiều ảnh lần lượt; nén ảnh, private storage, AI extraction JSON; retry và duyệt trước khi lưu. Từ/ nghĩa bắt buộc khi xác nhận, không tự bổ sung nếu AI thiếu.
- Flashcard hai chiều, lật thẻ, keyboard, shuffle, lưu tiến độ theo hướng, ôn lại từ chưa thuộc.
- Quiz: trắc nghiệm 2 chiều, viết từ, đúng/sai, matching, cloze (chỉ khi có câu ví dụ chứa đúng từ). Chọn dạng/số câu, chấm backend, history, làm lại câu sai. Đáp án được giữ trong snapshot server. Nếu không đủ câu hợp lệ thì sinh ít hơn và UI thông báo; không dùng AI để sinh/chấm quiz.
- Auth cloud: mỗi tài khoản sở hữu bộ từ riêng. Không có sharing trong bản này.

## D. Kiểm thử
```bash
cd backend
source .venv/bin/activate
pip install pytest
python -m pytest -q
```
Kiểm thử SQLite với FastAPI TestClient; AI import mock. Chưa test thực tế Gemini, Supabase PostgreSQL/Auth/Storage, Next.js build hoặc browser E2E. Xem `docs/implementation.md` để biết giới hạn và checklist production.

## E. Cấu trúc
```
backend/app/db.py          models, session, bootstrap
backend/app/security.py    Supabase auth / local demo
backend/app/schemas.py     Pydantic input contracts
backend/app/extraction.py  image, storage, Gemini REST
backend/app/learning.py    generator / evaluator
backend/app/main.py        FastAPI routes
backend/tests/             backend tests
frontend/app/              Next.js UI (JSX + CSS)
docs/implementation.md     phạm vi và checklist
```
