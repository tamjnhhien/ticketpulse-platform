# Điều chỉnh so với MASTER_PROMPT

File này được ưu tiên hơn `docs/MASTER_PROMPT.md` khi hai bên khác nhau.

## Áp dụng từ Phase 0

1. Schema bằng chứng có điều kiện theo `status`:
   - `measured`: bắt buộc `run_url`, `commit`, `result`, `environment` và ít nhất một phần tử trong `metrics`.
   - `validated`: bắt buộc `run_url`, `commit`, `result`; `metrics` tùy chọn.
   - `documented`: bắt buộc `source_url`; không được có `result`, `metrics`, `run_url`.
2. `run_url` chỉ nhận URL Actions của chính repo này. `captured_at` phải được kiểm bằng `FormatChecker`.
3. "Chưa đo" không phải một `status`: portal suy ra nó khi không có bản ghi. Không có bản ghi nào thì validator vẫn đạt và in `0 files`. Mẫu test nằm trong `scripts/tests/fixtures/`.
4. `pages.yml` có trigger `push` ở Phase 0. Khi `e2e.yml` gọi nó ở Phase 1 thì bỏ `push`, để một commit không deploy hai lần. Workflow gọi không dùng chung concurrency group với nó.
5. Nhánh `evidence` chưa tồn tại thì vẫn build được; mọi lỗi git khác phải làm hỏng build.
6. Target Makefile chưa làm phải thoát với mã khác 0.
7. CI và `make verify` dùng cùng phiên bản công cụ; binary tải về phải kiểm SHA-256.
8. Branch protection cho `main`: bắt buộc PR và CI xanh, số approval bằng 0 (một người không tự approve PR của mình được), chặn force push.

## Ghi lại cho phase sau

9. Phase 1, ticket-worker: `waitFor` chạy tuần tự cho Postgres rồi RabbitMQ, mỗi bên tối đa 2 phút. `startupProbe` (TCP 8082) phải cho ít nhất 270 giây.
10. Phase 1, ticket-worker: `shutdownTimeout` là 60 giây, nên đặt `terminationGracePeriodSeconds: 75`.
11. Phase 1, web-ui: ConfigMap của Nginx dùng FQDN cho cả `order-service` và `ticket-worker`.
12. Phase 3, SLO đặt vé: `503` do chờ khóa quá 5 giây tính là lỗi, vì khách thật bị từ chối.
13. Phase 3 và 5: `409` có hai nghĩa, hết vé (đúng nghiệp vụ) và tranh chấp optimistic lock sau 3 lần thử (hệ thống từ chối). k6 phải tách theo trường `detail`; ghi giới hạn của metric HTTP vào ADR của SLO.
14. Phase 5: TicketPulse không có `POST /api/v1/events`, nên load test tạo event bằng SQL.
