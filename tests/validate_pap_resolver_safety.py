#!/usr/bin/env python3
"""Static safety regression tests for the MODAVO PAP resolver."""
from pathlib import Path
import re
import sys

source_path = Path("modavo-ml-pap-resolver.php")
if not source_path.is_file():
    sys.exit("FAIL: modavo-ml-pap-resolver.php not found")
source = source_path.read_text(encoding="utf-8")


def method_body(name):
    pattern = rf"\b(?:private|public|protected)\s+static\s+function\s+{re.escape(name)}\s*\([^)]*\)\s*\{{"
    match = re.search(pattern, source)
    if not match:
        sys.exit(f"FAIL: could not locate method {name}()")
    next_method = re.search(
        r"\n\s{4}(?:private|public|protected)\s+static\s+function\s+",
        source[match.end():],
    )
    end = match.end() + next_method.start() if next_method else len(source)
    return source[match.end():end]


process_target = method_body("process_target")
assert "$post->post_status !== 'draft'" in process_target, (
    "process_target() must reject non-draft PAP records"
)
assert "$post->post_type !== 'papafpro_product'" in process_target, (
    "process_target() must restrict processing to PAP products"
)

update_existing = method_body("update_existing")
assert "$post->post_type !== 'papafpro_product'" in update_existing
assert "$post->post_status !== 'draft'" in update_existing
assert "update_post_meta($post_id, 'papafpro_affiliate_price'" in update_existing

audit = method_body("audit_published")
assert "'post_type'=>'papafpro_product'" in audit
assert "'post_status'=>'publish'" in audit
for forbidden in ("update_post_meta(", "add_post_meta(", "delete_post_meta(",
                  "update_post(", "wp_update_post(", "wp_delete_post("):
    assert forbidden not in audit, (
        f"audit_published() must remain read-only; found {forbidden}"
    )

assert "is_numeric($data['price'])" in update_existing
assert "(float)$data['price'] > 0" in update_existing

print("PASS: PAP processing is restricted to drafts.")
print("PASS: final write path independently enforces PAP draft status.")
print("PASS: published-product audit is read-only.")
print("PASS: native price writes require a positive numeric value.")
