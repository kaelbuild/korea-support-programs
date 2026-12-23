"""Run kaelbuilds/korea-support-programs and print open programs by deadline.

Install:  pip install apify-client
Token:    https://console.apify.com/settings/integrations  (or set APIFY_TOKEN)
"""

import os

from apify_client import ApifyClient

APIFY_TOKEN = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_API_TOKEN>")

# Example: 기업마당 (BizInfo) open startup programs, deadline first.
RUN_INPUT = {
    "keywords": [],
    "category": "09",
    "region": "ALL",
    "jurisdiction": "ALL",
    "onlyOpen": True,
    "sortBy": "deadline",
    "onlyNew": False,
    "includeDetails": True,
    "maxItems": 30,
}


def main() -> None:
    client = ApifyClient(APIFY_TOKEN)
    run = client.actor("kaelbuilds/korea-support-programs").call(run_input=RUN_INPUT)

    dataset_id = run.default_dataset_id
    print(f"Dataset: https://console.apify.com/storage/datasets/{dataset_id}")

    for item in client.dataset(dataset_id).iterate_items():
        left = item.get("daysLeft")
        left_text = "rolling" if left is None else f"D-{left}"
        print(f"{left_text:>8}  [{item['categoryEn']}]  {item['title']}")


if __name__ == "__main__":
    main()
