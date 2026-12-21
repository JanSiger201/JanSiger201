import html
import json
import os
import pathlib
import urllib.error
import urllib.request

POND_BAR_PALETTE = [
    "#5eead4",  # seafoam
    "#38bdf8",  # pond sky
    "#86efac",  # lily pad mint
    "#fbcfe8",  # lotus petal pink
    "#fde047",  # lotus stamen gold
]

TECH_STACK = [
    "C",
    "C++",
    "Java",
    "Python",
    "Git",
    "Linux",
    "VS Code",
]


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


def build_svg(
    stars: int,
    commits: int,
    prs: int,
    issues: int,
    repo_count: int,
    langs: list[tuple[str, int]],
) -> str:
    total_bytes = sum(b for _, b in langs) or 1
    top_langs = langs[:5]
    if not top_langs:
        top_langs = [("Java", 48), ("Python", 33), ("C", 19)]
        total_bytes = 100

    serif_font = "Georgia, 'Times New Roman', Charter, 'Bitstream Charter', serif"
    sans_font = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
    mono_font = "Consolas, 'Cascadia Mono', 'JetBrains Mono', 'SFMono-Regular', 'Liberation Mono', Menlo, monospace"

    stack_line = "   \u00b7   ".join(html.escape(item) for item in TECH_STACK)

    stats = [
        ("Public Repos", repo_count),
        ("Total Commits", commits),
        ("Total Stars", stars),
        ("Pull Requests", prs),
    ]
    if issues > 0:
        stats.append(("Open Issues", issues))

    stat_step = 23 if len(stats) >= 5 else 27
    stat_rows = []
    for idx, (label, value) in enumerate(stats):
        y = 148 + idx * stat_step
        stat_rows.append(
            f'  <g transform="translate(44, {y})">\n'
            f'    <text x="0" y="0" font-family="{sans_font}" font-size="13" fill="#94a3b8">{html.escape(label)}</text>\n'
            f'    <line x1="135" y1="-4" x2="365" y2="-4" stroke="#1e3a5f" stroke-width="1" stroke-dasharray="2 5"/>\n'
            f'    <text x="396" y="0" text-anchor="end" font-family="{mono_font}" font-size="13.5" fill="#e2e8f0">{value}</text>\n'
            f"  </g>"
        )

    lang_step = 24 if len(top_langs) >= 5 else 29
    lang_rows = []
    bar_max_w = 260.0
    for idx, (name, byte_count) in enumerate(top_langs):
        y = 148 + idx * lang_step
        pct = (byte_count / total_bytes) * 100.0
        w = max(4.0, (pct / 100.0) * bar_max_w)
        col = POND_BAR_PALETTE[idx % len(POND_BAR_PALETTE)]
        lang_rows.append(
            f'  <g transform="translate(536, {y})">\n'
            f'    <text x="0" y="0" font-family="{sans_font}" font-size="13" fill="#cbd5e1">{html.escape(name)}</text>\n'
            f'    <rect x="92" y="-7" width="{bar_max_w:.0f}" height="4" rx="2" fill="#0c213b"/>\n'
            f'    <rect x="92" y="-7" width="{w:.1f}" height="4" rx="2" fill="{col}" opacity="0.88"/>\n'
            f'    <text x="416" y="0" text-anchor="end" font-family="{mono_font}" font-size="12.5" fill="#94a3b8">{pct:.1f}%</text>\n'
            f"  </g>"
        )

    stat_block = "\n".join(stat_rows)
    lang_block = "\n".join(lang_rows)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 268" width="100%" style="display:block;">
  <defs>
    <radialGradient id="pondWater" cx="50%" cy="30%" r="75%">
      <stop offset="0%" stop-color="#091d38"/>
      <stop offset="60%" stop-color="#061326"/>
      <stop offset="100%" stop-color="#030a14"/>
    </radialGradient>
  </defs>

  <!-- Pond water surface & subtle frame matching aquarium.svg -->
  <rect width="1000" height="268" rx="16" fill="url(#pondWater)"/>
  <rect x="0.6" y="0.6" width="998.8" height="266.8" rx="15.4" fill="none" stroke="#38bdf8" stroke-opacity="0.24" stroke-width="1.2"/>

  <!-- Gentle expanding water ripples -->
  <g fill="none" stroke="#7dd3fc" stroke-width="0.9">
    <circle cx="880" cy="70" r="4" opacity="0">
      <animate attributeName="r" values="4;58" dur="9s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.35;0" dur="9s" repeatCount="indefinite"/>
    </circle>
    <circle cx="95" cy="60" r="4" opacity="0">
      <animate attributeName="r" values="4;46" dur="11s" begin="3s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.28;0" dur="11s" begin="3s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- Botanical lily pads & blooming lotus matching aquarium.svg -->
  <g transform="translate(932, 46) scale(0.78)" opacity="0.9">
    <path d="M 0 0 C 8 -6, 20 -12, 32 -10 C 42 -8, 46 2, 44 10 C 42 20, 36 28, 26 32 C 14 36, 2 34, -8 28 C -20 22, -28 10, -26 -2 C -24 -12, -14 -18, -6 -16 C -4 -16, -2 -14, 0 0 Z"
      fill="#1a4d2e" stroke="#2d7a46" stroke-width="1.2"/>
    <path d="M 0 0 C 10 2, 30 4, 44 10 M 0 0 C 8 10, 18 22, 26 32 M 0 0 C -10 2, -22 6, -26 -2"
      stroke="#4ade80" stroke-width="0.8" fill="none" opacity="0.4"/>
    <g transform="translate(-18, 22) scale(0.85)">
      <path d="M 0 0 C -3 -6, -2 -14, 0 -16 C 2 -14, 3 -6, 0 0 Z" fill="#fbcfe8"/>
      <path d="M 0 0 C -3 -6, -2 -14, 0 -16 C 2 -14, 3 -6, 0 0 Z" fill="#fbcfe8" transform="rotate(72)"/>
      <path d="M 0 0 C -3 -6, -2 -14, 0 -16 C 2 -14, 3 -6, 0 0 Z" fill="#fbcfe8" transform="rotate(144)"/>
      <path d="M 0 0 C -3 -6, -2 -14, 0 -16 C 2 -14, 3 -6, 0 0 Z" fill="#fbcfe8" transform="rotate(216)"/>
      <path d="M 0 0 C -3 -6, -2 -14, 0 -16 C 2 -14, 3 -6, 0 0 Z" fill="#fbcfe8" transform="rotate(288)"/>
      <circle cx="0" cy="0" r="3.2" fill="#fef08a"/>
    </g>
  </g>
  <g transform="translate(52, 48) rotate(-25) scale(0.68)" opacity="0.82">
    <path d="M 0 0 C 6 -4, 14 -8, 22 -7 C 30 -6, 32 2, 30 8 C 28 15, 22 20, 14 22 C 6 24, -2 22, -8 16 C -14 10, -16 2, -14 -4 C -12 -10, -6 -12, -2 -10 C -1 -10, 0 -6, 0 0 Z"
      fill="#235c37" stroke="#3b9657" stroke-width="1"/>
  </g>

  <!-- Literary serif header & understated stack strip -->
  <text x="500" y="42" text-anchor="middle" font-family="{serif_font}" font-weight="400" font-size="25" letter-spacing="0.4" fill="#f1f5f9">Jan Siger</text>
  <text x="500" y="65" text-anchor="middle" font-family="{serif_font}" font-style="italic" font-size="13.5" fill="#94a3b8">Computer Science student at Lodz University of Technology</text>
  <text x="500" y="91" text-anchor="middle" font-family="{mono_font}" font-size="11.5" letter-spacing="0.8" fill="#5eead4" opacity="0.85">{stack_line}</text>

  <!-- Ledger hairlines -->
  <line x1="44" y1="108" x2="956" y2="108" stroke="#1e3a5f" stroke-opacity="0.65" stroke-width="1"/>
  <line x1="488" y1="122" x2="488" y2="246" stroke="#1e3a5f" stroke-opacity="0.5" stroke-width="1"/>

  <!-- Column headers -->
  <text x="44" y="124" font-family="{sans_font}" font-size="10.5" font-weight="600" letter-spacing="1.6" fill="#64748b">ACTIVITY LEDGER</text>
  <text x="536" y="124" font-family="{sans_font}" font-size="10.5" font-weight="600" letter-spacing="1.6" fill="#64748b">LANGUAGES</text>

  <!-- Left column: dot-leader stats -->
{stat_block}

  <!-- Right column: pond language stems -->
{lang_block}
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
    (out_dir / "pond-ledger.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
