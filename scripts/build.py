"""Build the profile's project links, contribution charts, STL and PR index.

Run python3 scripts/build.py with the gh CLI authenticated. Only the section
between the upstream markers is generated in README.md. The two static WebP
banners are independent of the scheduled refresh. Text uses the repository's
Inter and Inter Tight glyphs (SIL OFL) for consistent sizing.
"""
import html
import json
import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
LOGIN = "Pushkar-Shahi"
FONTS = json.loads((ROOT / "scripts" / "glyphs.json").read_text())
PAPER, SUBTLE, BLUE = "#F6F9FF", "#C1D1E5", "#87C6FF"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def poly(points, fill, extra=""):
    pts = " ".join(f"{n(x)},{n(y)}" for x, y in points)
    return f'<polygon points="{pts}" fill="{fill}"{extra}/>'


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.parts, self.defs, self.css = [], {}, ""

    def add(self, *s):
        self.parts.extend(s)

    @staticmethod
    def width(s, size, font="text"):
        f = FONTS[font]
        return sum(f["glyphs"][c][0] for c in s) * size / f["upm"]

    def text(self, x, y, s, size, fill=PAPER, font="text", anchor="start"):
        f = FONTS[font]
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.width(s, size, font)
        scale = size / f["upm"]
        adv, uses = 0, []
        for c in s:
            width, d = f["glyphs"][c]
            if d:
                gid = f"{font[0]}{ord(c)}"
                self.defs[gid] = d
                uses.append(f'<use href="#{gid}" x="{adv}"/>')
            adv += width
        self.add(f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')

    def wrap(self, s, size, width, font="text"):
        lines = [""]
        for word in s.split():
            trial = f"{lines[-1]} {word}".strip()
            if lines[-1] and self.width(trial, size, font) > width:
                lines.append(word)
            else:
                lines[-1] = trial
        return lines

    def save(self, name):
        glyphs = "".join(
            f'<path id="{gid}" d="{d}"/>' for gid, d in sorted(self.defs.items()))
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{html.escape(self.label)}">'
            + (f"<style>{self.css}</style>" if self.css else "")
            + f"<defs>{glyphs}</defs>" + "".join(self.parts) + "</svg>\n")

    def panel(self, cx="0%", cy="0%", radius="100%"):
        self.add(
            f'<defs><radialGradient id="panel" cx="{cx}" cy="{cy}" r="{radius}">'
            '<stop stop-color="#102A4B"/><stop offset=".63" stop-color="#081423"/>'
            '<stop offset="1" stop-color="#040911"/></radialGradient></defs>',
            f'<rect x=".7" y=".7" width="{self.w-1.4}" height="{self.h-1.4}" '
            'rx="15" fill="url(#panel)" stroke="#293D54" stroke-width="1.4"/>',
        )


PROJECTS = [
    ("iris", "Iris MLOps Pipeline",
     "Train a classifier locally, serve predictions and check for input drift.",
     "MLflow  /  FastAPI  /  Docker", "AI-assisted demo"),
    ("recon", "ReconAI",
     "Match bank transactions to ledger entries and flag exceptions for review.",
     "Python  /  FastAPI  /  React", "Prototype"),
    ("cutout", "Background Remover",
     "Remove backgrounds from photos and export video with transparency.",
     "ONNX Runtime  /  OpenCV  /  FFmpeg", ""),
]


def icon(svg, slug, x, y, scale):
    """Project-specific diagrams, in a common 144 by 144 coordinate system."""
    svg.add(
        '<defs><linearGradient id="metal" x2="0.9" y2=".45">'
        '<stop stop-color="#ECF6FF"/><stop offset=".38" stop-color="#87A4C3"/>'
        '<stop offset=".7" stop-color="#D1E3F9"/><stop offset="1" stop-color="#6084AD"/></linearGradient>'
        '<linearGradient id="face" x1=".2" y1="0" x2=".8" y2="1">'
        '<stop stop-color="#2B4664"/><stop offset="1" stop-color="#061121"/></linearGradient>'
        '<linearGradient id="glass" x1=".25" y1="0" x2=".55" y2="1">'
        '<stop stop-color="#AAF4FF"/><stop offset=".39" stop-color="#369DFF"/>'
        '<stop offset="1" stop-color="#1852D8"/></linearGradient>'
        '<linearGradient id="edge"><stop stop-color="#0243B5"/><stop offset=".4" stop-color="#209EFF"/>'
        '<stop offset=".5" stop-color="#80E8FF"/><stop offset=".55" stop-color="#1479F8"/>'
        '<stop offset="1" stop-color="#042878"/></linearGradient>'
        '<radialGradient id="aura"><stop stop-color="#1678FF" stop-opacity=".42"/>'
        '<stop offset="1" stop-color="#0068EB" stop-opacity="0"/></radialGradient></defs>',
        f'<g transform="translate({x} {y}) scale({scale})" stroke-linejoin="round" stroke-linecap="round">',
        '<circle cx="72" cy="72" r="72" fill="url(#aura)"/>',
    )
    if slug == "iris":
        # Three model layers and the path of a single inference.
        svg.css = ("@media (prefers-reduced-motion:no-preference){"
                   ".lid{animation:lift 6s ease-in-out infinite}"
                   "@keyframes lift{0%,100%{transform:translateY(3px)}50%{transform:translateY(-5px)}}}")
        for i, mid in enumerate((96, 72, 48)):
            if i == 2:
                svg.add('<g class="lid">')
            edge = "edge" if i == 1 else "face"
            top = ("metal", "glass", "face")[i]
            rim = "#A0E7FF" if i == 1 else "#93ABC5"
            svg.add(f'<g transform="translate(0 {mid})">',
                    f'<path d="M17 0V7Q17 10 21 12L66 35Q72 38 78 35L123 12Q127 10 127 7V0" '
                    f'fill="url(#{edge})" stroke="{rim}"/>',
                    f'<path d="M21 -5L66 -28Q72 -31 78 -28L123 -5Q132 0 123 5L78 28Q72 31 66 28'
                    f'L21 5Q12 0 21 -5Z" fill="url(#{top})" stroke="{rim}" stroke-width="1.7"/>',
                    '<path d="M28 13L39 18.5M42 20L45 21.5" stroke="#C7F9FF" stroke-width="2"/>',
                    '</g>')
        svg.add('<g transform="matrix(.87 .45 -.87 .45 72 48)" fill="none" stroke="#6EBAFF" stroke-width="1.2">',
                '<rect x="-20" y="-20" width="40" height="40" rx="5"/><path d="M-20 0H20M0 -20V20"/>',
                '<circle r="10" fill="url(#glass)" stroke="#C6F7FF" stroke-width="2"/>',
                '<circle r="4" fill="#F1FFFF"/></g></g>')
    elif slug == "recon":
        # Two linked ledgers and a matched entry.
        for i in range(2):
            transform = "translate(54 39) skewY(-16)" if i else "translate(20 14) skewY(16)"
            layer = "face" if i else "glass"
            svg.add(f'<g transform="{transform}"><rect x="-4" y="4" width="66" height="88" rx="8" '
                    'fill="url(#edge)" stroke="#367EDA"/>',
                    f'<rect width="66" height="88" rx="8" fill="url(#{layer})" '
                    'stroke="url(#metal)" stroke-width="2"/>',
                    '<path d="M12 16H32" stroke="#FFF" stroke-width="4"/>',
                    '<path d="M12 31H53M12 45H53M12 59H53M12 73H53" stroke="#93C7F0" stroke-width="2"/>',
                    '<path d="M41 31H53M41 45H53" stroke="#EEF6FF" stroke-width="3"/></g>')
        svg.add('<circle cx="99" cy="103" r="24" fill="url(#edge)" stroke="#6496FF"/>',
                '<circle cx="102" cy="100" r="24" fill="url(#glass)" stroke="#A5EBFF" stroke-width="2"/>',
                '<path d="M91 100L99 108L114 91" stroke="white" stroke-width="5.5" fill="none"/>')
    else:
        # Transparency checkerboard behind the extracted image plane.
        svg.add('<defs><pattern id="alpha" width="20" height="20" patternUnits="userSpaceOnUse">'
                '<rect width="20" height="20" fill="#617FA5"/><path d="M0 0h10v10H0zM10 10h10v10H10z" '
                'fill="#A9C7E7"/></pattern></defs>')
        for i in range(2):
            x, y = ((19, 13), (43, 36))[i]
            fill = "face" if i else "alpha"
            svg.add(f'<g transform="translate({x} {y}) skewY(13)">'
                    '<rect x="-4" y="4" width="84" height="74" rx="9" fill="url(#edge)" stroke="#277CF4"/>',
                    f'<rect width="84" height="74" rx="9" fill="url(#{fill})" stroke="url(#metal)" '
                    'stroke-width="2.5"/>')
            if i:
                svg.add('<circle cx="60" cy="20" r="8" fill="#E1F9FF"/>',
                        '<path d="M8 61L32 22L57 61Z" fill="url(#glass)" stroke="#91DDFF"/>',
                        '<path d="M36 61L59 35L76 61Z" fill="url(#edge)" stroke="#60BFFF"/>')
            svg.add('</g>')
    svg.add('</g>')


def project(wide, slug, title, description, tech, note):
    w, h = (920, 146) if wide else (620, 199)
    svg = Svg(w, h, f"{title}. {description} {tech}. {note}")
    svg.panel("9%", "45%", "83%")
    svg.add(f'<path d="M{w-51} 48l20 -20m-18 0h18v18" fill="none" stroke="#85BEFF" '
            'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    if wide:
        icon(svg, slug, 16, 2, 0.98)
        svg.text(177, 46, title, 29, font="display")
        assert svg.width(description, 18.5) < w - 201
        svg.text(177, 82, description, 18.5, SUBTLE)
        svg.text(177, 118, tech, 17, BLUE)
        if note:
            svg.text(w-30, 118, note, 15.5, SUBTLE, anchor="end")
    else:
        icon(svg, slug, 13, 2, 0.75)
        svg.text(132, 50, title, 36, font="display")
        svg.text(132, 89, tech, 23, BLUE)
        rows = svg.wrap(f"{note}  /  {description}" if note else description, 26, w-52)
        assert len(rows) <= 2
        for i, row in enumerate(rows):
            svg.text(26, 134 + 33*i, row, 26, SUBTLE)
    svg.save(f"{slug}-{'wide' if wide else 'compact'}.svg")


def gh(*args):
    return json.loads(subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout)


def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{date weekday contributionCount contributionLevel}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name
        languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
    user = gh("graphql", "-f", f"query={query}", "-f", f"login={LOGIN}")["data"]["user"]
    search = f"author:{LOGIN} is:pr is:merged is:public -user:{LOGIN}"
    prs = []
    # Read full pages without requiring a recent version of the gh CLI.
    for page in range(1, 11):  # GitHub search returns at most 1,000 results.
        data = gh("-X", "GET", "search/issues", "-f", f"q={search}", "-f", "per_page=100",
                  "-f", f"page={page}")
        if data.get("incomplete_results"):
            raise RuntimeError("Incomplete pull request search. Keeping the previous profile.")
        prs.extend(data["items"])
        if not data["items"] or len(prs) >= data["total_count"]:
            break
    merged = []
    for pr in prs:
        repo = pr["repository_url"].split("/repos/")[1]
        if "practice" not in repo.lower():
            merged.append({"repo": repo, "url": pr["html_url"],
                           "number": pr["number"], "when": pr["pull_request"]["merged_at"]})
    sizes = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"] != LOGIN:
            for edge in repo["languages"]["edges"]:
                sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    total = sum(sizes.values()) or 1
    languages = [(name, size / total) for name, size in sorted(sizes.items(), key=lambda p: -p[1])[:5]]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    return calendar, sorted(merged, key=lambda p: p["when"], reverse=True), languages


def longest_streak(days):
    best = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        best = max(best, run)
    return best


# Roof, left wall and front wall. The full year is drawn in both layouts.
LEVELS = {
    "NONE": ("#1A2E46", "#0B1524", "#102033"),
    "FIRST_QUARTILE": ("#668ED6", "#203E77", "#31579A"),
    "SECOND_QUARTILE": ("#7AC0FF", "#134DAD", "#2677DE"),
    "THIRD_QUARTILE": ("#86E4FF", "#0876CB", "#1CA7F1"),
    "FOURTH_QUARTILE": ("#D2FFF9", "#0F9FBD", "#3CD8ED"),
}


def skyline(svg, weeks, wide):
    """Parallel projection, drawn from back to front. One cell per calendar day."""
    depth, drift, rise, margin = (10, 7, 61, 32) if wide else (11, 6, 40, 23)
    floor, tallest = (299, 122) if wide else (282, 118)
    n_weeks = len(weeks)
    step = (svg.w - 2 * margin - 7 * drift) / n_weeks
    slope = rise / n_weeks
    peak = max(1, max(d["contributionCount"] for w in weeks for d in w["contributionDays"]))
    svg.css = ("@media (prefers-reduced-motion:no-preference){"
               ".roof{animation:glow 6s ease-in-out infinite}"
               "@keyframes glow{0%,100%{opacity:.12}50%{opacity:.7}}}")
    for i in reversed(range(n_weeks)):
        for day in weeks[i]["contributionDays"]:
            count, row = day["contributionCount"], day["weekday"]
            roof, left, front = LEVELS[day["contributionLevel"]]
            x, y = margin + step*i + row*drift, floor - slope*i + row*depth
            h = 5 + tallest * math.sqrt(count / peak) if count else 3
            a, b, c, d = .91*step, .91*slope, .91*drift, .91*depth
            corners = [(x, y), (x+a, y-b), (x+a+c, y-b+d), (x+c, y+d)]
            top = [(u, v-h) for u, v in corners]
            svg.add(poly([top[0], top[3], corners[3], corners[0]], left),
                    poly([top[3], top[2], corners[2], corners[3]], front),
                    poly(top, roof))
            if count:
                svg.add(f'<path d="M{n(x+c)} {n(y+d-h)}v{n(h)}" stroke="#DAF5FF" '
                        'stroke-opacity=".35" stroke-width=".9"/>')
            if count == peak:
                svg.add(poly(top, "#FFFFFF", ' class="roof" opacity=".4"'))
    svg.text(margin, floor+7*depth+31, "One year ago", 17 if wide else 23, SUBTLE)
    svg.text(svg.w-margin, floor+7*depth-rise+33, "This week", 17 if wide else 23, SUBTLE, anchor="end")


def graph(wide, calendar, languages):
    days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    streak = longest_streak(days)
    stats = [(f"{calendar['totalContributions']:,}", "Contributions"),
             (str(sum(d["contributionCount"] > 0 for d in days)), "Active days"),
             (f"{streak} day{'s' if streak != 1 else ''}", "Longest streak")]
    w, size, pad = (920, 16, 32) if wide else (620, 22, 23)
    # Wrap complete language labels, including their percentages, as data changes.
    entries, x, row = [], pad, 0
    colors = ("#4B97FF", "#58D5FC", "#6DE2CD", "#AFA8FF", "#CBD7EB")
    for (name, share), color in zip(languages, colors):
        label = f"{name}  {share:.0%}"
        width = 20 + Svg.width(label, size)
        if x != pad and x+width > w-pad:
            x, row = pad, row+1
        entries.append((x, row, label, color))
        x += width + (28 if wide else 30)
    base, gap = (486, 30) if wide else (490, 39)
    svg = Svg(w, base+row*gap+pad, "Past year on GitHub. " + ". ".join(f"{k} {v}" for v, k in stats))
    svg.panel("70%", "45%", "75%")
    for i, (value, label) in enumerate(stats):
        middle = w*(i+.5)/3
        if i:
            svg.add(f'<path d="M{n(w*i/3)} 30v53" stroke="#2A3E56" stroke-width="1.5"/>')
        svg.text(middle, 58, value, 44 if wide else 41, PAPER, "display", "middle")
        svg.text(middle, 88, label, 18 if wide else 22, BLUE, anchor="middle")
    skyline(svg, calendar["weeks"], wide)
    if entries:
        svg.add(f'<path d="M{pad} 421H{w-pad}" stroke="#2A3E56"/>')
        svg.text(pad, 455, "Top languages in public repositories", 19 if wide else 24, PAPER, "display")
        for x, line, label, color in entries:
            y = base+line*gap
            svg.add(f'<circle cx="{n(x+5)}" cy="{n(y-.34*size)}" r="5.5" fill="{color}"/>')
            svg.text(x+19, y, label, size, SUBTLE)
    svg.save(f"graph-{'wide' if wide else 'compact'}.svg")


def stl(calendar):
    """The same year as an ASCII STL, which GitHub shows as a model you can rotate."""
    peak = max(d["contributionCount"] for w in calendar["weeks"] for d in w["contributionDays"]) or 1
    faces = [((0, 0, -1), (0, 3, 2, 1)), ((0, 0, 1), (4, 5, 6, 7)), ((0, -1, 0), (0, 1, 5, 4)),
             ((1, 0, 0), (1, 2, 6, 5)), ((0, 1, 0), (2, 3, 7, 6)), ((-1, 0, 0), (3, 0, 4, 7))]
    out = ["solid contributions"]

    def cuboid(x0, y0, z0, x1, y1, z1):
        v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for normal, (a, b, c, d) in faces:
            for tri in ((a, b, c), (a, c, d)):
                out.append("facet normal %d %d %d\nouter loop" % normal)
                out.extend("vertex " + " ".join(n(q) for q in v[i]) for i in tri)
                out.append("endloop\nendfacet")

    cuboid(-1, -1, -1.5, len(calendar["weeks"]) + 1, 8, 0)
    for w, week in enumerate(calendar["weeks"]):
        for day in week["contributionDays"]:
            if day["contributionCount"]:
                y = 6 - day["weekday"]
                cuboid(w + 0.08, y + 0.08, 0, w + 0.92, y + 0.92, round(0.6 + 9 * math.sqrt(day["contributionCount"] / peak), 1))
    out.append("endsolid contributions")
    (OUT / "skyline.stl").write_text("\n".join(out) + "\n")


def upstream_markdown(merged):
    """Link directly to every counted PR and leave the curated examples alone."""
    repos = {}
    for pr in merged:
        repos.setdefault(pr["repo"], []).append(pr)
    noun = "pull request" if len(merged) == 1 else "pull requests"
    projects = "repository" if len(repos) == 1 else "repositories"
    summary = f"{len(merged)} merged {noun} across {len(repos)} {projects}"
    lines = ["<details>", f"<summary><strong>{summary}</strong></summary>", ""]
    for repo, prs in repos.items():
        links = [f"[#{pr['number']}]({pr['url']})" for pr in prs]
        lines.append(f"- [{repo}](https://github.com/{repo}) · " + " · ".join(links))
    return "\n".join(lines + ["", "</details>"])


def update_readme(merged):
    path = ROOT / "README.md"
    start, end = "<!-- upstream:start -->", "<!-- upstream:end -->"
    text = path.read_text()
    assert start in text and end in text, "README.md lost its upstream markers"
    head, rest = text.split(start, 1)
    tail = rest.split(end, 1)[1]
    path.write_text(f"{head}{start}\n{upstream_markdown(merged)}\n{end}{tail}")


def main():
    calendar, merged, languages = fetch()
    OUT.mkdir(exist_ok=True)
    for wide in (True, False):
        for entry in PROJECTS:
            project(wide, *entry)
        graph(wide, calendar, languages)
    stl(calendar)
    update_readme(merged)


if __name__ == "__main__":
    main()
