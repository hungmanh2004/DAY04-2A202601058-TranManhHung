---
name: summary
track: team
kind: live_api
provider: openai
requires_env: [OPENAI_API_KEY]
inputs: [text, style, language, max_words]
outputs: [summary]
side_effect: false
---
# summary

Tóm tắt nội dung văn bản thô (bài báo, tweet, bài viết bất kỳ) bằng OpenAI.

## Khi nào dùng

- Sau khi đã `fetch` nội dung một URL và muốn tóm tắt gọn phần `summary` của kết quả.
- Khi có đoạn văn bản dài và người dùng muốn đọc nhanh ý chính.
- KHÔNG dùng để tìm kiếm thông tin — hãy dùng `lookup` hoặc `fetch` trước.

## Arguments

| Tham số    | Kiểu    | Mặc định | Mô tả |
|------------|---------|----------|-------|
| `text`     | string  | —        | **Bắt buộc.** Nội dung thô cần tóm tắt. |
| `style`    | string  | `"brief"` | Kiểu tóm tắt: `brief` (đoạn ngắn), `bullets` (gạch đầu dòng), `headline` (1 câu). |
| `language` | string  | `"vi"`   | Ngôn ngữ đầu ra: `vi` (tiếng Việt) hoặc `en` (tiếng Anh). |
| `max_words`| integer | `150`    | Số từ tối đa (chỉ áp dụng với style `brief`). |

## Output

```json
{
  "tool": "summary",
  "style": "brief",
  "language": "vi",
  "summary": "Nội dung tóm tắt...",
  "error": null
}
```

## Smoke test

```bash
python -c "
from pathlib import Path
from env_loader import load_lab_env
load_lab_env(Path.cwd())
from tools import TOOL_FUNCTIONS as T
r = T['summary'](text='OpenAI has released GPT-5, a new model that significantly outperforms its predecessors on reasoning benchmarks. The model is available via API starting today.', style='brief', language='vi')
print({'error': r.get('error'), 'summary': r.get('summary')})
"
```

PASS khi `error` là `None` và `summary` không rỗng.
