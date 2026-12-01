# Engineering KB Toolkit

Bộ công cụ để lần luồng Java/Spring Boot tại một commit, thu thập bằng chứng cho Detailed Design và review từng nhận định. Quy trình đầy đủ nằm trong [blueprint](engineering_knowledge_base_blueprint.md).

## Chạy thử sau khi clone

Cần Git và Python 3.11 trở lên. Python dùng thư viện chuẩn. JDK 17 trở lên và JDBC driver chỉ cần cho phần snapshot DB.

```powershell
python tests/smoke.py
python kb.py --help
```

Smoke test tự tạo repo Git tạm, commit Java/SQL minh họa, thử quét source, phát hiện file đổi tên, tạo DD và kiểm tra cả trường hợp pass lẫn bằng chứng hỏng. GitHub Actions chạy cùng smoke test và compile JDBC collector trên Windows và Ubuntu.

## Làm feature đầu tiên

Chạy từ thư mục toolkit. Đặt `$source` thành đường dẫn repo ứng dụng và `$baseline` thành tag hoặc SHA mà bạn muốn mô tả. Điền đường dẫn thật của feature vào bản sao `scope.json`. Các đường dẫn tính từ gốc repo ứng dụng và dùng `/`.

```powershell
$source = 'C:/work/application'
$baseline = 'v1.2.3'
$feature = '.kb/features/order-cancel'
New-Item -ItemType Directory -Force .kb | Out-Null
Copy-Item templates/scope.json .kb/scope.json
```

Sau khi sửa `.kb/scope.json`, chạy các lệnh sau. `delta` dùng hai cây commit để liệt kê file thay đổi, bao gồm file đổi tên khi Git nhận ra. Đổi `develop` thành ref cần đối chiếu.

```powershell
python kb.py scan --repo $source --ref $baseline --scope .kb/scope.json --out .kb/scan.json
python kb.py delta --repo $source --base $baseline --target develop --out .kb/delta.json
python kb.py init --repo $source --ref $baseline --feature $feature
```

`scan` tìm các vị trí ứng viên cho HTTP/event/job, persistence, transaction, lỗi, tích hợp, migration và test. Nó đọc từ Git commit đã resolve, nên dùng được khi working tree có thay đổi. Mở source để xác nhận kết quả, vì bộ quét theo mẫu dòng có thể khớp comment, bỏ qua wiring động hoặc annotation tùy biến. Khi lần call graph sâu, dùng Call Hierarchy của IDE hoặc bổ sung JavaParser/CodeQL theo repo. [JavaParser](https://github.com/javaparser/javaparser) · [CodeQL call graph](https://codeql.github.com/docs/codeql-language-guides/navigating-the-call-graph/)

### Viết DD và chạy gate

Viết claim ngay sau marker trong `dd.md`, chẳng hạn `<!-- claim: C-001 -->`. Khai báo cùng ID trong `feature.json`. Ví dụ cho claim đã đối chiếu code, điền SHA thật mà lệnh `init` đã tạo cùng đường dẫn và số dòng thật.

```json
{
  "id": "C-001",
  "level": "critical",
  "status": "verified",
  "evidence": [
    {
      "kind": "source",
      "commit": "<full-baseline-sha>",
      "path": "src/main/java/example/OrderService.java",
      "start": 42,
      "end": 49
    }
  ]
}
```

Với `schema`, `test-run`, `trace`, `ba` hoặc `release`, dùng các trường `kind`, `path` tính từ thư mục feature, `locator` chỉ đúng object/kịch bản/trang và `sha256` của file. Lấy hash bằng `(Get-FileHash -Algorithm SHA256 "$feature/schema.jsonl").Hash.ToLowerInvariant()`. Artifact dùng để kiểm tra hash cần giữ nguyên byte khi checkout. Với claim chưa đủ bằng chứng, ghi `status: unknown` và `reason` trong JSON. Claim `critical` còn `unknown` là lỗi gate.

```powershell
python kb.py gate --repo $source --feature $feature
```

Gate kiểm tra SHA của baseline, sự tồn tại và phạm vi dòng source, hash artifact và sự khớp giữa marker với manifest. Reviewer kiểm tra ý nghĩa của claim, dữ liệu còn thiếu và tính tương ứng của artifact với môi trường. Nếu chỉ có SHA của source, mô tả baseline là source snapshot cho tới khi có release evidence.

### Dùng agent để viết và review

Prompt khởi đầu cho phiên viết DD. Thay các đường dẫn bằng feature đang làm và thêm nguồn BA hoặc runtime mà agent được phép đọc.

> Đọc blueprint mục 3, 6 và 7, rồi viết DD vào .kb/features/order-cancel từ repo C:/work/application và .kb/scan.json. Dùng commit trong feature.json. Theo từng entry point, lần nhánh thành công và thất bại, ghi side effect và bằng chứng. Gắn marker cho các nhận định cần kiểm tra, điền feature.json và chạy gate. Ghi sai lệch BA, release, develop và các kịch bản còn thiếu bằng chứng.

Mở phiên review riêng với prompt dưới đây. Thay tên feature và đường dẫn repo. [Skill review](skills/engineering-kb-review/SKILL.md) · [Mẫu báo cáo](templates/review.md) · [Golden Questions](templates/golden-questions.md)

> Đọc AGENTS.md và skills/engineering-kb-review/SKILL.md. Review .kb/features/order-cancel đối chiếu với repo C:/work/application. Lập inventory từ commit trong feature.json trước khi mở dd.md. Chạy gate, kiểm tra claim theo cả hai chiều và trả findings theo templates/review.md.

Nếu muốn gọi trực tiếp `$engineering-kb-review` trong Codex, sao chép thư mục `skills/engineering-kb-review` vào `.agents/skills/` của checkout trên máy công ty.

## Chụp schema bằng JDBC

Dùng JDBC driver của DB công ty và tài khoản có quyền đọc metadata. Collector yêu cầu JDBC read-only, chỉ gọi `DatabaseMetaData` và xuất schema/table/view, cột, PK, FK và index mà driver trả về. Tài khoản DB vẫn là nơi giới hạn quyền. Trigger, stored procedure, chính sách và SQL động cần bằng chứng riêng từ migration hoặc catalog của DB.

```powershell
javac --release 17 -d .kb/classes tools/SchemaSnapshot.java
$driver = 'C:/tools/vendor-jdbc.jar'
$env:KB_JDBC_URL = '<jdbc-url>'
$env:KB_JDBC_USER = '<read-only-user>'
# Cấp KB_JDBC_PASSWORD từ cơ chế quản lý bí mật nội bộ nếu driver cần mật khẩu.
java -cp ".kb/classes;$driver" SchemaSnapshot uat - '<schema-name>' "$feature/schema.jsonl"
```

Thứ tự tham số là `environment catalog schema output [exact-table]`. `-` dùng catalog/schema mặc định của connection. Trên Bash dùng `:` trong classpath. Kết quả là JSON Lines, có môi trường và thời điểm capture. Khi cần diff, so các dòng metadata sau dòng đầu chứa timestamp. `.kb/` được Git bỏ qua để các snapshot và trace nội bộ ở local theo mặc định.

Nếu có H2 JDBC JAR, dùng `python tests/jdbc_smoke.py C:/tools/h2.jar` để thử collector trên database tạm.

## MCP tùy chọn

- **GitHub** dùng [mẫu TOML read-only](mcp/github-readonly.toml) và cấp `KB_GITHUB_TOKEN` qua môi trường. Ghép snippet vào cấu hình Codex đã được phép dùng, rồi bật khi cần lấy PR, issue hoặc CI evidence. [GitHub MCP cấu hình](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md) · [Codex MCP](https://developers.openai.com/codex/mcp)
- **Database** có thể dùng collector đi kèm mà không cần chạy MCP. Nếu công ty đã duyệt kết nối tương tác qua MCP, dùng SchemaCrawler theo JDBC hoặc Microsoft Postgres MCP cho PostgreSQL. Chọn instance và credential theo môi trường mà reviewer được phép truy cập. [SchemaCrawler MCP](https://www.schemacrawler.com/mcpserver.html) · [Microsoft Postgres Skills](https://github.com/microsoft/postgres-skills)

## Đưa bộ toolkit lên GitHub

Tạo repository rỗng rồi chạy từ thư mục này. Các file `.kb/` sinh trong quá trình chạy, JDBC driver và `.env` nằm trong `.gitignore`. Thay URL GitHub trong ví dụ.

```powershell
git init -b main
git add .
git diff --cached --stat
git commit -m 'Add Engineering KB toolkit'
git remote add origin https://github.com/OWNER/engineering-kb.git
git push -u origin main
```

Sau khi push, dùng `git clone` trên máy công ty cho lần đầu hoặc `git pull --ff-only` nếu đã clone.
