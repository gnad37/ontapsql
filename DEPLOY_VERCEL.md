# Hướng dẫn đưa **UIT SQL Judge** lên Vercel + Azure SQL Database (Miễn phí)

Ứng dụng giữ **100% cú pháp T-SQL chuẩn phòng thi UIT** (`CREATE TRIGGER` với `inserted`/`deleted`, `RAISERROR`, `TOP 1 WITH TIES`, `smalldatetime`, `money`, `N'...'`) nhờ chạy FastAPI trên **Vercel** kết nối tới **Azure SQL Database** (dùng gói **Azure for Students** miễn phí với email `@gm.uit.edu.vn` hoặc gói **Azure SQL Database Free Offer**).

---

## Bước 1: Tạo Azure SQL Database miễn phí (5 phút)

1. Đăng nhập [Azure Portal](https://portal.azure.com/) bằng tài khoản Microsoft / sinh viên UIT (`@gm.uit.edu.vn` đăng ký **Azure for Students** được tặng $100 credit, không cần thẻ tín dụng — hoặc chọn **Azure SQL Database Free Offer** miễn phí 100,000 vCore seconds/tháng).
2. Vào **Create a resource** → tìm **Azure SQL** → chọn **SQL Database** → **Create**.
3. Điền thông tin:
   - **Database name:** `uit-sql-practice` (chỉ cần tạo **1 DB duy nhất**, app tự tạo đủ 18 bảng của cả 3 bộ đề `QLPT`, `QLKB`, `QLSC` và tách biệt sạch sẽ khi test/reset).
   - **Server:** Bấm **Create new**:
     - **Server name:** ví dụ `uit-sql-sv` *(lưu lại thành `uit-sql-sv.database.windows.net`)*
     - **Location:** **Southeast Asia** *(Singapore — cùng vùng `sin1` với Vercel cho tốc độ nhanh nhất)*
     - **Authentication method:** chọn **Use SQL authentication**
     - **Server admin login:** ví dụ `sqladmin`
     - **Password:** đặt mật khẩu mạnh *(nhớ lưu lại)*
   - **Compute + storage:** chọn gói **Free / Serverless General Purpose (auto-pause)** để không tốn phí.
4. Sang tab **Networking**:
   - **Connectivity method:** `Public endpoint`
   - Bật **Yes** ở mục **Allow Azure services and resources to access this server** *(rất quan trọng để Vercel kết nối được vào SQL Server!)*.
5. Bấm **Review + create** → **Create**, đợi 1–2 phút cho tới khi tạo xong.

> **Lưu ý:** Bạn **không cần** tự chạy lệnh `CREATE TABLE` hay `INSERT` trên Azure! Khi web chạy lần đầu, ứng dụng tự động tạo đủ 18 bảng và nạp toàn bộ dữ liệu mẫu.

---

## Bước 2: Đẩy code lên GitHub và Deploy lên Vercel

### Cách 1: Qua GitHub + Vercel Dashboard (Dễ nhất, không cần cài CLI)
1. Tạo 1 repository mới trên GitHub (ví dụ `uit-sql-judge`).
2. Trong thư mục `uit-sql-grader`, chạy:
   ```powershell
   git add .
   git commit -m "Deploy UIT SQL Judge to Vercel + Azure SQL"
   git branch -M main
   git remote add origin https://github.com/<ten-github-cua-ban>/uit-sql-judge.git
   git push -u origin main
   ```
3. Truy cập [Vercel Dashboard](https://vercel.com/new) → **Import** repo `uit-sql-judge`.
4. Trong mục **Environment Variables**, thêm **4 biến** sau (xem mẫu trong `.env.example`):

| Name | Value (ví dụ) |
| :--- | :--- |
| `SQL_SERVER_HOST` | `uit-sql-sv.database.windows.net` |
| `SQL_SERVER_DATABASE` | `uit-sql-practice` |
| `SQL_SERVER_USER` | `sqladmin` |
| `SQL_SERVER_PASSWORD` | `MatKhauBanDaDat` |

5. Bấm **Deploy**! Xong là bạn có link `https://<ten-project>.vercel.app` để làm bài mọi lúc mọi nơi hoặc gửi cho bạn bè cùng ôn thi.

### Cách 2: Deploy trực tiếp bằng Vercel CLI (qua `npx`, không cần cài global)
```powershell
npx vercel login
npx vercel env add SQL_SERVER_HOST
npx vercel env add SQL_SERVER_DATABASE
npx vercel env add SQL_SERVER_USER
npx vercel env add SQL_SERVER_PASSWORD
npx vercel --prod
```

---

## Chạy Local trên máy Windows
Ở máy Windows cá nhân, bạn **không cần đặt** các biến môi trường `SQL_SERVER_*`. Chỉ cần chạy `start.bat` — ứng dụng tự động dùng SQL Server `localhost` (`UIT_PRACTICE_QLPT`, `UIT_PRACTICE_QLKB`, `UIT_PRACTICE_QLSC`) như cũ.
