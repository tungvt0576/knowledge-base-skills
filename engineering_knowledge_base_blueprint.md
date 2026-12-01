# Engineering Knowledge Base Blueprint

> Đề xuất xây dựng kho tri thức kỹ thuật dựa trên bằng chứng (Evidence-based Living Knowledge Base) cho dự án Java/Spring Boot.
>
> Phiên bản: 1.0 — 01/12/2026 | Trạng thái: Proposed

## Mục lục

1. [Bối cảnh và mục tiêu](#1-bối-cảnh-và-mục-tiêu)
2. [Các phương pháp tham khảo trên thế giới](#2-các-phương-pháp-tham-khảo-trên-thế-giới)
3. [Baseline và xử lý sai lệch](#3-baseline-và-xử-lý-sai-lệch)
4. [Mô hình phân lớp tri thức](#4-mô-hình-phân-lớp-tri-thức)
5. [Cấu trúc thư mục](#5-cấu-trúc-thư-mục)
6. [Template Detailed Design](#6-template-detailed-design)
7. [Evidence-first Documentation](#7-evidence-first-documentation)
8. [Kiến trúc Multi-Agent](#8-kiến-trúc-multi-agent)
9. [Tối ưu token và cập nhật gia tăng](#9-tối-ưu-token-và-cập-nhật-gia-tăng)
10. [Definition of Done](#10-definition-of-done)
11. [Review và Quality Gate](#11-review-và-quality-gate)
12. [Công cụ và technology stack](#12-công-cụ-và-technology-stack)
13. [Golden Question Dataset](#13-golden-question-dataset)
14. [Lộ trình triển khai](#14-lộ-trình-triển-khai)
15. [Thiết kế Engineering Knowledge Base Toolkit](#15-thiết-kế-engineering-knowledge-base-toolkit)
16. [Sai lầm cần tránh](#16-sai-lầm-cần-tránh)
17. [Tổng kết và thứ tự ưu tiên](#17-tổng-kết-và-thứ-tự-ưu-tiên)

---

## 1. Bối cảnh và mục tiêu

### 1.1. Bối cảnh

Các layer nghiệp vụ và functional specification đã được BA xây dựng. Đội kỹ thuật cần bổ sung tài liệu DD phản ánh cách code thực tế hoạt động, bao gồm:

- Entry point, luồng gọi hàm, logic nghiệp vụ và các nhánh xử lý.
- Dữ liệu đi từ đâu, biến đổi ra sao, lưu trữ tại bảng/cột nào.
- Query, transaction, rollback, trạng thái, concurrency và tích hợp.
- Mã lỗi, điều kiện phát sinh, cách tra cứu log và database, hướng troubleshooting.
- Bằng chứng kiểm chứng và liên kết với test case.

Các vấn đề hiện tại:

- Tài liệu BA, master và develop có thể không đồng nhất.
- Chưa có Definition of Done, template, tiêu chuẩn review và cách đo chất lượng.
- AI phải đọc nhiều source code, database và tài liệu, tiêu tốn token nhưng chưa rõ hiệu quả.
- Tài liệu AI sinh ra nhiều, khó xác minh chính xác và đầy đủ.
- Chưa có cơ chế duy trì tài liệu khi code thay đổi.

### 1.2. Bản chất bài toán

Đây là sự kết hợp của Software Reverse Engineering, As-is Documentation, Engineering Knowledge Management, Requirements Traceability, Living Documentation và AI-assisted Documentation.

**Mục tiêu không phải tạo ra nhiều tài liệu mà là xây dựng một hệ thống tri thức có thể kiểm chứng, truy vết, tìm kiếm và cập nhật với chi phí thấp.**

Không nên bắt đầu bằng một prompt rất dài đưa toàn bộ code, DB và BA vào AI để sinh DD. Tài liệu có vẻ chuyên nghiệp không đồng nghĩa với tài liệu đúng.

### 1.3. Phạm vi và giả định

Định hướng này dành cho dự án Java/Spring Boot, lấy hệ thống chứng khoán làm ví dụ. Chưa có source code, schema, cấu trúc layer BA, release metadata hay quy định bảo mật thực tế của dự án để xác minh. Tất cả tên method, API, bảng, mã lỗi và logic chứng khoán trong tài liệu đều là minh họa, không phải kết luận về hệ thống thực tế. Các layer, điểm số, ngưỡng và timeline là đề xuất cần hiệu chỉnh qua pilot.

## 2. Các phương pháp tham khảo trên thế giới

| Phương pháp | Giá trị áp dụng | Tài liệu tham khảo |
|---|---|---|
| Docs as Code | Markdown/AsciiDoc trong Git, version, pull request, review, CI | [Write the Docs](https://www.writethedocs.org/guide/docs-as-code/) |
| arc42 | Framework tài liệu kiến trúc, module, runtime, deployment, quyết định, rủi ro và technical debt; đặc biệt hữu ích ở Runtime View | [arc42](https://docs.arc42.org/) |
| Backstage TechDocs | Cổng tri thức tập trung, quản lý tài liệu tương tự source code | [Backstage](https://backstage.io/docs/features/techdocs/) |
| Google Engineering Documentation Practices | Tập trung khả năng sử dụng, người đọc và bảo trì tài liệu cùng phần mềm | [Google documentation guide](https://google.github.io/styleguide/docguide/best_practices.html) |
| Static Analysis & Runtime Observability | Phân tích quan hệ method/module và kiểm chứng bằng trace | [CodeQL Java call graph](https://codeql.github.com/docs/codeql-language-guides/navigating-the-call-graph/) |

Không có một tiêu chuẩn duy nhất giải quyết toàn bộ bài toán. Đề xuất kết hợp các phương pháp thành **Evidence-based Living Knowledge Base**. Các liên kết là tài liệu tham khảo để team đối chiếu thêm, không phải bằng chứng xác minh dự án.

## 3. Baseline và xử lý sai lệch

### 3.1. Phân loại nguồn sự thật

| Nguồn | Câu hỏi được trả lời |
|---|---|
| BA | Hệ thống được yêu cầu làm gì (intended behavior)? |
| Master | Source code trên master triển khai logic gì? |
| Develop | Hệ thống đang thay đổi như thế nào? |
| Release tag / Commit SHA | Phiên bản cụ thể chứa logic nào? |
| Database schema | Cấu trúc lưu trữ tại môi trường được kiểm tra là gì? |
| Runtime trace | Một request cụ thể thực sự chạy qua đâu? |
| Test case | Hành vi nào đã được kiểm thử? |
| ADR | Tại sao lựa chọn thiết kế này? |

```mermaid
flowchart TD
    BA[BA: Intended behavior] --> KB[Knowledge Base]
    M[Master / Release baseline] --> KB
    D[Develop: Future state] --> KB
    P[Production: Actual deployed behavior] --> KB
    S[DB schema / Configuration / Trace / Tests] --> KB
    KB --> G[Baseline + Evidence + Discrepancies]
```

**Master không nhất thiết là code đang chạy production.** Production có thể chạy release tag cũ, hotfix hoặc feature flag và config khác. Với tài liệu as-is production, ưu tiên commit thực sự được deploy, schema và cấu hình tương ứng. Nếu chưa xác định được, ghi rõ baseline chỉ là source snapshot và chưa được xác nhận là production.

### 3.2. Discrepancy Register

Không tự động kết luận BA sai, master sai hay develop đúng. Ghi nhận từng sai lệch, bằng chứng, tác động, owner và trạng thái xác nhận.

Ví dụ minh họa chức năng hủy lệnh:

| Business rule | BA | Master | Develop |
|---|---|---|---|
| Hủy lệnh chưa khớp | Có | Có | Có |
| Hủy lệnh khớp một phần | Có | Không | Có |
| Kiểm tra phiên giao dịch | Có | Có | Có |
| Kiểm tra trạng thái tài khoản | Không mô tả | Có | Có |

| ID | Sai lệch | Phân loại | Người xác nhận |
|---|---|---|---|
| GAP-001 | Master không cho hủy lệnh khớp một phần | BA–Code mismatch | BA + Dev |
| GAP-002 | Develop bổ sung logic hủy lệnh | Unreleased change | Dev Lead |
| GAP-003 | Code kiểm tra tài khoản nhưng BA chưa mô tả | Undocumented behavior | BA |

Trạng thái đề xuất:

- `CONFIRMED`: Đã xác nhận.
- `PENDING_BA`: Chờ BA xác nhận.
- `PENDING_DEV`: Chờ Dev xác nhận.
- `KNOWN_DEFECT`: Lỗi đã xác nhận.
- `UNRELEASED_CHANGE`: Thay đổi chưa release.
- `DOCUMENTATION_OUTDATED`: Tài liệu lỗi thời.
- `UNKNOWN`: Chưa đủ bằng chứng.

### 3.3. Không nhân bản toàn bộ tài liệu theo branch

```text
Released baseline + Develop delta + Discrepancy register
```

Tài liệu chính mô tả baseline. Develop chỉ mô tả thay đổi so với baseline đó. Khi release, cập nhật baseline và hợp nhất thay đổi đã xác nhận. Luôn pin commit SHA và phiên bản BA/DB liên quan để tránh trộn phiên bản.

## 4. Mô hình phân lớp tri thức

| Layer | Tên | Nội dung | Owner đề xuất |
|---|---|---|---|
| L0 | Business Knowledge | Mục tiêu, thuật ngữ, quy trình tổng thể | BA |
| L1 | Functional Specification | Use case, business rule, acceptance criteria | BA |
| L2 | System & Integration Design | Service, module, API, integration, kiến trúc | SA / Tech Lead |
| L3 | Implementation Knowledge | Luồng code, method, điều kiện, xử lý lỗi | Dev |
| L4 | Data Knowledge | DB, field mapping, SQL, transaction, data lineage | Dev / DBA |
| L5 | Operational Knowledge | Troubleshooting, log, trace, runbook, tra cứu | Dev / SRE |
| L6 | Verification Knowledge | Evidence, test, traceability, gap, review | Dev / QA / BA |

Tập trung L3–L6 và tham chiếu các layer BA thay vì sao chép. Đây là cách phân lớp đề xuất, không phải tiêu chuẩn đánh số layer bắt buộc của ngành.

## 5. Cấu trúc thư mục

Áp dụng Feature-centric Documentation kết hợp catalog kỹ thuật dùng chung.

```text
knowledge-base/
├── README.md
├── governance/
│   ├── documentation-standard.md
│   ├── definition-of-done.md
│   ├── review-checklist.md
│   └── baseline-policy.md
├── system/
│   ├── architecture.md
│   ├── service-catalog.md
│   └── integration-catalog.md
├── features/
│   ├── order-placement/
│   │   ├── overview.md
│   │   ├── implementation.md
│   │   ├── data-flow.md
│   │   ├── error-handling.md
│   │   ├── troubleshooting.md
│   │   ├── traceability.yaml
│   │   └── discrepancies.md
│   ├── order-cancellation/
│   └── order-matching/
├── catalogs/
│   ├── database/
│   ├── api/
│   ├── error-codes/
│   ├── kafka-topics/
│   ├── redis-keys/
│   ├── scheduled-jobs/
│   └── configurations/
├── evidence/
│   ├── code-index/
│   ├── database-schema/
│   ├── runtime-traces/
│   └── test-results/
├── templates/
└── automation/
    ├── extractors/
    ├── validators/
    └── agents/
```

Nếu bảng `ORDERS` được dùng ở 15 chức năng, chỉ có một catalog chuẩn mô tả bảng. DD của mỗi chức năng mô tả cách sử dụng bảng trong scope rồi dẫn link về catalog. Nhờ vậy giảm trùng lặp, token và công sức bảo trì.

## 6. Template Detailed Design

### 6.1. Các đầu mục chuẩn

| STT | Đầu mục | Nội dung | Mức độ |
|---|---|---|---|
| 01 | Metadata | Branch, commit, version, owner, review status | Bắt buộc |
| 02 | Functional Context | Tham chiếu BA | Bắt buộc |
| 03 | Entry Points | API, Kafka consumer, job, socket | Bắt buộc |
| 04 | Execution Flow | Luồng thực thi code | Bắt buộc |
| 05 | Business Rules | Điều kiện thực tế trong code | Bắt buộc |
| 06 | Data Flow | Dữ liệu truyền và biến đổi | Bắt buộc |
| 07 | Database Operations | Bảng, cột, query, CRUD | Bắt buộc |
| 08 | Transaction | Commit, rollback, transaction boundary | Nếu áp dụng |
| 09 | State Transition | Thay đổi trạng thái | Nếu áp dụng |
| 10 | Error Handling | Mã lỗi, điều kiện, exception, response | Bắt buộc |
| 11 | External Integration | Giao tiếp hệ thống ngoài | Nếu áp dụng |
| 12 | Async Processing | Kafka, event, thread, queue | Nếu áp dụng |
| 13 | Concurrency | Locking, race condition, idempotency | Nếu áp dụng |
| 14 | Configuration | Config, feature flag, timeout | Nếu áp dụng |
| 15 | Security | Authentication, authorization, dữ liệu nhạy cảm | Nếu áp dụng |
| 16 | Troubleshooting | Điều tra lỗi, tra cứu | Bắt buộc |
| 17 | Test Coverage | Test case và hành vi được kiểm chứng | Bắt buộc |
| 18 | Traceability | BA → Code → DB → Test | Bắt buộc |
| 19 | Discrepancies | Sai lệch giữa các nguồn | Bắt buộc |
| 20 | Evidence | Bằng chứng | Bắt buộc |

Không cần mọi mục có độ dài giống nhau. Mục không áp dụng ghi `N/A` kèm lý do và được reviewer chấp nhận.

### 6.2. Execution Flow

Ví dụ minh họa chức năng đặt lệnh:

```mermaid
flowchart TD
    A[POST /orders] --> B[OrderController.createOrder]
    B --> C[OrderService.validateOrder]
    C --> D[RiskService.checkBuyingPower]
    D --> E{Đủ sức mua?}
    E -- Không --> F[Error response]
    E -- Có --> G[OrderRepository.save]
    G --> H[(Database)]
    G --> I[OrderEventPublisher.publish]
    I --> J[Kafka]
    I --> K[API response]
```

| Step | Method | Xử lý | Evidence |
|---|---|---|---|
| S01 | `OrderController#createOrder` | Nhận request | EV-001 |
| S02 | `OrderService#validateOrder` | Kiểm tra điều kiện | EV-002 |
| S03 | `RiskService#checkBuyingPower` | Kiểm tra sức mua | EV-003 |
| S04 | `OrderRepository#save` | Lưu lệnh | EV-004 |
| S05 | `OrderEventPublisher#publish` | Phát event | EV-005 |

Sơ đồ chỉ là hình minh họa, cần mô tả điều kiện, nhánh thay thế, error path, thứ tự và transaction theo evidence thực tế. Người đọc có thể đi trực tiếp tới method và phiên bản source code tương ứng.

### 6.3. Data Flow và Database Mapping

| Source | Transformation | Destination |
|---|---|---|
| `request.accountNo` | Giữ nguyên | `ORDERS.ACCOUNT_NO` |
| `request.quantity` | Validate số lượng | `ORDERS.ORDER_QTY` |
| `request.price` | Chuẩn hóa decimal | `ORDERS.ORDER_PRICE` |
| Server time | Sinh tại backend | `ORDERS.CREATED_AT` |
| Initial status | Gán trạng thái ban đầu | `ORDERS.STATUS` |

CRUD Matrix minh họa:

| Table | Create | Read | Update | Delete |
|---|:---:|:---:|:---:|:---:|
| ORDERS | ✓ | ✓ | — | — |
| ACCOUNT_BALANCE | — | ✓ | ✓ | — |
| ORDER_HISTORY | ✓ | — | — | — |
| SECURITIES | — | ✓ | — | — |

Mỗi thao tác quan trọng cần mô tả transaction boundary, điều kiện WHERE, locking, trigger, stored procedure, rollback và tính nhất quán dữ liệu. Không suy diễn physical table chỉ từ tên JPA repository nếu chưa kiểm tra mapping.

### 6.4. Error Handling Catalog

| Error code | Điều kiện | Nguồn code | Kiểm tra ở đâu |
|---|---|---|---|
| ORD-001 | Không đủ sức mua | RiskService | ACCOUNT_BALANCE |
| ORD-002 | Sai phiên giao dịch | TradingSessionValidator | Config phiên |
| ORD-003 | Mã chứng khoán không hợp lệ | SecurityValidator | SECURITIES |
| ORD-004 | Trùng request ID | IdempotencyService | Request tracking |

Bổ sung exception type, HTTP status, message, điều kiện retry, tác động DB, hướng xử lý và evidence. Truy vết quá trình chuyển đổi exception qua `@ControllerAdvice`, exception handler và response wrapper; mã lỗi được throw chưa chắc là mã FE nhận được.

### 6.5. Troubleshooting Runbook

Câu hỏi minh họa: **Tại sao khách hàng đặt lệnh nhưng không thấy lệnh trong sổ lệnh?**

1. Kiểm tra request: request ID, account ID, correlation ID từ log được cấp quyền.
2. Kiểm tra dữ liệu gốc: tìm bản ghi lệnh trong bảng ORDERS.
3. Kiểm tra transaction đã commit hay rollback.
4. Kiểm tra event đã publish và consumer đã xử lý chưa.
5. Kiểm tra cache, read model và filter tại tầng truy vấn.
6. Xác định nguyên nhân theo mã lỗi, trạng thái và tình huống đã biết.

Ví dụ SQL read-only, chỉ sử dụng sau khi xác nhận schema và được cấp quyền:

```sql
SELECT order_id,
       account_no,
       status,
       order_qty,
       created_at
FROM orders
WHERE order_id = :order_id;
```

Không đưa dữ liệu khách hàng thật hoặc credentials vào tài liệu, prompt và evidence. Không tự động chạy query ghi dữ liệu để điều tra.

### 6.6. Template có thể sao chép cho từng feature

```markdown
---
feature_id: FEATURE-ID
owner: TBD
repository: TBD
branch: TBD
commit: TBD
release: TBD
environment: TBD
ba_reference: TBD
ba_version: TBD
schema_version: TBD
status: DRAFT
last_reviewed: TBD
---

# Feature name

## 1. Scope & Functional Context
## 2. Entry Points
## 3. Execution Flow (happy / alternate / error)
## 4. Business Rules
## 5. Data Flow & Field Mapping
## 6. Database Operations & CRUD Matrix
## 7. Transaction & Rollback
## 8. State Transition
## 9. Error Handling
## 10. External Integration
## 11. Async Processing
## 12. Concurrency & Idempotency
## 13. Configuration
## 14. Security
## 15. Troubleshooting & Read-only Queries
## 16. Test Coverage & Execution Status
## 17. Traceability Matrix
## 18. Discrepancies & Unknowns
## 19. Evidence References
## 20. Review & Approval
```

## 7. Evidence-first Documentation

### 7.1. Pipeline

Thay vì đưa toàn bộ code + BA + database vào AI để sinh DD trực tiếp, hãy xây dựng lớp bằng chứng trung gian.

```mermaid
flowchart TD
    C[Source code] --> X[Deterministic Extractors]
    D[Database] --> X
    B[BA / Tests] --> X
    X --> E[Evidence Store: Facts + References + Version]
    E --> A[AI Analysis & Documentation]
    A --> V[Independent Verification]
    E --> V
    V --> G{Quality Gate + Human Approval}
    G -- Pass --> K[Published Knowledge Base]
    G -- Fail --> A
```

**Máy thu thập những gì có thể xác định bằng thuật toán. AI phân tích những gì cần suy luận. Con người xác nhận những gì cần quyết định.**

### 7.2. Evidence Store

Ví dụ `evidence.yaml` (placeholder minh họa, không phải evidence đã được xác minh):

```yaml
evidence_id: EV-004
feature_id: ORDER-CREATE
source:
  repository: trading-service
  branch: master
  commit: "<actual-commit-sha>"
  file: OrderService.java
  symbol: OrderService#createOrder
  line_start: 120
  line_end: 138
fact:
  type: DATABASE_WRITE
  table: ORDERS
  operation: INSERT
verification:
  static_analysis: VERIFIED
  runtime: NOT_VERIFIED
status: STATIC_CONFIRMED
```

Mọi nhận định kỹ thuật quan trọng phải tham chiếu bằng chứng liên quan. Ví dụ: “Khi request hợp lệ, hệ thống lưu thông tin lệnh vào bảng ORDERS. [EV-004]”. Reviewer có thể truy ngược tới file, symbol và commit thay vì đọc lại toàn bộ repo. Evidence phải thực sự chứng minh claim, không chỉ chứa đường dẫn hợp lệ.

### 7.3. Trạng thái xác minh

| Trạng thái | Ý nghĩa |
|---|---|
| RUNTIME_VERIFIED | Quan sát trong lần chạy cụ thể |
| TEST_VERIFIED | Xác nhận thông qua test thực thi |
| STATIC_CONFIRMED | Có bằng chứng trực tiếp từ source |
| INFERRED | Suy luận, chưa xác minh đủ |
| UNKNOWN | Chưa đủ thông tin |
| CONFLICTED | Các nguồn mâu thuẫn |

Không thay bằng confidence score chủ quan như 95%. Runtime trace chỉ xác nhận tình huống đã chạy, không chứng minh tất cả nhánh. Test tồn tại không đồng nghĩa test đã pass. Có thể lưu nhiều loại bằng chứng cho một claim.

## 8. Kiến trúc Multi-Agent

### 8.1. Luồng điều phối

```mermaid
flowchart TD
    O[Orchestrator] --> BA[BA Analyst]
    O --> CE[Code Explorer]
    O --> DB[Database Analyst]
    O --> RT[Runtime Analyst]
    O --> ER[Error Analyst]
    O --> TE[Test Analyst]
    BA --> E[Evidence Store]
    CE --> E
    DB --> E
    RT --> E
    ER --> E
    TE --> E
    E --> DA[Discrepancy Analyst]
    DA --> C[Documentation Composer]
    E --> C
    C --> AR[Accuracy Reviewer]
    C --> CR[Coverage Reviewer]
    AR --> G[Quality Gate & Human Approval]
    CR --> G
```

### 8.2. Trách nhiệm và output

| Agent | Nhiệm vụ | Output |
|---|---|---|
| Orchestrator | Scope, baseline, điều phối, token budget | Execution plan |
| BA Analyst | Business rule có ID | requirements.yaml |
| Code Explorer | Entry point, method, nhánh logic | code-flow.json |
| Database Analyst | Schema, query, CRUD, lineage | data-mapping.json |
| Runtime Analyst | Trace, integration | runtime-evidence.json |
| Error Analyst | Exception, error code | errors.json |
| Test Analyst | Scenario, assertion, coverage | test-matrix.yaml |
| Discrepancy Analyst | So sánh BA, code, develop | gaps.yaml |
| Composer | Sinh tài liệu từ evidence | Markdown DD |
| Accuracy Reviewer | Kiểm tra từng nhận định | Review findings |
| Coverage Reviewer | Tìm thiếu sót từ source | Missing evidence |
| Quality Gate | Tổng hợp nghiệm thu | Quality report |

Các agent là vai trò logic, không bắt buộc tạo 12 phiên LLM cho mọi feature. Feature nhỏ có thể chỉ cần một analyst và một reviewer độc lập. Feature lớn mới phân công nhiều agent chuyên môn.

### 8.3. Mandatory Documentation Rules (dùng trong SKILL.md / AGENTS.md)

```markdown
# Mandatory Documentation Rules

1. Never invent a class, method, table, column, query,
   error code or business rule.
2. Every material technical claim must reference
   verifiable source evidence.
3. Always identify repository and commit SHA.
4. Never silently resolve BA-code discrepancies.
5. Distinguish static analysis, runtime observation,
   executed tests and inference.
6. Do not classify unexecuted tests as passed.
7. Mark insufficient evidence as UNKNOWN.
8. Analyze only the assigned feature scope.
9. Reuse existing verified evidence.
10. Never modify business source code or database
    during documentation generation.
11. Never expose credentials or sensitive customer data.
12. Report missing information explicitly.
```

## 9. Tối ưu token và cập nhật gia tăng

### 9.1. Dùng script cho công việc xác định được

| Công việc | Công cụ ưu tiên |
|---|---|
| Liệt kê Java class, method | Script / Parser |
| Tìm @RestController, @KafkaListener | Parser |
| Liệt kê API endpoint | Parser / Actuator |
| Liệt kê bảng và cột | SQL metadata |
| Tìm error enum | Parser |
| Tìm file thay đổi giữa branch | Git |
| Kiểm tra file/method tồn tại | Script / Parser |
| Giải thích business logic | AI |
| Phân tích sai lệch nghiệp vụ | AI |
| Tổng hợp luồng xử lý | AI |
| Phát hiện hành vi chưa có tài liệu | AI |
| Xác minh quyết định nghiệp vụ | Con người |

### 9.2. Project Index xây dựng một lần cho mỗi baseline

```text
project-index/
├── modules.json
├── classes.json
├── methods.json
├── endpoints.json
├── call-graph.json
├── database-tables.json
├── repository-queries.json
├── error-codes.json
├── kafka-listeners.json
├── transactions.json
├── configurations.json
└── tests.json
```

Khi phân tích feature, chỉ truy xuất dữ liệu và đoạn code liên quan. Index phải gắn commit/version và cập nhật khi nguồn thay đổi.

### 9.3. Feature Context Pack

```text
Feature Context Pack
├── Relevant BA requirements
├── Entry points
├── Relevant methods
├── Relevant database objects
├── Relevant configuration
├── Relevant error codes
├── Relevant tests
└── Existing verified evidence
```

Ưu tiên tìm kiếm theo symbol, API, dependency, table. RAG/vector search hỗ trợ semantic search nhưng không thay thế call graph. RAG có thể bỏ sót interceptor, transaction proxy hoặc method nằm sâu trong dependency chain. Agent được truy xuất bổ sung khi context pack không đủ, ghi nhận lý do và phần chưa xác minh.

### 9.4. Mô phỏng input token

Ký hiệu:

- F: số feature.
- R: token toàn repository.
- C: token context pack mỗi feature.
- A: số lượt phân tích AI mỗi feature.
- V: token review bổ sung mỗi feature.

```text
Old = F × R × A
New = F × (C × A + V)
Saving (%) = (1 - New / Old) × 100
```

| Tham số mặc định | Giá trị |
|---|---:|
| Feature | 50 |
| Repository tokens | 500.000 |
| Context pack tokens | 25.000 |
| Lượt phân tích | 3 |
| Review tokens bổ sung | 10.000 |
| Old input token | 75.000.000 |
| New input token | 4.250.000 |
| Chênh lệch mô phỏng | 94,33% |

Đây là mô hình giả định, không phải benchmark thực tế. Chưa tính output token, retry, context caching, indexing và kiểm chứng bổ sung. Cần đo token thực tế và chất lượng qua pilot; không đánh đổi độ đầy đủ để giảm token.

### 9.5. Incremental Documentation

```bash
git diff --name-status COMMIT_A COMMIT_B
```

```mermaid
flowchart LR
    A[Git diff] --> B[Changed symbols]
    B --> C[Impacted features]
    C --> D[Impacted evidence]
    D --> E[Impacted document sections]
    E --> F[Regenerate and review]
```

Ví dụ dependency mapping:

```yaml
feature_id: ORDER-CREATE
dependencies:
  classes:
    - OrderService
    - RiskService
  tables:
    - ORDERS
    - ACCOUNT_BALANCE
  configurations:
    - trading.session.enabled
  documents:
    - implementation.md
    - data-flow.md
    - error-handling.md
```

Nếu RiskService thay đổi, đánh dấu các feature phụ thuộc `REVIEW_REQUIRED` hoặc `POTENTIALLY_STALE`, không tự động khẳng định tài liệu sai. Chỉ tái phân tích và cập nhật phần bị ảnh hưởng sau khi đánh giá. Cần bao gồm thay đổi schema, config, BA và test ngoài Git diff của code.

## 10. Definition of Done

Checklist nghiệm thu cho một feature. Mục N/A phải có lý do và reviewer chấp nhận.

### A. Scope & Baseline

- [ ] Xác định phạm vi chức năng và tình huống ngoài phạm vi.
- [ ] Có repository, branch, commit SHA, môi trường áp dụng.
- [ ] Có liên kết và phiên bản tài liệu BA.

### B. Implementation

- [ ] Xác định tất cả entry point trong scope.
- [ ] Mô tả happy path và alternate/error path quan trọng.
- [ ] Mô tả business rule và điều kiện rẽ nhánh.
- [ ] Xác định external integration, async flow và configuration liên quan.

### C. Data

- [ ] Xác định bảng, cột và database operation.
- [ ] Mô tả field mapping và state transition.
- [ ] Mô tả transaction, rollback và locking nếu áp dụng.

### D. Error & Operations

- [ ] Có danh sách mã lỗi và điều kiện phát sinh.
- [ ] Xác định response, retry và tác động dữ liệu.
- [ ] Có hướng dẫn tra cứu và troubleshooting an toàn.

### E. Verification

- [ ] Mọi nhận định kỹ thuật quan trọng có evidence.
- [ ] Không còn source reference không hợp lệ.
- [ ] Có test matrix và trạng thái thực thi chính xác.
- [ ] Sai lệch BA, master, develop đã được ghi nhận.
- [ ] Thông tin chưa xác minh được đánh dấu rõ ràng.

### F. Approval & Maintenance

- [ ] Đã review độc lập về accuracy và completeness.
- [ ] Không còn lỗi tài liệu nghiêm trọng chưa xử lý.
- [ ] Có owner, ngày review và cơ chế cập nhật khi code thay đổi.

## 11. Review và Quality Gate

### 11.1. Bidirectional Verification

Không chỉ cho agent viết DD rồi hỏi chính agent đó tài liệu có đúng không. Reviewer dễ bị dẫn dắt bởi tài liệu có sẵn.

```mermaid
flowchart LR
    S[Source code / DB / Tests] --> I[Independent inventory]
    I --> D[Documentation]
    D --> C[Technical claims]
    C --> E[Source evidence]
```

- **Forward Verification:** Source → Expected knowledge → Documentation. Phát hiện luồng, điều kiện, bảng, mã lỗi, side effect bị bỏ sót. Reviewer lập inventory độc lập trước khi đối chiếu DD.
- **Backward Verification:** Documentation → Claim → Evidence. Xác minh từng nhận định đúng với source, schema và phiên bản tương ứng; phát hiện suy diễn và thông tin AI tự bịa.

Cần kết hợp script validation, reviewer AI độc lập và human review. Đặc biệt kiểm tra transaction, tiền, trạng thái, concurrency, idempotency và logic lỗi trong hệ thống chứng khoán.

### 11.2. Scoring Rubric (100 điểm)

| Tiêu chí | Điểm tối đa | Nội dung |
|---|---:|---|
| Technical Accuracy | 25 | Đúng source, schema, hành vi đã xác minh |
| Functional Completeness | 20 | Đầy đủ luồng, điều kiện, nhánh xử lý |
| Evidence & Traceability | 20 | Khả năng truy vết, kiểm chứng |
| Data Accuracy | 10 | Đúng bảng, cột, mapping, transaction |
| Error & Operational Coverage | 10 | Mã lỗi, hướng tra cứu và xử lý |
| Version & Consistency | 10 | Đúng baseline, không trộn version |
| Readability & Maintainability | 5 | Dễ đọc, tìm kiếm và cập nhật |
| **Tổng** | **100** | |

Ngưỡng đề xuất:

- 90–100: PASS về điểm nếu toàn bộ gate bắt buộc đã đạt.
- 80–89: NEEDS REVIEW.
- Dưới 80: NOT PASSED.
- Có bất kỳ blocking issue nào: BLOCKED, bất kể điểm số.

Ngưỡng là đề xuất cần hiệu chỉnh sau pilot, không phải tiêu chuẩn ngành. Điểm phải dựa vào findings/evidence, không dựa vào độ dài tài liệu hay confidence của LLM.

### 11.3. Blocking Issues

- [ ] Tài liệu mô tả sai business rule quan trọng.
- [ ] Bịa method, table, column hoặc error code.
- [ ] Không xác định được baseline.
- [ ] Bỏ sót luồng xử lý ảnh hưởng tiền hoặc dữ liệu.
- [ ] Thông tin quan trọng mâu thuẫn nhưng không được ghi nhận.

**Blocking Issue có quyền phủ quyết điểm số.** Không chấp nhận tài liệu đạt 95/100 nếu mô tả sai logic sức mua, transaction hoặc trạng thái giao dịch.

### 11.4. Metrics tự động hóa

| Metric | Tiêu chí đề xuất |
|---|---:|
| Valid Source References | 100% |
| Critical Claim Evidence Coverage | 100% |
| Entry Point Coverage trong scope | 100% |
| Known Error Code Coverage trong scope | 100% |
| Critical Scenario Coverage | 100% |
| Invalid Method/Table References | 0 |
| Unreported Known Discrepancies | 0 |
| Unresolved Blocking Issues | 0 |
| Documentation Build | PASS |

Mẫu số mỗi metric phải được xác định bằng inventory độc lập trong phạm vi đã chốt. Không để AI tự sinh danh sách 10 mã lỗi rồi viết đủ 10 mã lỗi và kết luận coverage 100%. Không đánh đồng valid reference với claim đúng. Nếu không xác định được mẫu số thì ghi UNKNOWN, không tự báo 100%.

### 11.5. Review report có thể sao chép

```markdown
# DD Quality Report

Feature ID:
Repository / Commit:
BA version / DB schema version:
Reviewer:
Review date:

## Scores
- Technical Accuracy: __/25
- Functional Completeness: __/20
- Evidence & Traceability: __/20
- Data Accuracy: __/10
- Error & Operations: __/10
- Version & Consistency: __/10
- Maintainability: __/5
- Total: __/100

## Findings
| ID | Severity | Document section | Claim / Missing item | Evidence | Required action | Owner | Status |
|---|---|---|---|---|---|---|---|

## Automated verification
- Valid references:
- Critical claim evidence coverage:
- Entry point coverage:
- Known error coverage:
- Critical scenario coverage:
- Documentation build:
- Tests executed / passed / failed / not run:

## Blocking issues
## Unresolved discrepancies & limitations
## Human approval
## Final decision: PASS / NEEDS REVIEW / NOT PASSED / BLOCKED
```

## 12. Công cụ và technology stack

| Công cụ | Mục đích |
|---|---|
| Git / Git Worktree | Baseline, phân tích nhiều branch |
| ripgrep | Tìm source nhanh |
| JavaParser / Spoon | AST, symbol, cấu trúc Java |
| CodeQL | Call graph và data flow chuyên sâu |
| IntelliJ IDEA | Call hierarchy, find usages |
| Spring Boot Actuator | Runtime mappings |
| Spring Modulith | Phân tích và tài liệu hóa cấu trúc module nếu phù hợp |
| OpenTelemetry | Runtime trace |
| Jaeger / Grafana Tempo | Quan sát luồng phân tán |
| SchemaSpy / SchemaCrawler | Database schema documentation |
| Flyway / Liquibase | Lịch sử schema |
| JUnit / Testcontainers | Kiểm chứng hành vi |
| JaCoCo | Code coverage |
| Spring REST Docs | Sinh API documentation từ test |
| Mermaid / PlantUML | Sequence diagram, flowchart, ERD |
| C4 Model | Kiến trúc và module |
| MkDocs | Publish Markdown thành website |
| Backstage TechDocs | Cổng tri thức nhiều dự án |
| markdownlint / Vale | Kiểm tra cấu trúc và cách viết |
| SQLite | Evidence index, dependency mapping |

### 12.1. Công cụ đáng quan tâm

- **Spring Boot Actuator:** `/actuator/mappings` giúp xác định HTTP request mapping đã đăng ký. Chỉ truy cập ở môi trường được phép, có kiểm soát quyền. [Tài liệu](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html).
- **OpenTelemetry:** Java agent có thể instrument JDBC và nhiều framework/thư viện giao tiếp; phù hợp kiểm chứng một số luồng runtime mà static analysis khó giải quyết. [Tài liệu Java agent](https://opentelemetry.io/docs/zero-code/java/agent/).
- **CodeQL:** Call graph và data flow; vẫn phải xem xét dynamic dispatch, reflection, Spring proxy và runtime configuration. [Tài liệu](https://codeql.github.com/docs/codeql-language-guides/navigating-the-call-graph/).
- **Spring Modulith:** Sinh tài liệu cấu trúc module dưới dạng AsciiDoc/PlantUML nếu dự án phù hợp mô hình module. [Tài liệu](https://docs.spring.io/spring-modulith/reference/).
- **C4 Model:** Phù hợp ở cấp system/container/component và tương tác động quan trọng; không cần vẽ cho từng method. [Tài liệu](https://c4model.com/).

### 12.2. Stack MVP đề xuất

| Thành phần | Lựa chọn |
|---|---|
| Storage | Git + Markdown + YAML |
| Code extraction | Python + ripgrep + JavaParser |
| Database extraction | JDBC metadata + migration scripts |
| Evidence index | JSON + SQLite |
| Visualization | Mermaid + PlantUML |
| AI orchestration | Coding agent + custom skills |
| Verification | Python validators + JUnit + independent AI reviewer |
| Publishing | MkDocs hoặc wiki hiện có |

Chưa cần Vector DB, Neo4j, GraphRAG hoặc nền tảng Multi-Agent quá phức tạp ngay từ đầu. Chỉ nâng cấp khi pilot cho thấy nhu cầu truy vấn và quy mô thực sự cần. Các công cụ trên là danh sách lựa chọn, không phải tất cả đều bắt buộc; cần kiểm tra compatibility, quyền truy cập, license và quy định bảo mật trước khi sử dụng.

## 13. Golden Question Dataset

Đánh giá Knowledge Base bằng câu hỏi thực tế, không chỉ dựa trên template.

| ID | Câu hỏi kiểm chứng minh họa |
|---|---|
| Q01 | API nào được gọi khi người dùng đặt lệnh? |
| Q02 | Kiểm tra sức mua tại method nào? |
| Q03 | Dữ liệu lệnh lưu vào những bảng nào? |
| Q04 | Trường trạng thái cập nhật khi nào? |
| Q05 | Transaction thất bại thì dữ liệu nào rollback? |
| Q06 | Mã lỗi ORD-001 phát sinh trong điều kiện nào? |
| Q07 | Làm sao tra cứu lệnh của một khách hàng? |
| Q08 | Điều gì xảy ra nếu Kafka publish thất bại? |
| Q09 | Hai request giống nhau đến đồng thời được xử lý thế nào? |
| Q10 | Develop thay đổi gì so với phiên bản đang chạy? |
| Q11 | Code không giống yêu cầu BA ở đâu? |
| Q12 | Test case nào xác minh hành vi này? |

```mermaid
flowchart TD
    Q[Golden Questions] --> A[AI chỉ đọc Knowledge Base]
    A --> R[Câu trả lời kèm evidence]
    R --> E[Đối chiếu đáp án xác minh độc lập]
    E --> M[Accuracy / Coverage / Citation evaluation]
    M --> U[Cập nhật Knowledge Base]
```

Đáp án chuẩn phải được kiểm chứng độc lập từ code, DB, test hoặc chuyên gia, không lấy từ chính tài liệu đang đánh giá. Câu trả lời phải nêu baseline, evidence và giới hạn khi thiếu thông tin. Một KB dài và đẹp nhưng không trả lời được nhu cầu developer thì chưa đạt mục tiêu.

## 14. Lộ trình triển khai

Không gen DD toàn bộ dự án ngay. Làm pilot để điều chỉnh tiêu chuẩn rồi mới scale.

| Giai đoạn | Thời lượng tham khảo | Công việc |
|---|---|---|
| 1. Tiêu chuẩn | 2–3 ngày | Baseline policy, layer, template, DoD, review checklist, evidence format, discrepancy process |
| 2. Pilot 3 feature | 3–5 ngày | Chọn 1 feature đơn giản, 1 nghiệp vụ phức tạp, 1 có async/integration/concurrency |
| 3. Extractor & Index | 3–7 ngày | Endpoint, schema, error code, method, dependency, Git diff |
| 4. Agent & Quality Gate | 3–5 ngày | Skill phân tích, viết, kiểm chứng hai chiều, scoring và findings |
| 5. Scale & Living Docs | Theo dự án | CI/CD, impact analysis, update qua PR, release, schema change |

Đây là ước lượng lập kế hoạch, không dựa trên khảo sát repository, độ phức tạp hay nguồn lực thực tế. Không phải cam kết thời gian triển khai.

### 14.1. Đo hiệu quả pilot

- Thời gian viết thủ công và thời gian AI phân tích.
- Thời gian review của developer và chuyên gia.
- Input/output token, chi phí và số lượt retry.
- Số lỗi AI sinh ra, tỷ lệ tài liệu cần sửa và mức độ lỗi.
- Tỷ lệ trả lời đúng Golden Questions và evidence hợp lệ.
- Chi phí cập nhật lại sau một thay đổi code/schema/BA.

So sánh chất lượng ở cùng scope và baseline. Dùng kết quả để điều chỉnh context pack, số agent, ngưỡng điểm và template trước khi nhân rộng.

## 15. Thiết kế Engineering Knowledge Base Toolkit

Không chỉ là skill `generate-dd`; quản lý toàn bộ vòng đời tri thức kỹ thuật.

```text
engineering-kb/
├── SKILL.md
├── AGENTS.md
├── policies/
│   ├── evidence-policy.md
│   ├── baseline-policy.md
│   ├── token-budget.md
│   └── quality-gate.md
├── agents/
│   ├── orchestrator.md
│   ├── ba-analyst.md
│   ├── code-explorer.md
│   ├── database-analyst.md
│   ├── error-analyst.md
│   ├── test-analyst.md
│   ├── discrepancy-analyst.md
│   ├── documentation-writer.md
│   ├── accuracy-reviewer.md
│   └── coverage-reviewer.md
├── templates/
│   ├── feature-dd.md
│   ├── data-flow.md
│   ├── error-catalog.md
│   ├── troubleshooting.md
│   ├── evidence.yaml
│   └── review-report.md
├── scripts/
│   ├── build-index.py
│   ├── extract-endpoints.py
│   ├── extract-schema.py
│   ├── build-context-pack.py
│   ├── compare-branches.py
│   ├── validate-evidence.py
│   ├── detect-stale-docs.py
│   └── quality-gate.py
└── evaluation/
    ├── golden-questions.yaml
    ├── review-checklist.md
    └── scoring-rubric.yaml
```

Các mode đề xuất:

| Mode | Chức năng |
|---|---|
| INIT | Khởi tạo Knowledge Base |
| DISCOVER | Khám phá module, feature, dependency |
| INDEX | Tạo project index |
| ANALYZE | Phân tích feature |
| COMPARE | So sánh BA, master, develop |
| GENERATE | Sinh DD từ evidence |
| REVIEW | Review độc lập |
| VERIFY | Kiểm chứng bằng source và test |
| SCORE | Chấm điểm chất lượng |
| UPDATE | Cập nhật theo Git diff |
| AUDIT | Kiểm tra tài liệu lỗi thời |
| ASK | Trả lời câu hỏi từ Knowledge Base |

Đây là thiết kế cấu trúc và chức năng của toolkit, chưa phải bộ skill/script đã được triển khai hay kiểm thử.

## 16. Sai lầm cần tránh

| Sai lầm | Hậu quả |
|---|---|
| AI đọc toàn bộ repo mỗi lần | Chi phí token cao |
| Không xác định baseline | Trộn logic giữa version |
| AI tự quyết định BA hay code đúng | Sai nghiệp vụ |
| Không lưu evidence | Không kiểm chứng được |
| Copy toàn bộ code vào DD | Dài, nhanh lỗi thời |
| Chỉ viết happy path | Bỏ sót lỗi và alternate flow |
| Một agent vừa viết vừa tự review | Dễ lặp lại cùng sai lầm |
| Chấm điểm theo độ dài | Nhiều tài liệu ít giá trị |
| Tài liệu hóa mọi getter/setter | Tốn công, ít hữu ích |
| Dùng test coverage thay tính đúng đắn | Bỏ qua lỗi nghiệp vụ |
| Xây RAG quá sớm | Tăng độ phức tạp trước khi có chuẩn |
| Đưa dữ liệu khách hàng, secret vào AI | Rủi ro bảo mật |

## 17. Tổng kết và thứ tự ưu tiên

1. **Documentation Standard & Baseline Policy:** Chốt tài liệu mô tả gì và phiên bản nào.
2. **Evidence & Traceability Standard:** Mọi tri thức quan trọng có nguồn gốc kiểm chứng.
3. **DD Template & Definition of Done:** Xác định thế nào là hoàn thành.
4. **Review Framework & Quality Gate:** Đánh giá tài liệu nhất quán.
5. **Pilot & Golden Questions:** Thử nghiệm ba feature thực tế.
6. **Extractor & Context Pack:** Giảm đọc lại source code/database.
7. **Multi-Agent Skill:** Tự động hóa phân tích, viết, review.
8. **Incremental Update & CI/CD:** Duy trì đồng bộ với dự án.

**Đừng xây dựng một hệ thống AI chuyên viết tài liệu. Hãy xây dựng một hệ thống AI chuyên thu thập, kiểm chứng và quản trị tri thức kỹ thuật, trong đó tài liệu chỉ là một dạng đầu ra.**

Khi có lớp tri thức đáng tin cậy, có thể dùng cho onboarding developer, code review, impact analysis, incident analysis, QA test design, phát hiện sai lệch nghiệp vụ và AI Assistant nội bộ hiểu hệ thống.

---

*Ghi chú: Tài liệu này tổng hợp nội dung tư vấn trước đó thành một bản Markdown độc lập. Các sơ đồ tương tác được chuyển thành Mermaid, checklist thành Markdown task list và mô phỏng token/chấm điểm thành công thức, bảng và mẫu review có thể sao chép. Chưa thực hiện khảo sát repository, chạy test, kiểm tra runtime hay xác minh schema của dự án.*
