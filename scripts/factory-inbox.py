"""Wait for new Factory comments. Requires authenticated GitHub CLI."""
import argparse
import json
import subprocess
import time

parser = argparse.ArgumentParser()
parser.add_argument("--wait", type=int, default=0, help="seconds to wait for a new message")
args = parser.parse_args()
deadline = time.monotonic() + args.wait
seen = set()
first = True
while True:
    started = time.monotonic()
    messages = []
    for number in (31, 29, 28):
        endpoint = f"repos/Ric-lab/King-Rico/issues/{number}/comments?per_page=100"
        pages = subprocess.check_output(["gh", "api", "--paginate", "--jq", ".", endpoint], timeout=30).splitlines()
        for page in pages:
            for item in json.loads(page):
                if item["id"] not in seen:
                    seen.add(item["id"])
                    messages.append((item["created_at"], item["html_url"], item["body"]))
    for date, link, body in sorted(messages)[-5 if first else 0:]:
        print(date, link, json.dumps(body, ensure_ascii=False), flush=True)
    if messages and not first:
        break
    if time.monotonic() >= deadline:
        break
    first = False
    time.sleep(max(0, min(started + 5, deadline) - time.monotonic()))
    if time.monotonic() >= deadline:
        break
