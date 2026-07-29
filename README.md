# Day 04 Lab v2 — Research Agent Tool Eval

## Thành viên và phân công công việc

| STT | Thành viên | Mã học viên | Vai trò | Nhiệm vụ cụ thể | Sản phẩm bàn giao | Kiểm thử và review | Tỷ trọng |
|:---:|---|---|---|---|---|---|:---:|
| 1 | Hồ Trọng Hảo | 2A202601358 | Prompt Engineering & Tool Routing | Phân tích lỗi `wrong_tool`, `missing_info`, `out_of_scope` từ baseline; xây dựng giả thuyết cải tiến; chỉnh `artifacts/system_prompt.md`; thực hiện vòng tối ưu `v1`; viết 2 single-turn case và 1 multi-turn case. | Prompt phiên bản `v1`; run JSON `v1`; 3 eval case; nội dung phân tích routing trong `REPORT.md`; một dòng kết quả `v1` trong `version_log.csv`. | Review tool mới của Trương Đan Vi; xác nhận tên tool, mô tả, schema và quy tắc routing đồng bộ. | 25% |
| 2 | Trương Đan Vi | 2A202601178 | Tool Development & Integration | Thiết kế và lập trình ít nhất 1 tool mới; viết `TOOL.md`; đăng ký tool trong `tools/__init__.py`; khai báo schema trong `artifacts/tools.yaml`; smoke-test tool; thực hiện vòng tối ưu `v2`; viết 1 single-turn case và 1 multi-turn case. | Source code tool; `TOOL.md`; tool declaration; kết quả smoke test; run JSON `v2`; 2 eval case; một dòng kết quả `v2` trong `version_log.csv`. | Review prompt `v1` của Hồ Trọng Hảo; kiểm tra thay đổi chỉ dựa trên evidence và không làm sai tool schema. | 25% |
| 3 | Trần Mạnh Hùng | 2A202601058 | Evaluation, Data & Versioning | Cấu hình provider và môi trường; chạy preflight; chạy baseline `v0`; đọc và parse run JSON thành CSV; tổng hợp metric và failure; quản lý `artifact_version`, hash và `version_log.csv`; viết 1 single-turn case và 1 multi-turn case. | Preflight thành công; run JSON `v0`; bảng CSV phân tích baseline; bảng so sánh metric `v0`–`v3`; 2 eval case; phần evidence và metric trong `REPORT.md`. | Review run `v2` và tool result của Trương Đan Vi; kiểm tra `provider_error_cases = 0` và `measured_cases = total_cases`. | 25% |
| 4 | Tạ Thị Thu Huyền | 2A202601782 | UI, Deployment & Demo | Phát triển UI tái sử dụng `run_model_tool_loop`; hiển thị request, response, tool trace, args, result/error và artifact version; lưu transcript; thực hiện vòng tối ưu `v3`; viết 1 single-turn case và 2 multi-turn case; chuẩn bị deploy và demo. | `app.py`; UI chạy được; transcript JSON; run JSON `v3`; 3 eval case; URL/demo guide; phần UI, demo và kết luận trong `REPORT.md`; một dòng kết quả `v3` trong `version_log.csv`. | Review dữ liệu và metric của Trần Mạnh Hùng; chạy end-to-end test trên UI và đối chiếu trace với run JSON. | 25% |

### Tổng hợp phân bổ

| Hạng mục của bài lab | Người phụ trách chính | Người review | Tiêu chí hoàn thành |
|---|---|---|---|
| Provider, preflight và baseline `v0` | Trần Mạnh Hùng | Tạ Thị Thu Huyền | Provider hoạt động; 20/20 case được đo; không có provider error. |
| Tối ưu prompt và routing `v1` | Hồ Trọng Hảo | Trương Đan Vi | Có giả thuyết, thay đổi artifact, run JSON và metric trước/sau. |
| Phát triển tool mới và tối ưu `v2` | Trương Đan Vi | Hồ Trọng Hảo | Tool có code, tài liệu, đăng ký, schema và smoke test thành công. |
| UI, tối ưu `v3` và deployment | Tạ Thị Thu Huyền | Trần Mạnh Hùng | UI hiển thị đầy đủ response/trace/version, lưu transcript và có thể demo. |
| 10 group eval case | Cả nhóm | Review chéo | Đúng 5 single-turn và 5 multi-turn; mỗi case có đủ schema bắt buộc. |
| Version log và phân tích metric | Trần Mạnh Hùng | Tạ Thị Thu Huyền | Ghi đủ `v0`–`v3`, hash, lý do, giả thuyết, metric và run file. |
| Báo cáo cuối và evidence | Cả nhóm theo phần được giao | Cả nhóm | Mọi kết luận trong `REPORT.md` có run JSON, transcript hoặc tool result làm bằng chứng. |
| Demo và kiểm thử bản nộp | Tạ Thị Thu Huyền | Cả nhóm | Scenario demo chạy ổn định; link, secrets và deliverable được kiểm tra trước khi nộp. |

Tổng số eval case được chia đều theo khối lượng: Hồ Trọng Hảo 3 case, Trương Đan Vi 2 case, Trần Mạnh Hùng 2 case và Tạ Thị Thu Huyền 3 case. Hai thành viên nhận 2 case đảm nhiệm phần tool integration và baseline/versioning; hai thành viên nhận 3 case đảm nhiệm phần prompt và UI. Vì vậy, tổng tỷ trọng công việc của mỗi thành viên được quy đổi ở mức **25%**.

## Brief

Trong lab này, nhóm build một research agent nhỏ nhưng chạy thật. Agent nhận request của user, chọn tool, truyền arguments, chạy tool thật, lưu full JSON log, rồi dùng log đó để tối ưu prompt/tool declaration qua nhiều version.

Điều cần học không phải là "chatbot trả lời hay". Điều cần học là vòng lặp evidence-driven:

1. Chạy baseline bằng API thật.
2. Đọc run JSON để biết sai tool, sai args, thiếu hỏi lại, hoặc gọi tool thừa.
3. Sửa `artifacts/system_prompt.md` hoặc `artifacts/tools.yaml`.
4. Chạy lại và ghi versioning.
5. Tự viết thêm eval case để đo những lỗi nhóm quan tâm.
6. Viết report dựa trên log thật, không dựa vào cảm giác.

## Scope

Nhiệm vụ bắt buộc:

- Setup chạy được bằng provider thật.
- Agent có ít nhất 5 tool trong `artifacts/tools.yaml`.
- Chạy base eval.
- Tối ưu ít nhất 3 vòng sau baseline: `v1`, `v2`, `v3`.
- Ghi `artifacts/version_log.csv`.
- Viết thêm ít nhất 1 tool mới (kèm `TOOL.md`, đăng ký trong `tools/__init__.py` và `tools.yaml`).
- Tự viết đúng 10 eval case vào `data/eval_group.json`: 5 single-turn + 5 multi-turn.
- Nộp run JSON, transcript JSON, report.
- Có UI chạy được. Khuyến nghị Streamlit để làm nhanh, nhưng nhóm có thể dùng bất kỳ framework nào và tự chọn nền tảng deploy phù hợp.
- Hoàn thành `artifacts/REPORT.md`: Phần A xong trước 16:30 để làm tài liệu phụ trợ khi demo; Phần B hoàn thiện sau để nộp bài.

UI là deliverable core, không phải bonus. Starter không cung cấp `app.py`; nhóm tự tạo UI bằng framework đã chọn.

Optional/advanced tools có sẵn (không tính là tool mới của team; giữ declaration vẫn có thể đổi routing):

- `send`: gửi text lên Telegram; live-send là optional.
- `policy`, `papers`, `paper_text`: tải/trích PDF; đều optional.

Điểm bonus dành cho team hoàn thành UI bắt buộc **và** tự viết thêm hơn 3 tool mới. UI riêng lẻ hoặc các optional tool có sẵn không được tính là bonus.

## Bằng chứng tối thiểu trên UI

UI tốt không chỉ cần "có chat". Mỗi demo nên nhìn được:

- request và response cuối cùng;
- trace của từng tool: tên tool, args, round/status, result/error;
- transcript/run/artifact_version để biết đang xem version nào;
- cùng một scenario demo được chạy qua nhiều prompt/tool version để thấy cải thiện rõ ràng.

Nếu chọn Streamlit, cài và ghi `streamlit>=1.30.0` vào `requirements.txt`. Tạo `app.py` tái sử dụng `run_model_tool_loop` trong `chat.py`, hiển thị `rounds/tool_events`, và lưu transcript thay vì viết một agent loop khác. Chạy `streamlit run app.py`; PASS khi mở được `http://localhost:8501`. Framework khác dùng contract tương đương và entrypoint của nhóm.

## Deploy để team khác test

UI chạy local chỉ đủ cho máy của team build; nếu team khác test từ máy khác thì phải có URL truy cập được. Framework hay nền tảng deploy nào cũng được, miễn là người ngoài máy trình chiếu mở được.

Cách nhanh nhất cho link tạm là Cloudflare Tunnel:

```bash
cloudflared tunnel --url http://localhost:8501
```

Lấy URL `trycloudflare.com` được sinh ra, paste vào `REPORT.md` phần A, rồi test lại bằng browser hoặc device khác trước showdown. Tunnel chỉ là giải pháp tạm thời; đừng để lộ secrets hoặc dữ liệu nhạy cảm trong UI public. Chi tiết cài đặt và lưu ý bảo mật nằm ở `TOOL-SETUP.md`.

## Thiết kế tool cũng là một phần của prompt engineering

Không chỉ prompt quyết định kết quả. Tên tool và mô tả tool cũng là một phần của interface với model.

Ưu tiên:

- tên tool phản ánh đúng intent;
- mô tả nói rõ khi nào dùng / khi nào không dùng;
- mô tả nêu convention cho arguments và default quan trọng;
- action tool phải nêu rõ confirmation boundary.

Nếu đổi tên tool, phải sync đồng bộ các file sau:

1. `artifacts/system_prompt.md`
2. `artifacts/tools.yaml`
3. `tools/<tool_name>/TOOL.md`
4. `tools/__init__.py`
5. `data/eval_base.json`
6. `data/eval_research_extension.json`
7. `data/eval_group.json` nếu case nhóm có nhắc đến tool đó
8. `artifacts/REPORT.md` và demo/poster text

Trong fixed eval, chỉ đổi field tên tool để đồng bộ rename; không sửa query, expected args hoặc expected behavior. Không sync đủ thì eval dễ báo `not declared in tools.yaml`, hoặc model và grader sẽ nói hai thứ khác nhau.

## Các file quan trọng

| Path | Mục đích |
|---|---|
| `artifacts/system_prompt.md` | instruction cho agent |
| `artifacts/tools.yaml` | tên, mô tả và schema của tool |
| `artifacts/version_log.csv` | giả thuyết và metric theo version |
| `artifacts/REPORT.md` | tài liệu demo và bằng chứng nộp bài |
| `data/eval_base.json` | base eval cố định |
| `data/eval_group.json` | 10 case do nhóm tự viết |
| `tools/<tool_name>/` | `TOOL.md` + implementation |
| `scripts/preflight_provider.py` | kiểm tra provider |

## Tool tracks

Phần dưới đây chỉ tóm tắt mỗi tool *làm gì*. Việc xác định *khi nào dùng* tool nào là phần nhóm tự định nghĩa trong prompt và tool declaration. Giữ một declaration optional trong `tools.yaml` vẫn có thể ảnh hưởng routing, dù nó không đổi yêu cầu must-have.

Core tools:

- `clarify`: hỏi lại người dùng khi thiếu thông tin hoặc cần xác nhận yes/no trước hành động nhạy cảm.
- `timeline`: lấy bài đăng gần đây của một tài khoản.
- `social_search`: tìm bài đăng theo từ khóa.
- `lookup`: tìm trên web.
- `fetch`: đọc nội dung một URL.
- `format`: trình bày các item đã có thành markdown digest.

Optional/advanced tools có sẵn:

- `send`: gửi text lên Telegram channel.
- `policy`: tìm trong company policy markdown nội bộ.
- `papers`: tìm paper trên arXiv.
- `paper_text`: tải PDF arXiv và trích text cục bộ.

## Setup

Xem chi tiết key, smoke test, và lưu ý Windows trong [TOOL-SETUP.md](TOOL-SETUP.md).

Tóm tắt nhanh:

```bash
cd starter_v0
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -f .env || cp .env.example .env
```

Mở `.env`, điền ít nhất key của model provider rồi lưu file. Sau đó mới chạy:

```bash
python scripts/preflight_provider.py --provider openrouter
```

Không ghi đè `.env` đã có. Nếu dùng provider khác, thay `openrouter` trong mọi command; xem lệnh Windows và quicktest chi tiết trong [TOOL-SETUP.md](TOOL-SETUP.md).

## Step 1 — Run baseline

Run the fixed base eval as `v0`:

Lưu ý: eval thực thi tool thật. Case Telegram trong base chỉ chấm `clarify(response_type="yes_no")`; để Telegram credentials unset trong mọi `run_eval`.

```bash
python run_eval.py --provider openrouter --version v0 --suite base --eval-cases data/eval_base.json
```

Đọc các trường chính trong run JSON:

- `summary.case_accuracy`
- `summary.tool_routing_accuracy`
- `summary.argument_accuracy`
- `summary.multiturn_accuracy`
- `summary.provider_error_cases`
- `summary.measured_cases`
- `results[*].result.failures`
- `results[*].result.observed_mismatch`

Điều kiện để metric có giá trị trong suite đang report:

- `provider_error_cases` phải bằng `0`.
- `measured_cases` phải bằng `total_cases`.
- `tool_results` có error phải được review thủ công; PASS ở routing không có nghĩa là tool chạy đúng.

Run JSON cũng lưu `artifact_version`, `prompt_hash`, `tools_hash`, actual tool calls, và actual tool results. Đó là evidence chính cho report.

Optional: parse run JSON into a flat CSV table for analysis:

```bash
python scripts/parse_runs.py runs/ --output analysis/base_runs.csv
```

## Step 2 — Fix one thing

Trong từng vòng tối ưu routing, chỉ sửa:

- `artifacts/system_prompt.md`
- `artifacts/tools.yaml`

Không sửa cases trong `data/eval_base.json`, ngoại trừ field tên tool khi rename theo checklist đồng bộ ở trên.

Đây là giới hạn cho mỗi thí nghiệm prompt/tool declaration, không cấm nhóm viết tool mới. Với tool mới, phải có `TOOL.md`, `tool.py`, đăng ký trong `tools/__init__.py`, thêm declaration vào `tools.yaml`, rồi smoke-test trực tiếp.

Method, not memorized answers:

1. Mở run JSON. Với mỗi case fail, đọc `observed_mismatch`, `failures`, `actual_tool_calls`, `tool_results`.
2. Đặt một giả thuyết: vì sao agent chọn sai.
3. Sửa đúng một thứ để kiểm chứng giả thuyết đó.
4. Chạy lại, so metric trước/sau, rồi ghi version log.

## Step 3 — Run 3 optimization versions

Không chạy cả ba lệnh liên tiếp. Trước mỗi version, sửa một hypothesis rồi mới chạy đúng một lệnh:

```bash
python run_eval.py --provider openrouter --version v1 --suite base --eval-cases data/eval_base.json
python run_eval.py --provider openrouter --version v2 --suite base --eval-cases data/eval_base.json
python run_eval.py --provider openrouter --version v3 --suite base --eval-cases data/eval_base.json
```

Sau mỗi run, fill `artifacts/version_log.csv`:

```text
version,author,changed_artifact,artifact_version,prompt_hash,tools_hash,reason,hypothesis,metric_name,metric_before,metric_after,run_file
```

Quan trọng: v1/v2/v3 phải là 3 vòng cải tiến thật, không phải 3 run copy-paste giống hệt nhau.

## Step 4 — Add team eval

`data/eval_group.json` phải có đúng 10 case:

- 5 single-turn dùng `query`
- 5 multi-turn dùng `turns`

Mỗi case cần:

- `id`
- `phase`: luôn `"B"`
- `failure_type`: một trong `wrong_tool`, `wrong_arg_value`, `wrong_boundary`, `unnecessary_tool`, `out_of_scope`, `missing_info`
- `expect`: `tool_calls` hoặc `no_tool`
- `metadata.what_it_tests`

File `data/eval_group.json` để trống có chủ đích vì phần team eval phải do chính nhóm tự thiết kế.
Cả template trong `starter_v0/` và `solution/` đều trống; điều đó không thay đổi yêu cầu đúng 10 case. Xem [2 case mẫu về schema](starter_v0/samples/eval_group.schema.example.json) (không tính vào 10 case và không nộp thay case của team). Với multi-turn, phần tử cuối của `turns` phải là user turn đang được chấm.

Run:

```bash
python run_eval.py --provider openrouter --version v3 --suite group --eval-cases data/eval_group.json
```

Optional extension eval — không phải điều kiện hoàn thành core; chỉ chạy khi team chọn dùng các capability built-in này:

```bash
python run_eval.py --provider openrouter --version v3 --suite extension --eval-cases data/eval_research_extension.json
```

Nếu đã bỏ optional declarations để isolate core, bật lại chúng trước khi chạy extension.

## Step 5 — Chat live

`chat.py` là cho tương tác multi-round thật. Nó log mỗi turn vào `transcripts/*.transcript.json`.

```bash
python chat.py --provider openrouter --version v3
```

Thử ít nhất 3 live turn: một request research bình thường; một request thiếu thông tin rồi bổ sung ở lượt sau; và một request có hành động nhạy cảm để kiểm tra boundary hỏi lại/xác nhận.

## Chuẩn bị demo

Trước demo, team nên rehearse 3–5 scenario cụ thể để showcase được tool đã làm gì và version nào cải thiện gì.

Checklist tối thiểu:

- khóa artifact trước buổi demo;
- kiểm tra API key, quota, và link demo còn sống;
- mở sẵn logs/run JSON/transcript cần chiếu;
- chuẩn bị fallback run hoặc fallback transcript nếu mạng chập chờn;
- không để lộ secrets trong screenshot, log, hoặc poster;
- cùng một scenario nên được so sánh xuyên suốt v0 → later versions để thấy cải thiện rõ.

Vòng lặp làm việc nên là:

1. đổi một hypothesis;
2. chạy một version;
3. inspect evidence + hash;
4. ghi lại;
5. rồi mới đi tiếp.

Không nên chạy ba bản sao giống hệt nhau chỉ để có tên v1/v2/v3.

## Hoàn thiện report

Hoàn thành `artifacts/REPORT.md`. File này có 2 phần với deadline khác nhau:

- **Phần A — Giới thiệu agent**: ngắn gọn 1 trang để team khác hiểu nhanh agent có tool gì, làm được gì, thử bằng câu hỏi nào. Xong trước 16:30 để làm tài liệu phụ trợ khi demo.
- **Phần B — Chi tiết / Bằng chứng**: bảng đầy đủ v0–v3, failure analysis, eval cases, live chat, reflection — dựa trên log thật. Có thể hoàn thiện sau buổi debate để nộp bài.

Khuyến nghị tối thiểu cho Phần A là markdown trong `REPORT.md`. Nếu muốn show mượt hơn, có thể làm thêm poster HTML/SVG 1 trang để trình bày cùng nội dung.

## Submit

Submit `starter_v0/` with:

- `artifacts/system_prompt.md`
- `artifacts/tools.yaml`
- `artifacts/version_log.csv` với ít nhất `v0`, `v1`, `v2`, `v3`
- `artifacts/REPORT.md`
- `data/eval_group.json` với đúng 10 team cases
- `runs/*.json`
- `analysis/*.csv` nếu có parse run logs
- `transcripts/*.transcript.json`
- implementation của tool mới, code UI, và dependency tương ứng

Do not submit `.env`, API keys, `.venv/`, hoặc cache/build output.
Kênh nộp, quy tắc đặt tên và deadline cuối theo thông báo của giảng viên; team cần xác nhận các thông tin này trước khi zip hoặc gửi repo link.

## Checkpoints — K4 buổi chiều (14:00–18:00)

0. **Kickoff — 14:00–14:15:** chia nhóm, phân vai và mở `starter_v0/`.
1. **Setup — 14:15–14:40:** chuẩn bị môi trường, API keys và chạy provider preflight.
2. **Baseline v0 — 14:40–15:15:** chạy base eval, đọc một failed trace, dựng UI local và ghi bốn metric.
3. **v1 + Tool — 15:15–15:50:** sửa một giả thuyết, hoàn thiện một tool mới, chạy v1 và cập nhật version log.
4. **Nghỉ — 15:50–16:05.**
5. **Eval + v2 — 16:05–16:30:** hoàn thành 10 team eval cases, evidence v2, ba kịch bản demo, Report A và rehearsal.
6. **Demo → Ship — 16:30–17:40:**
   - **Showdown — 16:30–17:15:** giới thiệu, live test và challenge.
   - **v3 + Report B — 17:15–17:35:** áp dụng feedback, chạy v3 và hoàn thiện report bằng evidence.
   - **Final gate — 17:35–17:40:** kiểm tra và chuẩn bị nộp `starter_v0/`.
7. **Kahoot Recap — 17:40–18:00.**
