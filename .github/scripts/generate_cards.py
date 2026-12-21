import json
import math
import os
import pathlib
import urllib.error
import urllib.request

LANG_COLORS = {
    "C": "#555555",
    "C++": "#f34b7d",
    "Python": "#3572A5",
    "Java": "#b07219",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Rust": "#dea584",
    "Go": "#00ADD8",
    "Shell": "#89e051",
    "CMake": "#DA3434",
    "Makefile": "#427819",
    "C#": "#178600",
}


def gh_get(url: str, token: str | None, accept: str = "application/vnd.github+json"):
    req = urllib.request.Request(url)
    req.add_header("Accept", accept)
    req.add_header("User-Agent", "JanSiger201-profile-cards")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def compute_grade(commits: int, stars: int, prs: int, issues: int, repos: int) -> tuple[str, float]:
    # Friendly progress ring (0.35 .. 0.95) and grade label
    score = commits * 1.5 + stars * 8 + prs * 5 + issues * 3 + repos * 6
    if score >= 250:
        return "A+", 0.92
    if score >= 120:
        return "A", 0.82
    if score >= 60:
        return "A-", 0.72
    if score >= 30:
        return "B+", 0.62
    return "B", 0.52


def build_svg(
    stars: int,
    commits: int,
    prs: int,
    issues: int,
    repo_count: int,
    langs: list[tuple[str, int]],
) -> str:
    grade, progress = compute_grade(commits, stars, prs, issues, repo_count)
    r = 36
    circ = 2 * math.pi * r
    dash = circ * progress
    gap = circ - dash

    total_bytes = sum(b for _, b in langs) or 1
    top_langs = langs[:5]
    if not top_langs:
        top_langs = [("C", 50), ("C++", 30), ("Python", 20)]
        total_bytes = 100

    # Build language progress bar segments (width 418, x=546, y=198, h=10)
    bar_x = 28
    bar_w = 428
    seg_x = 0.0
    bar_rects = []
    for name, b in top_langs:
        w = max(4.0, (b / total_bytes) * bar_w)
        if seg_x + w > bar_w:
            w = max(0.0, bar_w - seg_x)
        color = LANG_COLORS.get(name, "#58a6ff")
        if w > 0:
            bar_rects.append(
                f'<rect x="{bar_x + seg_x:.1f}" y="74" width="{w:.1f}" height="10" fill="{color}"/>'
            )
        seg_x += w

    # Build language legend items (up to 5, laid out in rows of 3)
    legend_items = []
    for idx, (name, b) in enumerate(top_langs):
        pct = (b / total_bytes) * 100.0
        col = idx % 3
        row = idx // 3
        lx = 28 + col * 145
        ly = 112 + row * 28
        color = LANG_COLORS.get(name, "#58a6ff")
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="5" cy="-4" r="5" fill="{color}"/>'
            f'<text x="16" y="0" class="lang-name">{name} <tspan class="lang-pct">{pct:.1f}%</tspan></text>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 326" width="100%" style="display:block;">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0a182e"/>
      <stop offset="55%" stop-color="#071224"/>
      <stop offset="100%" stop-color="#050d1a"/>
    </linearGradient>
    <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#2563eb"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="74" width="{bar_w}" height="10" rx="5" ry="5"/>
    </clipPath>
  </defs>

  <style>
    .hero-title {{
      font: 700 26px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #f0f6fc;
    }}
    .hero-sub {{
      font: 400 14.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #8b949e;
    }}
    @media (prefers-color-scheme: light) {{
      .hero-title {{ fill: #1f2328; }}
      .hero-sub {{ fill: #57606a; }}
    }}
    .pill {{
      fill: #0b1526;
      stroke: #1e3352;
      stroke-width: 1.2;
    }}
    .pill-text {{
      font: 600 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #e2e8f0;
    }}
    .card {{
      fill: url(#cardBg);
      stroke: #1a3356;
      stroke-width: 1.2;
    }}
    .card-title {{
      font: 700 16.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #58a6ff;
    }}
    .stat-label {{
      font: 500 13.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #94a3b8;
    }}
    .stat-val {{
      font: 700 13.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #f1f5f9;
    }}
    .grade-text {{
      font: 700 22px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #f0f6fc;
    }}
    .lang-name {{
      font: 600 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #e2e8f0;
    }}
    .lang-pct {{
      font: 400 12.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      fill: #8b949e;
    }}
  </style>

  <!-- ═══ HEADER & SUBTITLE ═══ -->
  <text x="500" y="30" text-anchor="middle" class="hero-title">Hey, I'm Jan</text>
  <text x="500" y="55" text-anchor="middle" class="hero-sub">Computer Science student at Lodz University of Technology</text>

  <!-- ═══ TECH STACK PILLS ═══ -->
  <g transform="translate(184, 74)">
    <!-- C -->
    <g transform="translate(0, 0)">
      <rect width="74" height="32" rx="8" class="pill"/>
      <polygon points="22,8 29,12 29,20 22,24 15,20 15,12" fill="#3b82f6"/>
      <text x="22" y="19.5" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="10.5" fill="#ffffff">C</text>
      <text x="46" y="20.5" text-anchor="middle" class="pill-text">C</text>
    </g>

    <!-- C++ -->
    <g transform="translate(84, 0)">
      <rect width="92" height="32" rx="8" class="pill"/>
      <polygon points="22,8 29,12 29,20 22,24 15,20 15,12" fill="#2563eb"/>
      <text x="22" y="18.8" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="7.2" fill="#ffffff">C++</text>
      <text x="56" y="20.5" text-anchor="middle" class="pill-text">C++</text>
    </g>

    <!-- Python -->
    <g transform="translate(186, 0)">
      <rect width="112" height="32" rx="8" class="pill"/>
      <rect x="15" y="9" width="11" height="9" rx="3" fill="#38bdf8"/>
      <rect x="19" y="14" width="11" height="9" rx="3" fill="#facc15"/>
      <text x="69" y="20.5" text-anchor="middle" class="pill-text">Python</text>
    </g>

    <!-- Git -->
    <g transform="translate(308, 0)">
      <rect width="86" height="32" rx="8" class="pill"/>
      <rect x="17" y="11" width="10" height="10" rx="2" transform="rotate(45 22 16)" fill="#f97316"/>
      <circle cx="22" cy="14" r="1.4" fill="#ffffff"/>
      <circle cx="24" cy="17" r="1.4" fill="#ffffff"/>
      <text x="54" y="20.5" text-anchor="middle" class="pill-text">Git</text>
    </g>

    <!-- Linux -->
    <g transform="translate(404, 0)">
      <rect width="102" height="32" rx="8" class="pill"/>
      <ellipse cx="22" cy="17" rx="5" ry="6.5" fill="#1e293b" stroke="#cbd5e1" stroke-width="1.2"/>
      <ellipse cx="22" cy="18" rx="3" ry="4" fill="#f8fafc"/>
      <polygon points="20,13 24,13 22,15.5" fill="#facc15"/>
      <text x="63" y="20.5" text-anchor="middle" class="pill-text">Linux</text>
    </g>

    <!-- VS Code -->
    <g transform="translate(516, 0)">
      <rect width="116" height="32" rx="8" class="pill"/>
      <path d="M16 12.5 L24 9 L27 10.8 L27 21.2 L24 23 L16 19.5 L22 16 Z" fill="#38bdf8"/>
      <text x="71" y="20.5" text-anchor="middle" class="pill-text">VS Code</text>
    </g>
  </g>

  <!-- ═══ LEFT CARD: GITHUB STATS ═══ -->
  <g transform="translate(0, 126)">
    <rect width="488" height="196" rx="12" class="card"/>
    <text x="28" y="38" class="card-title">Jan's GitHub Stats</text>

    <!-- Total Stars -->
    <g transform="translate(28, 66)">
      <path d="M7 1 L8.8 4.8 L13 5.3 L9.9 8.2 L10.7 12.4 L7 10.3 L3.3 12.4 L4.1 8.2 L1 5.3 L5.2 4.8 Z" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <text x="24" y="11" class="stat-label">Total Stars</text>
      <text x="165" y="11" class="stat-val">{stars}</text>
    </g>

    <!-- Total Commits -->
    <g transform="translate(28, 92)">
      <circle cx="7" cy="7" r="3.5" fill="none" stroke="#64748b" stroke-width="1.4"/>
      <line x1="0" y1="7" x2="3.5" y2="7" stroke="#64748b" stroke-width="1.4"/>
      <line x1="10.5" y1="7" x2="14" y2="7" stroke="#64748b" stroke-width="1.4"/>
      <text x="24" y="11" class="stat-label">Total Commits</text>
      <text x="165" y="11" class="stat-val">{commits}</text>
    </g>

    <!-- Total PRs -->
    <g transform="translate(28, 118)">
      <circle cx="4" cy="3.5" r="2" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <circle cx="4" cy="11.5" r="2" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <circle cx="11" cy="11.5" r="2" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <line x1="4" y1="5.5" x2="4" y2="9.5" stroke="#64748b" stroke-width="1.3"/>
      <path d="M6 3.5 H9 C10.2 3.5 11 4.3 11 5.5 V9.5" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <text x="24" y="11" class="stat-label">Total PRs</text>
      <text x="165" y="11" class="stat-val">{prs}</text>
    </g>

    <!-- Total Issues -->
    <g transform="translate(28, 144)">
      <circle cx="7" cy="7" r="5.5" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <line x1="7" y1="4" x2="7" y2="7.5" stroke="#64748b" stroke-width="1.4"/>
      <circle cx="7" cy="10" r="0.8" fill="#64748b"/>
      <text x="24" y="11" class="stat-label">Total Issues</text>
      <text x="165" y="11" class="stat-val">{issues}</text>
    </g>

    <!-- Public Repos -->
    <g transform="translate(28, 170)">
      <rect x="2" y="1.5" width="10" height="11" rx="1.5" fill="none" stroke="#64748b" stroke-width="1.3"/>
      <line x1="4.5" y1="5" x2="9.5" y2="5" stroke="#64748b" stroke-width="1.2"/>
      <text x="24" y="11" class="stat-label">Public Repos</text>
      <text x="165" y="11" class="stat-val">{repo_count}</text>
    </g>

    <!-- Grade Ring -->
    <g transform="translate(396, 108)">
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="#13294b" stroke-width="6"/>
      <circle cx="0" cy="0" r="{r}" fill="none" stroke="url(#ringGrad)" stroke-width="6"
        stroke-linecap="round" stroke-dasharray="{dash:.1f} {gap:.1f}" transform="rotate(-90)"/>
      <text x="0" y="7.5" text-anchor="middle" class="grade-text">{grade}</text>
    </g>
  </g>

  <!-- ═══ RIGHT CARD: MOST USED LANGUAGES ═══ -->
  <g transform="translate(512, 126)">
    <rect width="488" height="196" rx="12" class="card"/>
    <text x="28" y="38" class="card-title">Most Used Languages</text>

    <!-- Multi-color Progress Bar -->
    <rect x="{bar_x}" y="74" width="{bar_w}" height="10" rx="5" ry="5" fill="#13294b"/>
    <g clip-path="url(#langBarClip)">
      {"".join(bar_rects)}
    </g>

    <!-- Language Legend -->
    {"".join(legend_items)}
  </g>
</svg>
'''


def main() -> None:
    login = os.environ.get("GITHUB_REPOSITORY_OWNER") or "JanSiger201"
    token = os.environ.get("GITHUB_TOKEN")

    repos = gh_get(f"https://api.github.com/users/{login}/repos?per_page=100&type=owner", token) or []
    stars = 0
    repo_count = 0
    lang_totals: dict[str, int] = {}

    for r in repos:
        if r.get("fork"):
            continue
        name = r.get("name", "")
        repo_count += 1
        stars += int(r.get("stargazers_count", 0))
        if name.lower() == login.lower():
            continue
        langs = gh_get(f"https://api.github.com/repos/{login}/{name}/languages", token) or {}
        for k, v in langs.items():
            lang_totals[k] = lang_totals.get(k, 0) + int(v)

    commits_res = gh_get(
        f"https://api.github.com/search/commits?q=author:{login}",
        token,
        accept="application/vnd.github.cloak-preview+json",
    )
    commits = int(commits_res.get("total_count", 0)) if isinstance(commits_res, dict) else 0

    prs_res = gh_get(f"https://api.github.com/search/issues?q=author:{login}+type:pr", token)
    prs = int(prs_res.get("total_count", 0)) if isinstance(prs_res, dict) else 0

    issues_res = gh_get(f"https://api.github.com/search/issues?q=author:{login}+type:issue", token)
    issues = int(issues_res.get("total_count", 0)) if isinstance(issues_res, dict) else 0

    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)

    out_dir = pathlib.Path("koi")
    out_dir.mkdir(parents=True, exist_ok=True)
    svg = build_svg(stars, commits, prs, issues, repo_count, sorted_langs)
    (out_dir / "cards.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
