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

### 1.4. Khóa phiên bản + kiểm SHA-256 (`scripts/install-tools.sh`), khóa Action theo commit SHA, và `uv run --locked`
- **Để làm gì:** Đảm bảo `make verify` trên máy cá nhân và CI trên GitHub Actions chạy đúng cùng một bản nhị phân đã xác thực hàm băm SHA-256; mọi GitHub Action khóa theo 40 ký tự commit SHA bất biến; và mọi lệnh Python dùng `uv run --project scripts --locked` để bắt lỗi ngay nếu `scripts/uv.lock` lệch khỏi `scripts/pyproject.toml`.
- **Ví dụ đời thường:** Giống niêm phong container hàng có mã số chì rõ ràng — nếu trên đường vận chuyển ai đó tráo ruột thùng hàng hoặc sửa bảng kê mà không cập nhật niêm phong, hàng sẽ bị chặn ngay tại cửa khẩu.
- **Nếu bỏ nó:** Máy cá nhân cài bản mới hơn/cũ hơn CI dẫn tới tình trạng "máy tôi xanh, CI đỏ"; tệ hơn là nguy cơ bị đánh tráo binary hoặc tag từ chuỗi cung ứng bên thứ ba.

### 1.5. JSON Schema có điều kiện + `FormatChecker` + `parse_constant` (`evidence/schema.json` & `scripts/validate_evidence.py`)
- **Để làm gì:** Khóa chặt cấu trúc file bằng chứng `<id>.json` theo từng nhãn `measured`, `validated`, `documented`:
  - `measured`: bắt buộc `run_url` (chỉ nhận URL Actions của đúng repo `tamjnhhien/ticketpulse-platform`), `commit` 40 hex, `result`, và `metrics` không rỗng.
  - `validated`: bắt buộc `run_url`, `commit`, `result`; `metrics` tùy chọn.
  - `documented`: bắt buộc `source_url`; **cấm** có `result`, `metrics`, và `run_url`.
  - Bật `FormatChecker()` cho `captured_at`, dùng `parse_constant` để từ chối `NaN` / `Infinity` / `-Infinity`, và bắt buộc tên file `<id>.json` phải khớp với trường `id`.
- **Ví dụ đời thường:** Giống biểu mẫu kiểm toán bắt buộc hóa đơn đỏ thật, ngày hợp lệ, số tiền là số hữu hạn, và mã hồ sơ trên bìa trùng mã bên trong — sai bất kỳ điểm nào kế toán trả lại ngay.
- **Nếu bỏ nó:** Script ở các phase sau có thể xuất `NaN`, ghi sai ngày, đặt nhầm tên file hoặc gán nhầm nhãn `measured` cho phần chỉ mock, làm mất độ tin cậy của cổng bằng chứng.

### 1.6. `scripts/fetch-evidence.sh` và bố cục gốc của nhánh `evidence`
- **Để làm gì:** Chốt một bố cục duy nhất cho nhánh `evidence` (các file `<id>.json` nằm thẳng ở gốc nhánh) và tải về `evidence/results/` (đã gitignore). Nếu nhánh chưa tồn tại (`git ls-remote` trả `exit 2`) thì tiếp tục với thư mục rỗng; nếu nhánh đã tồn tại mà không có file `.json` nào ở gốc hoặc remote hỏng thì fail ngay.
- **Ví dụ đời thường:** Giống quy định tủ hồ sơ chỉ đặt tập bìa ở ngăn đầu tiên — nếu chưa mở tủ (Phase 0) thì báo "chưa có hồ sơ", còn nếu tủ đã mở mà rỗng không hoặc khóa hỏng thì phải báo sự cố ngay.
- **Nếu bỏ nó:** Inline bash dài trong workflow khó test; dễ nuốt nhầm lỗi mạng khi dùng `|| true` hoặc đọc nhầm đường dẫn khi Phase 1 ghi sang nhánh `evidence`.

### 1.7. Astro static site + kiểm tra `dist/` & chặn bỏ sót ID (`site/` & `scripts/verify_site_dist.py`)
- **Để làm gì:** Sinh các file HTML/CSS tĩnh thuần túy (route dạng thư mục `/evidence/index.html`, `/en/index.html`, cộng `404.html`, xuất CSS ngoài nhờ `inlineStylesheets: 'never'`) dưới `base: '/ticketpulse-platform'`, hiển thị đầy đủ từng metric (`name`, `value`, `unit`, `threshold`), `captured_at`, `environment`, và 7 ký tự đầu của `commit`. Build sẽ **lỗi ngay** nếu gặp `id` không có trong `EVIDENCE_CATALOG` hoặc hai bản ghi trùng `id`.
- **Ví dụ đời thường:** Giống đi kiểm tra từng biển chỉ đường và bảng thông số trong tòa nhà trước ngày khai trương để chắc chắn không có mũi tên nào dẫn vào tường cụt và không có báo cáo nào bị rơi khỏi bảng tin trong im lặng.
- **Nếu bỏ nó:** Lỗi quên tiền tố `/ticketpulse-platform/` làm hỏng CSS hoặc 404 khi F5 trên GitHub Pages; còn bản ghi lệch `id` sẽ biến mất âm thầm khỏi portal.

### 1.8. `AGENTS.md` và skill `.agents/skills/phase-gate/SKILL.md`
- **Để làm gì:** Đóng gói luật vận hành (không bịa số liệu, không yếu hóa CI, thứ tự ưu tiên `docs/AMENDMENTS.md > docs/MASTER_PROMPT.md`) và quy trình tự kiểm trước khi mở PR để làm việc với AI có kiểm soát và lặp lại được.
- **Ví dụ đời thường:** Giống bảng kiểm trước khi cất cánh (pre-flight checklist) của phi công — dù bay giỏi đến đâu vẫn đi từng dòng để không sót bước quan trọng.
- **Nếu bỏ nó:** Phiên làm việc sau dễ quên các ràng buộc cũ (ví dụ quên email `noreply`, tự thêm `|| true` khi bí, hoặc làm lố sang phase kế tiếp).

---

## 2. Sơ đồ luồng của Phase 0

```mermaid
flowchart TD
  A[Developer / AI trên nhánh phase-0/bootstrap] --> B[make verify cục bộ]
  B --> B1[scripts/install-tools.sh<br/>tải & kiểm SHA-256]
  B1 --> B2[actionlint + zizmor + gitleaks]
  B --> B3[Astro build + verify_site_dist.py]
  B --> B4[uv run --locked validate_evidence.py + pytest<br/>validator, fetch-evidence, portal build]
  B2 & B3 & B4 -->|Tất cả exit 0| C[Push nhánh & mở Pull Request vào main]
  C --> D[GitHub Actions: ci.yml<br/>5 job kiểm độc lập, uv --locked]
  D -->|CI xanh + Owner review & merge| E[Nhánh main]
  E --> F[GitHub Actions: pages.yml<br/>build: contents read, không configure-pages]
  F --> F1[scripts/fetch-evidence.sh<br/>exit 2 = chưa có nhánh -> 0 files<br/>nhánh rỗng hoặc remote lỗi -> fail]
  F1 --> F2[Validate evidence/results + Astro build + verify_site_dist]
  F2 --> G[deploy job<br/>pages: write + id-token: write<br/>concurrency: pages-deploy]
  G --> H[GitHub Pages tĩnh<br/>tamjnhhien.github.io/ticketpulse-platform/]
```

---

## 3. Các lệnh tự gõ thực hành (7 lệnh)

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

### Lệnh 2: Chạy toàn bộ chuỗi kiểm tra cục bộ (`make verify`)
```bash
make verify
```
- **Output mong đợi:** Chạy lần lượt 6 bước (`actionlint`, `zizmor`, `gitleaks`, `Astro portal build`, `dist internal links and assets check`, `evidence validation & full test suite` với `uv run --project scripts --locked`), kết thúc bằng `31 passed` và mã thoát `0`.
- **Cách đọc:** Nếu bất kỳ bước nào sai hoặc `scripts/uv.lock` lệch `pyproject.toml`, `make` dừng ngay với mã thoát khác 0; không có bước nào nuốt lỗi bằng `|| true`.

### Lệnh 3: Xác minh validator chấp nhận thư mục `evidence/` rỗng ở Phase 0
```bash
uv run --project scripts --locked python scripts/validate_evidence.py evidence
```
- **Output mong đợi:**
  ```text
  Evidence validation passed: 0 files checked.
  ```
- **Cách đọc:** Trong `evidence/` chỉ có `schema.json` (được bỏ qua tự động). Không có JSON giả, validator vẫn trả exit `0` và in rõ `0 files`.

### Lệnh 4: Chạy các mẫu lỗi (test âm) kiểm `FormatChecker`, `parse_constant` và tên file khớp `id`
```bash
uv run --project scripts --locked python scripts/validate_evidence.py \
  scripts/tests/fixtures/invalid/bad-captured-at-date.json \
  scripts/tests/fixtures/invalid/bad-nan-metric.json \
  scripts/tests/fixtures/invalid/filename-mismatch.json
echo "exit=$?"
```
- **Output mong đợi:**
  ```text
  FAIL: scripts/tests/fixtures/invalid/bad-captured-at-date.json: [captured_at] '2027-02-30T25:99:00Z' is not a 'date-time'
  FAIL: scripts/tests/fixtures/invalid/bad-nan-metric.json: invalid JSON (NaN is not valid JSON)
  FAIL: scripts/tests/fixtures/invalid/filename-mismatch.json: [id] 'smoke-e2e-flow' must match file name 'filename-mismatch'
  Evidence validation failed: 3 error(s) across 3 file(s).
  exit=1
  ```
- **Cách đọc:** Chứng minh cùng lúc 3 lớp chặn: `FormatChecker()` chặn ngày không tồn tại, `parse_constant` chặn `NaN`, và kiểm tra tên file chặn `<tên-khác>.json` khác với trường `id`.

### Lệnh 5: Kiểm tra `scripts/fetch-evidence.sh` khi nhánh `evidence` chưa tồn tại
```bash
./scripts/fetch-evidence.sh /tmp/tp-ev-check origin && rm -rf /tmp/tp-ev-check
```
- **Output mong đợi:**
  ```text
  Branch 'evidence' does not exist yet; continuing with empty /tmp/tp-ev-check.
  ```
- **Cách đọc:** Chỉ mã thoát `2` của `git ls-remote --exit-code` (thiếu nhánh) mới cho phép thoát `0`; lỗi remote hỏng hay nhánh rỗng không có `.json` đều bị chặn và đã có test trong `scripts/tests/test_fetch_evidence.py`.

### Lệnh 6: Kiểm tra target chưa triển khai trong `Makefile` trả mã lỗi khác 0
```bash
make up; echo "exit=$?"
```
- **Output mong đợi:**
  ```text
  up: chưa có, thuộc Phase 1
  make: *** [Makefile:27: up] Error 1
  exit=2
  ```
- **Cách đọc:** Target chưa làm không báo xanh giả; thoát khác 0 để mọi script/CI gọi nhầm sẽ dừng ngay.

### Lệnh 7: Xem cây file sinh ra trong `site/dist/`
```bash
find site/dist -type f | sort
```
- **Output mong đợi:** Có `site/dist/404.html`, `site/dist/_astro/BaseLayout.<hash>.css`, `site/dist/en/evidence/index.html`, `site/dist/en/index.html`, `site/dist/evidence/index.html`, `site/dist/favicon.svg`, `site/dist/index.html`.
- **Cách đọc:** Mỗi route con đều là thư mục có `index.html` riêng → tải lại (F5) trên GitHub Pages không bị 404, còn CSS nằm trong `_astro/` được liên kết qua `/ticketpulse-platform/_astro/...`.

---

## 4. Bài tập "Tự phá rồi tự sửa"

### Tình huống
Bạn thêm một liên kết mới trong `site/src/layouts/BaseLayout.astro` trỏ tới `/evidence/` (quên dùng helper `withBase('evidence/')`), sau đó chạy `make verify`.

### Triệu chứng
- `npm --prefix site run build` vẫn thành công (Astro không kiểm tra link chết!).
- Nhưng ngay ở bước 5 (`verify_site_dist.py`), lệnh thất bại với thông báo tương tự:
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
3. Chạy lại `npm --prefix site run build && uv run --project scripts --locked python scripts/verify_site_dist.py site/dist --base /ticketpulse-platform` — kết quả sẽ trả về `Site dist verification passed` với `exit 0`.

</details>

---

## 5. Năm câu hỏi phỏng vấn (Việt + Anh)

### Câu 1: Vì sao trong GitHub Actions bạn khóa action theo commit SHA 40 ký tự, kiểm SHA-256 cho CLI tải về và dùng `uv run --locked`?
- **Tiếng Việt:** Tag Git là nhãn di động (mutable): nếu repo bên thứ ba bị chiếm hoặc tag bị đẩy lại, workflow sẽ tự động chạy mã mới mà không có PR thay đổi nào trong repo của mình. Trong `ticketpulse-platform`, mọi `uses:` trong `.github/workflows/ci.yml` và `pages.yml` đều khóa bằng commit SHA đầy đủ (ví dụ `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`), `actionlint v1.7.12`, `zizmor v1.33.1`, `gitleaks v8.30.1` được tải qua `scripts/install-tools.sh` có đối chiếu SHA-256 trước khi giải nén, và cả CI lẫn `Makefile` đều chạy Python bằng `uv run --project scripts --locked` để chặn ngay mọi sai lệch giữa `pyproject.toml` và `uv.lock`.
- **English:** Git tags are mutable: if an upstream repository is compromised or a tag is re-pointed, workflows silently execute untrusted code without any PR in our repo. In `ticketpulse-platform`, every `uses:` entry in `.github/workflows/ci.yml` and `pages.yml` is pinned to a full 40-character commit SHA (e.g., `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`), `actionlint v1.7.12`, `zizmor v1.33.1`, and `gitleaks v8.30.1` are installed via `scripts/install-tools.sh` with mandatory SHA-256 verification before extraction, and both CI and `Makefile` run Python via `uv run --project scripts --locked` so any drift between `pyproject.toml` and `uv.lock` fails immediately.

### Câu 2: Tại sao bạn áp dụng `permissions: contents: read` ở job `build`, bỏ `actions/configure-pages`, và chỉ cấp `pages: write`, `id-token: write` cho job `deploy`?
- **Tiếng Việt:** Đó là nguyên tắc quyền tối thiểu (least privilege). Job `build` chạy `npm ci` và build Astro — tức là thực thi mã từ hàng trăm package trong `node_modules`. `actions/configure-pages` gọi GitHub Pages REST API nên đòi hỏi quyền Pages rộng hơn `contents: read`; trong khi `site` và `base: '/ticketpulse-platform'` đã cố định trong `site/astro.config.mjs`. Vì vậy ta bỏ hẳn `actions/configure-pages`, giữ `build` ở đúng `contents: read` (kèm `persist-credentials: false`), còn `deploy` không checkout code và không chạy npm mà chỉ nhận artifact tĩnh để xuất bản lên GitHub Pages.
- **English:** It enforces least privilege. The `build` job runs `npm ci` and Astro builds, executing third-party code from `node_modules`. `actions/configure-pages` calls the GitHub Pages REST API, which requires more than `contents: read`, while `site` and `base: '/ticketpulse-platform'` are already fixed in `site/astro.config.mjs`. Removing `actions/configure-pages` keeps `build` strictly at `contents: read` (with `persist-credentials: false`), while only `deploy` receives `pages: write` and `id-token: write` to publish the built artifact.

### Câu 3: Thiết kế `evidence/schema.json` và `scripts/validate_evidence.py` chặn những loại dữ liệu hỏng hoặc gian lận nào?
- **Tiếng Việt:** Schema dùng nhánh điều kiện `allOf` (`if`/`then`) theo `status`: `measured` bắt buộc `run_url` thuộc đúng repo `tamjnhhien/ticketpulse-platform`, `commit` 40 ký tự hex, `result`, và `metrics` có ít nhất 1 phần tử; `validated` bắt buộc `run_url`, `commit`, `result` (`metrics` tùy chọn); `documented` bắt buộc `source_url` và **cấm** có `result`, `metrics`, lẫn `run_url`. Ngoài schema, `validate_evidence.py` bật `FormatChecker()` để chặn `captured_at` sai định dạng RFC 3339, dùng `parse_constant` để từ chối `NaN` / `Infinity` / `-Infinity`, và bắt buộc tên file `<id>.json` phải trùng với trường `id`. Khi build portal, `site/src/lib/evidence.ts` cũng làm fail build nếu có `id` lạ hoặc hai bản ghi trùng `id`.
- **English:** The schema applies conditional `allOf` (`if`/`then`) rules per `status`: `measured` requires a `run_url` belonging to `tamjnhhien/ticketpulse-platform`, a 40-char hex `commit`, `result`, and non-empty `metrics`; `validated` requires `run_url`, `commit`, and `result` with optional `metrics`; `documented` requires `source_url` and explicitly forbids `result`, `metrics`, and `run_url`. In addition, `validate_evidence.py` enables `FormatChecker()` to reject invalid RFC 3339 `captured_at` values, passes `parse_constant` to reject `NaN`/`Infinity`/`-Infinity`, and enforces that `<id>.json` matches the `id` field. During portal builds, `site/src/lib/evidence.ts` also fails the build on any unknown or duplicate `id`.

### Câu 4: Khi `e2e.yml` (ở Phase 1+) gọi `pages.yml` qua `workflow_call`, những cái bẫy nào đã được xử lý sẵn ngay từ Phase 0?
- **Tiếng Việt:** Có ba cái bẫy đã xử lý sẵn:
  1. **Trùng `concurrency.group`:** `pages.yml` tách concurrency riêng ở mức job (`pages-build-${{ github.ref }}` và `pages-deploy`) để không bao giờ tự chặn hoặc hủy lẫn nhau với workflow gọi (`e2e.yml`).
  2. **Tải nhánh `evidence` an toàn qua `scripts/fetch-evidence.sh`:** Nhánh `evidence` thống nhất lưu `<id>.json` ở gốc nhánh. Script chỉ coi mã thoát `2` của `git ls-remote --exit-code` là "chưa có nhánh" (`exit 0`); lỗi remote hỏng sẽ fail với đúng mã lỗi git, và nhánh đã tồn tại mà không có file `.json` nào ở gốc cũng fail (`exit 1`) — cả 5 kịch bản (kể cả gọi qua remote tên `origin` như trong `pages.yml`) đều có test tự động bằng repo Git tạm.
  3. **Tránh deploy hai lần & giới hạn `GITHUB_TOKEN`:** Push bằng `GITHUB_TOKEN` sang nhánh `evidence` không kích hoạt workflow khác nên Phase 1 `e2e.yml` sẽ gọi thẳng `pages.yml` qua `workflow_call` và bỏ trigger `push: [main]` (đã ghi `TODO`).
- **English:** Three real-world GitHub Actions pitfalls are handled from Phase 0:
  1. **Shared `concurrency.group` deadlock/cancellation:** `pages.yml` scopes distinct job-level concurrency groups (`pages-build-${{ github.ref }}` and `pages-deploy`) so caller (`e2e.yml`) and callee never block or cancel each other.
  2. **Safe `evidence` branch fetching via `scripts/fetch-evidence.sh`:** The `evidence` branch stores `<id>.json` at the branch root. Only `git ls-remote --exit-code` exit `2` (missing branch) returns `0`; remote errors propagate their non-zero exit code, and an existing branch with zero root JSON files exits `1` — all covered by automated tests against temporary git repos.
  3. **Double deployment & `GITHUB_TOKEN` behavior:** Because pushing to `evidence` with `GITHUB_TOKEN` does not trigger downstream workflows, Phase 1 `e2e.yml` will invoke `pages.yml` via `workflow_call` and remove the temporary `push: [main]` trigger (marked with `TODO`).

### Câu 5: Vì sao chỉ chạy `astro build` hoặc `grep '/ticketpulse-platform'` là chưa đủ để đảm bảo GitHub Pages không hỏng?
- **Tiếng Việt:** `astro build` chỉ đóng gói file mà không kiểm tra link chết hay lỗi quên tiền tố `base`, còn `grep` dễ cho kết quả dương giả vì chỉ cần 1 thẻ có chuỗi đó là đạt. Repo dùng `scripts/verify_site_dist.py` phân tích toàn bộ file HTML và CSS trong `site/dist/`, bắt buộc có `404.html`, bắt buộc mọi đường dẫn tuyệt đối nội bộ bắt đầu bằng `/ticketpulse-platform/` và ánh xạ tới file thật trên đĩa (kèm `inlineStylesheets: 'never'` để kiểm chứng cả file CSS ngoài `_astro/*.css`), cộng thêm `scripts/tests/test_portal_build.py` xác minh dữ liệu metric/metadata thực sự xuất hiện trên cả 4 trang VI/EN.
- **English:** `astro build` bundles output without validating broken links or missing `base` prefixes, while `grep` produces false positives when even one valid link exists. `scripts/verify_site_dist.py` parses every HTML and CSS file in `site/dist/`, requires `404.html`, enforces the `/ticketpulse-platform/` prefix on all root-relative internal references, and resolves each one (including external `_astro/*.css` via `inlineStylesheets: 'never'`) to a real file on disk, complemented by `scripts/tests/test_portal_build.py` verifying metric and metadata rendering across all four VI/EN pages.
