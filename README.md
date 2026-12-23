# korea-support-programs

Turn open Korean government support programs (grants, vouchers, R&D, export, hiring and startup funding) from 기업마당 (BizInfo) into clean JSON.

- Apify Actor: https://apify.com/kaelbuilds/korea-support-programs
- Apify Task example (startup grants, category 09): https://apify.com/kaelbuilds/korea-support-programs/examples/korean-startup-grants
- Auto-generated API reference: https://apify.com/kaelbuilds/korea-support-programs.md

Source: 기업마당 (BizInfo, https://www.bizinfo.go.kr), the official support-program announcement portal run by Korea's Ministry of SMEs and Startups (중소벤처기업부). No login, no API key.

## Why

기업마당 publishes announcements from central ministries, local governments and public agencies, roughly 1,000 live programs at any time. The site has no public API and no English version. If you track openings for a company, a client or a research project, you end up checking an HTML search page every day.

This Actor does that check for you:

- Filters: keyword (Korean, matched on the title), category (지원분야), region (province or metro city), jurisdiction (central or local), only open, sort by deadline or registration date, registered after a date.
- Detail fields: summary, how to apply, contact, attachments.
- Delta mode (`onlyNew`): returns only programs that were not returned in earlier runs, so a daily schedule gives you only the new announcements.
- English labels: `categoryEn`, ISO dates, `daysLeft` computed against KST.

## Input

| Input | Default | Meaning |
|---|---|---|
| `keywords` | `[]` | Korean keywords searched in the title, for example `["로봇"]`, `["수출", "바이오"]`, `["청년창업"]`. Each keyword is searched separately, results are merged and de-duplicated. |
| `category` | `"ALL"` | `01` 금융 · `02` 기술 · `03` 인력 · `07` 수출 · `08` 내수 · `09` 창업 · `10` 경영 · `12` 기타 |
| `region` | `"ALL"` | Province or metro city code (서울 `6110000`, 부산 `6260000`, 경기 `6410000`, ... all 16 are in the input schema) |
| `jurisdiction` | `"ALL"` | `CENTRAL`, `LOCAL`, or `ALL` |
| `onlyOpen` | `true` | Drop programs whose application period already ended |
| `sortBy` | `"deadline"` | `deadline` (closing soonest) or `newest` |
| `registeredAfter` | `""` | `YYYY-MM-DD`; keep programs registered on or after this date |
| `onlyNew` | `false` | Delta mode: only programs not seen in earlier runs of this Actor |
| `includeDetails` | `true` | Fetch each program's detail page (summary, how to apply, contact, attachments) |
| `maxItems` | `30` | 1 to 100; also the billing cap |

Example: open startup programs, deadline first (this is the Apify Task example, also in [`examples/input_startup_grants.json`](./examples/input_startup_grants.json)):

```json
{
  "keywords": [],
  "category": "09",
  "region": "ALL",
  "jurisdiction": "ALL",
  "onlyOpen": true,
  "sortBy": "deadline",
  "registeredAfter": "",
  "onlyNew": false,
  "includeDetails": true,
  "maxItems": 30
}
```

## Output

One dataset item per program. Fields: `id`, `url`, `title`, `category`, `categoryEn`, `ministry`, `agency`, `applicationPeriod`, `applicationStart`, `applicationEnd`, `status`, `daysLeft`, `registeredAt`, `views`, `regions`, `nationwide`, `hashtags`, `summary`, `howToApply`, `contact`, `attachments[]`.

`status` is one of `open`, `upcoming`, `closed`, `rolling`, `unknown`. `daysLeft` is an integer or `null` for rolling programs. Titles and summaries stay in Korean because the source is Korean only.

Trimmed sample from a real run on 2026-12-23:

```json
{
  "id": "PBLN_000000000128336",
  "url": "https://www.bizinfo.go.kr/sii/siia/selectSIIA200Detail.do?pblancId=PBLN_000000000128336",
  "title": "2027년 희망리턴패키지 재기사업화(재창업) 홈플러스 피해 소상공인 지원 모집 공고",
  "category": "창업",
  "categoryEn": "Startup",
  "ministry": "중소벤처기업부",
  "agency": "소상공인시장진흥공단",
  "applicationPeriod": "2026-12-09 ~ 2026-12-23",
  "applicationStart": "2026-12-09",
  "applicationEnd": "2026-12-23",
  "status": "open",
  "daysLeft": 0,
  "registeredAt": "2026-12-10",
  "views": 34728,
  "regions": [],
  "nationwide": true,
  "hashtags": ["재기사업", "재창업진단", "실전교육", "2026", "재창업", "..."],
  "summary": "홈플러스 입점 소상공인의 안정적 재기를 지원하기 위한 2027년 ...",
  "howToApply": "온라인 접수 (소상공인24)",
  "contact": "(사업관련 문의) 소진공 통합콜센터 1533-0100 / ...",
  "attachments": [
    {
      "name": "「2027년 희망리턴패키지 재기사업화(재창업)」 홈플러스 피해 소상공인 지원 소상공인 모집 공고.pdf",
      "url": "https://www.bizinfo.go.kr/cmm/fms/fileDown.do?atchFileId=FILE_000000000782082&fileSn=1&downloadToken=..."
    }
  ]
}
```

The full 30-record run is in [`examples/sample_output.json`](./examples/sample_output.json).

## Run it

### 1. Apify Console (no code)

Open the Actor page and press Start, or open the Task example and run it as-is: https://apify.com/kaelbuilds/korea-support-programs/examples/korean-startup-grants

### 2. Apify CLI

```bash
echo '{"category":"09","onlyOpen":true,"maxItems":30}' | \
  apify call kaelbuilds/korea-support-programs --silent --output-dataset
```

### 3. Python (apify-client)

The script is in [`examples/python_client.py`](./examples/python_client.py).

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_API_TOKEN>")
run = client.actor("kaelbuilds/korea-support-programs").call(run_input={
    "keywords": ["로봇"],
    "onlyOpen": True,
    "includeDetails": True,
    "maxItems": 20,
})

for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["daysLeft"], item["title"])
```

### 4. MCP server (Claude, Cursor and other MCP clients)

Apify hosts an MCP server. Add the block below to your MCP config (also in [`examples/mcp_config.json`](./examples/mcp_config.json)). The first connect signs you in with OAuth, so no token is stored in the config.

```json
{
  "mcpServers": {
    "apify": {
      "type": "http",
      "url": "https://mcp.apify.com/?tools=actors,docs,kaelbuilds/korea-support-programs,apify/web-fetch,apify/web-search"
    }
  }
}
```

Then ask your assistant to run it, for example: "run the Korean startup grants Actor and list the 10 closest deadlines".

## Daily alerts for new programs only

Schedule the Actor once a day (for example 08:00 KST) with `onlyNew: true` and your filter. The seen list is stored in the Actor's named key-value store `korea-support-programs-state` (record `STATE`, last 5,000 IDs), so each run returns only programs that were not returned before. Forward the dataset to Slack, n8n, email or a spreadsheet as you like.

## Cost and speed

The Actor is on Apify's pay per usage pricing: you pay only the platform usage of the run. A measured 30-program run with detail pages took 67 seconds at 256 MB and cost $0.0012 of usage (2026-12-23). `maxItems` is capped at 100.

## How it works, and limits

- Reads public BizInfo list and detail pages over HTTPS (robots.txt disallows only `/lib`; checked 2026-12-23). No login, no cookies, no proxy.
- Throttled: about one list page per 0.25 s and one detail page per 0.35 s. A 30-program run takes roughly 15 to 70 seconds.
- Titles and summary text are Korean only. `categoryEn` and ISO dates are English-friendly.
- Attachment URLs include a short-lived `downloadToken` issued by BizInfo, so download attachments soon after the run.
- If BizInfo changes its HTML, the parser may need a small update.
- Unofficial wrapper. Not affiliated with or endorsed by 기업마당 or 중소벤처기업부. Each record keeps the original `url`; check BizInfo's terms before republishing the full text.

## 한국어 요약

기업마당(BizInfo)의 열린 지원사업 공고를 조건(키워드, 분야, 지역, 마감 여부, 정렬)으로 골라 JSON 데이터셋으로 돌려주는 Apify Actor입니다. 목록과 상세 페이지에서 제목, 분야, 소관부처, 수행기관, 접수 기간, 남은 일수, 요약, 신청 방법, 문의처, 첨부파일을 가져오고, `onlyNew`로 스케줄 실행마다 새 공고만 받을 수 있습니다. 로그인이나 API 키는 필요 없고 Apify 사용료만 지불합니다(30건 실행 실측 67초, $0.0012). 입력과 출력 필드는 위 표를 참고하세요.

## License

MIT for the example code and documentation in this repository. The collected program text belongs to its authors; see the source links.
