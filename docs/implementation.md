# Implementation notes — v0.1

## Quyết định khác baseline
- Giữ Next.js/FastAPI/SQLAlchemy/Supabase/Gemini, nhưng dùng JSX + CSS thường, React state và fetch để giảm dependency. Chưa tích hợp TypeScript, shadcn/ui, Tailwind, Zustand, TanStack Query. UI single-page, chưa tách route/component riêng.
- Local SQLite single-user demo, khởi tạo tự động. Production PostgreSQL private schema. Dùng ID chuỗi UUID và SQLAlchemy JSON portable thay cho UUID/JSONB PostgreSQL-specific. user_id xác thực qua Supabase Auth nhưng chưa tạo cross-schema FK auth.users.
- Thay Alembic bằng bootstrap script cho phiên bản đầu; cần migration thật trước khi nâng cấp schema. Đã có npm lockfile để giữ phiên bản frontend đã cài và kiểm tra build.
- Gemini REST API + Pydantic thay SDK để giảm dependency; model chỉnh được qua env.
- Bảy bảng nghiệp vụ (thêm import_usage để giới hạn AI 20 lần/tài khoản trong 24 giờ). Không cần worker/Celery/Redis. Production dùng advisory lock cho quota; SQLite demo không thiết kế cho concurrent users.
- Flashcard lưu batch khi hoàn thành, chưa lưu khi đóng tab giữa chừng. Quiz chỉ lưu đáp án khi submit; mở lại quiz đang làm sẽ bắt đầu với đáp án trống. Dữ liệu bộ từ, kết quả đã nộp được lưu.
- Matching dùng dropdown, không kéo thả. Điểm từng cặp; câu hoàn toàn đúng tính 1 vào correct_count. Cloze chỉ hỗ trợ exact surface form (không tự chia từ). Lọc distractor dựa trên dữ liệu nghĩa/đáp án đã biết, chưa bảo đảm loại hết đồng nghĩa. Không có IPA/TTS enrichment tự động.
- CRUD set và từ, import drafts, retry, flashcard progress, quiz snapshot, submit idempotent, retry sai, history. Chưa hỗ trợ sharing, FSRS, search nâng cao, AI tutor. Một số trường metadata/constraints đã đơn giản hóa so với thiết kế ban đầu.
- Storage/DB không có distributed transaction; lỗi giữa hai bên có thể để ảnh mồ côi hoặc metadata ảnh không còn file. Cần cleanup/reconciliation trước khi mở rộng. Không có backup tự động trong code. Backend error format dùng FastAPI detail, chưa custom toàn bộ error codes.

## Checklist trước khi gửi link cho người dùng
1. `npm install && npm run build` frontend; thử đăng nhập, tạo bộ từ và tất cả loại quiz trên browser.
2. Khởi tạo DB Supabase; xác minh schema không exposed, private bucket, CORS. Thử hai tài khoản kiểm tra cách ly dữ liệu.
3. Kiểm tra model/quota Gemini; dùng ảnh vở thật, đánh giá từng cặp từ–nghĩa, ảnh mờ và retry. Không mặc định AI đọc đúng 100%.
4. Deploy hai project Vercel; kiểm tra log, function timeout, payload và database pooler. Thử upload, retry, xóa ảnh nguồn và nộp quiz trên cloud.
5. Tắt public signup, bảo vệ key, chỉ dùng account của mình. Đăng nhập và học trên máy khác để kiểm tra persistence.
6. Sau npm install tạo lockfile, pin dependencies theo version đã test. Trước schema change cần thêm Alembic migration, sao lưu DB và kiểm thử rollback.

## Reference repositories (ideas only)
- https://github.com/quenti-io/quenti — study set, term/progress separation
- https://github.com/hwgilbert16/scholarsome — simple data modeling
- https://github.com/zyronon/TypeWords — quiz distractors, keyboard learning UX

## Documentation
- https://vercel.com/docs/frameworks/backend/fastapi
- https://supabase.com/docs/guides/database/connecting-to-postgres
- https://supabase.com/docs/guides/storage/serving/downloads
- https://ai.google.dev/gemini-api/docs/structured-output
