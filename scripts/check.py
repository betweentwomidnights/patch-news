"""Validate the news feed and its matching Markdown files."""

from datetime import date
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
TOUR_ICONS = ("pencil", "audio-lines", "circle-dot", "grid-2x2", "plus", "waves", "download")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def iso_day(value):
    return isinstance(value, str) and date.fromisoformat(value).isoformat() == value


def valid_text(value, limit):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit and "—" not in value


def validate_diagram(diagram, key):
    check(isinstance(diagram, dict), f"invalid diagram for {key}")
    check(valid_text(diagram.get("title"), 80), f"invalid diagram title for {key}")
    check(valid_text(diagram.get("caption"), 220), f"invalid diagram caption for {key}")
    steps = diagram.get("steps")
    check(isinstance(steps, list) and 2 <= len(steps) <= 5, f"invalid diagram steps for {key}")
    for step in steps:
        check(isinstance(step, dict), f"invalid diagram step for {key}")
        check(valid_text(step.get("label"), 60), f"invalid diagram label for {key}")
        check(valid_text(step.get("detail"), 150), f"invalid diagram detail for {key}")
        url = step.get("url")
        check(valid_text(url, 500) and re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+(?:/[^\s]*)?", url),
              f"invalid diagram link for {key}")


def validate_comparison(chart, key):
    def valid_range(value):
        return (isinstance(value, list) and len(value) == 2
                and all(type(n) in (float, int) and math.isfinite(n) for n in value)
                and value[0] <= value[1])

    check(isinstance(chart, dict), f"invalid comparison for {key}")
    for field, limit in (("title", 80), ("caption", 320), ("unit", 12)):
        check(valid_text(chart.get(field), limit), f"invalid comparison {field} for {key}")
    url = chart.get("url")
    check(valid_text(url, 500) and re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+(?:/[^\s]*)?", url),
          f"invalid comparison link for {key}")
    axis, rows = chart.get("axis"), chart.get("rows")
    check(valid_range(axis) and axis[0] < axis[1] and math.isfinite(axis[1] - axis[0]),
          f"invalid comparison axis for {key}")
    check(isinstance(rows, list) and 1 <= len(rows) <= 5, f"invalid comparison rows for {key}")
    for row in rows:
        check(isinstance(row, dict) and valid_text(row.get("label"), 50), f"invalid comparison row for {key}")
        for stage in ("before", "after"):
            span = row.get(stage)
            check(valid_range(span) and axis[0] <= span[0] <= span[1] <= axis[1],
                  f"invalid comparison {stage} range for {key}")


def validate_tour(tour, key):
    check(isinstance(tour, dict), f"invalid tour for {key}")
    check(valid_text(tour.get("title"), 80), f"invalid tour title for {key}")
    if "caption" in tour:
        check(valid_text(tour["caption"], 220), f"invalid tour caption for {key}")
    slides = tour.get("slides")
    check(isinstance(slides, list) and 2 <= len(slides) <= 7, f"invalid tour slides for {key}")
    for slide in slides:
        check(isinstance(slide, dict), f"invalid tour slide for {key}")
        check(valid_text(slide.get("label"), 60), f"invalid tour slide label for {key}")
        check(valid_text(slide.get("detail"), 150), f"invalid tour slide detail for {key}")
        check(slide.get("icon") in TOUR_ICONS, f"invalid tour slide icon for {key}")


def validate_kit(kit, key):
    check(isinstance(kit, dict), f"invalid kit for {key}")
    check(valid_text(kit.get("title"), 80), f"invalid kit title for {key}")
    check(valid_text(kit.get("caption"), 220), f"invalid kit caption for {key}")
    pads, folders = kit.get("pads"), kit.get("folders")
    check(isinstance(pads, list) and len(pads) == 8 and all(valid_text(pad, 24) for pad in pads),
          f"invalid kit pads for {key}")
    check(isinstance(folders, list) and 1 <= len(folders) <= 5 and
          all(valid_text(folder, 40) for folder in folders), f"invalid kit folders for {key}")


def main():
    index = json.loads((ROOT / "index.json").read_text())
    days, posts = index["days"], index["posts"]
    check(index["version"] == 1, "unsupported index version")
    check(index["checkedThrough"] == max(days, default=None), "wrong checked-through date")
    posted_days = set()
    for key, day in days.items():
        check(iso_day(key), f"invalid date {key}")
        check(day["status"] in ("posted", "quiet"), f"invalid status for {key}")
        for name in ("releases", "merges"):
            check(type(day[name]) is int and day[name] >= 0, f"invalid {name} for {key}")
        if day["status"] == "posted":
            posted_days.add(key)

    check(len(posts) == len(posted_days), "wrong number of index entries")
    check({post["date"] for post in posts} == posted_days, "index dates don't match posted days")
    check({post.stem for post in (ROOT / "posts").glob("*.md")} == posted_days,
          "post files don't match posted days")
    for post in posts:
        key, title = post["date"], post["title"]
        check(0 < len(title.strip()) <= 100 and "—" not in title, f"invalid title for {key}")
        if "summary" in post:
            summary = post["summary"]
            check(isinstance(summary, str) and 0 < len(summary.strip()) <= 160 and "—" not in summary,
                  f"invalid summary for {key}")
        if "diagram" in post:
            validate_diagram(post["diagram"], key)
        if "comparison" in post:
            validate_comparison(post["comparison"], key)
        if "tour" in post:
            validate_tour(post["tour"], key)
        if "kit" in post:
            validate_kit(post["kit"], key)
        videos = post.get("videos", [])
        check(isinstance(videos, list), f"invalid videos for {key}")
        for video in videos:
            check(isinstance(video, dict), f"invalid video for {key}")
            video_id, video_title = video.get("id"), video.get("title")
            check(isinstance(video_id, str) and re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id),
                  f"invalid video id for {key}")
            check(isinstance(video_title, str) and bool(video_title.strip()) and len(video_title) <= 100,
                  f"invalid video title for {key}")
        check(len({video["id"] for video in videos}) == len(videos), f"duplicate video for {key}")
        markdown = (ROOT / "posts" / f"{key}.md").read_text().strip()
        check(0 < len(markdown) < 8000 and "—" not in markdown, f"invalid Markdown for {key}")
        links = re.findall(r"\[[^\]\n]+\]\(([^)]+)\)", markdown)
        check((links or videos) and all(link.startswith("https://github.com/") for link in links),
              f"missing or invalid source links for {key}")
    print(f"checked {len(days)} days and {len(posts)} posts")


if __name__ == "__main__":
    main()
