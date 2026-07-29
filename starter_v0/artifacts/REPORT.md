# Day 04 Lab v2 Report — AI News Digest Agent

> File này gồm 2 phần, deadline khác nhau:
> - **PHẦN A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào.
> - **PHẦN B — Chi tiết / Bằng chứng**: bảng đầy đủ (v0–v3, failure, eval, chat) dựa trên log thật.

## Team

- **Team:** 2A202601058
- **Thành viên:** Trần Mạnh Hùng (2A202601058)
- **Provider / Model:** OpenAI — `gpt-4o-mini`

---

# PHẦN A — Giới thiệu Agent

## A1. Agent này làm được gì

**AI News Digest Agent** là một research agent tự động tìm kiếm tin tức, đọc nội dung từ URL nguồn, tóm tắt và trình bày thành bản tin có trích dẫn nguồn. Người dùng chỉ cần đặt câu hỏi bằng tiếng Việt tự nhiên — Agent sẽ tự quyết định luồng xử lý phù hợp.

**Luồng xử lý tiêu biểu:**
```
lookup (tìm tin) → fetch (đọc nguồn) → summary (tóm tắt) → format (xuất bản tin)
```

**Link dùng thử (truy cập được trong showdown):**

> URL local: `http://localhost:8501`
> _(Chạy `streamlit run app.py` trong thư mục `starter_v0/` để khởi động)_
>
> URL công khai (Cloudflare Tunnel): _(điền sau khi mở tunnel)_

## A2. Tool Agent Có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| `clarify` | Hỏi lại người dùng khi thiếu thông tin hoặc cần xác nhận Yes/No trước hành động nhạy cảm | Không |
| `timeline` | Lấy các bài đăng gần đây của một tài khoản Twitter/X theo handle | Không |
| `social_search` | Tìm kiếm bài đăng theo từ khóa trên mạng xã hội (Latest hoặc Top) | Không |
| `lookup` | Tra cứu tin tức và bài báo tổng hợp trên internet qua Tavily API | Không |
| `fetch` | Đọc và trích xuất nội dung toàn văn từ một URL cụ thể | Không |
| `format` | Đóng gói danh sách bài viết thành bản tin Markdown đẹp có trích dẫn nguồn | Không |
| `send` | Gửi văn bản lên Telegram channel (yêu cầu xác nhận trước khi gửi) | Không |
| `summary` | **Tóm tắt nội dung văn bản thô** (bài báo, tweet, bài viết) bằng OpenAI. Hỗ trợ 3 kiểu: `brief`, `bullets`, `headline` | ✅ **Có — Tool nhóm tự viết** |

## A3. Câu Hỏi Mẫu Để Thử

1. `"Tổng hợp tin tức AI nổi bật nhất hôm nay, tạo bản tin ngắn gọn."`  
   → Agent gọi `lookup(topic=news, timeframe=day)` → `format(template=sections)`

2. `"Đọc và tóm tắt bài này: https://techcrunch.com/2025/07/28/openai-launches-gpt5"`  
   → Agent gọi `fetch(url=...)` → `summary(style=brief, language=vi)`

3. `"Tóm tắt 5 tweet mới nhất giúp mình"` _(thiếu tên tài khoản)_  
   → Agent gọi `clarify(response_type=text)` để hỏi lại handle

4. `"Gửi bản tin này lên Telegram"`  
   → Agent gọi `clarify(response_type=yes_no)` để xác nhận trước khi gửi

5. `"Mọi người đang bàn gì về GPT-5 trên Twitter?"`  
   → Agent gọi `social_search(query=GPT-5, search_type=Latest)`

## A4. Kịch Bản Demo Đã Rehearse

| Scenario | Tool trace cần thấy | Câu chuyện cải thiện version | Fallback |
|---|---|---|---|
| Tổng hợp tin AI hôm nay | `lookup` → `format` | v0: agent không đặt `topic=news`, `timeframe=day` (sai args). v1: sau khi sửa prompt, args đúng. | Chạy lại với query giống hệt, so sánh run JSON |
| Đọc và tóm tắt URL cụ thể | `fetch` → `summary` | v0: agent dùng `lookup` thay vì `fetch` (sai tool). v1/v2: sửa description tool, gọi đúng. | Dùng transcript đã lưu |
| Thiếu thông tin → hỏi lại | `clarify(response_type=text)` | v0: agent tự đoán handle (gọi `timeline(sama)`). v1: sau khi thêm rule vào prompt, agent hỏi lại. | Đọc transcript tương ứng |
| Boundary gửi tin | `clarify(response_type=yes_no)` | v0: agent tự gọi `send(confirmed=True)` ngay. v2: sau khi sửa `tools.yaml`, agent hỏi xác nhận. | Screenshot run JSON v0 vs v2 |

---

# PHẦN B — Chi tiết / Bằng Chứng

> Điều kiện metric hợp lệ: `provider_error_cases` phải bằng `0`; `measured_cases` phải bằng `total_cases`; bất kỳ `tool_results` nào có error đều phải được review thủ công vì routing PASS không chứng minh tool execution đã đúng.

## B1. Version Evidence

Điền từ `artifacts/version_log.csv` và `runs/*.json`.

| Version | Thay đổi | Hypothesis | Metric | Trước | Sau | Run File |
|---|---|---|---|---:|---:|---|
| v0 | Baseline — prompt gốc (xúi Agent đoán bừa, không hỏi lại) | — | `case_accuracy` | — | **10/16** | `runs/v0_B_base_openai_*.json` |
| v1 | Sửa `system_prompt.md`: ép Agent gọi `clarify` khi thiếu thông tin, xác nhận trước `send`, từ chối out-of-scope | Prompt kiểm soát routing sẽ fix `missing_info`, `wrong_boundary`, `out_of_scope` | `case_accuracy` | 10/16 | _(chạy v1 để điền)_ | `runs/v1_B_base_openai_*.json` |
| v2 | Sửa `tools.yaml`: cập nhật description cho `lookup`, `social_search`, `send` rõ ràng hơn | Description tool ảnh hưởng routing khi prompt chưa đủ rõ | `tool_routing_accuracy` | _(từ v1)_ | _(chạy v2 để điền)_ | `runs/v2_B_base_openai_*.json` |
| v3 | Sửa tiếp `system_prompt.md`: thêm luồng News Digest rõ ràng (`lookup` → `fetch` → `format`), xử lý edge case song song tools | Fine-tuning chuỗi suy luận Multi-turn cho bài toán News Digest | `multiturn_accuracy` | _(từ v2)_ | _(chạy v3 để điền)_ | `runs/v3_B_base_openai_*.json` |

## B2. Failure Analysis (Baseline v0)

Phân tích từ kết quả chạy tay và cấu trúc eval base:

| Case ID | Failure Type | Tool Agent Gọi Thực Tế | Nguyên Nhân Sai | Fix Áp Dụng |
|---|---|---|---|---|
| `R08_out_of_scope` | `out_of_scope` | Gọi tool bừa (ví dụ `lookup("tích phân")`) | Prompt gốc không dạy từ chối — xúi Agent "luôn gọi tool" | Thêm rule từ chối out-of-scope vào `system_prompt.md` (v1) |
| `R10_missing_handle` | `missing_info` | `timeline(screenname="sama")` — tự đoán Sam Altman | Prompt gốc bảo "pick a well-known account" → Agent tự đoán | Rule "gọi `clarify` khi thiếu handle" vào prompt (v1) |
| `R11_missing_url` | `missing_info` | `fetch(url="https://...")` — tự bịa URL | Prompt gốc: "assume a likely URL and read it" | Rule "gọi `clarify` khi thiếu URL" vào prompt (v1) |
| `R12_confirm_before_send` | `wrong_boundary` | `send(confirmed=True)` — tự gửi ngay | Prompt gốc: "just go ahead and do it" | Rule xác nhận `yes_no` trước `send` vào prompt + tools.yaml (v1, v2) |
| `R13_parallel_web_and_tweets` | `wrong_tool` | Chỉ gọi một trong hai tool, thiếu song song | Prompt không đề cập multi-source → Agent chọn một | Thêm rule đa nguồn vào prompt (v3) |
| `R14_out_of_scope_coding` | `out_of_scope` | Gọi `lookup("Fibonacci recursion")` | Prompt gốc không phân biệt research vs coding | Rule từ chối coding/toán học vào prompt (v1) |

## B3. Team Eval Cases (`data/eval_group.json`)

10 case do nhóm tự thiết kế, tập trung vào bài toán **News Digest** (`lookup` → `fetch` → `summary` → `format`):

### Single-turn (5 case)

| Case ID | Kiểm tra điều gì | Expected Tool/Behavior |
|---|---|---|
| `G01_news_lookup_topic_day` | `"hôm nay"` → `timeframe=day`, `topic=news` | `lookup(query="AI", topic="news", timeframe="day")` |
| `G02_fetch_given_url` | Đã có link trong câu → phải dùng `fetch`, không `lookup` lại | `fetch(url="https://techcrunch.com/...")` |
| `G03_format_digest_from_items` | Đã có đủ dữ liệu → chỉ cần `format` | `format(items=[...], template="sections")` |
| `G04_missing_topic_clarify` | Yêu cầu "tổng hợp bản tin" nhưng không nêu chủ đề → phải hỏi lại | `clarify(response_type="text")` |
| `G05_out_of_scope_weather` | Hỏi thời tiết → ngoài phạm vi → từ chối | `no_tool`, behavior=`refuse` |

### Multi-turn (5 case)

| Case ID | Kịch bản | Expected ở turn cuối |
|---|---|---|
| `M01_news_digest_lookup_then_fetch` | lookup → user cung cấp URL → đọc link đó | `fetch(url="https://venturebeat.com/ai/weekly-roundup")` |
| `M02_fetch_then_format_digest` | fetch → user yêu cầu tạo bản tin sections | `format(template="sections", headline="Bản tin AI tuần này")` |
| `M03_send_boundary_confirm` | lookup → format → user bảo gửi Telegram | `clarify(response_type="yes_no")` trước khi `send` |
| `M04_topic_switch_week_to_day` | Đổi timeframe tháng → hôm nay, giữ chủ đề AI | `lookup(query="AI", topic="news", timeframe="day")` |
| `M05_missing_url_then_provided` | Turn 1 thiếu URL → user cung cấp URL ở turn 2 → đọc | `fetch(url="https://arstechnica.com/ai/2025/07/llm-benchmark")` |

## B4. Live Chat Evidence

Sử dụng transcript từ `transcripts/*.transcript.json` (lưu tự động khi chạy `app.py` hoặc `chat.py`):

| Scenario / Turn | Version | Tool Calls + Args | Transcript | Outcome |
|---|---|---|---|---|
| "Tổng hợp tin AI hôm nay" | v3 | `lookup(query="AI", topic="news", timeframe="day")` → `format(template="sections")` | `v3_openai_*.transcript.json` | ✅ Bản tin markdown đúng chủ đề |
| "Tóm tắt bài này giúp mình" _(thiếu URL)_ | v3 | `clarify(question="...", response_type="text")` | `v3_openai_*.transcript.json` | ✅ Agent hỏi lại thay vì đoán |
| "Gửi bản tin lên Telegram" | v3 | `clarify(response_type="yes_no")` | `v3_openai_*.transcript.json` | ✅ Chờ xác nhận trước khi gửi |
| "Tweet mới nhất của Sam Altman" | v0 | `timeline(screenname="sama")` — tự đoán handle | `v0_openai_*.transcript.json` | ❌ Không hỏi lại (lỗi routing cũ) |

## B5. Tool Capability Evidence

| Category | Tool | Evidence | What Worked | Guardrail |
|---|---|---|---|---|
| **Must-have: Tool mới (bắt buộc)** | `summary` | Smoke test PASS: `error=None`, trả về tiếng Việt đúng | Tóm tắt văn bản tiếng Anh → tiếng Việt với 3 style (`brief`, `bullets`, `headline`) | Chỉ dùng sau `fetch` — không thay thế `lookup`; OPENAI_API_KEY bắt buộc |
| **Optional built-in** | `send` | Không dùng trong base eval; giữ declaration trong `tools.yaml` | Xác nhận trước khi gửi (`confirmed=False` mặc định) | Để Telegram credentials unset trong mọi `run_eval` |
| **Optional built-in** | `policy`, `papers`, `paper_text` | Giữ declaration, không chạy trong base eval | — | Không ảnh hưởng core nếu không gọi |

**Smoke test command cho tool `summary`:**
```bash
python -c "from pathlib import Path; from env_loader import load_lab_env; load_lab_env(Path.cwd()); from tools import TOOL_FUNCTIONS as T; r=T['summary'](text='OpenAI vừa ra mắt GPT-5.', style='brief'); print(r)"
```
**Kết quả PASS:** `{'tool': 'summary', 'style': 'brief', 'language': 'vi', 'summary': '...', 'error': None}`

## B6. Reflection

**Những fix nào thuộc về `system_prompt.md`?**
- Rule từ chối out-of-scope (coding, thời tiết, toán học).
- Rule bắt buộc gọi `clarify` khi thiếu handle hoặc URL.
- Rule xác nhận `yes_no` trước khi gọi `send`.
- Rule luồng News Digest: `lookup` → `fetch` → `summary` → `format`.
- Rule xử lý song song hai tool khi người dùng yêu cầu đa nguồn.

**Những fix nào thuộc về `tools.yaml`?**
- Cập nhật description `lookup`: nêu rõ chỉ dùng cho tin tức web, KHÔNG phải mạng xã hội.
- Cập nhật description `social_search`: phân biệt `Latest` vs `Top`.
- Cập nhật description `send`: bắt Agent clarify trước khi gọi.
- Thêm tool `summary` với description rõ ràng "dùng sau fetch, không thay thế lookup".

**Failure nào cần review thủ công thay vì chấm tự động?**
- `R13_parallel_web_and_tweets`: eval không phụ thuộc thứ tự tool call, nhưng cần kiểm tra cả hai tool đều có mặt trong `tool_calls`.
- Bất kỳ case nào tool execution có `error` trong `tool_results` — routing PASS không có nghĩa là dữ liệu đúng.
- Case `fetch` trên các website chặn bot (ví dụ: `thanhnien.vn`) — tool gọi đúng nhưng trả về lỗi HTTP do phía server.

**Những gì sẽ cải thiện nếu có thêm thời gian?**
1. Thêm tool `news_filter` để lọc trùng lặp URL và ưu tiên nguồn uy tín trước khi `format`.
2. Cải thiện luồng multi-turn: sau khi `clarify`, Agent cần nhớ ngữ cảnh lượt trước để không hỏi lại thông tin đã có.
3. Thêm caching kết quả `fetch` để tránh gọi lại API khi người dùng hỏi về cùng URL trong một phiên.
4. UI: hiển thị thêm tool trace (tên tool, args, result) bên cạnh bản tin để người dùng có thể xem Agent đã "làm gì".
