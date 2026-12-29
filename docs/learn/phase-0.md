# Tài liệu học Phase 0: Nền repo, bảo mật CI, hợp đồng bằng chứng và GitHub Pages

Phase 0 đặt nền móng cho toàn bộ dự án `ticketpulse-platform`: trước khi dựng Kubernetes hay chạy bất kỳ bài đo hiệu năng nào, repo phải có hàng rào bảo mật chuỗi cung ứng (supply-chain), hợp đồng dữ liệu bằng chứng chặt chẽ, và cổng tĩnh Astro triển khai được lên GitHub Pages.

---

## 1. Vì sao cần từng công cụ ở Phase 0?

### 1.1. `actionlint` (v1.7.12)
- **Để làm gì:** Kiểm cú pháp, tên sự kiện, expression `${{ ... }}`, kiểu input/output và lỗi shell trong `.github/workflows/*.yml` ngay trên máy trước khi push.
- **Ví dụ đời thường:** Giống như đọc kiểm lỗi chính tả và địa chỉ trước khi gửi thư bảo đảm ra bưu điện — sửa ngay tại bàn mất 2 giây thay vì chờ thư trả về sau 3 ngày.
- **Nếu bỏ nó:** Lỗi gõ sai tên field hoặc sai cú pháp YAML/expression chỉ lộ ra sau khi đã push và chờ GitHub Actions khởi động runner, làm chậm vòng phản hồi và dễ tạo hàng loạt commit rác kiểu `fix ci 1`, `fix ci 2`.

### 1.2. `zizmor` (v1.33.1)
- **Để làm gì:** Phân tích bảo mật tĩnh chuyên sâu cho GitHub Actions: phát hiện cấp quyền quá tay (`excessive-permissions`), quên `persist-credentials: false` (`artipacked`), action không khóa commit SHA (`unpinned-uses`), lỗi tiêm lệnh qua `${{ github.event... }}` (`template-injection`), hoặc dùng `pull_request_target` nguy hiểm.
- **Ví dụ đời thường:** `actionlint` kiểm tra xem cửa nhà có đóng khít không; còn `zizmor` kiểm tra xem bạn có để chìa khóa dự phòng ngay dưới thảm chùi chân hay không.
- **Nếu bỏ nó:** Một workflow trông "chạy xanh bình thường" vẫn có thể vô tình rò rỉ `GITHUB_TOKEN`, bị kẻ tấn công chiếm quyền qua PR độc hại, hoặc chạy code mới bị chèn vào tag `@v4` của bên thứ ba.

### 1.3. `gitleaks` (v8.30.1) quét toàn bộ lịch sử Git (`fetch-depth: 0`)
- **Để làm gì:** Quét toàn bộ commit trong lịch sử repo để phát hiện API key, token, private key, mật khẩu bị lỡ commit.
- **Ví dụ đời thường:** Giống máy soi hành lý kiểm tra cả những ngăn kéo cũ từng đóng lại — vì trong Git, xóa file ở commit sau không xóa nó khỏi lịch sử commit trước.
- **Nếu bỏ nó:** Repo public bị lộ bí mật dù bạn đã xóa file ở commit kế tiếp; bot quét GitHub có thể thu hoạch token chỉ trong vài phút.

### 1.4. Khóa phiên bản + kiểm SHA-256 (`scripts/install-tools.sh`) và khóa Action theo commit SHA
- **Để làm gì:** Đảm bảo `make verify` trên máy cá nhân và CI trên GitHub Actions chạy đúng cùng một bản nhị phân đã xác thực hàm băm SHA-256; còn GitHub Action khóa theo 40 ký tự commit SHA bất biến thay vì tag di động.
- **Ví dụ đời thường:** Giống niêm phong container hàng có mã số chì rõ ràng — nếu trên đường vận chuyển ai đó tráo ruột thùng hàng, dấu niêm phong sẽ không khớp và bị chặn ngay lập tức.
- **Nếu bỏ nó:** Máy cá nhân cài bản mới hơn/cũ hơn CI dẫn tới tình trạng "máy tôi xanh, CI đỏ"; tệ hơn là nguy cơ bị đánh tráo binary hoặc tag (như vụ tấn công chuỗi cung ứng GitHub Actions ngoài đời thực).

### 1.5. JSON Schema có điều kiện + `FormatChecker` (`evidence/schema.json` & `scripts/validate_evidence.py`)
- **Để làm gì:** Khóa chặt cấu trúc file bằng chứng JSON theo từng nhãn `measured`, `validated`, `documented` (cấm trộn nhãn, cấm `run_url` trỏ ra repo khác, cấm ngày giờ vô lý nhờ `FormatChecker`, cấm bịa trạng thái `"Chưa đo"` trong JSON).
- **Ví dụ đời thường:** Giống biểu mẫu kiểm toán bắt buộc hóa đơn đỏ thật mới được ghi sổ chi phí; giấy ghi tay không có mã hóa đơn sẽ bị kế toán trả lại ngay.
- **Nếu bỏ nó:** Script ở các phase sau có thể xuất thiếu trường, ghi sai ngày hoặc gán nhầm nhãn `measured` cho phần chỉ mock (như module AWS), làm mất toàn bộ độ tin cậy của cổng bằng chứng.

### 1.6. Astro static site + kiểm tra `dist/` (`site/` & `scripts/verify_site_dist.py`)
- **Để làm gì:** Sinh ra các file HTML/CSS tĩnh thuần túy (route dạng thư mục `/evidence/index.html`, `/en/index.html`, cộng `404.html`) dưới `base: '/ticketpulse-platform'`, và tự động kiểm tra mọi đường dẫn nội bộ/asset trong `dist/` đều trỏ tới file có thật.
- **Ví dụ đời thường:** Giống đi kiểm tra từng biển chỉ đường trong tòa nhà trước ngày khai trương để chắc chắn không có mũi tên nào dẫn vào bức tường cụt.
- **Nếu bỏ nó:** Lỗi quên tiền tố `/ticketpulse-platform/` rất hay xảy ra trên GitHub Pages (project site): trang chủ mở được nhưng CSS hỏng hoặc bấm F5 ở trang con bị 404.

### 1.7. `AGENTS.md` và skill `.agents/skills/phase-gate/SKILL.md`
- **Để làm gì:** Đóng gói luật vận hành (không bịa số liệu, không yếu hóa CI, thứ tự ưu tiên `AMENDMENTS.md > MASTER_PROMPT.md`) và quy trình tự kiểm trước khi mở PR để làm việc với AI có kiểm soát và lặp lại được.
- **Ví dụ đời thường:** Giống bảng kiểm trước khi cất cánh (pre-flight checklist) của phi công — dù bay giỏi đến đâu vẫn đi từng dòng để không sót bước quan trọng.
- **Nếu bỏ nó:** Phiên làm việc sau dễ quên các ràng buộc cũ (ví dụ quên email `noreply`, tự thêm `|| true` khi bí, hoặc làm lố sang phase kế tiếp).

---

## 2. Sơ đồ luồng của Phase 0

```mermaid
flowchart TD
  A[Developer / AI trên nhánh phase-0/bootstrap] --> B[make verify cục bộ]
  B --> B1[scripts/install-tools.sh<br/>tải & kiểm SHA-256]
  B1 --> B2[actionlint + zizmor + gitleaks]
  B --> B3[uv run validate_evidence.py + pytest]
  B --> B4[Astro build + verify_site_dist.py]
  B2 & B3 & B4 -->|Tất cả exit 0| C[Push nhánh & mở Pull Request vào main]
  C --> D[GitHub Actions: ci.yml<br/>5 job kiểm độc lập]
  D -->|CI xanh + Owner review & merge| E[Nhánh main]
  E --> F[GitHub Actions: pages.yml<br/>build: contents read]
  F --> F1[Kiểm nhánh evidence<br/>exit 2 = chưa có nhánh -> tiếp tục<br/>lỗi khác -> fail]
  F1 --> F2[Validate evidence + Astro build + verify_site_dist]
  F2 --> G[deploy job<br/>pages: write + id-token: write<br/>concurrency: pages-deploy]
  G --> H[GitHub Pages tĩnh<br/>tamjnhhien.github.io/ticketpulse-platform/]
```

---

## 3. Các lệnh tự gõ thực hành (6 lệnh)

Chạy toàn bộ các lệnh sau tại thư mục gốc repo `ticketpulse-platform`:

### Lệnh 1: Kiểm tra email Git trước khi commit vào repo public
```bash
git config --local --list | grep -E '^user\.(name|email)='
```
- **Output mong đợi:**
  ```text
  user.name=tamjnhhien
  user.email=24770515+tamjnhhien@users.noreply.github.com
  ```
- **Cách đọc:** Xác nhận commit không lộ email công ty hay email cá nhân thật. ID `24770515` khớp với `gh api user --jq .id`.

### Lệnh 2: Chạy toàn bộ chuỗi kiểm tra cục bộ
```bash
make verify
```
- **Output mong đợi:** In lần lượt 6 bước (`actionlint`, `zizmor`, `gitleaks`, `evidence validation & unit tests`, `Astro portal build`, `dist internal links and assets check`), kết thúc bằng:
  ```text
  Site dist verification passed: 5 HTML file(s), ... internal link/asset reference(s), 404.html present, base='/ticketpulse-platform'.
  ```
  và mã thoát `0`.
- **Cách đọc:** Nếu bất kỳ bước nào sai, `make` dừng ngay tại bước đó với mã thoát khác 0; không có bước nào bị nuốt lỗi bằng `|| true`.

### Lệnh 3: Xác minh validator chấp nhận thư mục `evidence/` rỗng ở Phase 0
```bash
uv run --project scripts python scripts/validate_evidence.py evidence
```
- **Output mong đợi:**
  ```text
  Evidence validation passed: 0 files checked.
  ```
- **Cách đọc:** Trong `evidence/` chỉ có `schema.json` (được bỏ qua tự động). Không có JSON giả, validator vẫn trả exit `0` và in rõ `0 files`.

### Lệnh 4: Tự chạy một mẫu lỗi (test âm) để thấy `FormatChecker` hoạt động
```bash
uv run --project scripts python scripts/validate_evidence.py scripts/tests/fixtures/invalid_bad_captured_at.json
echo "exit=$?"
```
- **Output mong đợi:**
  ```text
  FAIL: scripts/tests/fixtures/invalid_bad_captured_at.json: [captured_at] '2027-02-30T25:99:00Z' is not a 'date-time'
  Evidence validation failed: 1 error(s) across 1 file(s).
  exit=1
  ```
- **Cách đọc:** Chứng minh `FormatChecker()` thực sự kiểm ngày tháng RFC 3339 (ngày 30 tháng 2 giờ 25 bị chặn) chứ không bỏ qua `"format"` như hành vi mặc định của `jsonschema`.

### Lệnh 5: Kiểm tra target chưa triển khai trong `Makefile` trả mã lỗi khác 0
```bash
make up; echo "exit=$?"
```
- **Output mong đợi:**
  ```text
  up: chưa có, thuộc Phase 1
  make: *** [Makefile:25: up] Error 1
  exit=2
  ```
- **Cách đọc:** Target chưa làm không được báo xanh giả (exit 0); thoát khác 0 để bất kỳ script/CI nào gọi nhầm sẽ dừng ngay.

### Lệnh 6: Xem cây file sinh ra trong `site/dist/`
```bash
find site/dist -type f | sort
```
- **Output mong đợi:** Có `site/dist/index.html`, `site/dist/404.html`, `site/dist/evidence/index.html`, `site/dist/en/index.html`, `site/dist/en/evidence/index.html`, `site/dist/favicon.svg`, và file CSS dưới `site/dist/_astro/`.
- **Cách đọc:** Mỗi route con đều là thư mục có `index.html` riêng → khi tải lại (F5) trên GitHub Pages sẽ không gặp 404, còn CSS nằm trong `_astro/` được liên kết qua `/ticketpulse-platform/_astro/...`.

---

## 4. Bài tập "Tự phá rồi tự sửa"

### Tình huống
Bạn thêm một liên kết mới trong `site/src/layouts/BaseLayout.astro` trỏ tới `/evidence/` (quên dùng helper `withBase('evidence/')`), sau đó chạy `make verify`.

### Triệu chứng
- `npm --prefix site run build` vẫn thành công (Astro không kiểm tra link chết!).
- Nhưng ngay ở bước 6 (`verify_site_dist.py`), lệnh thất bại với thông báo tương tự:
  ```text
  FAIL: index.html: <a href>='/evidence/' is missing base prefix '/ticketpulse-platform/'
  Site dist verification failed: 5 error(s) across 5 HTML file(s) ...
  ```

### Gợi ý theo từng nấc
1. **Gợi ý 1:** GitHub Pages project site phục vụ repo ở đường dẫn `https://tamjnhhien.github.io/ticketpulse-platform/`, không phải ở gốc `/`. Vậy `<a href="/evidence/">` sẽ trỏ đi đâu trên trình duyệt thật?
2. **Gợi ý 2:** Xem hàm `withBase` trong `site/src/lib/evidence.ts` và cách `astro.config.mjs` cấu hình `base` + `trailingSlash`.
3. **Gợi ý 3:** Mọi đường dẫn nội bộ (cả `<a href>` lẫn `<link href>` cho favicon) phải đi qua `withBase(...)` thay vì viết chuỗi bắt đầu bằng `/`.

<details>
<summary>Lời giải chi tiết</summary>

1. Trên GitHub Pages project site, `<a href="/evidence/">` sẽ đưa trình duyệt tới `https://tamjnhhien.github.io/evidence/` (404 vì thiếu `/ticketpulse-platform`).
2. Mở `site/src/layouts/BaseLayout.astro` và thay đường dẫn cứng `/evidence/` bằng `withBase('evidence/')` (với `withBase` lấy từ `import.meta.env.BASE_URL` = `/ticketpulse-platform`).
3. Chạy lại `npm --prefix site run build && uv run --project scripts python scripts/verify_site_dist.py site/dist --base /ticketpulse-platform` — kết quả sẽ trả về `Site dist verification passed` với `exit 0`.

</details>

---

## 5. Năm câu hỏi phỏng vấn (Việt + Anh)

### Câu 1: Vì sao trong GitHub Actions bạn khóa action theo commit SHA 40 ký tự và kiểm SHA-256 cho CLI tải về thay vì dùng tag `@v4`?
- **Tiếng Việt:** Tag Git là nhãn di động (mutable): nếu tài khoản maintainer bị chiếm hoặc tag bị đẩy lại, workflow sẽ tự động chạy mã mới mà không có PR thay đổi nào trong repo của mình. Trong `ticketpulse-platform`, mọi `uses:` trong `.github/workflows/ci.yml` và `pages.yml` đều khóa bằng commit SHA đầy đủ (ví dụ `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`), còn `actionlint v1.7.12`, `zizmor v1.33.1`, `gitleaks v8.30.1` được tải qua `scripts/install-tools.sh` có đối chiếu SHA-256 trước khi giải nén. Nhờ dùng chung một script, CI và `make verify` cục bộ luôn chạy đúng cùng một bản.
- **English:** Git tags are mutable: if an upstream repository is compromised or a tag is re-pointed, workflows silently execute untrusted code without any PR in our repo. In `ticketpulse-platform`, every `uses:` entry in `.github/workflows/ci.yml` and `pages.yml` is pinned to a full 40-character commit SHA (e.g., `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`), and `actionlint v1.7.12`, `zizmor v1.33.1`, and `gitleaks v8.30.1` are installed via `scripts/install-tools.sh` with mandatory SHA-256 verification before extraction. Sharing one script also guarantees zero version drift between CI and local `make verify`.

### Câu 2: Tại sao bạn áp dụng `permissions: contents: read` ở mức workflow và chỉ cấp `pages: write`, `id-token: write` riêng cho job `deploy`?
- **Tiếng Việt:** Đó là nguyên tắc quyền tối thiểu (least privilege). Job `build` chạy `npm ci` và build Astro — tức là thực thi code của hàng trăm package bên thứ ba trong `node_modules`. Nếu cấp `pages: write` hay `id-token: write` ở cấp toàn workflow, một dependency bị xâm nhập trong lúc build có thể trực tiếp gọi API deploy hoặc xin OIDC token. Khi tách riêng, `build` chỉ có `contents: read` (kèm `persist-credentials: false` trên `actions/checkout` để tránh lỗi `artipacked`), còn `deploy` không checkout code và không chạy npm mà chỉ nhận artifact tĩnh để xuất bản lên GitHub Pages.
- **English:** It enforces least privilege. The `build` job runs `npm ci` and Astro build steps, executing code from third-party packages in `node_modules`. Granting `pages: write` or `id-token: write` at the workflow level would expose Pages deployment and OIDC tokens to any compromised build dependency. By scoping `build` to `contents: read` (with `persist-credentials: false` on checkout to prevent `artipacked` token leaks) and granting `pages: write` + `id-token: write` strictly to the `deploy` job, deployment credentials are completely isolated from untrusted build code.

### Câu 3: Thiết kế `evidence/schema.json` giải quyết bài toán chống "số liệu ảo" và phân biệt kiểm thật với kiểm tĩnh như thế nào?
- **Tiếng Việt:** Schema dùng nhánh điều kiện `allOf` (`if`/`then`) theo trường `status`: `measured` bắt buộc `run_url` trỏ đúng vào `https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/<id>`, `commit` 40 ký tự hex, `result`, và mảng `metrics` có ít nhất 1 phần tử; `validated` (ví dụ kiểm tĩnh/mock AWS) bắt buộc `run_url`, `commit`, `result` nhưng `metrics` tùy chọn; còn `documented` bắt buộc `source_url` và **cấm** có `result` lẫn `metrics`. Trạng thái "Chưa đo" không tồn tại trong schema mà được Astro suy ra khi không có file JSON, nên không bao giờ phải tạo JSON giả. Validator Python bật `FormatChecker()` (cài `jsonschema[format-nongpl]`) để không bỏ qua kiểm định dạng RFC 3339 của `captured_at`, được chứng minh bằng bộ test âm trong `scripts/tests/fixtures/`.
- **English:** The schema applies conditional `allOf` (`if`/`then`) rules per `status`: `measured` requires a `run_url` matching `https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/<id>`, a 40-char hex `commit`, `result`, and at least one `metrics` item; `validated` (for static/mock checks like AWS modules) requires `run_url`, `commit`, and `result` with optional `metrics`; `documented` requires `source_url` and explicitly forbids `result` and `metrics`. "Not measured yet" is derived by the Astro site whenever no JSON file exists, avoiding fake placeholder records. The Python validator enables `FormatChecker()` via `jsonschema[format-nongpl]` so invalid `captured_at` dates are rejected, verified by negative test fixtures under `scripts/tests/fixtures/`.

### Câu 4: Khi `e2e.yml` (ở Phase 1+) gọi `pages.yml` qua `workflow_call`, những cái bẫy nào cần xử lý sẵn ngay từ Phase 0?
- **Tiếng Việt:** Có ba cái bẫy đã xử lý sẵn trong `pages.yml`:
  1. **Trùng `concurrency.group`:** Nếu workflow gọi (`e2e.yml`) và workflow được gọi (`pages.yml`) dùng chung `concurrency.group`, chúng sẽ tự chặn hoặc tự hủy nhau. Vì vậy `pages.yml` chỉ đặt `concurrency: group: pages-deploy` riêng trên job `deploy`, tách biệt hoàn toàn với group của `e2e.yml`.
  2. **Nhánh `evidence` chưa tồn tại:** Dùng `git ls-remote --exit-code --heads ... evidence` và chỉ bỏ qua đúng mã thoát `2` (không có ref), tuyệt đối không dùng `|| true` kẻo nuốt luôn lỗi mạng hoặc lỗi TLS.
  3. **Tránh deploy hai lần:** Phase 0 tạm có trigger `push: [main]` để Pages hoạt động ngay khi merge PR đầu tiên, kèm ghi chú `TODO (Phase 1)` bỏ `push` khi `e2e.yml` gọi thẳng `pages.yml` qua `workflow_call` (vì push bằng `GITHUB_TOKEN` sang nhánh `evidence` không tự kích hoạt workflow khác).
- **English:** Three real-world GitHub Actions pitfalls are already addressed in `pages.yml`:
  1. **Shared `concurrency.group` deadlock/cancellation:** Putting caller (`e2e.yml`) and callee (`pages.yml`) in the same concurrency group causes them to block or cancel each other. `pages.yml` scopes `concurrency: group: pages-deploy` exclusively to its `deploy` job.
  2. **Missing `evidence` branch without swallowing real errors:** We check `git ls-remote --exit-code --heads ... evidence` and only treat exit code `2` (missing ref) as empty defaults; any other non-zero code fails the build instead of masking network or auth errors with `|| true`.
  3. **Double deployment & `GITHUB_TOKEN` limitation:** Because pushing to `evidence` with `GITHUB_TOKEN` does not trigger another workflow, `e2e.yml` will call `pages.yml` via `workflow_call`. Phase 0 keeps `push: [main]` temporarily with an explicit `TODO` to remove it in Phase 1 so one commit never triggers two Pages deployments.

### Câu 5: Vì sao chỉ chạy `astro build` hoặc `grep '/ticketpulse-platform'` là chưa đủ để đảm bảo GitHub Pages không hỏng?
- **Tiếng Việt:** `astro build` chỉ kiểm tra cú pháp component và đóng gói file, không xác minh các thẻ `<a href>` hay `<link href>` có trỏ tới đường dẫn có thật hay bị thiếu `base` `/ticketpulse-platform/` hay không. Còn `grep` chuỗi base dễ cho kết quả dương giả (chỉ cần 1 thẻ có chuỗi đó là đạt, dù 5 link khác bị sai). Vì vậy repo có `scripts/verify_site_dist.py` phân tích toàn bộ file HTML và CSS trong `site/dist/`, bắt buộc tồn tại `404.html`, bắt buộc mọi đường dẫn tuyệt đối nội bộ phải bắt đầu bằng `/ticketpulse-platform/`, và ánh xạ từng đường dẫn đó tới file thật trên đĩa (kèm `inlineStylesheets: 'never'` để kiểm chứng cả file CSS ngoài trong `_astro/`).
- **English:** `astro build` validates syntax and bundles assets, but does not detect broken internal links or missing base prefixes on GitHub Pages project sites. Grepping for the base string produces false positives because one valid link hides broken ones. Instead, `scripts/verify_site_dist.py` parses every generated HTML and CSS file in `site/dist/`, asserts `404.html` exists, enforces the `/ticketpulse-platform/` prefix on all internal root-relative references, and resolves each link and asset (including external `_astro/*.css` emitted via `inlineStylesheets: 'never'`) to an actual file on disk.
