#!/usr/bin/env python3
"""Compare an ATC FET export with a project opened and saved by native FET.

FET 7.14.2 rewrites a small number of equivalent XML field names when it
saves a project. This checker normalizes only those known aliases and then
compares resources, activities, and active/inactive constraints semantically.
It does not prove that the ATC browser importer accepts the file.
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


FIELD_ALIASES = {
    "ConstraintTeacherMaxGapsPerWeek": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMaxGapsPerDay": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMaxHoursDaily": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMaxHoursContinuously": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMaxSpanPerDay": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMinDaysPerWeek": {"Teacher_Name": "Teacher"},
    "ConstraintTeacherMaxDaysPerWeek": {"Teacher_Name": "Teacher"},
    "ConstraintActivityPreferredStartingTime": {
        "Preferred_Day": "Day",
        "Preferred_Hour": "Hour",
    },
}

RESOURCE_LISTS = (
    "Days_List",
    "Hours_List",
    "Subjects_List",
    "Teachers_List",
    "Students_List",
    "Activity_Tags_List",
    "Rooms_List",
)


def normalize(element: ET.Element) -> Any:
    aliases = FIELD_ALIASES.get(element.tag, {})
    children = []
    for child in list(element):
        normalized_tag = aliases.get(child.tag, child.tag)
        child_value = normalize(child)
        # Native FET adds empty optional long-name fields to day/hour records.
        if child_value == "":
            continue
        children.append((normalized_tag, child_value))
    if not children:
        return (element.text or "").strip()
    return tuple(sorted(children, key=lambda pair: (pair[0], json.dumps(pair[1], ensure_ascii=False, sort_keys=True))))


def required(parent: ET.Element, tag: str, source: Path) -> ET.Element:
    node = parent.find(tag)
    if node is None:
        raise ValueError(f"{source}: missing <{tag}>")
    return node


def parse(path: Path) -> ET.Element:
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        raise ValueError(f"{path}: {error}") from error
    if root.tag != "fet" or root.attrib.get("version") != "7.14.2":
        raise ValueError(f"{path}: expected a FET 7.14.2 <fet> project")
    for tag in (*RESOURCE_LISTS, "Activities_List", "Time_Constraints_List", "Space_Constraints_List"):
        required(root, tag, path)
    return root


def compare_section(left: ET.Element, right: ET.Element, tag: str, left_path: Path, right_path: Path) -> int:
    a = required(left, tag, left_path)
    b = required(right, tag, right_path)
    left_items = sorted((normalize(item) for item in list(a)), key=lambda value: json.dumps(value, ensure_ascii=False, sort_keys=True))
    right_items = sorted((normalize(item) for item in list(b)), key=lambda value: json.dumps(value, ensure_ascii=False, sort_keys=True))
    if left_items != right_items:
        raise ValueError(f"{tag} differs after known FET field-name normalization")
    return len(left_items)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atc_export", type=Path, help="ATC-generated .fet file before native FET save")
    parser.add_argument("native_saved", type=Path, help="same project after opening and saving in native FET")
    args = parser.parse_args()
    try:
        before = parse(args.atc_export)
        after = parse(args.native_saved)
        counts = {tag: compare_section(before, after, tag, args.atc_export, args.native_saved) for tag in RESOURCE_LISTS}
        counts["activities"] = compare_section(before, after, "Activities_List", args.atc_export, args.native_saved)
        counts["time constraints"] = compare_section(before, after, "Time_Constraints_List", args.atc_export, args.native_saved)
        counts["space constraints"] = compare_section(before, after, "Space_Constraints_List", args.atc_export, args.native_saved)
    except ValueError as error:
        print(f"FET round-trip check failed: {error}", file=sys.stderr)
        return 1

    print("FET 7.14.2 semantic XML round-trip passed (known field aliases normalized).")
    for name, count in counts.items():
        print(f"  {name}: {count}")
    print("  Browser importer: not exercised by this check.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
