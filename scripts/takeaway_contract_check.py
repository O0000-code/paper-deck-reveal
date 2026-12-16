#!/usr/bin/env python3
"""Validate the evidence-bound, two-source take-away contract.

This checker is deliberately small and deterministic. It validates the structured
input before layout, then optionally checks that an opt-in rendered page preserves
the same groups, item ids, evidence rows, and transfer rows. Semantic worth still
requires a human source read; this script catches schema drift and result parroting.
"""

from __future__ import annotations

import argparse
import copy
import html as html_lib
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "takeaway_contract"
GROUPS = ("outside_structure", "inside_structure")
GROUP_LABELS = {
    "outside_structure": "固有结构之外的亮点",
    "inside_structure": "固有结构内值得学的做法",
}
RESULT_LEAD = re.compile(r"^(?:本研究|研究|结果|实验\s*[0-9一二三四五六七八九十]*)[^。；]{0,12}(?:发现|显示|表明|支持|证实|得到)")


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _norm(value: object) -> str:
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", _text(value).lower())


def _looks_like_result_paraphrase(move: str, result_claims: list[str]) -> bool:
    move_norm = _norm(move)
    if RESULT_LEAD.search(move.strip()):
        return True
    for claim in result_claims:
        claim_norm = _norm(claim)
        if not move_norm or not claim_norm:
            continue
        if move_norm == claim_norm:
            return True
        shorter, longer = sorted((move_norm, claim_norm), key=len)
        if len(shorter) >= 12 and shorter in longer:
            return True
        if SequenceMatcher(None, move_norm, claim_norm).ratio() >= 0.88:
            return True
    return False


def validate_payload(payload: dict) -> list[str]:
    errors: list[str] = []
    root = payload.get("takeaway_input")
    if not isinstance(root, dict):
        return ["missing object: takeaway_input"]

    status = root.get("status")
    if status not in {"ready", "insufficient_evidence"}:
        errors.append("takeaway_input.status must be ready or insufficient_evidence")

    result_claims_raw = root.get("result_claims_for_dedup", [])
    if not isinstance(result_claims_raw, list):
        errors.append("result_claims_for_dedup must be an array")
        result_claims_raw = []
    result_claims: list[str] = []
    for index, claim in enumerate(result_claims_raw):
        if not isinstance(claim, dict) or not _text(claim.get("id")) or not _text(claim.get("text")):
            errors.append(f"result_claims_for_dedup[{index}] needs non-empty id and text")
            continue
        result_claims.append(_text(claim["text"]))
    if status == "ready" and not result_claims:
        errors.append("ready take-away input needs at least one result_claims_for_dedup item")

    seen_ids: set[str] = set()
    total = 0
    for group_name in GROUPS:
        items = root.get(group_name)
        if not isinstance(items, list):
            errors.append(f"{group_name} must be an array (use [] when unsupported)")
            continue
        total += len(items)
        for index, item in enumerate(items):
            where = f"{group_name}[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{where} must be an object")
                continue
            item_id = _text(item.get("id"))
            if not item_id:
                errors.append(f"{where}.id is required")
            elif item_id in seen_ids:
                errors.append(f"duplicate takeaway id: {item_id}")
            else:
                seen_ids.add(item_id)
            for field in ("title", "move"):
                if not _text(item.get(field)):
                    errors.append(f"{where}.{field} is required")

            evidence = item.get("evidence")
            if not isinstance(evidence, dict):
                errors.append(f"{where}.evidence is required")
            else:
                for field in ("locator", "basis"):
                    if not _text(evidence.get(field)):
                        errors.append(f"{where}.evidence.{field} is required")

            transfer = item.get("transfer")
            if not isinstance(transfer, dict):
                errors.append(f"{where}.transfer is required")
            else:
                for field in ("situation", "action"):
                    if not _text(transfer.get(field)):
                        errors.append(f"{where}.transfer.{field} is required")

            move = _text(item.get("move"))
            if move and _looks_like_result_paraphrase(move, result_claims):
                errors.append(f"{where}.move looks like a result restatement, not a transferable research move")

    if status == "ready" and not 2 <= total <= 4:
        errors.append(f"ready take-away input must contain 2-4 items in total; found {total}")
    if status == "insufficient_evidence" and total > 1:
        errors.append(f"insufficient_evidence may retain at most one supported item; found {total}")
    return errors


def _strip_tags(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def _attr(tag: str, name: str) -> str:
    match = re.search(rf"\b{re.escape(name)}\s*=\s*(['\"])(.*?)\1", tag, flags=re.I | re.S)
    return html_lib.unescape(match.group(2)).strip() if match else ""


def validate_html(payload: dict, html_path: Path) -> list[str]:
    errors: list[str] = []
    root = payload["takeaway_input"]
    source = html_path.read_text(encoding="utf-8")
    sections = re.findall(
        r"<section\b(?=[^>]*\bdata-takeaway-contract\s*=\s*['\"]v1['\"])[^>]*>(.*?)</section>",
        source,
        flags=re.I | re.S,
    )
    if root.get("status") == "insufficient_evidence":
        return [] if not sections else ["insufficient_evidence input must not render a dedicated take-away section"]
    if len(sections) != 1:
        return [f"expected exactly one data-takeaway-contract=v1 section; found {len(sections)}"]

    section = sections[0]
    group_tags = list(re.finditer(r"<div\b[^>]*\bdata-takeaway-group\s*=\s*(['\"])(.*?)\1[^>]*>", section, flags=re.I | re.S))
    rendered: dict[str, dict] = {}
    for index, match in enumerate(group_tags):
        name = html_lib.unescape(match.group(2)).strip()
        end = group_tags[index + 1].start() if index + 1 < len(group_tags) else len(section)
        block = section[match.end():end]
        headings = re.findall(r"<[^>]+class\s*=\s*(['\"])[^'\"]*\bh2sub\b[^'\"]*\1[^>]*>(.*?)</[^>]+>", block, flags=re.I | re.S)
        heading_text = _strip_tags(headings[0][1]) if headings else ""
        card_tags = list(re.finditer(r"<div\b(?=[^>]*class\s*=\s*['\"][^'\"]*\btakeaway\b)(?=[^>]*data-takeaway-id\s*=)[^>]*>", block, flags=re.I | re.S))
        cards: dict[str, dict[str, str]] = {}
        for card_index, card_match in enumerate(card_tags):
            card_end = card_tags[card_index + 1].start() if card_index + 1 < len(card_tags) else len(block)
            card_tag = card_match.group(0)
            card_block = block[card_match.end():card_end]
            item_id = _attr(card_tag, "data-takeaway-id")
            roles: dict[str, str] = {}
            for role in ("evidence", "transfer"):
                role_match = re.search(
                    rf"<[^>]+\bdata-role\s*=\s*(['\"]){role}\1[^>]*>(.*?)</[^>]+>",
                    card_block,
                    flags=re.I | re.S,
                )
                roles[role] = _strip_tags(role_match.group(2)) if role_match else ""
            cards[item_id] = roles
        if name in rendered:
            errors.append(f"duplicate rendered group: {name}")
        rendered[name] = {"heading": heading_text, "cards": cards}

    for group_name in GROUPS:
        expected_items = root[group_name]
        actual = rendered.get(group_name)
        if not expected_items:
            if actual is not None:
                errors.append(f"empty group rendered with a heading: {group_name}")
            continue
        if actual is None:
            errors.append(f"missing rendered group: {group_name}")
            continue
        if actual["heading"] != GROUP_LABELS[group_name]:
            errors.append(f"{group_name} heading mismatch: {actual['heading']!r}")
        expected_ids = {_text(item.get("id")) for item in expected_items}
        actual_ids = set(actual["cards"])
        if actual_ids != expected_ids:
            errors.append(f"{group_name} ids differ: expected {sorted(expected_ids)}, found {sorted(actual_ids)}")
        for item_id, roles in actual["cards"].items():
            if not roles["evidence"]:
                errors.append(f"rendered {item_id} missing non-empty evidence row")
            if not roles["transfer"]:
                errors.append(f"rendered {item_id} missing non-empty transfer row")

    unknown = set(rendered) - set(GROUPS)
    if unknown:
        errors.append(f"unknown rendered groups: {sorted(unknown)}")
    return errors


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run_self_test() -> list[str]:
    failures: list[str] = []
    for stem in ("single_study", "multi_study"):
        payload_path = FIXTURE_DIR / f"{stem}.json"
        html_path = FIXTURE_DIR / f"{stem}_deck" / "index.html"
        payload = load_json(payload_path)
        valid_errors = validate_payload(payload) + validate_html(payload, html_path)
        if valid_errors:
            failures.append(f"{stem} valid fixture failed: {'; '.join(valid_errors)}")

    baseline = load_json(FIXTURE_DIR / "single_study.json")
    missing_evidence = copy.deepcopy(baseline)
    del missing_evidence["takeaway_input"]["outside_structure"][0]["evidence"]
    if not any("evidence is required" in error for error in validate_payload(missing_evidence)):
        failures.append("negative control did not reject deleted evidence")

    result_parrot = copy.deepcopy(baseline)
    result_parrot["takeaway_input"]["outside_structure"][0]["move"] = baseline["takeaway_input"]["result_claims_for_dedup"][0]["text"]
    if not any("result restatement" in error for error in validate_payload(result_parrot)):
        failures.append("negative control did not reject a result restatement")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="structured take-away JSON")
    parser.add_argument("--html", type=Path, help="assembled deck index.html")
    parser.add_argument("--self-test", action="store_true", help="run bundled single-study, multi-study, and negative fixtures")
    args = parser.parse_args()
    if args.self_test:
        failures = run_self_test()
        if failures:
            print("FAIL")
            for failure in failures:
                print(f"- {failure}")
            return 1
        print("PASS: single-study + multi-study fixtures; deleted-evidence + result-restatement negatives rejected")
        return 0
    if not args.input:
        parser.error("--input is required unless --self-test is used")
    payload = load_json(args.input)
    errors = validate_payload(payload)
    if args.html and not errors:
        errors.extend(validate_html(payload, args.html))
    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
