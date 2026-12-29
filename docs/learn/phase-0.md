# Phase 0: Nền repo và Pages

Phase này chưa có Kubernetes. Nó dựng "luật chơi": mọi thay đổi đều bị kiểm, và mọi con số công bố đều phải dẫn được về nơi sinh ra nó.

## 1. Vì sao cần từng công cụ

| Công cụ | Ví dụ đời thường | Nếu bỏ thì sao |
|---|---|---|
| GitHub Actions | Trạm kiểm tra trước khi hàng vào kho | Lỗi chỉ lộ ra sau khi đã merge |
| actionlint | Người soát chính tả cho file workflow | Gõ sai một khóa, phải push lên mới biết |
| zizmor | Bảo vệ kiểm khóa cửa của chính trạm kiểm tra | Workflow có thể bị lợi dụng để chiếm token |
| Gitleaks | Người lục túi trước khi ra khỏi nhà | Lộ mật khẩu trên repo public, xóa commit cũng không đủ |
| JSON Schema | Mẫu đơn có các ô bắt buộc | Kết quả thiếu nguồn vẫn được đăng |
| Khóa SHA | Nhận đúng số seri, không chỉ đúng tên hàng | Tag của action bị trỏ sang mã khác mà bạn không hay |
| Astro | Máy in: đưa dữ liệu vào, ra trang giấy | Phải sửa HTML bằng tay mỗi lần có số mới |

## 2. Sơ đồ

```mermaid
flowchart TD
  A[Bạn push nhánh] --> B[Pull request]
  B --> C[Lint]
  B --> D[Secret scan]
  B --> E[Evidence contract]
  B --> F[Site build]
  C & D & E & F --> G{Đều xanh?}
  G -->|Không| A
  G -->|Có| H[Merge vào main]
  H --> I[pages.yml build lại]
  I --> J[GitHub Pages]
```

Pull request không deploy. Chỉ `main` mới được đăng lên Pages.

## 3. Lệnh tự gõ

Chạy từng lệnh ở thư mục gốc của repo.

1. Chạy mọi bài kiểm mà CI chạy:

   ```sh
   make verify; echo "exit $?"
   ```

   Dòng cuối phải là `exit 0`. Số 0 nghĩa là thành công, số khác là lỗi. CI chỉ nhìn con số này.

2. Kiểm bằng chứng khi chưa có gì:

   ```sh
   make evidence
   ```

   Mong đợi: `evidence: 0 files, 0 invalid`. Chưa đo không phải là lỗi.

3. Cho bộ kiểm đọc các bản ghi cố tình sai:

   ```sh
   uv run --locked python scripts/validate_evidence.py scripts/tests/fixtures/invalid
   ```

   Mong đợi dòng cuối: `evidence: 15 files, 15 invalid`. Các dòng trên nói file nào sai và sai ở đâu, ví dụ `$: 'run_url' is a required property`. Dấu `$` là gốc của file JSON.

4. Gọi một bước chưa làm:

   ```sh
   make up; echo "exit $?"
   ```

   Mong đợi: `'make up' is not implemented yet: Phase 1` rồi `exit 2`. Nếu nó thoát 0, một script khác sẽ tưởng cụm đã chạy.

5. Xem SHA đứng sau một tag:

   ```sh
   git ls-remote https://github.com/actions/checkout refs/tags/v7.0.1
   ```

   Mong đợi `3d3c42e5aac5ba805825da76410c181273ba90b1`. So với dòng `uses:` trong `ci.yml`.

6. Xem nơi khai quyền:

   ```sh
   grep -n -A3 "permissions:" .github/workflows/pages.yml
   ```

   Khối ở đầu file chỉ có `contents: read`. `pages: write` và `id-token: write` chỉ nằm ở job `deploy`, nên job build không thể tự đăng trang.

7. Xem portal trên máy:

   ```sh
   make dev
   ```

   Mở địa chỉ được in ra, có đuôi `/ticketpulse-platform/`. Bấm `Ctrl+C` để dừng.

## 4. Tự phá rồi tự sửa

Tạo nhánh nháp: `git switch -c thu-pha`. Trong `site/src/data/ui.ts`, tìm dòng bắt đầu bằng `const base =` và thay cả dòng bằng:

```ts
const base = '';
```

Chạy `make site`.

**Triệu chứng:** Astro báo build xong, nhưng lệnh vẫn thất bại.

- Gợi ý 1: đọc các dòng ngay sau `Complete!`.
- Gợi ý 2: trang nằm ở `/ticketpulse-platform/`, vậy link `/evidence/` sẽ mở địa chỉ nào?
- Gợi ý 3: thử hình dung bạn chỉ dựa vào việc "build không lỗi" thì khi nào mới phát hiện ra.

<details>
<summary>Lời giải</summary>

`check_site.py` báo các link `is outside /ticketpulse-platform/`. GitHub Pages đặt trang của repo trong thư mục con, nên link phải có tiền tố đó. Astro không tự thêm tiền tố vào link viết tay, vì vậy build vẫn thành công.

Khôi phục: `git restore site/src/data/ui.ts`, rồi `git switch -` và `git branch -D thu-pha`.

Bài học: "build xong" chỉ chứng minh rằng build xong. Muốn biết link có đúng không thì phải kiểm link.
</details>

## 5. Câu hỏi phỏng vấn

**1. Vì sao khóa action bằng SHA thay vì tag? / Why pin actions by commit SHA?**

- VI: Tag có thể bị trỏ sang commit khác, còn SHA thì không. Đổi lại, tôi phải chủ động nâng phiên bản, kể cả bản vá bảo mật.
- EN: A tag can be moved to different code, but a commit SHA cannot. The cost is that I have to update versions myself, including security fixes.

**2. Bạn áp dụng quyền tối thiểu trong CI thế nào? / How do you apply least privilege in CI?**

- VI: Workflow mặc định chỉ đọc mã nguồn. Riêng job deploy có quyền ghi Pages và lấy OIDC token. Job build chạy npm nên không được có các quyền đó.
- EN: The workflow can only read the code by default. Only the deploy job can write to Pages and request an OIDC token. The build job runs npm packages, so it does not get those permissions.

**3. Làm sao biết bài kiểm của bạn có tác dụng? / How do you know your checks work?**

- VI: Tôi thử cho nó thất bại. Bộ kiểm bằng chứng có 15 mẫu sai, mỗi mẫu vi phạm một luật, và test kiểm cả nội dung thông báo lỗi.
- EN: I make them fail. The evidence validator has 15 invalid samples, each breaking one rule, and the tests also check the error message.

**4. GitHub Pages không chạy được Kubernetes, vậy trang này chứng minh điều gì? / Pages cannot run Kubernetes, so what does the site prove?**

- VI: Trang chỉ hiển thị kết quả. Bằng chứng nằm ở lần chạy CI mà mỗi kết quả dẫn tới. Ở Phase 0 chưa có cụm nên mọi mục đều ghi "Chưa đo".
- EN: The site only displays results. The proof is the CI run that each result links to. In Phase 0 there is no cluster, so every check says "not measured yet".

**5. Hệ thống này còn điểm yếu nào? / What is still weak here?**

- VI: Schema chỉ bảo đảm có dẫn nguồn, không bảo đảm con số do lần chạy đó sinh ra. Người có quyền ghi vẫn giả mạo được. Bước tiếp theo có thể là ký bản ghi ngay trong workflow.
- EN: The schema guarantees that a source is cited, not that the run produced the number. Someone with write access could forge a record. Signing records inside the workflow would be a next step.
