# patch news

this is the public development log for the collabage patch. the [website](https://github.com/betweentwomidnights/the-patch-next) reads this repo at runtime.

## run the daily review

use [TASK.md](TASK.md) for a standalone ChatGPT Work scheduled task on the web. choose GPT-6.2 Sol at standard speed and schedule it for 7:17 a.m. in `America/Phoenix`. connect GitHub with read access to the repos in [repos.json](repos.json) and write access here. the task uses your ChatGPT allowance and existing GitHub connection.

start with a manual run in the Work chat that will own the schedule. point its writes at the `preview` branch and replay november 19, 2026 and november 22, 2026 using the previous day's context. compare the first day’s small visualizer change with the installable Mac preview on the second day. verify the resulting commit on GitHub before pointing the saved task at `main`.

for a local replay with an existing GitHub CLI sign-in, run:

```sh
python3 scripts/collect.py --from 2026-11-20 --through 2026-11-23
```

the collector reads repo metadata, published releases, pull requests and default-branch commits. an older PR's current body can contain edits from after the replay date. use evidence within the edition’s window. the collector prints the UTC start and stop and labels each result with its edition.

## when a news day ends

editions roll over at 4 a.m. Arizona time (America/Phoenix). the edition dated december 2 covers 4 a.m. december 2 up to 4 a.m. december 3. the 7:17 a.m. scheduled run has the previous edition’s complete window.

december 1 is the one longer edition, from midnight december 1 up to 4 a.m. december 2. editions through november 30 keep their original midnight windows.

## feed format

- `posts/YYYY-MM-DD.md` contains short paragraphs with ordinary Markdown links to GitHub. the title lives in the index. use blank lines between paragraphs.
- `index.json` has a `version` of 1, a `checkedThrough` date or null, a `days` map keyed by date, and a `posts` array of date and title pairs. a post can also include a `summary`: one plain sentence, under 160 characters, that someone who has never used gary could follow (the site shows it under the title and in the archive). a post can also include a `diagram` with a title, two to five steps, and a caption. each step has a `label`, `detail`, and public GitHub `url`. a post can also include a `comparison` with `title`, `caption`, a public GitHub `url`, a short `unit`, an `axis` of two increasing numbers, and one to five `rows`. each row has a `label` and two ordered numeric ranges, `before` and `after`, within the axis. equal endpoints show one measurement. see november 30 in the index for an example of both visuals.
- a post can also include a `tour` with a `title`, an optional `caption`, and two to seven ordered `slides`. each slide has a `label`, a `detail`, and an `icon` from `pencil`, `audio-lines`, `circle-dot`, `grid-2x2`, `plus`, `waves`, and `download`. the site draws the icons. see december 6 in the index for an example.
- a post can include a `kit` illustration with a `title`, eight short `pads` labels, one to five `folders` labels, and a `caption` identifying the example. see december 6 for a tour and a kit in the same post.
- each recorded day has a `status` of `posted` or `quiet` and a nonnegative integer count of `releases` and `merges`. count public releases, including published prereleases, by publication time within the edition. count distinct PRs merged to default branches by merge time within the same window. the chart leaves a gap for an unchecked date.
- for each posted day there is exactly one index entry and Markdown file. quiet days have no post. `checkedThrough` is the most recent successfully checked edition date.

commit a new post and its index entry together. user-facing corrections can be made by editing the dated file and its title in the same commit. use `python3 scripts/check.py` to check the index and its files before pushing.

### youtube videos

an index post may have a `videos` array. each entry has a YouTube `id` (11 characters using letters, digits, underscores or hyphens) and the published `title` (up to 100 characters). the site builds the thumbnail and watch link from the ID. describe what viewers will see in the dated Markdown. for a video-only edition, the index video entry supplies the source link. keep GitHub counts scoped to `repos.json`.
