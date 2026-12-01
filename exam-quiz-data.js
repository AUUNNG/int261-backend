window.QUIZ_TOPICS = [
  {
    "id": "pagination",
    "name": "Pagination",
    "descTh": "การแบ่งหน้า Page, Slice, Sort, Pageable, VIA_DTO และผลกระทบต่อ SQL/Performance"
  },
  {
    "id": "filtering",
    "name": "Data Filtering",
    "descTh": "การรับพารามิเตอร์กรองข้อมูล, Range, IN, LIKE, SQL Injection และ Validation"
  },
  {
    "id": "specification",
    "name": "JPA Specification",
    "descTh": "JpaSpecificationExecutor, Root, CriteriaBuilder, CriteriaQuery, JOIN และ Spring JPA 4"
  },
  {
    "id": "authentication",
    "name": "Authentication",
    "descTh": "JWT (RS256 vs HS256), Public/Private Key, Claims, Password Hashing, UserDetails"
  },
  {
    "id": "authorization",
    "name": "Authorization",
    "descTh": "RBAC vs Authority, hasRole vs hasAuthority, ลำดับ URL, @PreAuthorize, Ownership"
  },
  {
    "id": "spring_security",
    "name": "Spring Security",
    "descTh": "SecurityFilterChain, STATELESS, CSRF, SecurityContextHolder, 401/403 Handlers"
  }
];

window.QUIZ_QUESTIONS = [
  {
    "id": 1,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "In Spring Data JPA, if a client requests `GET /api/products?page=1&size=10`, which slice of records is returned?",
    "choices": [
      "Records 1 to 10 (1-based indexing)",
      "Records 0 to 9 because size defaults to 10",
      "Records 11 to 20 (0-based indexing)",
      "An IllegalArgumentException is thrown unless page=0 is passed"
    ],
    "answer": 2,
    "explainTh": "ใน Spring Data JPA เลข `page` เป็นแบบ **0-based index** (`page=0` คือหน้าแรก 10 รายการแรก, `page=1` จึงเป็นหน้าที่สอง คือรายการที่ 11–20)"
  },
  {
    "id": 2,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "What are the default values used by Spring MVC's `Pageable` resolver when `page` and `size` query parameters are omitted and no `@PageableDefault` is specified?",
    "choices": [
      "page = 0, size = 20",
      "page = 0, size = 10",
      "page = 1, size = 10",
      "page = 0, size = Integer.MAX_VALUE"
    ],
    "answer": 0,
    "explainTh": "ค่า Default ของ `PageableHandlerMethodArgumentResolver` ใน Spring Data Web คือ `page = 0` และ `size = 20` (ถ้าไม่ได้ใส่ `@PageableDefault` ครอบไว้)"
  },
  {
    "id": 3,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "Which statement accurately describes the difference between `Page<T>` and `Slice<T>` in Spring Data JPA?",
    "choices": [
      "`Slice<T>` executes an extra `COUNT(*)` query whereas `Page<T>` does not",
      "`Page<T>` only works with native SQL queries while `Slice<T>` works with JPQL",
      "`Slice<T>` cannot be combined with `Sort`",
      "`Page<T>` executes a `COUNT(*)` query to compute `totalElements` and `totalPages`, whereas `Slice<T>` only fetches `size + 1` rows to determine `hasNext()`"
    ],
    "answer": 3,
    "explainTh": "`Page<T>` จะยิง query เพิ่มอีก 1 รอบ (`SELECT COUNT(*)`) เพื่อหาจำนวนทั้งหมด (`totalElements`, `totalPages`) ส่วน `Slice<T>` จะดึงข้อมูล `size + 1` แถวแทน เพื่อรู้แค่ว่ามีหน้าถัดไป (`hasNext()`) หรือไม่ จึงประหยัดกว่าในตารางใหญ่"
  },
  {
    "id": 4,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "How does a client request sorting by `productLine` ascending and then `buyPrice` descending using Spring Data's default query parameters?",
    "choices": [
      "?sort=productLine:asc,buyPrice:desc",
      "?sort=productLine,asc&sort=buyPrice,desc",
      "?orderBy=productLine+ASC,buyPrice+DESC",
      "?sortBy=productLine&dir=asc&sortBy=buyPrice&dir=desc"
    ],
    "answer": 1,
    "explainTh": "รูปแบบมาตรฐานของ Spring Data Web สำหรับเรียงหลายคอลัมน์คือส่งพารามิเตอร์ `sort` ซ้ำหลายตัว: `?sort=col1,asc&sort=col2,desc` (คั่นชื่อฟิลด์กับทิศทางด้วย `,`)"
  },
  {
    "id": 5,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "How do you programmatically construct a `Pageable` for the 3rd page (5 items per page) sorted by `buyPrice` descending?",
    "choices": [
      "PageRequest.of(3, 5, Sort.by(\"buyPrice\").descending())",
      "PageRequest.of(2, 5, Sort.by(Sort.Direction.DESC, \"buyPrice\"))",
      "Pageable.ofSize(5).withPage(3).sort(\"buyPrice\", \"DESC\")",
      "new PageRequest(2, 5, \"buyPrice DESC\")"
    ],
    "answer": 1,
    "explainTh": "หน้าที่ 3 ในแบบ 0-based คือ `page = 2`, `size = 5` และใช้ `PageRequest.of(2, 5, Sort.by(Sort.Direction.DESC, \"buyPrice\"))` (ส่วน `PageRequest.of(3, 5, ...)` ผิดตรงส่งเลข 3 ซึ่งจะได้หน้าที่ 4)"
  },
  {
    "id": 6,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "Look at the controller method below:\n```java\n@GetMapping\npublic Page<Product> list(\n    @PageableDefault(size = 15, sort = \"productName\", direction = Sort.Direction.ASC) Pageable pageable) {\n    return service.findAll(pageable);\n}\n```\nWhat happens if the client calls `GET /api/products?size=5&sort=buyPrice,desc`?",
    "choices": [
      "`@PageableDefault` forces `size=15` and ignores the client query params",
      "Spring throws a 400 Bad Request because `@PageableDefault` conflicts with query params",
      "`size=5` is applied, but `productName ASC` is appended after `buyPrice DESC`",
      "Client parameters override the defaults, resulting in `size=5` and `buyPrice DESC`"
    ],
    "answer": 3,
    "explainTh": "`@PageableDefault` เป็นเพียง **ค่าเริ่มต้นเมื่อ Client ไม่ส่งมา** ถ้า Client ส่ง `?size=5&sort=buyPrice,desc` มา ค่าจาก Client จะทับค่า Default ทันที"
  },
  {
    "id": 7,
    "topic": "pagination",
    "difficulty": "tricky",
    "question": "Why does Spring Boot log the warning: `Serializing PageImpl instances as-is is not supported, meaning that there is no guarantee about the stability of the resulting JSON structure!`?",
    "choices": [
      "Because `PageImpl` exposes internal implementation fields whose JSON layout may change across Spring versions, unless `PagedModel` or `VIA_DTO` serialization mode is enabled",
      "Because `PageImpl` cannot be serialized by Jackson at all and always throws an exception",
      "Because `PageImpl` contains lazy-loaded Hibernate proxies in its metadata",
      "Because `@PageableDefault` is missing on the controller method"
    ],
    "answer": 0,
    "explainTh": "ใน Spring Data รุ่นใหม่ (Spring Boot 3.3+/4.x) การคืน `Page<T>` (`PageImpl`) ตรง ๆ จะมีคำเตือนเรื่องโครงสร้าง JSON ไม่เสถียร ควรใช้ `@EnableSpringDataWebSupport(pageSerializationMode = VIA_DTO)` หรือ `PagedModel` เพื่อคุมโครง JSON (`content` + `page`) ให้คงที่"
  },
  {
    "id": 8,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "When `@EnableSpringDataWebSupport(pageSerializationMode = PageSerializationMode.VIA_DTO)` is configured, where does `totalElements` appear in the JSON response?",
    "choices": [
      "At the root level: `$.totalElements`",
      "Inside `$.metadata.totalElements`",
      "Inside `$.page.totalElements`",
      "Inside the HTTP response header `X-Total-Count`"
    ],
    "answer": 2,
    "explainTh": "เมื่อเปิดโหมด `VIA_DTO` (`PagedModel`) ข้อมูล metadata ของหน้า (`size`, `number`, `totalElements`, `totalPages`) จะถูกจัดกลุ่มไว้ใต้คีย์ `page` เช่น `$.page.totalElements` (ส่วนรายการข้อมูลยังอยู่ที่ `$.content`)"
  },
  {
    "id": 9,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "Which method converts a `Page<Product>` into a `Page<ProductDto>` while preserving pagination metadata (`totalElements`, `totalPages`, `number`)?",
    "choices": [
      "page.getContent().stream().map(ProductDto::from).toList()",
      "page.transform(ProductDto::from)",
      "new PageImpl<>(page.stream().map(ProductDto::from).toList())",
      "page.map(ProductDto::from)"
    ],
    "answer": 3,
    "explainTh": "`page.map(converter)` เป็นเมธอดของ `Page<T>` ที่แปลงเฉพาะ element ภายในโดยคง `Pageable` และ `totalElements` เดิมไว้ครบ ส่วน `getContent().stream()...` จะได้ `List` ทำให้ metadata หายหมด"
  },
  {
    "id": 10,
    "topic": "pagination",
    "difficulty": "tricky",
    "question": "What is the main performance problem with deep SQL `OFFSET` pagination (e.g., `OFFSET 1000000 FETCH NEXT 20 ROWS ONLY`)?",
    "choices": [
      "SQL databases reject `OFFSET` values larger than 100,000",
      "The database must still scan, sort, and discard the first 1,000,000 rows before returning 20 rows",
      "JPA automatically loads all 1,000,020 rows into Java heap memory first",
      "`OFFSET` disables all `WHERE` clause filtering"
    ],
    "answer": 1,
    "explainTh": "ปัญหาของ Offset Pagination เมื่อไปหน้าลึก ๆ คือ DB ยังต้องอ่านและเรียงข้อมูล 1,000,000 แถวแรกแล้วโยนทิ้งก่อนจะส่ง 20 แถวออกมา ทำให้ช้าลงเรื่อย ๆ ยิ่งหน้าลึกยิ่งหน่วง"
  },
  {
    "id": 11,
    "topic": "pagination",
    "difficulty": "tricky",
    "question": "A user is viewing page 0 (10 items) sorted by `createdAt DESC`. Before they click page 1, two new records are inserted. Using standard `OFFSET` pagination, what anomaly occurs on page 1?",
    "choices": [
      "Spring Data throws `OptimisticLockingFailureException`",
      "Two records are permanently skipped and never shown",
      "Two records from page 0 appear again at the top of page 1 (duplicates)",
      "The `COUNT(*)` query returns `0`"
    ],
    "answer": 2,
    "explainTh": "เมื่อเรียงจากใหม่ไปเก่า (`DESC`) แล้วมีแถวใหม่แทรกเข้ามา 2 แถว ข้อมูลเดิมจะเลื่อนลง 2 ตำแหน่ง ทำให้ **2 แถวท้ายของหน้า 0 เลื่อนลงมาโผล่ซ้ำที่หัวหน้า 1** (วิธีแก้ปัญหาในระบบฟีดใหญ่ ๆ คือใช้ Keyset/Cursor Pagination)"
  },
  {
    "id": 12,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "Which pagination strategy avoids deep-offset scanning and duplicate/skipped items by querying `WHERE id < :lastSeenId ORDER BY id DESC`?",
    "choices": [
      "Keyset (Cursor-based) pagination",
      "Slice-only pagination",
      "Offset-based pagination",
      "In-memory sublist pagination"
    ],
    "answer": 0,
    "explainTh": "**Keyset / Cursor Pagination** ใช้ค่าอ้างอิงสุดท้ายที่เห็น (เช่น `id` หรือ `createdAt`) มาใส่ใน `WHERE` ทำให้ DB กระโดดผ่าน Index ได้เลย ไม่ต้องนับ `OFFSET` ทิ้ง และไม่เกิดแถวซ้ำเมื่อมีข้อมูลแทรก"
  },
  {
    "id": 13,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "What does passing `Pageable.unpaged()` to `repository.findAll(spec, pageable)` accomplish?",
    "choices": [
      "It executes the query without `LIMIT`/`OFFSET` (returning all matching rows wrapped in a single `Page`)",
      "It returns only the first 1 record",
      "It throws `IllegalArgumentException` because `Pageable` must have a positive size",
      "It defaults to `page = 0, size = 20`"
    ],
    "answer": 0,
    "explainTh": "`Pageable.unpaged()` (หรือ `Pageable.unpaged(sort)`) ใช้เมื่อต้องการดึงข้อมูลทั้งหมดโดยไม่ใส่ `LIMIT`/`OFFSET` แต่ยังใช้ API เดิมที่รับ `Pageable` ได้"
  },
  {
    "id": 14,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "What happens if a client sends `?sort=nonExistentField,asc` to a Spring Data JPA repository?",
    "choices": [
      "Spring Data silently ignores the invalid sort field",
      "The database falls back to sorting by primary key",
      "Spring Data throws `PropertyReferenceException` (typically resulting in a 400 or 500 error unless handled)",
      "Spring Security blocks the request with `403 Forbidden`"
    ],
    "answer": 2,
    "explainTh": "Spring Data จะตรวจชื่อ property กับ Entity ถ้าไม่มีฟิลด์ชื่อนั้นจริงจะโยน `PropertyReferenceException` ทันที จึงควร Validate/Whitelist ชื่อฟิลด์ที่อนุญาตให้ `sort` ได้"
  },
  {
    "id": 15,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "In Spring Data JPA, if a query returns a `List<Product>` instead of `Page<Product>` while still accepting a `Pageable` parameter, what is true?",
    "choices": [
      "Pagination stops working and all rows are returned",
      "Spring Data applies `LIMIT`/`OFFSET` in SQL, but skips executing the `COUNT(*)` query",
      "Spring Boot fails to start due to an invalid repository return type",
      "You cannot pass `Sort` inside that `Pageable`"
    ],
    "answer": 1,
    "explainTh": "Repository สามารถรับ `Pageable` แล้วคืนค่าเป็น `List<T>` ได้ โดยจะได้ผลลัพธ์เฉพาะหน้านั้น (`LIMIT`/`OFFSET`) แต่จะ **ไม่ยิง `COUNT(*)`** และไม่มี metadata (`totalPages`/`totalElements`)"
  },
  {
    "id": 16,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "What is the maximum page size enforced by Spring Data Web's `PageableHandlerMethodArgumentResolver` by default (`max-page-size`)?",
    "choices": [
      "100",
      "500",
      "Unlimited",
      "2000"
    ],
    "answer": 3,
    "explainTh": "ค่า Default ของ `spring.data.web.pageable.max-page-size` คือ **2000** เพื่อป้องกันไม่ให้ Client ส่ง `?size=99999999` จนทำระบบ Memory เต็มหรือ DB ล่ม (ถ้าส่งเกินจะถูกปัดลงมาเท่ากับ `max-page-size`)"
  },
  {
    "id": 17,
    "topic": "pagination",
    "difficulty": "tricky",
    "question": "Suppose `products` has 23 rows matching a filter and the client requests `page=2&size=10`. What are `page.getNumberOfElements()` and `page.getTotalElements()`?",
    "choices": [
      "numberOfElements = 10, totalElements = 23",
      "numberOfElements = 3, totalElements = 3",
      "numberOfElements = 3, totalElements = 23",
      "numberOfElements = 0, totalElements = 23"
    ],
    "answer": 2,
    "explainTh": "มีทั้งหมด 23 แถว: `page=0` มี 10 แถว, `page=1` มี 10 แถว, `page=2` (หน้าสุดท้าย) มี **3 แถว** (`getNumberOfElements() == 3`) ส่วน `getTotalElements()` คือจำนวนทั้งหมดทุกหน้ารวมกัน = **23**"
  },
  {
    "id": 18,
    "topic": "pagination",
    "difficulty": "easy",
    "question": "Which property in `application.properties` changes Spring Data REST / Web pagination from 0-based to 1-based page numbers?",
    "choices": [
      "spring.data.web.pageable.one-indexed-parameters=true",
      "spring.jpa.pageable.one-indexed=true",
      "spring.web.pagination.start-index=1",
      "spring.data.jpa.page-offset=1"
    ],
    "answer": 0,
    "explainTh": "ใช้ `spring.data.web.pageable.one-indexed-parameters=true` เพื่อให้พารามิเตอร์ `?page=1` ที่รับจากหน้าเว็บถูกแปลงเป็นหน้าที่ 0 ของ Spring Data อัตโนมัติ"
  },
  {
    "id": 19,
    "topic": "pagination",
    "difficulty": "medium",
    "question": "Why should you always specify a deterministic `Sort` (such as including the primary key as a tie-breaker) when paginating?",
    "choices": [
      "Without `Sort`, the `COUNT(*)` query returns `null`",
      "Spring Data JPA throws an exception if `Pageable` has `Sort.unsorted()`",
      "H2 and MySQL refuse `OFFSET`/`FETCH` queries without an `ORDER BY`",
      "Without an `ORDER BY`, SQL databases do not guarantee row order across pages, which can cause duplicate or missing items between pages"
    ],
    "answer": 3,
    "explainTh": "ถ้าไม่มี `ORDER BY` (หรือเรียงด้วยคอลัมน์ที่ค่าซ้ำกันเยอะโดยไม่มี Primary Key ต่อท้าย) Database ไม่รับประกันลำดับแถวในแต่ละ query ทำให้เปลี่ยนหน้าแล้วอาจเจอแถวซ้ำหรือหายได้"
  },
  {
    "id": 20,
    "topic": "pagination",
    "difficulty": "tricky",
    "question": "Why should you AVOID combining JPA `JOIN FETCH` on a `@OneToMany` collection with `Pageable` in a single query?",
    "choices": [
      "Because `JOIN FETCH` disables `WHERE` predicates",
      "Because Hibernate cannot apply SQL `LIMIT`/`OFFSET` safely on duplicated parent rows from a collection join, so it logs `HHH90003004` and paginates **in memory** after loading all rows",
      "Because `JOIN FETCH` converts `Page<T>` into `Slice<T>`",
      "Because `Pageable` only works with `@ManyToOne`"
    ],
    "answer": 1,
    "explainTh": "ถ้าใช้ `JOIN FETCH` กับ Collection (`@OneToMany`) คู่กับ `Pageable` 1 แม่จะมีหลายลูก ทำให้ `LIMIT` ใน SQL ตัดแม่ขาด Hibernate เลยดึงข้อมูลทั้งหมดเข้า RAM แล้วค่อยมาตัดหน้าใน Memory (`HHH90003004: firstResult/maxResults specified with collection fetch; applying in memory`) ซึ่งอันตรายต่อ Memory มาก"
  },
  {
    "id": 21,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "Why is `@ModelAttribute ProductQueryDto filter` preferred over listing 8 separate `@RequestParam` parameters in a search controller?",
    "choices": [
      "Because `@RequestParam` cannot accept `BigDecimal` or `LocalDate`",
      "Because `@ModelAttribute` binds multiple optional query parameters cleanly into a single DTO object, keeping controller signatures concise and easy to extend",
      "Because `@ModelAttribute` automatically generates SQL `WHERE` clauses without JPA",
      "Because `@RequestParam` only works on `POST` requests"
    ],
    "answer": 1,
    "explainTh": "`@ModelAttribute` ช่วยมัดรวม query parameter หลายตัว (เช่น `keyword`, `minPrice`, `maxPrice`) เข้าเป็น DTO ก้อนเดียว ทำให้เมธอดใน Controller และ Service อ่านง่ายและเพิ่มฟิลด์ใหม่ได้โดยไม่ต้องแก้ signature หลายจุด"
  },
  {
    "id": 22,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "Which HTTP method and parameter location follow REST best practices for data filtering and pagination?",
    "choices": [
      "`POST` with filter parameters in the JSON request body so URLs stay clean",
      "`GET` with all filter values concatenated into path variables (`/products/ford/50`)",
      "`PUT` with filter parameters in HTTP headers",
      "`GET` with optional query parameters (`?keyword=ford&minPrice=50&page=0&size=10`)"
    ],
    "answer": 3,
    "explainTh": "การค้นหา/กรองข้อมูลเป็นการอ่าน (Safe & Idempotent) จึงควรใช้ `GET` ร่วมกับ Query Parameters ที่เปิดโอกาสให้ส่งหรือไม่ส่งก็ได้ (Optional)"
  },
  {
    "id": 23,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "In `ProductSpecifications`, why did we fix `classic-model-api` by adding `.toLowerCase()` to the pattern alongside `cb.lower(root.get(\"productName\"))`?",
    "choices": [
      "Without `.toLowerCase()` on the keyword, searching `\"Ford\"` against `lower(productName)` produces `'%' + 'Ford' + '%'` (`%Ford%`), which fails to match `'ford'`",
      "`cb.lower(...)` throws `NullPointerException` if the pattern has uppercase letters",
      "H2 rejects `LIKE` queries with uppercase letters",
      "`.toLowerCase()` automatically enables full-text indexing"
    ],
    "answer": 0,
    "explainTh": "ถ้าฝั่ง DB แปลงเป็นตัวพิมพ์เล็กด้วย `LOWER(productName)` แล้ว แต่ pattern ที่ส่งไปยังไม่ `.toLowerCase()` เช่น `%Ford%` ตัวพิมพ์ใหญ่ `F` จะไม่มีวันตรงกับตัวพิมพ์เล็กทั้งหมดในคอลัมน์ ทำให้หาไม่เจอ!"
  },
  {
    "id": 24,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "Which `LIKE` pattern can still utilize a standard B-Tree index on a column (provided `LOWER(...)` is not preventing index usage), whereas the other typically forces a full table scan?",
    "choices": [
      "`%keyword%` can use a B-Tree index, while `keyword%` forces a full scan",
      "Both patterns always use the primary key index equally",
      "`keyword%` (prefix match) can use a B-Tree index, while `%keyword%` (leading wildcard) generally forces a full table scan",
      "Neither pattern can ever match more than 1 row"
    ],
    "answer": 2,
    "explainTh": "B-Tree Index เรียงจากซ้ายไปขวา ดังนั้นการค้นหาที่ขึ้นต้นด้วย wildcard อย่าง `%keyword%` จะกระโดดหาใน Index ไม่ได้ (มักเกิด Full Table Scan) ต่างจาก `keyword%` ที่ใช้ Index ช่วยค้นหาช่วงเริ่มต้นได้"
  },
  {
    "id": 25,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "When implementing an optional price range filter (`minPrice`, `maxPrice`), what should happen if the user supplies ONLY `minPrice=50` (`maxPrice` is `null`)?",
    "choices": [
      "Return 400 Bad Request because both bounds are required",
      "Ignore `minPrice` and return all products",
      "Treat `maxPrice` as `0`, returning no products",
      "Apply only `buyPrice >= 50` (`greaterThanOrEqualTo`)"
    ],
    "answer": 3,
    "explainTh": "ตัวกรองช่วงควรรองรับขอบข้างเดียว: ถ้ามีแค่ `minPrice` ให้ใช้ `>= minPrice`, ถ้ามีแค่ `maxPrice` ให้ใช้ `<= maxPrice`, และถ้ามีทั้งคู่ค่อยใช้ `BETWEEN`"
  },
  {
    "id": 26,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "What HTTP status code should the API return when a client explicitly requests `?minPrice=100&maxPrice=10` (an inverted/invalid range)?",
    "choices": [
      "`200 OK` with an empty list",
      "`400 Bad Request`",
      "`404 Not Found`",
      "`403 Forbidden`"
    ],
    "answer": 1,
    "explainTh": "เมื่อ Client ส่งเงื่อนไขช่วงที่ขัดแย้งกันเอง (`min > max` หรือ `startDate > endDate`) ถือเป็น Input ที่ไม่ถูกต้อง ควรตรวจสอบใน Service แล้วตอบ `400 Bad Request` (เช่นโยน `ResponseStatusException(HttpStatus.BAD_REQUEST, ...)`)"
  },
  {
    "id": 27,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "How does a client send multiple values for a `List<String> statuses` filter parameter in Spring MVC?",
    "choices": [
      "?statuses=[Shipped,Resolved]",
      "?statuses=Shipped|Resolved",
      "?statuses=Shipped&statuses=Resolved (or `?statuses=Shipped,Resolved`)",
      "It is impossible with `@ModelAttribute` in `GET` requests"
    ],
    "answer": 2,
    "explainTh": "Spring MVC รองรับการผูกพารามิเตอร์ซ้ำชื่อ (`?statuses=Shipped&statuses=Resolved`) และแบบคั่นจุลภาค (`?statuses=Shipped,Resolved`) เข้าสู่ `List<String>` ได้ทั้งคู่"
  },
  {
    "id": 28,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "What is the default date string format expected by Spring MVC when binding a query parameter to `java.time.LocalDate` (without `@DateTimeFormat`)?",
    "choices": [
      "ISO-8601 `yyyy-MM-dd` (e.g., 2024-12-31)",
      "MM-dd-yyyy (e.g., 12-31-2024)",
      "dd/MM/yyyy (e.g., 31/12/2024)",
      "Unix epoch milliseconds"
    ],
    "answer": 0,
    "explainTh": "Spring Boot ใช้รูปแบบ ISO-8601 (`yyyy-MM-dd` เช่น `2024-12-31`) เป็นค่าเริ่มต้นสำหรับ `LocalDate`"
  },
  {
    "id": 29,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "If a client sends `?minPrice=abc` (non-numeric text) for a `BigDecimal minPrice` field, which exception does Spring MVC raise before entering the controller body?",
    "choices": [
      "MethodArgumentTypeMismatchException (or BindException for `@ModelAttribute`), mapped to 400 Bad Request",
      "NullPointerException",
      "HttpMessageNotReadableException",
      "AccessDeniedException"
    ],
    "answer": 0,
    "explainTh": "การแปลง Query Parameter ผิดชนิดสำหรับ `@RequestParam` จะโยน `MethodArgumentTypeMismatchException` (และใน `@ModelAttribute` จะเป็น `BindException` / `MethodArgumentNotValidException` ที่สืบทอดมา) ซึ่งควรคืน `400 Bad Request`"
  },
  {
    "id": 30,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "Why is string concatenation like `\"SELECT p FROM Product p WHERE p.name LIKE '%\" + keyword + \"%'\"` dangerous compared to JPA `Specification` / bind parameters?",
    "choices": [
      "It causes `StackOverflowError` in Hibernate",
      "It forces Hibernate to disable H2 Console",
      "It exposes the application to **SQL / JPQL Injection** if `keyword` contains quotes or query syntax",
      "It prevents `BigDecimal` fields from being serialized"
    ],
    "answer": 2,
    "explainTh": "การต่อ String ตรง ๆ เข้าคำสั่ง SQL/JPQL เปิดช่องโหว่ **SQL/JPQL Injection** ทันที แต่การใช้ JPA Specification / Criteria API หรือ `:param` จะส่งค่าแบบ Bind Parameter (`?`) ทำให้ DB แยกข้อมูลออกจากโค้ดคำสั่ง SQL ได้ปลอดภัย 100%"
  },
  {
    "id": 31,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "What is the biggest drawback of relying solely on Spring Data JPA derived query methods (e.g. `findByNameContainingAndLineAndBuyPriceBetween(...)`) for multi-field optional filtering?",
    "choices": [
      "Derived query methods do not support `Pageable`",
      "Combinatorial explosion: 4 optional filters would require 2^4 = 16 separate method names and rigid parameter handling",
      "Derived query methods only return `Object[]`",
      "Derived query methods cannot be used with MySQL"
    ],
    "answer": 1,
    "explainTh": "ถ้ามีตัวกรองทางเลือก (Optional) 4–5 ตัวแล้วเขียนเมธอดแยกทุกคู่ผสมกัน จำนวนเมธอดจะระเบิดเป็น $2^n$ เมธอด จึงต้องใช้ **JPA Specification** มาประกอบเงื่อนไขแบบ Dynamic แทน"
  },
  {
    "id": 32,
    "topic": "filtering",
    "difficulty": "tricky",
    "question": "Why is Spring Data's **Query by Example (QBE)** usually NOT sufficient when an exam asks for range filtering (`minPrice`/`maxPrice`) or `OR` conditions (`name LIKE x OR desc LIKE x`)?",
    "choices": [
      "QBE does not work with `JpaRepository`",
      "QBE cannot paginate results",
      "QBE requires writing native SQL XML files",
      "QBE only supports exact/`LIKE`/`IS NULL` matching joined with `AND` (or global `OR`), and does NOT support `<`, `>`, `BETWEEN`, or grouped `OR` predicates"
    ],
    "answer": 3,
    "explainTh": "Query by Example (`Example.of(...)`) เหมาะกับเงื่อนไข `=` หรือ `LIKE` ง่าย ๆ แต่ **ทำช่วง `<`, `>`, `BETWEEN` ไม่ได้** และจับกลุ่ม `OR` ยาก ดังนั้นงาน Data Filtering จริง ๆ จึงใช้ **JPA Specification**"
  },
  {
    "id": 33,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "Why should string filter checks use `keyword == null || keyword.isBlank()` instead of just `keyword == null || keyword.isEmpty()`?",
    "choices": [
      "`isEmpty()` throws `NullPointerException` even after `keyword == null`",
      "`isBlank()` automatically trims the string in place",
      "`isBlank()` also treats whitespace-only strings like `\"   \"` as empty, avoiding useless `LIKE '%   %'` queries",
      "`isEmpty()` was removed in Java 17"
    ],
    "answer": 2,
    "explainTh": "ถ้า Client ส่ง `?keyword=%20%20` (มีแต่ช่องว่าง) `isEmpty()` จะคืน `false` และเอาช่องว่างไปค้นหา ทำให้ผลลัพธ์เพี้ยน แต่ `isBlank()` เช็กทั้งสตริงว่างและมีแต่ช่องว่างให้ข้ามไปเลย"
  },
  {
    "id": 34,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "Why do `Specification` `LIKE` filters commonly apply `.trim()` on user input before wrapping with `%...%`?",
    "choices": [
      "To remove accidental leading/trailing spaces typed by the user so `?keyword= ford ` still matches `\"Ford\"`",
      "Because SQL `LIKE` rejects trailing spaces with a syntax error",
      "Because `.trim()` converts the string to lowercase",
      "Because `CriteriaBuilder` requires exact string lengths"
    ],
    "answer": 0,
    "explainTh": "`.trim()` ช่วยตัดช่องว่างหัว-ท้ายที่ผู้ใช้อาจเผลอพิมพ์ติดมา เช่น `\" ford \"` เพื่อให้ค้นหาตรงกับ `\"Ford\"` ได้"
  },
  {
    "id": 35,
    "topic": "filtering",
    "difficulty": "tricky",
    "question": "When filtering a `String` field in a `LIKE` query and the user searches for literal `%` or `_` characters, what is true if you do not escape them?",
    "choices": [
      "SQL treats `%` as a division operator",
      "Hibernate throws `IllegalArgumentException` automatically",
      "Spring MVC strips `%` and `_` from all query parameters",
      "SQL treats `%` and `_` as `LIKE` wildcards (matching everything or any single character), unless escaped via `cb.like(..., pattern, escapeChar)`"
    ],
    "answer": 3,
    "explainTh": "ใน SQL `LIKE` ตัว `%` (แทนกี่ตัวก็ได้) และ `_` (แทน 1 ตัว) เป็น Wildcard ถ้าผู้ใช้พิมพ์ `%` มาตรง ๆ โดยไม่ escape จะกลายเป็นการ match ทุกแถวได้"
  },
  {
    "id": 36,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "When filtering AND paginating simultaneously with `repository.findAll(spec, pageable)`, what does the `COUNT(*)` query do?",
    "choices": [
      "It counts ALL rows in the table, ignoring `spec`",
      "It applies the SAME `WHERE` predicates from `spec` so `totalElements` reflects only the filtered rows",
      "It skips counting when `spec` is non-null",
      "It counts only the rows on the current page"
    ],
    "answer": 1,
    "explainTh": "`findAll(spec, pageable)` จะนำเงื่อนไข `WHERE` จาก `spec` ไปใส่ใน `SELECT COUNT(*)` ด้วยเสมอ เพื่อให้ `totalElements` และ `totalPages` ตรงกับจำนวนข้อมูลที่ผ่านการกรองจริง ๆ"
  },
  {
    "id": 37,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "Why is it good practice to return a DTO (or projection) from a filtered endpoint rather than exposing raw `@Entity` objects containing sensitive columns or bidirectional loops?",
    "choices": [
      "JPA `Specification` cannot return `@Entity` classes",
      "Returning DTOs prevents leaking internal/sensitive fields (like `passwordHash` or internal cost) and avoids infinite JSON recursion on bidirectional relationships",
      "Jackson cannot serialize `@Entity` classes with `@Id`",
      "DTOs automatically bypass Spring Security filters"
    ],
    "answer": 1,
    "explainTh": "การแปลงเป็น DTO ก่อนส่งออกช่วย **ซ่อนฟิลด์ลับ** (เช่น รหัสผ่าน, ต้นทุนภายใน) และป้องกันปัญหา **Infinite Recursion** เวลา Entity มีความสัมพันธ์ไป-กลับ (`@OneToMany` / `@ManyToOne`)"
  },
  {
    "id": 38,
    "topic": "filtering",
    "difficulty": "tricky",
    "question": "In `OrderService`, if a non-admin authenticated user passes `?customerNumber=999` in the query string while their JWT has `customerNumber=103`, what happens if the service blindly appends `.and(hasCustomerNumber(103))` without checking?",
    "choices": [
      "The user sees customer 999's orders",
      "Spring Security throws `401 Unauthorized`",
      "Hibernate updates customer 999 to 103",
      "The SQL becomes `WHERE customerNumber = 999 AND customerNumber = 103`, which safely returns 0 rows (no leak of customer 999's data), or you can overwrite/reject with `403`"
    ],
    "answer": 3,
    "explainTh": "เมื่อต่อเงื่อนไขด้วย `AND customerNumber = 103` แม้ผู้ใช้พยายามส่ง `?customerNumber=999` เข้ามา ผล SQL จะเป็น `999 AND 103` ซึ่งไม่มีทางตรง ข้อมูลของคนอื่นจึง **ไม่รั่วไหล** (หรือจะเช็กแล้วโยน `403` ตั้งแต่ก่อน query ก็ได้)"
  },
  {
    "id": 39,
    "topic": "filtering",
    "difficulty": "easy",
    "question": "Why should a generic filtering endpoint NOT allow clients to pass arbitrary database column names and operators directly without whitelisting?",
    "choices": [
      "Because it lets attackers probe hidden/sensitive columns (e.g., sorting or filtering by `passwordHash` or `salary`) and trigger unexpected errors",
      "Because HTTP `GET` limits URLs to 1 parameter",
      "Because Spring Data JPA forbids more than 2 filters",
      "Because `CriteriaBuilder` only works on `String` columns"
    ],
    "answer": 0,
    "explainTh": "การเปิดให้กรองหรือเรียงตามชื่อคอลัมน์ใดก็ได้โดยไม่จำกัดสิทธิ์ อาจทำให้ผู้โจมตีเดา/ค้นหาข้อมูลลับที่ไม่ได้แสดงใน Response หรือทำให้ระบบพังจากชื่อฟิลด์มั่วได้"
  },
  {
    "id": 40,
    "topic": "filtering",
    "difficulty": "medium",
    "question": "Which `@RestControllerAdvice` handler converts invalid query param types (e.g., `?startDate=not-a-date`) into a clean `400 Bad Request` JSON response?",
    "choices": [
      "`@ExceptionHandler(NullPointerException.class)`",
      "`@ExceptionHandler(AuthenticationException.class)`",
      "`@ExceptionHandler(MethodArgumentTypeMismatchException.class)`",
      "`@ExceptionHandler(AccessDeniedException.class)`"
    ],
    "answer": 2,
    "explainTh": "เมื่อส่งค่า Query Param ผิด type (เช่น ส่งคำว่า `abc` เข้าฟิลด์ `LocalDate` หรือ `Integer`) Spring MVC จะโยน `MethodArgumentTypeMismatchException` จึงดักแปลงเป็น JSON `400 Bad Request` ได้"
  },
  {
    "id": 41,
    "topic": "specification",
    "difficulty": "easy",
    "question": "Which Spring Data JPA interface must a repository extend in order to call `findAll(Specification<T> spec, Pageable pageable)`?",
    "choices": [
      "`CrudRepository<T, ID>`",
      "`PagingAndSortingRepository<T, ID>`",
      "`QueryByExampleExecutor<T>`",
      "`JpaSpecificationExecutor<T>`"
    ],
    "answer": 3,
    "explainTh": "Repository ต้อง `extends JpaRepository<T, ID>, JpaSpecificationExecutor<T>` จึงจะมีเมธอดรับ `Specification<T>` (เช่น `findAll(spec, pageable)`, `count(spec)`, `exists(spec)`)"
  },
  {
    "id": 42,
    "topic": "specification",
    "difficulty": "easy",
    "question": "What are the three parameters of the single abstract method `toPredicate(...)` in `Specification<T>`?",
    "choices": [
      "`(EntityManager em, Pageable page, Sort sort)`",
      "`(Root<T> root, CriteriaQuery<?> query, CriteriaBuilder criteriaBuilder)`",
      "`(Specification<T> left, Specification<T> right, CriteriaBuilder cb)`",
      "`(HttpServletRequest req, CriteriaQuery<?> query, Root<T> root)`"
    ],
    "answer": 1,
    "explainTh": "`Specification<T>` เป็น Functional Interface ที่มีเมธอดเดียวคือ `toPredicate(Root<T> root, CriteriaQuery<?> query, CriteriaBuilder cb)` ซึ่งเขียนเป็น Lambda `(root, query, cb) -> ...` ได้ทันที"
  },
  {
    "id": 43,
    "topic": "specification",
    "difficulty": "medium",
    "question": "In `root.get(\"buyPrice\")`, what does `\"buyPrice\"` refer to?",
    "choices": [
      "The physical database column name (even if different from the Java field name)",
      "The HTTP query parameter name",
      "The Java field name on the `@Entity` class (not the SQL column name)",
      "The database table alias"
    ],
    "answer": 2,
    "explainTh": "**จุดหลอกยอดฮิต!** `root.get(\"...\")` อ้างถึง **ชื่อฟิลด์ในคลาส Java `@Entity`** (เช่น `msrp` หรือ `buyPrice`) ไม่ใช่ชื่อคอลัมน์ใน SQL (เช่น `MSRP`) หากใส่ชื่อคอลัมน์ SQL ที่ไม่ตรงกับชื่อฟิลด์ Java จะพังทันที"
  },
  {
    "id": 44,
    "topic": "specification",
    "difficulty": "easy",
    "question": "In `Specification<T>`, what is the primary responsibility of `CriteriaBuilder` (`cb`)?",
    "choices": [
      "Creating `Predicate` and `Expression` objects such as `cb.equal`, `cb.like`, `cb.between`, `cb.and`, `cb.or`, and `cb.lower`",
      "Executing the final SQL statement against JDBC",
      "Managing HTTP session cookies",
      "Converting JSON requests to DTOs"
    ],
    "answer": 0,
    "explainTh": "`CriteriaBuilder` (`cb`) ทำหน้าที่เป็นโรงงานสร้างเงื่อนไข (Predicate) และฟังก์ชัน SQL เช่น `equal`, `like`, `lower`, `between`, `greaterThanOrEqualTo`, `and`, `or`"
  },
  {
    "id": 45,
    "topic": "specification",
    "difficulty": "tricky",
    "question": "In Spring Data JPA 4.x (used in Spring Boot 4), what happens if you call `Specification.allOf(hasKeyword(null), priceBetween(min, max))` where `hasKeyword(null)` returns `null`?",
    "choices": [
      "It throws `IllegalArgumentException: Other specification must not be null`",
      "It safely ignores the `null` specification",
      "It returns an empty `Page`",
      "It generates `WHERE 1 = 0`"
    ],
    "answer": 0,
    "explainTh": "**จุดระวังสำคัญของ Spring Boot 4 / Spring Data JPA 4!** เมธอด `Specification.allOf(...)` / `spec.and(null)` จะตรวจ `Assert.notNull` ถ้ามีตัวใดตัวหนึ่งเป็น `null` จะโยน `IllegalArgumentException` ทันที ต้องกรอง `null` ออกก่อนด้วย `Stream.of(...).filter(Objects::nonNull).reduce(Specification.unrestricted(), Specification::and)`"
  },
  {
    "id": 46,
    "topic": "specification",
    "difficulty": "medium",
    "question": "In Spring Data JPA 4.x, which factory method returns a no-op `Specification<T>` (replacing the deprecated `Specification.where(null)`)?",
    "choices": [
      "`Specification.empty()`",
      "`Specification.alwaysTrue()`",
      "`Specification.unrestricted()`",
      "`Specification.none()`"
    ],
    "answer": 2,
    "explainTh": "ใน Spring Data JPA เวอร์ชันใหม่ `Specification.where(null)` ถูก deprecate/ถอดออก และใช้ `Specification.unrestricted()` แทนสำหรับเงื่อนไขเริ่มต้นที่ไม่มีข้อจำกัด (`WHERE` ว่าง)"
  },
  {
    "id": 47,
    "topic": "specification",
    "difficulty": "medium",
    "question": "What does returning `null` directly from the lambda `(root, query, cb) -> null` inside a `Specification<T>` mean to Spring Data JPA?",
    "choices": [
      "Throw a `NullPointerException`",
      "No `Predicate` is added for this `Specification` (match all / skip condition)",
      "Generate `WHERE NULL = NULL` (match nothing)",
      "Delete all rows from the table"
    ],
    "answer": 1,
    "explainTh": "ถ้า `toPredicate(...)` คืนค่า `null` Spring Data JPA จะถือว่าไม่มีเงื่อนไข `Predicate` สำหรับส่วนนี้ (ข้ามเงื่อนไขนี้ไป ไม่ถือเป็น error)"
  },
  {
    "id": 48,
    "topic": "specification",
    "difficulty": "medium",
    "question": "Look at `OrderSpecifications`:\n```java\nreturn (root, query, cb) -> cb.equal(\n    cb.lower(root.join(\"customer\").get(\"country\")),\n    country.trim().toLowerCase()\n);\n```\nWhat SQL join type does `root.join(\"customer\")` generate by default?",
    "choices": [
      "`LEFT OUTER JOIN`",
      "`CROSS JOIN`",
      "`RIGHT JOIN`",
      "`INNER JOIN`"
    ],
    "answer": 3,
    "explainTh": "`root.join(\"customer\")` จะสร้าง **`INNER JOIN`** โดยค่าเริ่มต้น หากต้องการ `LEFT OUTER JOIN` (เช่น เก็บแถวแม่ไว้แม้ไม่มีลูก) ต้องระบุ `root.join(\"customer\", JoinType.LEFT)`"
  },
  {
    "id": 49,
    "topic": "specification",
    "difficulty": "tricky",
    "question": "What happens if you use `root.fetch(\"customer\", JoinType.LEFT)` unconditionally inside a `Specification` passed to `findAll(spec, pageable)`?",
    "choices": [
      "It speeds up both the data query and the `COUNT(*)` query",
      "It automatically removes duplicates",
      "Hibernate throws `QueryException` (`query specified join fetching, but the owner of the fetched association was not present in the select list`) during the `COUNT(*)` query unless you check `query.getResultType()` first",
      "`fetch` turns the query into a `DELETE` statement"
    ],
    "answer": 2,
    "explainTh": "เวลา `findAll(spec, pageable)` ทำงาน Hibernate จะรัน `SELECT COUNT(*)` ด้วย ถ้าเราสั่ง `root.fetch(...)` โดยไม่เช็ก `if (Long.class != query.getResultType() && long.class != query.getResultType())` ตัว `COUNT(*)` จะพังทันทีเพราะ select list เป็น `count`, ไม่ใช่ Entity!"
  },
  {
    "id": 50,
    "topic": "specification",
    "difficulty": "tricky",
    "question": "When joining a `@OneToMany` collection in a `Specification` (e.g., finding `Order`s that contain a specific `Product`), how do you prevent the same `Order` from appearing multiple times in the result?",
    "choices": [
      "Call `query.distinct(true)`",
      "Call `cb.unique()`",
      "Use `root.get(\"orderDetails\").distinct()`",
      "Disable pagination"
    ],
    "answer": 0,
    "explainTh": "การ Join จาก 1 ไป หลาย (`@OneToMany`) จะทำให้แถวแม่ซ้ำตามจำนวนแถวลูกที่ตรงเงื่อนไข ต้องสั่ง `query.distinct(true)` บน `CriteriaQuery` เพื่อตัดแถวแม่ที่ซ้ำออก"
  },
  {
    "id": 51,
    "topic": "specification",
    "difficulty": "medium",
    "question": "Which `Specification` expression checks `WHERE (lower(productName) LIKE :p OR lower(productDescription) LIKE :p) AND buyPrice >= :min`?",
    "choices": [
      "`hasKeyword(kw).or(minPrice(min))`",
      "`Specification.anyOf(hasKeyword(kw), minPrice(min))`",
      "`cb.or(hasKeyword(kw), minPrice(min))`",
      "`hasKeyword(kw).and(minPrice(min))` where `hasKeyword` uses `cb.or(cb.like(...), cb.like(...))`"
    ],
    "answer": 3,
    "explainTh": "เงื่อนไข `(A OR B)` อยู่ใน `hasKeyword` ด้วย `cb.or(...)` แล้วค่อยนำมาเชื่อมกับ `minPrice` ด้วย `.and(...)` จึงจะได้ `(A OR B) AND C` ถูกต้องตามลำดับวงเล็บ"
  },
  {
    "id": 52,
    "topic": "specification",
    "difficulty": "easy",
    "question": "Which `CriteriaBuilder` method generates a `WHERE column IS NULL` predicate?",
    "choices": [
      "`cb.equal(root.get(\"shippedDate\"), null)`",
      "`cb.isNull(root.get(\"shippedDate\"))`",
      "`cb.isEmpty(root.get(\"shippedDate\"))`",
      "`root.get(\"shippedDate\").isNullPredicate()`"
    ],
    "answer": 1,
    "explainTh": "ใน SQL ค่า `NULL` เทียบด้วย `= NULL` ไม่ได้ ต้องใช้ `IS NULL` ซึ่งใน Criteria API คือ `cb.isNull(root.get(\"...\"))` (และ `cb.isNotNull(...)` สำหรับ `IS NOT NULL`)"
  },
  {
    "id": 53,
    "topic": "specification",
    "difficulty": "medium",
    "question": "Look at this code:\n```java\nList<String> statuses = List.of();\nreturn (root, query, cb) -> root.get(\"status\").in(statuses);\n```\nWhy should you guard `if (statuses == null || statuses.isEmpty()) return null;` BEFORE returning `.in(statuses)`?",
    "choices": [
      "`.in(List.of())` selects every row in the table",
      "An empty `IN ()` clause can cause invalid SQL syntax errors on some databases or unintentionally match 0 rows when no filter was meant",
      "`.in(...)` only accepts `Integer` lists",
      "`List.of()` is mutable"
    ],
    "answer": 1,
    "explainTh": "ถ้าปล่อย list ว่างเข้า `.in(emptyList)` บาง DB (เช่น MySQL) จะเกิด SQL syntax error `IN ()` หรือไม่คืนแถวเลย แทนที่จะข้ามตัวกรองเมื่อผู้ใช้ไม่เลือก status ใด ๆ"
  },
  {
    "id": 54,
    "topic": "specification",
    "difficulty": "medium",
    "question": "What does `cb.conjunction()` represent vs `cb.disjunction()`?",
    "choices": [
      "`conjunction()` is always FALSE (`1=0`); `disjunction()` is always TRUE (`1=1`)",
      "They are aliases for `cb.and()` and `cb.not()`",
      "`conjunction()` creates an `INNER JOIN`; `disjunction()` creates a `LEFT JOIN`",
      "`conjunction()` is an empty `AND` (always TRUE / match all); `disjunction()` is an empty `OR` (always FALSE / match none)"
    ],
    "answer": 3,
    "explainTh": "`cb.conjunction()` = จริงเสมอ (neutral element ของ `AND`), ส่วน `cb.disjunction()` = เท็จเสมอ (neutral element ของ `OR` — ใช้เวลาต้องการให้เงื่อนไขเป็นเท็จ เช่น `statuses` ว่างในบางบริบท)"
  },
  {
    "id": 55,
    "topic": "specification",
    "difficulty": "easy",
    "question": "Which method on `JpaSpecificationExecutor<Product>` returns the count of matching entities WITHOUT fetching the entities themselves?",
    "choices": [
      "`repository.count(spec)`",
      "`repository.size(spec)`",
      "`repository.findAll(spec).size()`",
      "`repository.exists(spec)`"
    ],
    "answer": 0,
    "explainTh": "`repository.count(spec)` ยิง `SELECT COUNT(*)` ตรง ๆ โดยไม่ดึงแถวข้อมูลขึ้นมา ส่วน `findAll(spec).size()` จะดึงข้อมูลทุกแถวเข้า Memory ก่อนแล้วค่อยนับซึ่งเปลืองมาก"
  },
  {
    "id": 56,
    "topic": "specification",
    "difficulty": "medium",
    "question": "How do you invert an existing `Specification<Product> spec` (i.e., `NOT (...)`) in Spring Data JPA?",
    "choices": [
      "`spec.negate()`",
      "`!spec`",
      "`Specification.not(spec)`",
      "`spec.opposite()`"
    ],
    "answer": 2,
    "explainTh": "ใช้ `Specification.not(spec)` เพื่อกลับเงื่อนไขเป็น `NOT (...)` ได้ทันที (ช่วยให้ Reuse Specification เดิมซ้ำได้ง่าย)"
  },
  {
    "id": 57,
    "topic": "specification",
    "difficulty": "tricky",
    "question": "If you call `root.join(\"customer\")` twice inside two separate `Specification` objects that get combined with `.and(...)`, what SQL does Hibernate generate?",
    "choices": [
      "It automatically merges them into 1 join always",
      "It converts both into `CROSS JOIN`",
      "It throws `DuplicateMappingException`",
      "It can generate TWO separate `JOIN customers` clauses in SQL, unless you reuse the same `Join` or access the path cleanly"
    ],
    "answer": 3,
    "explainTh": "การเรียก `root.join(\"customer\")` ใน 2 Specification แยกกันจะทำให้ Hibernate สร้าง `JOIN customers` ซ้ำ 2 รอบใน SQL ได้ (ถ้าเป็น `@ManyToOne` อย่าง `customer` การใช้ `root.get(\"customer\").get(\"country\")` หรือเช็ก `root.getJoins()` จะช่วยเลี่ยง join ซ้ำได้)"
  },
  {
    "id": 58,
    "topic": "specification",
    "difficulty": "medium",
    "question": "What is a major advantage of `Specification` over a `@Query` string with `:param IS NULL OR ...` in JPQL?",
    "choices": [
      "JPQL `:param IS NULL` doesn't support `String` parameters",
      "With `Specification`, unused `null` filters are completely omitted from the SQL `WHERE` clause (giving cleaner SQL and better index usage), and predicates are reusable & composable",
      "`Specification` automatically caches results in Redis",
      "`Specification` does not require `@Entity` classes"
    ],
    "answer": 1,
    "explainTh": "ท่า `:param IS NULL OR col = :param` ใน `@Query` ทำให้ SQL ยาวและบาง DB วางแผนใช้ Index ได้แย่ลง แต่ `Specification` จะใส่เฉพาะเงื่อนไขที่ส่งมาจริงลงใน `WHERE` เท่านั้น แถมยังนำไปประกอบซ้ำได้"
  },
  {
    "id": 59,
    "topic": "specification",
    "difficulty": "easy",
    "question": "Which `CriteriaBuilder` predicate matches `WHERE buyPrice BETWEEN :min AND :max` (inclusive of both endpoints)?",
    "choices": [
      "`cb.range(root.get(\"buyPrice\"), min, max)`",
      "`cb.inRange(root.get(\"buyPrice\"), min, max)`",
      "`cb.between(root.get(\"buyPrice\"), min, max)`",
      "`cb.greaterThan(root.get(\"buyPrice\"), min)`"
    ],
    "answer": 2,
    "explainTh": "`cb.between(path, min, max)` สร้างเงื่อนไข SQL `BETWEEN min AND max` (รวมขอบทั้ง `min` และ `max`)"
  },
  {
    "id": 60,
    "topic": "specification",
    "difficulty": "medium",
    "question": "In `JpaSpecificationExecutor<T>`, what does `findOne(Specification<T> spec)` return and when does it throw an exception?",
    "choices": [
      "Returns `Optional<T>`; throws `IncorrectResultSizeDataAccessException` if MORE than 1 row matches",
      "Returns `T`; throws `NullPointerException` if 0 rows match",
      "Returns `List<T>`; never throws",
      "Returns `T`; always picks the first row if multiple match"
    ],
    "answer": 0,
    "explainTh": "`findOne(spec)` คืนค่า `Optional<T>` (ถ้าไม่เจอจะได้ `Optional.empty()`) แต่ถ้าเงื่อนไข `spec` ดันเจอมากกว่า 1 แถวจะโยน `IncorrectResultSizeDataAccessException`"
  },
  {
    "id": 61,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "Which question best defines **Authentication** as opposed to **Authorization**?",
    "choices": [
      "\"Who are you, and can you prove your identity?\"",
      "\"What resources and actions are you permitted to access?\"",
      "\"How many pages of results can you fetch?\"",
      "\"Which database schema stores your orders?\""
    ],
    "answer": 0,
    "explainTh": "**Authentication** คือการยืนยันตัวตนว่า \"คุณคือใคร\" (เช่น ล็อกอินหรือตรวจลายเซ็น JWT) ส่วน **Authorization** คือการตรวจสิทธิ์ว่า \"คุณทำอะไรได้บ้าง\""
  },
  {
    "id": 62,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "A client sends a request to a protected endpoint WITHOUT an `Authorization` header (or with an expired/tampered JWT). Which HTTP status code should the Resource Server return?",
    "choices": [
      "`400 Bad Request`",
      "`403 Forbidden`",
      "`401 Unauthorized`",
      "`404 Not Found`"
    ],
    "answer": 2,
    "explainTh": "เมื่อยังไม่ยืนยันตัวตน (ไม่มี Token, Token หมดอายุ, หรือ Token ลายเซ็นผิด) ต้องคืน **`401 Unauthorized`** (ชื่อมาตรฐาน HTTP เขียนว่า Unauthorized แต่ความหมายจริงคือ Unauthenticated)"
  },
  {
    "id": 63,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "What are the three dot-separated parts of a standard signed JWT (`xxxxx.yyyyy.zzzzz`)?",
    "choices": [
      "Username, Password, Salt",
      "Header, Payload, Signature",
      "Public Key, Private Key, Certificate",
      "Issuer, Audience, Expiration"
    ],
    "answer": 1,
    "explainTh": "JWT 1 ก้อนประกอบด้วย 3 ส่วนคั่นด้วยจุด: **Header** (บอก `alg`, `typ`, `kid`), **Payload** (เก็บ Claims เช่น `sub`, `roles`, `exp`), และ **Signature** (ลายเซ็นกันปลอมแปลง)"
  },
  {
    "id": 64,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Why must you NEVER put sensitive secrets (such as a user's plaintext password or credit card PIN) inside a standard signed JWT (JWS) payload?",
    "choices": [
      "Because JWT payloads have a 16-byte maximum size",
      "Because `RS256` rejects JSON payloads containing numbers",
      "Because Spring Security automatically deletes the payload after parsing",
      "Because Header and Payload are only **Base64URL-encoded**, NOT encrypted — anyone who intercepts the token can decode and read them"
    ],
    "answer": 3,
    "explainTh": "JWS (JWT แบบเซ็นชื่อทั่วไป) **ไม่ได้เข้ารหัสความลับ** แค่ encode เป็น Base64URL เท่านั้น ใครจับ Token ได้ก็ถอดอ่าน Payload ได้ทันที จึงห้ามใส่รหัสผ่านหรือความลับลงใน Payload"
  },
  {
    "id": 65,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "In **RS256 (RSA + SHA-256)** asymmetric JWT signing, which key signs the token and which key verifies it?",
    "choices": [
      "Public Key signs at the Auth Server; Private Key verifies at the Resource Server",
      "The same shared secret string signs and verifies at both servers",
      "Private Key signs at the Auth Server; Public Key verifies at the Resource Server",
      "The client's browser password signs and verifies the token"
    ],
    "answer": 2,
    "explainTh": "**RS256 เป็น Asymmetric Cryptography:** ฝั่ง Auth Server เก็บ **Private Key** ไว้เซ็นออก Token เพียงคนเดียว ส่วน Resource Server ใช้แค่ **Public Key** มาตรวจสอบลายเซ็น (แม้ Public Key หลุด คนอื่นก็ปลอม Token ไม่ได้)"
  },
  {
    "id": 66,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "What is the key architectural advantage of **RS256** over **HS256** when separating an Auth Server from multiple Resource Servers?",
    "choices": [
      "Resource Servers only receive the **Public Key** (so they can verify tokens without ever possessing the signing key needed to forge tokens)",
      "RS256 tokens are shorter in byte length than HS256 tokens",
      "RS256 does not require checking token expiration (`exp`)",
      "HS256 cannot carry custom claims like `roles`"
    ],
    "answer": 0,
    "explainTh": "ถ้าใช้ HS256 (Symmetric) ทุก Resource Server ต้องถือ Secret Key เดียวกันหมด (ถ้าหลุด 1 เครื่อง = ปลอม Token ได้ทั้งระบบ) แต่ RS256 แจกแค่ Public Key ให้ Resource Server ใช้ตรวจอย่างเดียว ออก Token เองไม่ได้"
  },
  {
    "id": 67,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "Which standard JWT claim identifies the principal (user ID or username) who is the subject of the token?",
    "choices": [
      "`iss`",
      "`aud`",
      "`jti`",
      "`sub`"
    ],
    "answer": 3,
    "explainTh": "`sub` (**Subject**) คือตัวระบุเจ้าของ Token (มักเก็บ `username` หรือ `userId`) และ Spring Security จะใช้ค่านี้เป็น `jwt.getSubject()` / `auth.getName()` โดยอัตโนมัติ"
  },
  {
    "id": 68,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Which pair of JWT claims represent the **Issuer** (who created the token) and the **Intended Recipient** (which API/service the token is meant for)?",
    "choices": [
      "`sub` and `exp`",
      "`iss` and `aud`",
      "`iat` and `nbf`",
      "`kid` and `alg`"
    ],
    "answer": 1,
    "explainTh": "`iss` (**Issuer**) คือผู้ออก Token (เช่น Auth Server URL), ส่วน `aud` (**Audience**) คือระบบปลายทางที่อนุญาตให้นำ Token นี้ไปใช้ (เช่น `int261-api`)"
  },
  {
    "id": 69,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "In Spring Security's `NimbusJwtDecoder`, what happens automatically when a JWT contains an `exp` claim whose timestamp is in the past (beyond clock skew)?",
    "choices": [
      "The token is accepted if the signature is valid",
      "`JwtTimestampValidator` rejects the token, causing a `401 Unauthorized` response",
      "The Resource Server silently refreshes the token",
      "Spring returns `403 Forbidden`"
    ],
    "answer": 1,
    "explainTh": "`NimbusJwtDecoder` มี `JwtTimestampValidator` ตรวจ `exp` (Expiration) และ `nbf` (Not Before) ให้อัตโนมัติ ถ้าหมดอายุแล้วจะโยน `JwtValidationException` -> `401 Unauthorized`"
  },
  {
    "id": 70,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "What is the purpose of the `kid` (Key ID) field in the JWT Header?",
    "choices": [
      "It stores the user's primary key ID from the database",
      "It encrypts the `exp` claim",
      "It specifies the hash algorithm for password encoding",
      "It tells the Resource Server which Public Key (in a JWKS key set) to use for verifying the signature, enabling safe key rotation"
    ],
    "answer": 3,
    "explainTh": "`kid` (**Key ID**) ใน JWT Header ใช้ระบุรหัสกุญแจ เผื่อ Auth Server มีการหมุนเปลี่ยนคีย์ (Key Rotation) หลายตัวใน JWKS Endpoint ตัว Resource Server จะได้เลือก Public Key ที่ตรงกันมาตรวจได้ถูกตัว"
  },
  {
    "id": 71,
    "topic": "authentication",
    "difficulty": "tricky",
    "question": "Why should a Resource Server explicitly restrict accepted signature algorithms (e.g., `spring.security.oauth2.resourceserver.jwt.jws-algorithms=RS256`)?",
    "choices": [
      "To mitigate algorithm-confusion / `alg: none` attacks where an attacker alters the header algorithm (e.g., trying to use a public key as an HS256 secret)",
      "To allow unsigned tokens with `\"alg\": \"none\"`",
      "Because `RS256` tokens cannot be verified without setting this property",
      "To disable `exp` validation"
    ],
    "answer": 0,
    "explainTh": "การล็อก `jws-algorithms=RS256` ป้องกันการโจมตีแบบเปลี่ยน `alg` ใน Header เป็น `none` หรือสลับเป็น `HS256` แล้วเอา Public Key มาใช้เซ็นปลอมเป็น Secret"
  },
  {
    "id": 72,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Why does `auth-server` (in this course) include a `type` claim (`ACCESS_TOKEN` vs `REFRESH_TOKEN`) and check it before issuing new tokens?",
    "choices": [
      "Because `REFRESH_TOKEN` uses `HS256` while `ACCESS_TOKEN` uses `RS256`",
      "Because JWT requires a `type` claim by RFC 7519",
      "So a long-lived `REFRESH_TOKEN` cannot be accepted as an `ACCESS_TOKEN` (and an `ACCESS_TOKEN` cannot be misused on the refresh endpoint)",
      "To compress the JSON payload"
    ],
    "answer": 2,
    "explainTh": "Access Token มีอายุสั้นใช้เรียก API ส่วน Refresh Token มีอายุยาวใช้ขอ Access Token ใหม่เท่านั้น จึงต้องแยก `type` (หรือ scope) ชัดเจนเพื่อไม่ให้เอา Token สลับหน้าที่กันได้"
  },
  {
    "id": 73,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "When storing user passwords in an authentication database, which approach is secure and standard in Spring Security?",
    "choices": [
      "AES encryption so the admin can decrypt forgotten passwords",
      "Plain SHA-256 without salt",
      "Base64 encoding",
      "Adaptive slow one-way password hashing with automatic per-user random salt, such as **Argon2** or **BCrypt**"
    ],
    "answer": 3,
    "explainTh": "รหัสผ่านต้องเก็บแบบ **One-way Hashing ที่ช้าและใส่ Salt เฉพาะตัว** เช่น **Argon2** (`Argon2PasswordEncoder` ที่ใช้ใน `auth-server` ของคลาส) หรือ **BCrypt** เพื่อกัน Rainbow Table และ Brute-force"
  },
  {
    "id": 74,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Why can you NOT verify a BCrypt/Argon2 password by hashing the login input again and comparing with `.equals()`?",
    "choices": [
      "Because BCrypt/Argon2 is reversible encryption",
      "Because BCrypt/Argon2 embeds a **random salt** into each hash, so hashing the same password twice yields different strings; you must use `passwordEncoder.matches(rawPassword, storedHash)`",
      "Because Spring Security deletes the salt after saving",
      "Because `.equals()` only compares the first 8 characters"
    ],
    "answer": 1,
    "explainTh": "BCrypt และ Argon2 สุ่ม Salt ใหม่ทุกครั้งที่ `encode()` ผลลัพธ์จึงไม่ซ้ำกัน! ตอนตรวจล็อกอินจึงต้องใช้ `passwordEncoder.matches(rawPassword, storedHash)` เพื่อให้มันดึง Salt จาก hash เดิมมาคำนวณเทียบให้"
  },
  {
    "id": 75,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "In Spring Security's username/password login flow (`DaoAuthenticationProvider`), which interface loads the user record (username, hashed password, authorities, enabled flags) from your database?",
    "choices": [
      "`JwtDecoder`",
      "`SecurityFilterChain`",
      "`UserDetailsService` (`loadUserByUsername`)",
      "`AccessDeniedHandler`"
    ],
    "answer": 2,
    "explainTh": "`DaoAuthenticationProvider` จะเรียก `UserDetailsService.loadUserByUsername(username)` เพื่อดึง `UserDetails` จากฐานข้อมูลมาตรวจรหัสผ่านกับ `PasswordEncoder` และตรวจสถานะบัญชี"
  },
  {
    "id": 76,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "In `AuthService.java`, why is `UsernamePasswordAuthenticationToken.unauthenticated(username, password)` passed to `authenticationManager.authenticate(...)`?",
    "choices": [
      "To create an unauthenticated credentials token (`authenticated = false`) for `AuthenticationManager` to verify and return a fully authenticated `Authentication` containing `UserDetails`",
      "To skip password checking",
      "To log the user out immediately",
      "To encode the password into Argon2"
    ],
    "answer": 0,
    "explainTh": "`UsernamePasswordAuthenticationToken.unauthenticated(user, pass)` เป็นแค่กล่องห่อข้อมูลดิบก่อนตรวจ (`isAuthenticated() == false`) จากนั้น `AuthenticationManager` จะตรวจสอบแล้วคืน Token ที่ `isAuthenticated() == true` พร้อม `UserDetails` กลับมา"
  },
  {
    "id": 77,
    "topic": "authentication",
    "difficulty": "easy",
    "question": "How must a client attach a JWT in an HTTP request header for Spring Boot's OAuth2 Resource Server to recognize it?",
    "choices": [
      "`Authorization: Bearer <token>`",
      "`X-Auth-Token: <token>`",
      "`Cookie: JWT=<token>`",
      "`Authorization: Basic <token>`"
    ],
    "answer": 0,
    "explainTh": "มาตรฐาน OAuth2 Bearer Token (RFC 6750) และ `BearerTokenAuthenticationFilter` ของ Spring Security อ่านจาก Header: `Authorization: Bearer <token>` (มีคำว่า `Bearer ` เว้นวรรค 1 ช่องนำหน้า)"
  },
  {
    "id": 78,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Compare configuring `spring.security.oauth2.resourceserver.jwt.public-key-location=classpath:public.pem` vs `jwk-set-uri=http://.../jwks`. Which is true?",
    "choices": [
      "`public-key-location` requires the Auth Server to be online at runtime, whereas `jwk-set-uri` works completely offline",
      "Both require putting the Private Key inside `src/main/resources`",
      "`public-key-location` verifies tokens locally using a static PEM file (no Auth Server HTTP call needed), whereas `jwk-set-uri` fetches public keys from an Auth Server JWKS endpoint",
      "`jwk-set-uri` only supports HS256"
    ],
    "answer": 2,
    "explainTh": "ตอนสอบจริงอาจารย์ไม่ให้รัน Auth Server แต่แจก Public Key มาให้ ดังนั้น `public-key-location` (หรือ `NimbusJwtDecoder.withPublicKey(...)`) จึงตรวจ Token ได้แบบ Local ทันทีโดยไม่ต้องยิงไปหา Auth Server เหมือน `jwk-set-uri`"
  },
  {
    "id": 79,
    "topic": "authentication",
    "difficulty": "tricky",
    "question": "What happens in Spring Boot if `spring-boot-starter-security-oauth2-resource-server` is configured with `.oauth2ResourceServer(o -> o.jwt(...))` in `SecurityConfig`, but you forget to provide BOTH `public-key-location`/`jwk-set-uri` AND a `JwtDecoder` `@Bean`?",
    "choices": [
      "Spring Boot silently disables JWT verification and permits all requests",
      "The application fails to start (`UnsatisfiedDependencyException` / missing `JwtDecoder` bean)",
      "Spring generates a random key pair on startup to accept all tokens",
      "Spring falls back to HTTP Basic auth"
    ],
    "answer": 1,
    "explainTh": "ถ้าเปิด `.oauth2ResourceServer(o -> o.jwt(...))` แต่ไม่มีทั้ง property (`public-key-location` / `jwk-set-uri` / `issuer-uri`) และไม่มี `@Bean JwtDecoder` ตัวแอปจะ **สตาร์ทไม่ติด** ทันที"
  },
  {
    "id": 80,
    "topic": "authentication",
    "difficulty": "medium",
    "question": "Which JWT format does `NimbusJwtDecoder.withPublicKey(RSAPublicKey)` expect for decoding an `RS256` public key?",
    "choices": [
      "A `PKCS#8` Private Key",
      "A symmetric AES-256 key",
      "A plain MD5 hash string",
      "A `java.security.interfaces.RSAPublicKey` (typically loaded from an X.509 `-----BEGIN PUBLIC KEY-----` PEM or parsed from a public JWK)"
    ],
    "answer": 3,
    "explainTh": "`NimbusJwtDecoder.withPublicKey(rsaPublicKey)` รับ `RSAPublicKey` (ซึ่งได้จาก X.509 Public Key PEM `-----BEGIN PUBLIC KEY-----` หรือ `RSAKey.parse(jwkJson).toRSAPublicKey()`)"
  },
  {
    "id": 81,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "A user presents a **valid, unexpired** RS256 JWT with `roles: [\"USER\"]`, and requests `GET /api/products/admin-only` which requires `hasRole(\"ADMIN\")`. Which HTTP status is returned?",
    "choices": [
      "`401 Unauthorized`",
      "`404 Not Found`",
      "`403 Forbidden`",
      "`405 Method Not Allowed`"
    ],
    "answer": 2,
    "explainTh": "Token ถูกต้อง = **ผ่าน Authentication แล้ว** แต่สิทธิ์ไม่พอสำหรับเส้นทางนั้น = ไม่ผ่าน Authorization จึงต้องตอบ **`403 Forbidden`**"
  },
  {
    "id": 82,
    "topic": "authorization",
    "difficulty": "tricky",
    "question": "What is the exact difference between `.hasRole(\"ADMIN\")` and `.hasAuthority(\"ADMIN\")` in Spring Security?",
    "choices": [
      "`.hasRole(\"ADMIN\")` automatically prepends `\"ROLE_\"` and checks for `\"ROLE_ADMIN\"`, whereas `.hasAuthority(\"ADMIN\")` checks for the exact string `\"ADMIN\"`",
      "They are identical aliases",
      "`.hasAuthority(\"ADMIN\")` automatically prepends `\"ROLE_\"`",
      "`.hasRole(...)` only works in `@PreAuthorize`, never in `SecurityFilterChain`"
    ],
    "answer": 0,
    "explainTh": "**ออกสอบบ่อยมาก!** `.hasRole(\"ADMIN\")` จะแอบเติม `ROLE_` ข้างหน้าแล้วไปหา `\"ROLE_ADMIN\"` ใน `GrantedAuthority` ส่วน `.hasAuthority(\"ADMIN\")` เช็กคำนั้นตรง ๆ ไม่เติม `ROLE_` ให้"
  },
  {
    "id": 83,
    "topic": "authorization",
    "difficulty": "tricky",
    "question": "Suppose your `JwtAuthenticationConverter` creates `new SimpleGrantedAuthority(\"ADMIN\")` (WITHOUT the `ROLE_` prefix), and `SecurityConfig` has `.requestMatchers(\"/admin/**\").hasRole(\"ADMIN\")`. What happens when an ADMIN calls `/admin/stats`?",
    "choices": [
      "200 OK — Spring matches `ADMIN` automatically",
      "500 Internal Server Error",
      "401 Unauthorized",
      "403 Forbidden — because `hasRole(\"ADMIN\")` looks for `ROLE_ADMIN`, not `ADMIN`"
    ],
    "answer": 3,
    "explainTh": "ถ้า Converter สร้างแค่ `\"ADMIN\"` (ไม่มี `ROLE_`) แล้วไปใช้ `.hasRole(\"ADMIN\")` จะโดน **`403 Forbidden`** ทันที! ต้องทำให้ตรงคู่: Converter เติม `ROLE_` + `hasRole`, หรือไม่เติม + `hasAuthority`"
  },
  {
    "id": 84,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "Look at this `SecurityFilterChain` configuration:\n```java\n.authorizeHttpRequests(auth -> auth\n    .requestMatchers(\"/api/products/**\").authenticated()\n    .requestMatchers(\"/api/products/admin-only\").hasRole(\"ADMIN\")\n    .anyRequest().denyAll()\n)\n```\nWhat happens when a `USER` (not `ADMIN`) requests `/api/products/admin-only`?",
    "choices": [
      "403 Forbidden because `hasRole(\"ADMIN\")` is stricter",
      "200 OK (allowed!) because Spring Security evaluates rules **top-to-bottom (first match wins)** and `/api/products/**` matched first!",
      "Spring Boot fails to start because rules overlap",
      "401 Unauthorized"
    ],
    "answer": 1,
    "explainTh": "**กฎเหล็กของลำดับ Rule:** Spring Security เช็กจาก **บนลงล่าง (First Match Wins)** ดังนั้น `/api/products/**` ที่กว้างกว่าอยู่บน จึงดักจับ `/api/products/admin-only` ไปแล้ว ทำให้ `USER` หลุดเข้าไปได้! ต้องเอาเส้นเฉพาะเจาะจงไว้บนเสมอ"
  },
  {
    "id": 85,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "Where MUST `.anyRequest().authenticated()` (or `.anyRequest().denyAll()`) be placed inside `.authorizeHttpRequests(...)`?",
    "choices": [
      "As the very first rule",
      "As the very last rule (after all specific `requestMatchers`)",
      "Right before `.permitAll()` rules",
      "Order does not matter in Spring Security 6/7"
    ],
    "answer": 1,
    "explainTh": "`.anyRequest()` ต้องอยู่ **บรรทัดสุดท้ายเสมอ** ถ้าวางไว้ก่อน `requestMatchers(...)` Spring Security จะโยน error ตอนสตาร์ทแอปทันที (`Can't configure requestMatchers after anyRequest`)"
  },
  {
    "id": 86,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "How do you allow anonymous `GET` requests to `/api/products/**` while requiring `ADMIN` role for `POST`, `PUT`, and `DELETE` on `/api/products/**`?",
    "choices": [
      "Call `.csrf(c -> c.permitGet())`",
      "Use `@GetMapping(public = true)` on the controller",
      "Set `spring.security.get-public=true`",
      "Put `.requestMatchers(HttpMethod.GET, \"/api/products/**\").permitAll()` and `.requestMatchers(\"/api/products/**\").hasRole(\"ADMIN\")`"
    ],
    "answer": 3,
    "explainTh": "ระบุ `HttpMethod` เฉพาะใน `requestMatchers(HttpMethod.GET, ...)` ได้เลย และวางกฎ `GET` ที่เฉพาะเจาะจงกว่าไว้เหนือกฎรวม `/api/products/**` ที่ต้องใช้ `hasRole(\"ADMIN\")`"
  },
  {
    "id": 87,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "By default (WITHOUT a custom `JwtAuthenticationConverter`), which JWT claims does Spring Boot's OAuth2 Resource Server extract into `GrantedAuthority` objects, and with what prefix?",
    "choices": [
      "Reads `scope` or `scp` claim with prefix `SCOPE_`",
      "Reads `roles` claim with prefix `ROLE_`",
      "Reads `authorities` claim without any prefix",
      "Reads `sub` claim as `ROLE_<username>`"
    ],
    "answer": 0,
    "explainTh": "ค่า Default ของ `JwtGrantedAuthoritiesConverter` ใน Spring Security จะอ่านเฉพาะ claim `scope` หรือ `scp` แล้วเติม prefix `SCOPE_` ให้ (เช่น `SCOPE_read`) จึงต้องเขียน `JwtAuthenticationConverter` เองเมื่อ Token ใช้ claim `roles` หรือ `authorities`"
  },
  {
    "id": 88,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "In `simple-api` from this course, the JWT payload contains `\"authorities\": [{\"role\": \"product:read\"}]`. Which Spring Security authorization check matches this setup without adding a `ROLE_` prefix?",
    "choices": [
      "`.hasRole(\"product:read\")`",
      "`.hasPermission(\"product:read\")`",
      "`.hasAuthority(\"product:read\")`",
      "`.isAuthenticated(\"product:read\")`"
    ],
    "answer": 2,
    "explainTh": "ใน `simple-api` อาจารย์เก็บสิทธิ์เป็น `\"product:read\"` (Permission-based) และใน Converter สร้าง `SimpleGrantedAuthority(\"product:read\")` ตรง ๆ จึงต้องใช้ `.hasAuthority(\"product:read\")`"
  },
  {
    "id": 89,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "Which annotation must be added to a `@Configuration` class to enable `@PreAuthorize` and `@PostAuthorize` annotations on controller or service methods?",
    "choices": [
      "`@EnableWebSecurity` alone is sufficient",
      "`@EnableResourceServer`",
      "`@EnableJpaRepositories`",
      "`@EnableMethodSecurity`"
    ],
    "answer": 3,
    "explainTh": "ต้องใส่ **`@EnableMethodSecurity`** (ใน Spring Security 6/7 แทน `@EnableGlobalMethodSecurity(prePostEnabled = true)` เดิม) เพื่อให้ `@PreAuthorize` / `@PostAuthorize` ทำงาน"
  },
  {
    "id": 90,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "When should `@PreAuthorize(\"hasRole('ADMIN') or hasAuthority('product:write')\")` be evaluated relative to the method body?",
    "choices": [
      "After the method runs and returns a value",
      "Before the method body executes — if the SpEL expression evaluates to `false`, the method body is never called and `AuthorizationDeniedException` (403) is thrown",
      "Only during `mvn test`",
      "Only if the method returns `void`"
    ],
    "answer": 1,
    "explainTh": "`@PreAuthorize` ตรวจเงื่อนไข SpEL **ก่อน** เข้าเมธอด ถ้าไม่ผ่านจะไม่รันโค้ดในเมธอด (ไม่แก้ DB แน่นอน) และโยน Access/Authorization Denied -> `403 Forbidden`"
  },
  {
    "id": 91,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "What is the key difference between `@PreAuthorize` and `@PostAuthorize`?",
    "choices": [
      "`@PostAuthorize` rolls back authentication after the response",
      "`@PostAuthorize` only works on `POST` endpoints",
      "`@PreAuthorize` checks before execution; `@PostAuthorize` runs the method first and can inspect the returned object via `returnObject` (e.g. `returnObject.owner == authentication.name`)",
      "`@PreAuthorize` cannot access method parameters"
    ],
    "answer": 2,
    "explainTh": "`@PostAuthorize` ยอมให้เมธอดทำงานก่อนเพื่อนำค่าที่คืนมาเช็กสิทธิ์ด้วยตัวแปร `returnObject` (เช่น ดูว่าข้อมูลที่ดึงมาจาก DB มี `owner` ตรงกับคนล็อกอินไหม — แต่ระวังอย่าใช้กับเมธอด `DELETE`/`UPDATE` เพราะข้อมูลถูกแก้ไปแล้วก่อนเช็ก!)"
  },
  {
    "id": 92,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "In `@PreAuthorize(\"#ownerUsername == authentication.name or hasRole('ADMIN')\")`, what does `#ownerUsername` refer to?",
    "choices": [
      "The method parameter named `ownerUsername`",
      "A database column named `ownerUsername`",
      "An HTTP cookie named `ownerUsername`",
      "An `application.properties` key"
    ],
    "answer": 0,
    "explainTh": "ใน SpEL ของ `@PreAuthorize` เครื่องหมาย `#ชื่อตัวแปร` ใช้ดึงค่าของ **Parameter** ในเมธอดนั้นมาเปรียบเทียบกับ `authentication.name` ได้เลย"
  },
  {
    "id": 93,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "What is the difference between `.permitAll()` and `.anonymous()` in `authorizeHttpRequests`?",
    "choices": [
      "`.permitAll()` allows everyone (both unauthenticated AND authenticated users with a valid JWT), whereas `.anonymous()` allows ONLY unauthenticated users (rejecting authenticated users!)",
      "They are completely identical",
      "`.anonymous()` permits `ADMIN` only",
      "`.permitAll()` requires an `ANONYMOUS` role inside the JWT"
    ],
    "answer": 0,
    "explainTh": "`.permitAll()` เข้าได้หมดทั้งคนยังไม่ล็อกอินและคนที่มี Token, แต่ `.anonymous()` เข้าได้ **เฉพาะคนที่ยังไม่ล็อกอิน** (ถ้ามี Token ส่งมาจะโดนปฏิเสธ! เช่น ใช้เฉพาะหน้า `/register`)"
  },
  {
    "id": 94,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "What is **Role-Based Access Control (RBAC)** vs **Permission/Authority-Based** authorization?",
    "choices": [
      "RBAC works only in H2 while Authority-based works only in MySQL",
      "RBAC uses asymmetric keys while Authority-based uses symmetric keys",
      "RBAC assigns coarse roles like `ADMIN` or `STAFF`; Authority/Permission-based checks fine-grained actions like `product:read` or `order:cancel`",
      "They are opposite terms for authentication"
    ],
    "answer": 2,
    "explainTh": "RBAC แบ่งตามตำแหน่ง/บทบาท (`ADMIN`, `USER`) ส่วน Authority/Permission-based แบ่งละเอียดตามการกระทำบนทรัพยากร (เช่น `product:read`, `customer:read` ใน `simple-api`)"
  },
  {
    "id": 95,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "Which rule correctly allows a user who holds EITHER `ROLE_ADMIN` OR `ROLE_MANAGER`?",
    "choices": [
      "`.hasRole(\"ADMIN,MANAGER\")`",
      "`.hasAnyRole(\"ADMIN\", \"MANAGER\")`",
      "`.hasAllRoles(\"ADMIN\", \"MANAGER\")`",
      "`.hasAuthority(\"ADMIN\").hasAuthority(\"MANAGER\")`"
    ],
    "answer": 1,
    "explainTh": "ใช้ `.hasAnyRole(\"ADMIN\", \"MANAGER\")` สำหรับเงื่อนไข OR ระหว่างหลาย Role (หรือ `.hasAnyAuthority(...)` สำหรับ Authority)"
  },
  {
    "id": 96,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "Why should the fallback rule at the end of `authorizeHttpRequests` be `.anyRequest().authenticated()` or `.anyRequest().denyAll()` instead of `.anyRequest().permitAll()`?",
    "choices": [
      "Because H2 Console requires `.denyAll()`",
      "Because Spring Boot throws a compile error on `.anyRequest().permitAll()`",
      "Because `.permitAll()` disables JPA Specifications",
      "Following the **Principle of Least Privilege (Fail-Closed)**: any newly added endpoint is protected by default rather than accidentally exposed publicly"
    ],
    "answer": 3,
    "explainTh": "ตามหลัก **Principle of Least Privilege / Fail-Closed** ควรล็อกปลายทางไว้เป็นค่าเริ่มต้น (`.authenticated()` หรือ `.denyAll()`) เพื่อไม่ให้เผลอเปิด API ใหม่ที่เพิ่งเพิ่มขึ้นมาสู่สาธารณะโดยไม่ตั้งใจ"
  },
  {
    "id": 97,
    "topic": "authorization",
    "difficulty": "tricky",
    "question": "Suppose `GET /api/orders` allows both `USER` and `ADMIN`, but `USER` may only see their own orders (`customerNumber` from JWT) while `ADMIN` sees all orders. Where is the cleanest place to enforce this **row-level (data-level) authorization**?",
    "choices": [
      "Inside `authorizeHttpRequests` URL matchers only",
      "Inside `application.properties`",
      "Inside `OrderService`, by checking `auth` authorities for `ROLE_ADMIN` and otherwise appending `.and(OrderSpecifications.hasCustomerNumber(jwtCustomerNo))`",
      "Inside `CorsConfiguration`"
    ],
    "answer": 2,
    "explainTh": "URL Matcher ดูได้แค่ Path/Method ไม่เห็นข้อมูลแต่ละแถวใน DB ดังนั้นการคุมสิทธิ์ระดับแถว (Row-level / Ownership Scoping) ต้องทำใน **Service** โดยนำ `customerNumber` หรือ `sub` จาก JWT มาต่อเข้า `Specification` สำหรับคนที่ไม่ใช่ `ADMIN`"
  },
  {
    "id": 98,
    "topic": "authorization",
    "difficulty": "easy",
    "question": "In `SecurityConfig`, why did we check `!trimmed.startsWith(\"ROLE_\") && !trimmed.contains(\":\")` before adding `\"ROLE_\" + trimmed` in our universal converter?",
    "choices": [
      "To avoid turning `\"ROLE_ADMIN\"` into `\"ROLE_ROLE_ADMIN\"` and to keep permission strings like `\"product:read\"` untouched while still supporting `hasRole(\"ADMIN\")` for `\"ADMIN\"`",
      "Because `SimpleGrantedAuthority` rejects colons `:`",
      "Because Spring Security deletes authorities starting with `ROLE_`",
      "To convert `scope` claims into `ADMIN`"
    ],
    "answer": 0,
    "explainTh": "เช็ก `!startsWith(\"ROLE_\")` เพื่อไม่ให้เติมซ้ำเป็น `ROLE_ROLE_ADMIN` และเช็ก `!contains(\":\")` เพื่อคงสิทธิ์แนว `product:read` ไว้ตรง ๆ สำหรับ `hasAuthority`"
  },
  {
    "id": 99,
    "topic": "authorization",
    "difficulty": "medium",
    "question": "If an endpoint requires `403 Forbidden` when user `bob` requests `/api/products/owners/alice`, what is true about `bob`'s JWT?",
    "choices": [
      "`bob`'s JWT was invalid or expired",
      "The endpoint URL does not exist",
      "`bob` forgot to include `Content-Type: application/json`",
      "`bob`'s JWT passed signature & expiration validation (Authentication succeeded), but failed the ownership check (`auth.getName().equals(ownerUsername)`)"
    ],
    "answer": 3,
    "explainTh": "การเช็ก Ownership จะเกิด **หลัง** Token ผ่านการตรวจลายเซ็นแล้ว ถ้าไม่ใช่เจ้าของและไม่ใช่ `ADMIN` จะคืน `403 Forbidden` (ไม่ใช่ `401`)"
  },
  {
    "id": 100,
    "topic": "authorization",
    "difficulty": "tricky",
    "question": "What happens if a route `/api/does-not-exist` is NOT matched by any controller, and `SecurityConfig` ends with `.anyRequest().authenticated()`?",
    "choices": [
      "An unauthenticated request receives `404 Not Found` immediately",
      "An unauthenticated request receives **`401 Unauthorized`** (intercepted by the Security Filter Chain BEFORE reaching DispatcherServlet); only an authenticated request proceeds to get `404 Not Found`",
      "It returns `200 OK` empty JSON",
      "Spring redirects to `/h2-console`"
    ],
    "answer": 1,
    "explainTh": "Spring Security Filter Chain ทำงาน **ก่อน** `DispatcherServlet` (Controller)! ดังนั้นหากไม่ส่ง Token มายิง URL มั่วที่ไม่มีอยู่จริง ระบบจะหยุดที่ Filter แล้วตอบ `401` ก่อน (ต่อเมื่อส่ง Token ถูกเข้าไปถึง `DispatcherServlet` แล้วไม่เจอ Controller จึงจะได้ `404`)"
  },
  {
    "id": 101,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "What happens right after you add `spring-boot-starter-security` to a Spring Boot web project WITHOUT creating any `SecurityFilterChain` `@Bean`?",
    "choices": [
      "All endpoints remain completely public until you enable `@EnableWebSecurity`",
      "Spring Security locks down **all** HTTP endpoints by default, generates a random password in logs, and redirects browser requests to `/login`",
      "Only `POST` endpoints are protected",
      "The application refuses to boot"
    ],
    "answer": 1,
    "explainTh": "แค่ใส่ `spring-boot-starter-security` ลง `pom.xml` โดยยังไม่เขียน Config ตัว Spring Security จะล็อกทุก URL (รวมถึง `/h2-console`) แล้วเด้งไปหน้า `/login` ทันที"
  },
  {
    "id": 102,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "How does Spring Security hook its `FilterChainProxy` (which runs your `SecurityFilterChain`) into the Servlet container (Tomcat)?",
    "choices": [
      "Via `@RestControllerAdvice`",
      "Via `WebMvcConfigurer.addInterceptors`",
      "Via JPA Entity Listeners",
      "Via `DelegatingFilterProxy`, a Servlet filter registered with Tomcat that delegates incoming requests to the Spring-managed `FilterChainProxy` bean"
    ],
    "answer": 3,
    "explainTh": "สถาปัตยกรรมหลักของ Spring Security คือ `Servlet Container (Tomcat)` -> `DelegatingFilterProxy` -> `FilterChainProxy` -> `SecurityFilterChain` -> `DispatcherServlet` -> `Controller`"
  },
  {
    "id": 103,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "What does `.sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))` instruct Spring Security to do?",
    "choices": [
      "Never create or use an `HttpSession` to persist `SecurityContext` between requests (every request must authenticate independently via its Bearer token)",
      "Store JWT tokens inside `HttpSession` on the server",
      "Disable all authentication checks",
      "Automatically expire H2 database connections after 1 request"
    ],
    "answer": 0,
    "explainTh": "`STATELESS` สั่งไม่ให้ Spring Security สร้างหรือใช้ `HttpSession` / `JSESSIONID` เก็บสถานะการล็อกอิน ทุก Request ที่เข้ามาต้องส่ง JWT มาให้ตรวจใหม่ทุกครั้ง"
  },
  {
    "id": 104,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "Why is it safe and standard to call `.csrf(csrf -> csrf.disable())` in a **stateless JWT Bearer-token REST API**, whereas CSRF protection MUST stay enabled for cookie/session-based web apps?",
    "choices": [
      "Because JWT tokens are already encrypted by HTTPS",
      "Because CSRF only affects `GET` requests",
      "Because browsers automatically attach `Session Cookies` on cross-site requests (making CSRF attacks possible), whereas browsers do NOT automatically attach `Authorization: Bearer <jwt>` headers",
      "Because `csrf.disable()` enables RS256 verification"
    ],
    "answer": 2,
    "explainTh": "การโจมตี CSRF อาศัยช่องโหว่ที่เบราว์เซอร์ **ส่ง Cookie แนบไปเองอัตโนมัติ** เวลาโดนหลอกยิงข้ามเว็บ แต่ `Authorization: Bearer <token>` เบราว์เซอร์ไม่ได้แนบให้เอง จึงปิด CSRF ได้ใน Stateless REST API (ถ้าใช้ Cookie เก็บ Auth ห้ามปิด CSRF!)"
  },
  {
    "id": 105,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "How does Spring Security store the currently authenticated `Authentication` object during a single HTTP request, and how is it accessed from a Service?",
    "choices": [
      "Stored in a static global `Map` shared across all users",
      "Passed inside `Pageable`",
      "Stored inside H2 memory tables",
      "Stored in `SecurityContextHolder` (using `ThreadLocal` by default) and cleared at the end of the request"
    ],
    "answer": 3,
    "explainTh": "`SecurityContextHolder` เก็บ `SecurityContext` (ซึ่งมี `Authentication`) ไว้ใน `ThreadLocal` ของเธรดที่กำลังประมวลผล Request นั้น และล้างออกหลังจบ Request เพื่อไม่ให้ปนกับผู้ใช้อื่น"
  },
  {
    "id": 106,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "Which three ways can a Spring MVC controller read the authenticated user's identity from a verified JWT?",
    "choices": [
      "`@RequestBody Jwt`, `@PathVariable Principal`, `@RequestHeader UserDetails`",
      "`@AuthenticationPrincipal Jwt jwt`, `Authentication auth`, or `Principal principal` (plus `SecurityContextHolder.getContext().getAuthentication()`)",
      "`@Autowired HttpSession`, `@CookieValue`, `@ModelAttribute`",
      "`@Value(\"${jwt.sub}\")`, `@Bean Authentication`, `@Entity User`"
    ],
    "answer": 1,
    "explainTh": "ดึงได้ 3 ท่าหลัก (built-in ทั้งหมด): `@AuthenticationPrincipal Jwt jwt` (ได้ทุก claim สะดวกสุด), `Authentication auth` (ได้ `name` + `authorities`), `Principal principal` (ได้ `name`), หรือเรียก `SecurityContextHolder.getContext().getAuthentication()` ใน Service"
  },
  {
    "id": 107,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "Which two interfaces handle `401 Unauthorized` and `403 Forbidden` responses triggered inside the Spring Security filter chain?",
    "choices": [
      "`GlobalExceptionHandler` and `ErrorController`",
      "`JwtDecoder` and `PasswordEncoder`",
      "`AuthenticationEntryPoint` (handles `401` on `AuthenticationException`) and `AccessDeniedHandler` (handles `403` on `AccessDeniedException`)",
      "`UserDetailsService` and `AuthenticationManager`"
    ],
    "answer": 2,
    "explainTh": "`AuthenticationEntryPoint` จัดการ **`401`** (ยังไม่ผ่าน Authentication) ส่วน `AccessDeniedHandler` จัดการ **`403`** (Authenticated แล้วแต่สิทธิ์ไม่พอ)"
  },
  {
    "id": 108,
    "topic": "spring_security",
    "difficulty": "tricky",
    "question": "Why does a `@RestControllerAdvice` (`GlobalExceptionHandler`) normally NOT catch `401` or `403` errors caused by `.authorizeHttpRequests(...)` or an invalid Bearer token?",
    "choices": [
      "Because filter-chain authentication and URL authorization happen in Tomcat's **Servlet Filters BEFORE reaching `DispatcherServlet` and `@Controller`**",
      "Because `@RestControllerAdvice` only catches `RuntimeException`",
      "Because `@RestControllerAdvice` is disabled when `spring-boot-starter-security` is present",
      "Because Jackson cannot serialize `401` responses"
    ],
    "answer": 0,
    "explainTh": "`@RestControllerAdvice` ทำงานอยู่ข้างใน `DispatcherServlet` (รอบ Controller) แต่ `SecurityFilterChain` ดักและโยน 401/403 ตั้งแต่ชั้น **Servlet Filter ข้างนอก** จึงต้องใช้ `AuthenticationEntryPoint` และ `AccessDeniedHandler` ใน `SecurityConfig` แทน"
  },
  {
    "id": 109,
    "topic": "spring_security",
    "difficulty": "tricky",
    "question": "What subtle bug happens if you add `@ExceptionHandler(Exception.class)` (returning HTTP `500`) inside your `@RestControllerAdvice` when using `@PreAuthorize` on controller methods?",
    "choices": [
      "Spring MVC invokes `@ExceptionHandler(Exception.class)` for `@PreAuthorize`'s `AuthorizationDeniedException` BEFORE Spring Security's `ExceptionTranslationFilter` can translate it to `403`, accidentally turning `403` into **`500`**!",
      "Nothing — Spring Security still returns `403`",
      "`@PreAuthorize` stops checking roles and allows everyone (`200`)",
      "The server shuts down"
    ],
    "answer": 0,
    "explainTh": "**กับดักยอดฮิต!** `@PreAuthorize` ทำงานผ่าน AOP รอบ Controller ดังนั้น `AuthorizationDeniedException` จะวิ่งผ่าน `@RestControllerAdvice` ก่อนถึง `ExceptionTranslationFilter` ถ้าดันเขียน `@ExceptionHandler(Exception.class)` ครอบจักรวาลไว้ มันจะกลืน `403` กลายเป็น **`500`** ทันที!"
  },
  {
    "id": 110,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "Why did `SecurityConfig` in `m3` wire `entryPoint` and `deniedHandler` into BOTH `.exceptionHandling(...)` AND `.oauth2ResourceServer(...)`?",
    "choices": [
      "Because `oauth2ResourceServer` runs on a different port",
      "Because Spring Boot throws an error if they are only set once",
      "Because `oauth2ResourceServer` uses its own `BearerTokenAuthenticationFilter` entry point/denied handler by default unless explicitly configured on `.oauth2ResourceServer(...)` as well",
      "To convert `401` into `404`"
    ],
    "answer": 2,
    "explainTh": "`BearerTokenAuthenticationFilter` ของ OAuth2 Resource Server มี default entry point ที่คืน header `WWW-Authenticate` เปล่า ๆ ถ้าอยากให้ทั้งกรณี Token พังและ URL ล็อกคืน JSON รูปแบบเดียวกัน ต้องส่ง handler เข้าไปทั้งใน `.exceptionHandling(...)` และ `.oauth2ResourceServer(...)`"
  },
  {
    "id": 111,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "Why does opening `/h2-console` fail (blank frames or blocked content) in Spring Security unless `.headers(h -> h.frameOptions(f -> f.sameOrigin()))` (or `.disable()`) is configured?",
    "choices": [
      "Because H2 Console uses WebSockets",
      "Because H2 Console renders inside HTML `<frame>`/`<iframe>` elements, and Spring Security sets `X-Frame-Options: DENY` by default to prevent clickjacking",
      "Because H2 Console requires `RS256` tokens",
      "Because H2 Console runs on port `9090`"
    ],
    "answer": 1,
    "explainTh": "Spring Security ตั้ง Header `X-Frame-Options: DENY` เป็นค่าเริ่มต้นเพื่อกัน Clickjacking แต่หน้า `/h2-console` ใช้ `<frame>` จึงต้องปรับเป็น `.sameOrigin()` หรือ `.disable()` (และอนุญาต `.requestMatchers(\"/h2-console/**\").permitAll()`)"
  },
  {
    "id": 112,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "When writing a custom servlet filter (e.g., logging or custom header inspection) to register inside `SecurityFilterChain`, which Spring base class guarantees the filter executes **at most once** per HTTP request?",
    "choices": [
      "`GenericBeanFilter`",
      "`AbstractControllerFilter`",
      "`HttpServletFilter`",
      "`OncePerRequestFilter`"
    ],
    "answer": 3,
    "explainTh": "ควรสืบทอด `OncePerRequestFilter` เพื่อให้มั่นใจว่า Filter ของเราทำงาน **เพียงครั้งเดียวต่อ 1 Request** แม้ภายในจะมีการ forward/error dispatch ภายใน Servlet"
  },
  {
    "id": 113,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "Which filter inside Spring Security's filter chain extracts the `Bearer <token>` from the `Authorization` header, calls `JwtDecoder.decode(...)`, and populates `SecurityContextHolder`?",
    "choices": [
      "`UsernamePasswordAuthenticationFilter`",
      "`BasicAuthenticationFilter`",
      "`BearerTokenAuthenticationFilter`",
      "`CsrfFilter`"
    ],
    "answer": 2,
    "explainTh": "เมื่อเปิด `.oauth2ResourceServer(o -> o.jwt(...))` Spring Security จะใส่ `BearerTokenAuthenticationFilter` เข้าไปใน Chain เพื่อดึง Bearer Token -> ส่งให้ `JwtAuthenticationProvider` -> `JwtDecoder` -> `JwtAuthenticationConverter` -> ยัดลง `SecurityContextHolder`"
  },
  {
    "id": 114,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "If a frontend browser app on `http://localhost:5173` calls your Spring Boot Resource Server on `http://localhost:8080` with an `Authorization: Bearer ...` header, why is configuring `.cors(...)` in Spring Security necessary?",
    "choices": [
      "Because browsers send an unauthenticated `OPTIONS` **preflight** request before `GET`/`POST` with custom `Authorization` headers, which would get blocked with `401`/`403` if Spring Security CORS is not enabled",
      "Because CORS replaces JWT signature verification",
      "Because `localhost` disables HTTPS",
      "Because H2 does not allow `5173`"
    ],
    "answer": 0,
    "explainTh": "เวลาเบราว์เซอร์ยิงข้าม Origin พร้อม Header `Authorization` มันจะส่ง `OPTIONS` (Preflight) แบบ **ไม่มี Token** มาก่อนเสมอ ถ้าไม่เปิด `http.cors(...)` ใน `SecurityFilterChain` ตัว Preflight จะโดน Security บล็อกด้วย `401` ทันที"
  },
  {
    "id": 115,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "In Spring Security 6/7 (Spring Boot 3/4), how is HTTP security configured compared to the old Spring Boot 2 approach?",
    "choices": [
      "Extend `WebSecurityConfigurerAdapter` and override `configure(HttpSecurity)`",
      "Use `@EnableWebSecurity(stateless = true)` without any beans",
      "Configure everything in `web.xml`",
      "Declare a `@Bean SecurityFilterChain securityFilterChain(HttpSecurity http)` using lambda DSL (component-based configuration)"
    ],
    "answer": 3,
    "explainTh": "ตั้งแต่ Spring Security 6+ (Spring Boot 3 และ 4) `WebSecurityConfigurerAdapter` ถูกลบไปแล้ว ต้องประกาศเป็น `@Bean SecurityFilterChain` และเขียนคอนฟิกแบบ Lambda DSL (`http.csrf(c -> c.disable())`) เท่านั้น"
  },
  {
    "id": 116,
    "topic": "spring_security",
    "difficulty": "tricky",
    "question": "Suppose you define TWO `SecurityFilterChain` beans in the same Spring Boot application (e.g., one for `/api/**` and one for `/public/**`). What MUST you configure so they work predictably without conflict?",
    "choices": [
      "Give both chains `.anyRequest().permitAll()`",
      "Give the narrower chain `http.securityMatcher(...)` (so it only matches its specific paths) and order them with `@Order`",
      "Put both in the same method and return `List<SecurityFilterChain>`",
      "Disable `@Configuration` on the class"
    ],
    "answer": 1,
    "explainTh": "ถ้ามีหลาย `SecurityFilterChain` ต้องกำหนดขอบเขตด้วย `http.securityMatcher(...)` ให้ Chain ย่อย และกำหนดลำดับด้วย `@Order(1)`, `@Order(2)` (Chain สุดท้ายที่ไม่มี `securityMatcher` จะรับทุกเส้นที่เหลือ)"
  },
  {
    "id": 117,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "During `MockMvc` security testing (`@AutoConfigureMockMvc`), what is the difference between testing with `.with(jwt())` (from `SecurityMockMvcRequestPostProcessors`) vs signing a real JWT string with `private.pem`?",
    "choices": [
      "`.with(jwt())` runs `NimbusJwtDecoder` twice",
      "`.with(jwt())` mocks the `Jwt` directly into `SecurityContext` **bypassing `JwtDecoder`**, whereas sending a real `Authorization: Bearer <signedJwt>` header tests your actual `public.pem`, `RS256` signature verification, expiration, AND `JwtAuthenticationConverter` end-to-end",
      "Sending a real `Bearer` header skips `SecurityFilterChain`",
      "There is no difference"
    ],
    "answer": 1,
    "explainTh": "`.with(jwt())` เป็นตัวจำลอง (Mock) ที่ข้ามขั้น `JwtDecoder` ไปเลย (ต่อให้ `public.pem` ผิดก็ยังผ่าน!) แต่การยิง `Authorization: Bearer <token>` ที่เซ็นจริงด้วย `private.pem` (แบบที่เราเขียนใน `SecurityIntegrationTest`) จะทดสอบทั้ง Public Key, RS256, `exp` และ Converter จริงครบวงจร"
  },
  {
    "id": 118,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "Where should `JwtDecoder` verify the `RS256` signature when you set `spring.security.oauth2.resourceserver.jwt.public-key-location=classpath:public.pem`?",
    "choices": [
      "Inside every `@RestController` manually",
      "Inside `GlobalExceptionHandler`",
      "Inside `ProductSpecifications`",
      "Spring Boot auto-configures a `NimbusJwtDecoder` bean using `public.pem`, and `BearerTokenAuthenticationFilter` calls it automatically before controllers run"
    ],
    "answer": 3,
    "explainTh": "เมื่อระบุ `public-key-location=classpath:public.pem` ใน `application.properties` ตัว Spring Boot Auto-configuration จะสร้าง `NimbusJwtDecoder` Bean ให้เอง และถูกเรียกตรวจอัตโนมัติใน Filter Chain ก่อนเข้า Controller"
  },
  {
    "id": 119,
    "topic": "spring_security",
    "difficulty": "medium",
    "question": "If you define your own `@Bean JwtDecoder` inside `SecurityConfig` (for example, to parse a Base64 string or JWK JSON), what happens to Spring Boot's auto-configured `JwtDecoder`?",
    "choices": [
      "Spring Boot's auto-configured `JwtDecoder` uses `@ConditionalOnMissingBean`, so it backs off cleanly and uses your custom `@Bean JwtDecoder` instead",
      "Spring Boot throws `NoUniqueBeanDefinitionException` because two `JwtDecoder` beans exist",
      "Your custom bean is ignored",
      "Both decoders run in sequence"
    ],
    "answer": 0,
    "explainTh": "Auto-configuration ของ Spring Boot มี `@ConditionalOnMissingBean(JwtDecoder.class)` ดังนั้นเมื่อเราสร้าง `@Bean JwtDecoder` เอง ตัวอัตโนมัติจะถอยให้และใช้ของเราทันที (ไม่ชนกัน)"
  },
  {
    "id": 120,
    "topic": "spring_security",
    "difficulty": "easy",
    "question": "Which class represents an entry in `Authentication.getAuthorities()` in Spring Security, typically created by `JwtAuthenticationConverter`?",
    "choices": [
      "`Specification`",
      "`JwtClaimsSet`",
      "`SimpleGrantedAuthority` (implementing `GrantedAuthority`)",
      "`ResponseStatusException`"
    ],
    "answer": 2,
    "explainTh": "`SimpleGrantedAuthority` เป็นคลาสมาตรฐานที่ implement `GrantedAuthority` ใช้เก็บชื่อ Role/Permission แต่ละตัวที่แปลงออกมาจาก JWT Claim ครับ"
  }
];
