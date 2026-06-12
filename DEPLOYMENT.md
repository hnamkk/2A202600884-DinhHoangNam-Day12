# Deployment Information

> [!NOTE]  
> Đây là tài liệu thông tin triển khai (Deployment Information) cho hệ thống AI Food Agent. Hãy thay đổi URL và khóa API dưới đây cho khớp với thông tin dự án thực tế của bạn khi bạn deploy lên môi trường cá nhân.

## Public URL
https://food-recommended-agent-production.up.railway.app

## Platform
Railway

## Test Commands

### 1. Health Check (Liveness Probe)
Kiểm tra xem hệ thống đã khởi chạy và phản hồi thành công hay chưa.
```bash
curl https://food-recommended-agent-production.up.railway.app/health
```
**Expected Response:**
```json
{
  "status": "ok",
  "version": "2.0.0",
  "environment": "production",
  "uptime_seconds": 124.5,
  "checks": {
    "llm": "openai"
  }
}
```

### 2. Readiness Check
Kiểm tra xem Agent đã sẵn sàng nhận kết nối hay chưa (kiểm tra các kết nối DB/Redis).
```bash
curl https://food-recommended-agent-production.up.railway.app/ready
```
**Expected Response:**
```json
{
  "ready": true
}
```

### 3. API Test (With Authentication)
Kiểm tra endpoint hỏi đáp chính của Agent bằng cách truyền API Key qua header.
```bash
curl -X POST https://food-recommended-agent-production.up.railway.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Trưa nay ăn gì ở Hà Nội tầm 50k hả Yumi?",
    "lat": 21.0285,
    "lon": 105.8542
  }'
```
*(Nếu endpoint chính yêu cầu API Key dạng X-API-Key đối với phiên bản hoàn chỉnh ở cổng gateway)*:
```bash
curl -X POST https://food-recommended-agent-production.up.railway.app/ask \
  -H "X-API-Key: agent-secret-key-prod" \
  -H "Content-Type: application/json" \
  -d '{"question": "Trưa nay ăn gì ngon ở Gia Lâm dưới 50k?"}'
```

## Environment Variables Set
Các biến môi trường cấu hình trên Cloud Dashboard:
- `PORT`: `8000` (được Railway/Render tự động bind và ánh xạ)
- `ENVIRONMENT`: `production`
- `LLM_PROVIDER`: `openai`
- `LLM_MODEL`: `gpt-4o-mini`
- `OPENAI_API_KEY`: `sk-proj-...` (Khóa API OpenAI thật của bạn)
- `AGENT_API_KEY`: `agent-secret-key-prod` (Khóa bảo vệ API Gateway)
- `REDIS_URL`: `redis://default:password@your-redis-host:6379/0` (Được liên kết tự động trong Railway/Render)
- `DEFAULT_LAT`: `21.0341`
- `DEFAULT_LON`: `105.9072`

## Screenshots
Các ảnh chụp màn hình minh chứng dịch vụ hoạt động ổn định:
- **Deployment Dashboard:** [Xem ảnh minh họa](screenshots/dashboard.png) *(Tạo thư mục screenshots/ và đặt ảnh dashboard.png của bạn vào đây)*
- **Service Running (Logs):** [Xem ảnh minh họa](screenshots/running.png)
- **Test Results (Postman/Curl):** [Xem ảnh minh họa](screenshots/test.png)
