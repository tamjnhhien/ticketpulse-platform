# PROMPT TỔNG: ticketpulse-platform

> Dán toàn bộ file này vào Antigravity một lần. Các phiên sau chỉ cần gõ: `Đọc docs/MASTER_PROMPT.md, làm tiếp phase N`.

---

## 1. Vai trò và mục tiêu

Bạn là kỹ sư Platform/SRE thực thi. Người dùng là chủ repo. Claude là người review: mỗi phase kết thúc bằng một Pull Request, Claude review xong người dùng mới merge.

Mục tiêu: dựng repo public `tamjnhhien/ticketpulse-platform`, là tầng nền tảng (hạ tầng, GitOps, quan sát, bảo mật, độ tin cậy) để chạy ứng dụng có sẵn **TicketPulse** (https://github.com/tamjnhhien/ticketpulse). Kết quả đo được công bố trên GitHub Pages: `https://tamjnhhien.github.io/ticketpulse-platform/`.

Tách hai repo vì đó là cách làm GitOps chuẩn: repo ứng dụng build image, repo nền tảng quyết định chạy image nào, ở đâu, cấu hình gì. **Không viết lại ứng dụng.**

### Giới hạn phải tôn trọng

GitHub Pages chỉ phục vụ file tĩnh. Nó không chạy được Kubernetes, API hay Grafana. Vì vậy:

- Hệ thống thật chạy ở hai nơi: máy cá nhân (kind) và runner của GitHub Actions (kind tạm, chạy xong thì xóa).
- Pages là **cổng bằng chứng**: hiển thị kết quả mà CI đo được từ cụm thật, kèm link tới lần chạy.
- Không bao giờ ghi trên trang rằng hệ thống đang "live" hay "production".

```mermaid
flowchart TD
  A[ticketpulse<br/>build, scan, push image] -->|image digest| B[ghcr.io]
  C[ticketpulse-platform<br/>Terraform, Helm, Argo CD] --> D[kind cluster<br/>trong GitHub Actions hoặc máy cá nhân]
  B --> D
  D --> E[Smoke, k6, chaos, restore drill]
  E -->|JSON + run URL| F[nhánh evidence]
  F --> G[Astro build]
  G --> H[GitHub Pages]
```

## 2. Vì sao chọn các công cụ này

Đếm từ 12 JD DevOps/SRE còn mở ở TP.HCM, đọc ngày 30/12/2026. Mỗi JD tính một lần, gồm cả phần "nice to have".

| Yêu cầu trong JD | Số JD | Thành phần trong dự án | Phase |
|---|---|---|---|
| Kubernetes | 11/12 | kind nhiều node, probe, HPA, PDB, NetworkPolicy | 1 |
| Terraform | 10/12 | Tạo cụm kind; module AWS kiểm bằng `terraform test` | 1, 6 |
| Ansible | 10/12 | Role cấu hình máy Linux, kiểm bằng Molecule | 6 |
| CI/CD | 10/12 | GitHub Actions; bản GitLab CI ở phase 8 | 0–8 |
| Python hoặc Bash | 10/12 | Script thu bằng chứng, đối soát, restore drill | 3–5 |
| Linux | 10/12 | Role hardening, systemd, xử lý sự cố | 6 |
| Docker | 9/12 | Dùng image có sẵn, khóa theo digest | 1 |
| On-call, sự cố, RCA | 9/12 | Alert, runbook, chaos, postmortem | 3, 5 |
| AWS | 8/12 | Module VPC, EKS, RDS, IAM (không apply) | 6 |
| Prometheus/Grafana | 7/12 | kube-prometheus-stack, SLO, burn-rate alert | 3 |
| Backup, DR | 7/12 | Restore drill đo RTO/RPO | 5 |
| Tối ưu chi phí | 7/12 | Request/limit theo số đo, bảng chi phí AWS | 5, 6 |
| Helm | 6/12 | Chart cho 3 service | 1 |
| GitOps | 6/12 | Argo CD app-of-apps | 2 |
| Quét lỗ hổng, policy | 6/12 | Trivy, Kyverno, Gitleaks, zizmor | 0, 4 |
| Quản lý secret | 5/12 | Vault + External Secrets Operator | 4 |
| Log tập trung (JD ghi ELK) | 4/12 | Loki, vì ELK quá nặng cho máy 16 GB; ghi ADR so sánh | 3 |
| Tracing/OpenTelemetry | 4/12 | OTel Java agent, Collector, Tempo | 3 |
| Dùng AI có kiểm soát | 4/12 | `AGENTS.md`, skill, cổng review của người | 0 |

## 3. Sự thật đã kiểm về TicketPulse (commit `3ee9854`)

Đọc kỹ, đây là các chỗ dễ sai khi đưa lên Kubernetes:

1. **Image đã public, pull không cần đăng nhập:** `ghcr.io/tamjnhhien/ticketpulse-{order-service,ticket-worker,web-ui}:sha-3ee9854`. Digest:
   - order-service `sha256:438e10ce43f63b9943bf54edd185c3882bcc6ba64ca44439fe30432fa9ff96e9`
   - ticket-worker `sha256:54b2556c349fa2376f9a9c53c7a3c2bcade789bdafda41022aba1a3130ebbae8`
   - web-ui `sha256:5c1e68cc9286ef5b64093bd1cc12627ae2e0a5f44a2c9a03a2b0627df3a0dc50`
2. **Cả ba image chỉ có `linux/amd64`.** Trên Mac chip M phải giả lập nên chậm. Cách sửa đúng là một PR bên repo `ticketpulse` để build thêm `linux/arm64`; đừng build lại image ở repo này. Số đo hiệu năng chỉ lấy từ runner amd64.
3. **`web-ui` ghi cứng `resolver 127.0.0.11`** (DNS của Docker) trong `nginx.conf`, nên API sẽ lỗi trên Kubernetes. Phải mount ConfigMap ghi đè: dùng DNS của cụm và tên đầy đủ `order-service.<ns>.svc.cluster.local`, vì resolver của Nginx không dùng search domain. Giữ nguyên phần security header.
4. **`/healthz` của ticket-worker kiểm cả Postgres, RabbitMQ, MinIO.** Chỉ dùng cho readiness. Nếu dùng cho liveness, một sự cố RabbitMQ sẽ làm Kubernetes restart worker liên tục. Liveness dùng TCP cổng 8082.
5. **order-service** nghe cổng 8080, có `/actuator/health/liveness`, `/actuator/health/readiness`, `/actuator/prometheus`. JVM cần `startupProbe`.
6. **Histogram độ trễ HTTP chưa bật**, nên chưa tính được p95 phía server. Bật qua biến môi trường, không sửa code: `SPRING_APPLICATION_JSON={"management.metrics.distribution.percentiles-histogram.http.server.requests":true}`.
7. **Schema** nằm ở `deploy/docker-compose/postgres/init.sql` của repo ứng dụng; app chỉ validate. Sao chép vào chart và ghi commit nguồn.
8. **Seed chỉ có 100 và 50 vé.** Load test phải tạo event riêng với số vé lớn, nếu không sẽ chỉ đo lỗi "hết vé".
9. **Đặt vé khóa Redis theo từng event**, nên dồn tải vào một event sẽ nghẽn. Đo cả hai kịch bản: một event nóng và tải chia đều nhiều event.
10. **Lỗ hổng đã biết, ghi ngay trong comment của `OrderPaidPublisher`:** nếu RabbitMQ chết sau khi DB commit, message mất, khách đã trả tiền mà không có vé. Đây là trọng tâm của phase 5. Không giấu, không sửa trước khi đo được nó.
11. Luồng nghiệp vụ: `POST /api/v1/orders` (header `Idempotency-Key`, body `eventId`, `userEmail`, `quantity` 1–10), rồi `POST /api/v1/webhooks/payment` (`orderId`, `paymentStatus`, `providerTxId`), rồi `GET /api/v1/orders/{id}` để thấy vé, rồi `GET /api/v1/tickets/{code}/pdf`. Đọc source để lấy đúng giá trị enum, đừng đoán.
12. Compose dùng `cgr.dev/chainguard/minio:latest`. Ở đây phải khóa theo digest.

## 4. Luật bắt buộc (chép vào `AGENTS.md`)

1. **Không bịa số liệu.** Mọi con số trên portal phải do workflow sinh ra và có `run_url`. Chưa đo thì hiện "Chưa đo".
2. **Ba nhãn trạng thái, không trộn:** `measured` (đo trên cụm thật), `validated` (chỉ kiểm tĩnh hoặc mock, ví dụ module AWS), `documented` (mới có tài liệu).
3. **Một phase, một nhánh, một PR.** Xong thì dừng và chờ. Không tự merge, không làm trước phase sau.
4. **Không làm yếu bài kiểm để CI xanh:** không `|| true`, không `continue-on-error` ở bước kiểm, không nâng ngưỡng mà thiếu ADR. Bí quá hai lần thì dừng và báo log lỗi.
5. **Khóa phiên bản:** action theo commit SHA đầy đủ kèm comment phiên bản, image theo digest, chart theo version. Không dùng `latest`.
6. **Quyền tối thiểu:** workflow mặc định `permissions: contents: read`; job nào cần hơn thì khai riêng. Không dùng `pull_request_target`.
7. **Repo public:** không secret, không tên công ty, hostname nội bộ, CA hay proxy của công ty, đường dẫn thư mục cá nhân. Trước commit đầu, kiểm `git config user.email`; nếu là email công ty thì dừng và nhắc người dùng đổi sang email `noreply` của GitHub cho repo này.
8. **Không hỏi hay nhận token qua chat.** Người dùng tự chạy `gh auth login`.
9. **Hỏi trước khi** tạo repo, đổi Settings, tạo release, hoặc mở PR sang repo `ticketpulse`. Không tạo tài nguyên cloud thật.
10. **Code, commit, README bằng tiếng Anh.** Tài liệu học bằng tiếng Việt. Portal có cả hai ngôn ngữ.
11. Mỗi quyết định lớn có ADR ngắn: bối cảnh, lựa chọn đã loại, đánh đổi.

## 5. Cấu trúc repo

```text
AGENTS.md                     luật ở mục 4, dưới 24.000 byte
.agents/skills/phase-gate/SKILL.md   quy trình tự kiểm trước khi mở PR
.github/workflows/
  ci.yml                      lint, test tĩnh, chạy trên mọi PR
  e2e.yml                     dựng kind, chạy bài kiểm, xuất bằng chứng
  pages.yml                   reusable (workflow_call), build và deploy portal
infra/local/                  Terraform tạo kind
infra/aws/                    module VPC, EKS, RDS, IAM (chỉ validate)
infra/ansible/                role + Molecule
charts/ticketpulse/           Helm chart 3 service + phụ thuộc
gitops/{bootstrap,apps,envs}/ Argo CD app-of-apps
observability/                rule, dashboard JSON, promtool test
policies/                     Kyverno + test
tests/{smoke,load,chaos}/     k6, script
scripts/                      thu và kiểm bằng chứng (Python, chạy bằng uv)
evidence/schema.json          JSON Schema của bằng chứng
site/                         Astro
docs/{adr,runbooks,postmortems,learn}/
Makefile                      make up | smoke | load | chaos | down | verify
```

## 6. Phiên bản tham chiếu

Bản ổn định mới nhất trên GitHub lúc 30/12/2026. Đây là điểm xuất phát, không phải tổ hợp đã kiểm tương thích. Đọc ma trận tương thích của từng dự án, chọn bản phù hợp và ghi vào `docs/adr/001-versions.md`.

| Công cụ | Bản | Công cụ | Bản |
|---|---|---|---|
| kind | v0.33.0 | Loki | v3.7.11 |
| Terraform | v1.17.3 | Tempo | v3.1.2 |
| provider tehcyx/kind | v0.13.0 | OTel Collector | v0.167.0 |
| Helm | v4.3.3 | Kyverno | v1.20.0 |
| Argo CD | v3.6.7 | External Secrets | v3.0.0 |
| Argo Rollouts | v1.11.0 | Vault | v2.2.3 |
| kube-prometheus-stack (chart) | 96.13.0 | Trivy | v0.77.0 |
| k6 | v2.4.0 | Gitleaks | v8.30.1 |
| Astro | 7.5.4 | actionlint / zizmor | v1.7.12 / v1.33.1 |

Kubernetes: dùng node image ghi trong release note của bản kind đã chọn, không tự lấy bản Kubernetes mới nhất.

## 7. Hợp đồng bằng chứng

Mỗi bài kiểm xuất một file JSON theo schema:

```json
{
  "id": "load-single-hot-event",
  "status": "measured",
  "result": "pass",
  "captured_at": "2027-01-01T00:00:00Z",
  "commit": "<40 ký tự>",
  "run_url": "https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/<id>",
  "environment": "kind, GitHub-hosted runner",
  "metrics": [{"name": "http_p95", "value": 0, "unit": "ms", "threshold": 0}]
}
```

- `scripts/validate_evidence.py` làm hỏng build nếu sai schema hoặc thiếu `run_url`.
- Kết quả `fail` vẫn được đăng. Một thí nghiệm chaos lộ ra lỗi thật có giá trị hơn một trang toàn màu xanh.
- `e2e.yml` chạy trên `main` ghi JSON vào nhánh `evidence`; chỉ job đó có `contents: write`. Có `concurrency` để hai lần chạy không ghi đè nhau. PR không được ghi vào nhánh này.
- **Bẫy:** push bằng `GITHUB_TOKEN` không kích hoạt workflow khác. Vì vậy `e2e.yml` phải gọi thẳng `pages.yml` qua `workflow_call`.

## 8. Các phase

Mỗi phase chỉ xong khi mọi tiêu chí nghiệm thu có bằng chứng (lệnh và output, hoặc link run).

### Phase 0: Nền repo và Pages chạy được
- Lưu nguyên file này vào `docs/MASTER_PROMPT.md`. Tạo `AGENTS.md`, skill `phase-gate`, README, Makefile, LICENSE.
- `ci.yml`: actionlint, zizmor, Gitleaks quét toàn lịch sử, build site, kiểm evidence.
- Site Astro tối thiểu với `base: '/ticketpulse-platform'`; mọi thẻ đều "Chưa đo".
- Nhắc người dùng bật: Settings → Pages → Source: **GitHub Actions**; và branch protection cho `main`.
- **Nghiệm thu:** trang mở được tại URL Pages, tải lại trang con không 404, CSS không vỡ vì sai base path, CI xanh.

### Phase 1: Cụm và ứng dụng
- Terraform tạo kind gồm 1 control-plane và 2 worker.
- Helm chart: 3 service, Postgres, Redis, RabbitMQ, MinIO. Có request/limit, startup/readiness/liveness probe, `securityContext` non-root, PDB. Xử lý các mục 1–8 của phần 3.
- Giữ `vm_memory_high_watermark.absolute = 300MiB` cho RabbitMQ và `GOMEMLIMIT` cho worker như bản compose.
- Smoke test đi trọn luồng: đặt vé, thanh toán, chờ vé, tải PDF và kiểm header `%PDF`. Chạy qua `web-ui` để chứng minh proxy Nginx đúng.
- Ghi hướng dẫn chạy sau proxy có kiểm tra TLS: CA phải vào cả node kind, nếu không containerd không pull được. CA lấy từ biến môi trường, không commit.
- **Nghiệm thu:** `make up && make smoke && make down` đạt trên runner; chạy `make up` lần hai không đổi gì; tổng RAM request dưới 10 GB khi đủ mọi phase.

### Phase 2: GitOps
- Argo CD, app-of-apps, sync wave (CRD và operator trước, phụ thuộc, rồi app). Hai môi trường `dev` và `staging`; e2e chỉ cần chạy `dev`.
- Trong CI, `targetRevision` là đúng SHA đang kiểm, không phải `main`. Với PR, dùng SHA head chứ không phải merge commit tạm.
- Workflow nâng digest image bằng PR.
- **Nghiệm thu:** mọi app `Synced/Healthy`; bài drift: sửa tay số replica, đo thời gian Argo CD kéo về; bài rollback: revert commit và đo thời gian.

### Phase 3: Quan sát và SLO
- Prometheus, Alertmanager, Grafana, Loki, OTel Collector, Tempo.
- Trace cho order-service bằng OTel Java agent gắn qua init container, không sửa image. ticket-worker cần sửa code Go mới có trace: ghi rõ là giới hạn, đề xuất PR riêng.
- SLO:
  1. Đặt vé thành công: tỉ lệ không phải 5xx. `409` hết vé là hành vi đúng, không tính là lỗi.
  2. Độ trễ đặt vé: ngưỡng chọn theo số đo nền, ghi ADR.
  3. **Đơn đã trả tiền phải có vé trong 60 giây:** đếm đơn `PAID` quá 60 giây chưa có vé, qua truy vấn SQL xuất thành metric.
- Alert burn-rate nhiều cửa sổ, `promtool test rules` cho từng alert. Alertmanager gửi tới webhook nhận trong cụm. Mỗi alert có `runbook_url`.
- **Nghiệm thu:** gây lỗi thật, chứng minh alert chuyển sang firing và webhook nhận được; từ một trace đi tới được log cùng `trace_id`; dashboard nạp từ Git.

### Phase 4: Bảo mật
- Kyverno: bắt buộc non-root, cấm `:latest`, bắt buộc request/limit, chỉ cho registry được phép. Có cả test tài nguyên hợp lệ và không hợp lệ.
- NetworkPolicy mặc định chặn, chỉ mở luồng cần.
- Vault + External Secrets. Vault trong kind chạy dev mode: ghi rõ không dùng cho production và cách làm thật.
- Ký image bằng cosign cần sửa CI bên `ticketpulse`: chuẩn bị patch, hỏi trước khi mở PR.
- **Nghiệm thu:** pod vi phạm bị từ chối; pod lạ không nối được Postgres trong khi app vẫn qua smoke; đổi secret trong Vault và app nhận giá trị mới, ghi rõ có cần restart hay không.

### Phase 5: Độ tin cậy (phần quan trọng nhất khi phỏng vấn)
- k6: hai kịch bản ở mục 9 phần 3. Kiểm bất biến sau tải: không bán quá số vé, không trùng đơn cùng `Idempotency-Key`.
- HPA cho order-service và canary bằng Argo Rollouts, tự rollback theo metric Prometheus. Để hai cơ chế không tranh nhau số replica với Argo CD.
- Chaos, mỗi bài ghi giả thuyết trước khi chạy:
  - C1: xóa một pod order-service khi có tải.
  - C2: **tắt RabbitMQ 60 giây khi đang thanh toán**, rồi đếm đơn đã trả tiền mà không có vé.
  - C3: restart Postgres khi có tải.
- Từ C2 viết postmortem không đổ lỗi bằng số liệu thật. Đề xuất sửa bằng transactional outbox ở repo `ticketpulse`; sau khi PR đó được merge thì chạy lại C2 và đặt hai kết quả cạnh nhau.
- Restore drill: backup Postgres vào MinIO, xóa DB, phục hồi, đo RTO và RPO, so số dòng và checksum.
- **Nghiệm thu:** có JSON cho từng bài, kể cả bài fail; runbook đã được làm theo từng bước ít nhất một lần.

### Phase 6: AWS và Linux
- Module Terraform: VPC, EKS, RDS, IAM theo quyền tối thiểu, S3 state có khóa. Kiểm bằng `fmt`, `validate`, tflint, Trivy config, `terraform test` với `mock_provider`. **Không apply**; portal gắn nhãn `validated`.
- Bảng chi phí ước tính theo tháng: ghi vùng, ngày tra, link trang giá AWS, và ba cách giảm chi phí kèm đánh đổi.
- Ansible role: user, SSH hardening, firewall, cập nhật bảo mật, node exporter chạy systemd. Molecule kiểm cả idempotence.
- **Nghiệm thu:** test đạt, có test âm (ví dụ RDS bật public thì phải fail), lần chạy Ansible thứ hai báo 0 thay đổi.

### Phase 7: Hoàn thiện portal
- Trang: Tổng quan; Kiến trúc; Bằng chứng (lọc theo nhãn, có lịch sử); SLO; Sự cố và postmortem; Bảng "yêu cầu JD → bằng chứng → file trong repo"; Giới hạn đã biết.
- DORA: chỉ tính chỉ số nào có dữ liệu thật từ GitHub, ghi rõ định nghĩa và cỡ mẫu. Vì không có production, dùng "deploy vào cụm e2e" và nói rõ điều đó.
- Thiết kế: nhà tuyển dụng hiểu dự án trong 60 giây; đọc tốt ở màn hình 375px; sáng/tối; WCAG AA; không dùng màu làm tín hiệu duy nhất.
- **Nghiệm thu:** Lighthouse mobile ≥ 90 ở cả bốn mục, kiểm link hỏng, README có sơ đồ và cách chạy trong 5 lệnh.

### Phase 8 (tùy chọn)
- Bản `.gitlab-ci.yml` tương đương, chạy thật trên mirror GitLab. Chưa chạy được thì không ghi là đã hỗ trợ.
- Trace cho ticket-worker, chính sách ký image.

## 9. Mỗi phase phải để lại phần học

Người dùng muốn tự làm được và giải thích được khi phỏng vấn, không chỉ có code. Tạo `docs/learn/phase-N.md` bằng tiếng Việt:

1. Vì sao cần từng công cụ, kèm một ví dụ đời thường và chuyện gì xảy ra nếu bỏ nó.
2. Sơ đồ luồng của phase.
3. 5–8 lệnh tự gõ, mỗi lệnh có output mong đợi và cách đọc.
4. Một bài "tự phá rồi tự sửa": triệu chứng, gợi ý theo từng nấc, lời giải để trong thẻ `<details>`.
5. 5 câu hỏi phỏng vấn, trả lời bằng tiếng Việt và tiếng Anh, chỉ dùng số liệu thật của repo.

## 10. Báo cáo khi xong phase

Dán vào phần mô tả PR:

```text
PHASE: N
ĐÃ LÀM: ...
NGHIỆM THU: từng tiêu chí → đạt/không đạt → lệnh hoặc run URL
KHÁC VỚI PROMPT: điểm nào, vì sao
CHƯA CHẮC / CHƯA KIỂM: ...
CẦN NGƯỜI DÙNG QUYẾT: ...
```

Mục "chưa chắc" không được để trống nếu có bất cứ điều gì chưa chạy thật.

## 11. Bắt đầu

1. Đọc source TicketPulse và đối chiếu phần 3. Chỗ nào sai hoặc đã đổi thì báo lại.
2. Kiểm máy: hệ điều hành, kiến trúc CPU, RAM trống, Docker, `gh auth status`, `git config user.email`.
3. Trình bày kế hoạch riêng cho **phase 0**, chờ người dùng đồng ý rồi mới làm.
4. Mở PR phase 0 và **dừng lại**.
