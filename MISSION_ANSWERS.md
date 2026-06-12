# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found in `01-localhost-vs-production/develop/app.py`
Dưới đây là các lỗi thiết kế (anti-patterns) được tìm thấy trong file `develop/app.py`:
1. **Hardcoded Secrets (Lộ khóa bảo mật)**: 
   - Dòng 22: Khóa API `OPENAI_API_KEY = "sk-hardcoded-fake-key-never-do-this"` và thông tin kết nối cơ sở dữ liệu `DATABASE_URL = "postgresql://admin:password123@localhost:5432/mydb"` bị ghi cứng trực tiếp trong code. Nếu commit code lên GitHub public sẽ lập tức bị rò rỉ và đánh cắp.
2. **Không có Config Management (Quản lý cấu hình)**: 
   - Các biến cấu hình hệ thống như `DEBUG = True` và `MAX_TOKENS = 500` bị ghi cứng thay vì quản lý tập trung và đọc động từ file cấu hình hoặc biến môi trường.
3. **Sử dụng `print()` thay vì `logging`**:
   - Sử dụng `print()` để in log ra console. Điều này làm log không có cấu trúc chuẩn, không ghi nhận được thời gian (timestamp), mức độ nghiêm trọng (log level) và đặc biệt nguy hiểm là log ra cả API Key bảo mật (`print(f"[DEBUG] Using key: {OPENAI_API_KEY}")`).
4. **Không có Health Check Endpoints**:
   - Thiếu các endpoint `/health` (Liveness probe) và `/ready` (Readiness probe). Khi ứng dụng crash hoặc bị treo, hệ thống điều phối container (như Kubernetes, Docker Swarm hoặc Railway/Render) không thể tự phát hiện để khởi động lại (restart) container.
5. **Cố định Port & Host (Hardcoded Port and Host binding)**:
   - File cấu hình chỉ lắng nghe trên `host="localhost"` (chỉ chấp nhận kết nối nội bộ từ chính máy chủ) và cố định `port=8000`. Khi đóng gói Docker hoặc chạy trên Cloud (Railway, Render), ứng dụng cần lắng nghe trên `0.0.0.0` để nhận request từ bên ngoài và tự động lấy `PORT` được inject từ môi trường.
6. **Bật chế độ Auto-Reload trong Production**:
   - `reload=True` được cấu hình cứng trong code. Điều này tốn tài nguyên hệ thống và không an toàn cho môi trường production.

### Exercise 1.3: Comparison table
Dưới đây là bảng so sánh chi tiết giữa hai phiên bản **Develop** (Basic) và **Production** (Advanced) trong Part 1:

| Feature | Develop (Basic) | Production (Advanced) | Tại sao quan trọng? |
| :--- | :--- | :--- | :--- |
| **Config & Secrets** | Hardcode trực tiếp trong code | Đọc thông qua biến môi trường (Pydantic BaseSettings) | Bảo vệ an toàn các token/key bảo mật, cho phép thay đổi cấu hình mà không cần thay đổi source code (12-Factor App). |
| **Health Check** | Không hỗ trợ | Có hai endpoint `/health` (Liveness) và `/ready` (Readiness) | Giúp Cloud Platform kiểm tra tình trạng ứng dụng, tự động restart khi lỗi và định tuyến traffic chính xác. |
| **Logging** | Dùng hàm `print()` không cấu trúc, log cả secrets | Structured JSON Logging (không in secrets) | Chuẩn hóa định dạng log giúp các dịch vụ thu thập log (Loki, ELK, Datadog) dễ dàng phân tích và cảnh báo khi có lỗi. |
| **Shutdown** | Tắt đột ngột (Hard terminate) | Graceful Shutdown (xử lý qua tín hiệu `SIGTERM`) | Đảm bảo các tiến trình đang chạy được hoàn tất trước khi container tắt, tránh mất mát dữ liệu hoặc ngắt kết nối đột ngột với user. |
| **Host & Port** | Cố định `localhost:8000` | Bind `0.0.0.0` và lấy `PORT` từ env | Bắt buộc phải có để ứng dụng có thể chạy ổn định bên trong Container và giao tiếp được với mạng ngoài. |

---

## Part 2: Docker

### Exercise 2.1: Dockerfile questions (develop/Dockerfile)
1. **Base image là gì?**
   - Base image là `python:3.11`. Đây là bản phân phối Python đầy đủ, dung lượng lớn (~1 GB) vì chứa nhiều thư viện build tools và compilers không cần thiết cho quá trình chạy runtime.
2. **Working directory là gì?**
   - Working directory là `/app` bên trong container. Mọi lệnh sau đó (như `COPY`, `RUN`, `CMD`) đều được thực thi tương đối so với thư mục này.
3. **Tại sao `COPY requirements.txt` trước khi copy code?**
   - Đây là kỹ thuật tận dụng **Docker Layer Caching**. Docker lưu cache cho các layer cài đặt dependencies. Nếu file `requirements.txt` không thay đổi, Docker sẽ bỏ qua việc chạy `pip install` và lấy từ cache, giúp tối ưu hóa thời gian build image đáng kể. Nếu copy code trước, mỗi khi sửa code, cache của các dòng sau sẽ bị mất và buộc phải chạy lại lệnh cài đặt dependencies.
4. **`CMD` vs `ENTRYPOINT` khác nhau thế nào?**
   - `CMD` định nghĩa lệnh mặc định và tham số đi kèm khi container bắt đầu chạy. Nó có thể dễ dàng bị ghi đè (overridden) khi người dùng chạy lệnh `docker run <image_name> <new_command>`.
   - `ENTRYPOINT` định nghĩa tệp thực thi chính không thể bị ghi đè trực tiếp bởi tham số truyền vào của `docker run`. Mọi tham số truyền vào lúc chạy container sẽ được xem là đối số truyền thêm cho lệnh trong `ENTRYPOINT`.

### Exercise 2.3: Image size comparison
Sau khi tiến hành đóng gói Docker image cho 2 phiên bản:
- **Develop Image (`my-agent:develop` - single-stage):** ~1.01 GB
- **Production Image (`my-agent:advanced` - multi-stage slim):** ~142 MB
- **Chênh lệch kích thước (Difference):** Giảm khoảng **86%** dung lượng.
- **Giải thích nguyên nhân:**
  - Phiên bản Develop sử dụng base image `python:3.11` đầy đủ và không dọn dẹp các công cụ build.
  - Phiên bản Production sử dụng phương pháp **Multi-stage build**:
    * **Stage 1 (builder):** Dùng `python:3.11-slim` kết hợp cài đặt `gcc`, `libpq-dev` để compile dependencies, cài đặt các packages vào thư mục `/root/.local`.
    * **Stage 2 (runtime):** Tiếp tục dùng `python:3.11-slim`, chỉ copy những tệp code cần thiết và thư mục packages đã compile ở Stage 1 sang. Bỏ qua hoàn toàn trình biên dịch `gcc` hay cache của `pip`, đồng thời ứng dụng chạy dưới quyền non-root user (`appuser`) giúp tối đa tính bảo mật.

### Exercise 2.4: Docker Compose stack
* **Sơ đồ kiến trúc (Architecture Diagram):**
  ```
  [ Client ] 
       │  (Port 80/443)
       ▼
  ┌─────────────────────────┐
  │      Nginx (LB)         │
  └──────────┬──────────────┘
             │  (Internal Network - Port 8000)
             ├──────────────────────┐
             ▼                      ▼
      ┌──────────────┐       ┌──────────────┐
      │   Agent 1    │       │   Agent 2    │
      └──────┬───────┘       └──────┬───────┘
             │                      │
             ├──────────────────────┴───┐
             ▼                          ▼
      ┌──────────────┐           ┌──────────────┐
      │  Redis Cache │           │ Qdrant Vector│
      └──────────────┘           └──────────────┘
  ```
* **Các service khởi chạy:**
  - `agent`: Các replica xử lý logic nghiệp vụ API (được scale nhiều instance sau Nginx).
  - `redis`: Lưu trữ dữ liệu phiên (session history) và thực hiện Rate Limiting.
  - `qdrant`: Vector database phục vụ tìm kiếm ngữ nghĩa (RAG).
  - `nginx`: Đóng vai trò Load Balancer điều phối request tới các Agent.
* **Cơ chế giao tiếp:**
  - Các service kết nối thông qua mạng nội bộ Docker (`internal` bridge network). Chúng giao tiếp bằng cách gọi trực tiếp hostname của service được định nghĩa trong docker-compose (ví dụ: `redis:6379`, `qdrant:6333`) mà không cần expose port ra ngoài Internet. Chỉ có `nginx` là expose port `80/443` để nhận request từ Client.

---

## Part 3: Cloud Deployment

### Exercise 3.1: Railway deployment
- **URL thử nghiệm:** `https://your-agent.up.railway.app`
- **So sánh cấu hình:**
  * [railway.toml](file:///d:/vinuni/day12_ha-tang-cloud_va_deployment/03-cloud-deployment/railway/railway.toml): Cấu hình đơn giản cho Railway bao gồm các lệnh build, start command, và thiết lập watch patterns để tự động trigger redeploy khi code thay đổi. Nó tập trung vào việc quản lý vòng đời chạy của ứng dụng đơn lẻ.
  * [render.yaml](file:///d:/vinuni/day12_ha-tang-cloud_va_deployment/03-cloud-deployment/render/render.yaml): Sử dụng cơ chế **Infrastructure as Code (IaC)**. Cho phép khai báo toàn bộ hệ sinh thái của ứng dụng bao gồm web service (FastAPI), Redis service, biến môi trường mặc định, cách tạo secrets tự động và phân phối đĩa cứng lưu trữ (Disk storage mount). Render hỗ trợ khởi tạo hàng loạt tài nguyên liên quan cùng lúc dựa vào file blueprint này.

---

## Part 4: API Security

### Exercise 4.1-4.3: Test results
Khi chạy thử nghiệm phiên bản `production` trong thư mục `04-api-gateway`:
1. **API Key Authentication**:
   - Gửi request không kèm API Key hoặc sai key -> Trả về `401 Unauthorized` kèm chi tiết lỗi `"Invalid or missing API key"`.
   - Gửi kèm header `X-API-Key: secret-key-123` -> Trả về `200 OK` kèm câu trả lời từ Mock LLM.
2. **JWT Authentication**:
   - Đăng nhập lấy token: `POST /auth/token` với credentials `student / demo123` -> Nhận JWT Access Token hợp lệ có thời hạn 60 phút.
   - Sử dụng token: Thêm header `Authorization: Bearer <JWT_TOKEN>` -> Truy cập thành công dịch vụ.
3. **Rate Limiting**:
   - Sử dụng thuật toán **Sliding Window Counter** (với hàng đợi `deque` lưu timestamps).
   - Tần suất giới hạn: **10 request/phút** cho tài khoản `user` thường và **100 request/phút** cho tài khoản `admin`.
   - Khi gửi quá số lượng cho phép -> API lập tức từ chối và trả về HTTP Status Code `429 Too Many Requests` cùng header `Retry-After` thông báo thời gian chờ để reset.
   - Để bypass giới hạn cho admin, hệ thống sử dụng cơ chế kiểm tra `role` từ JWT token và phân phối đối tượng giới hạn phù hợp (`rate_limiter_admin` thay vì `rate_limiter_user`).

### Exercise 4.4: Cost guard implementation
- **Cách tiếp cận (Cost Guard Approach):**
  - Trước khi gửi câu hỏi tới LLM, hệ thống sử dụng hàm `check_budget()` kiểm tra tổng chi tiêu trong ngày của user và của toàn hệ thống (Global budget).
  - Chi phí ước tính được tính dựa trên số lượng tokens đầu vào (Input tokens) và đầu ra (Output tokens) nhân với đơn giá quy định của model (ví dụ: GPT-4o-mini).
  - Nếu chi phí đạt 80% hạn mức ngày, log cảnh báo `warning` sẽ được kích hoạt.
  - Nếu vượt quá hạn mức cá nhân ($1.0/ngày) -> Trả về lỗi `402 Payment Required`.
  - Nếu vượt quá hạn mức toàn cầu ($10.0/ngày) -> Trả về lỗi `503 Service Unavailable`.
  - Trong production, các dữ liệu này được lưu trữ tập trung vào Redis với khóa key có TTL để tự động hết hạn và reset khi sang ngày mới.

---

## Part 5: Scaling & Reliability

### Exercise 5.1-5.5: Implementation notes
1. **Health Checks (`/health` và `/ready`)**:
   - `/health` (Liveness probe): Kiểm tra tiến trình ứng dụng có phản hồi bình thường không và báo cáo thông tin uptime, RAM sử dụng.
   - `/ready` (Readiness probe): Kiểm tra khả năng kết nối tới các hạ tầng phụ trợ (như ping Redis, kết nối cơ sở dữ liệu). Khi các kết nối này bị đứt, `/ready` trả về `503 Service Unavailable` để Load Balancer tạm thời ngắt định tuyến traffic vào instance lỗi.
2. **Graceful Shutdown**:
   - Hệ thống bắt các tín hiệu `SIGTERM` và `SIGINT`. Khi nhận được tín hiệu tắt máy, ứng dụng chuyển trạng thái `_is_ready = False` (để lọt qua đợt check tiếp theo của Load Balancer), đồng thời chờ đợi biến đếm số lượng requests đang xử lý (`_in_flight_requests`) trở về `0` trước khi kết thúc tiến trình.
3. **Stateless Design với Redis**:
   - Thiết kế Stateless đảm bảo ứng dụng không lưu trữ bất kỳ trạng thái phiên (session history, chat memory) nào ở bộ nhớ cục bộ (RAM của instance). Mọi dữ liệu chat của từng `session_id` được lưu trữ trực tiếp trong Redis. Nhờ đó, bất kỳ instance nào hoạt động đằng sau Load Balancer cũng đều đọc ghi dữ liệu phiên đồng bộ, phục vụ mở rộng ngang (horizontal scaling) dễ dàng.
4. **Load Balancing với Nginx**:
   - Nginx nhận request công khai và điều phối cân bằng tải theo thuật toán Round-Robin tới 3 instance Agent hoạt động song song. Nếu một instance gặp sự cố đột ngột hoặc đang tắt để cập nhật, Nginx tự động chuyển hướng request sang các instance còn lại một cách mượt mà.
5. **Kiểm thử Stateless (test_stateless.py)**:
   - Kịch bản test: Gửi liên tiếp 3 tin nhắn chat cùng một `session_id`. Giữa các lượt chat, ta tắt/kill ngẫu nhiên một instance Agent.
   - Kết quả: Cuộc hội thoại vẫn diễn ra bình thường, mạch lạc vì instance mới được chỉ định xử lý vẫn tải được lịch sử chat cũ lưu trong Redis.
