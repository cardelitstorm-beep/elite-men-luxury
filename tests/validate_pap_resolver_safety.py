#!/usr/bin/env python3
"""Static safety regression tests for the MODAVO PAP resolver."""
from pathlib import Path
import re
import sys

source_path = Path("modavo-ml-pap-resolver.php")
if not source_path.is_file():
    sys.exit("FAIL: modavo-ml-pap-resolver.php not found")
source = source_path.read_text(encoding="utf-8")


def method_body(name, next_name):
    pattern = (
        rf"private static function {re.escape(name)}\([^)]*\)\s*\{{"
        rf"(.*?)\n    \}}\n    private static function {re.escape(next_name)}\("
    )
    match = re.search(pattern, source, re.S)
    if not match:
        sys.exit(f"FAIL: could not locate method {name}()")
    return match.group(1)


# The single-record entry point must reject every non-draft status before resolving.
process_target = method_body("process_target", "render")
assert "$post->post_status !== 'draft'" in process_target, (
    "process_target() must reject non-draft PAP records"
)
assert "$post->post_type !== 'papafpro_product'" in process_target, (
    "process_target() must restrict processing to PAP products"
)

# The final write function must independently enforce the same guard.
update_existing = method_body("update_existing", "audit_published")
assert "$post->post_type !== 'papafpro_product'" in update_existing
assert "$post->post_status !== 'draft'" in update_existing
assert "update_post_meta($post_id, 'papafpro_affiliate_price'" in update_existing

# Published audit must query only published PAP products and remain read-only.
audit = method_body("audit_published", "process_target")
assert "'post_type'=>'papafpro_product'" in audit
assert "'post_status'=>'publish'" in audit
for forbidden in ("update_post_meta(", "add_post_meta(", "delete_post_meta(",
                  "update_post(", "wp_update_post(", "wp_delete_post("):
    assert forbidden not in audit, (
        f"audit_published() must remain read-only; found {forbidden}"
    )

# Native price writes must be conditional on a positive numeric value.
assert "is_numeric($data['price'])" in update_existing
assert "(float)$data['price'] > 0" in update_existing

print("PASS: PAP processing is restricted to drafts.")
print("PASS: final write path independently enforces PAP draft status.")
print("PASS: published-product audit is read-only.")
print("PASS: native price writes require a positive numeric value.")
