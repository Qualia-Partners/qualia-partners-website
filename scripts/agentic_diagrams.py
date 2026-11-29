#!/usr/bin/env python3
"""Generate the agentic-setup diagrams (SVG, plus PNG for social sharing).

Usage: python3 scripts/agentic_diagrams.py [--png]
--png renders assets/agentic-*.png with headless Google Chrome (macOS path).
Diagram 01 doubles as the image for social posts.
"""
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

# Site palette (style.css :root)
NAVY, NAVY2, INK = '#123A73', '#0F2F5F', '#0b0f1a'
TEXT, MUTED, LINE = 'rgba(11,15,26,0.70)', 'rgba(11,15,26,0.50)', 'rgba(18,58,115,0.22)'
FONT = 'ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial, Helvetica Neue, sans-serif'
W = 1600
XS, CW = [60, 435, 810, 1185], 355


def head(h, eyebrow, title, subtitle):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" font-family="{FONT}">',
        '<defs>'
        f'<marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="{NAVY}"/></marker>'
        f'<radialGradient id="glow" cx="50%" cy="0%" r="70%"><stop offset="0" stop-color="{NAVY}" stop-opacity="0.12"/><stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.5" stop-color="#f1f3f7"/><stop offset="1" stop-color="#ffffff"/></linearGradient>'
        f'<linearGradient id="solid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY2}"/></linearGradient>'
        '<filter id="sh" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="8" stdDeviation="11" flood-color="#0b0f1a" flood-opacity="0.10"/></filter>'
        '</defs>',
        f'<rect width="{W}" height="{h}" fill="url(#bg)"/><rect width="{W}" height="{h}" fill="url(#glow)"/>',
        f'<text x="60" y="58" font-size="15" font-weight="750" letter-spacing="2.2" fill="{NAVY}" fill-opacity="0.75">{escape(eyebrow.upper())}</text>',
        f'<text x="60" y="104" font-size="40" font-weight="800" letter-spacing="-1.2" fill="{INK}" fill-opacity="0.86">{escape(title)}</text>',
        f'<text x="60" y="140" font-size="19" fill="{MUTED}">{escape(subtitle)}</text>',
    ]


def box(x, y, w, h, title, lines, kind='white', title_size=18, note_last=False):
    """kind: solid (navy), white, tint (shared layer), dashed (secrets)."""
    fill = {'solid': 'url(#solid)', 'white': '#ffffff', 'tint': '#eef2f8', 'dashed': '#ffffff'}[kind]
    stroke = {'solid': NAVY2, 'dashed': NAVY}.get(kind, LINE)
    dash = ' stroke-dasharray="7 6"' if kind == 'dashed' else ''
    tcol, bcol = ('#ffffff', 'rgba(255,255,255,0.86)') if kind == 'solid' else (NAVY, TEXT)
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash} filter="url(#sh)"/>',
           f'<text x="{x + w / 2}" y="{y + 36}" text-anchor="middle" font-size="{title_size}" font-weight="750" letter-spacing="1.6" fill="{tcol}">{escape(title.upper())}</text>']
    if lines:
        out.append(f'<rect x="{x + w / 2 - 17}" y="{y + 48}" width="34" height="2" rx="1" fill="{tcol}" fill-opacity="0.72"/>')
    for i, ln in enumerate(lines):
        col = (MUTED if kind != 'solid' else 'rgba(255,255,255,0.62)') if note_last and i == len(lines) - 1 else bcol
        out.append(f'<text x="{x + w / 2}" y="{y + 80 + i * 28}" text-anchor="middle" font-size="16.5" fill="{col}">{escape(ln)}</text>')
    return out


def path(d, dashed=False, end=True, start=False):
    attrs = (' stroke-dasharray="7 6"' if dashed else '') + (' marker-end="url(#arr)"' if end else '') + (' marker-start="url(#arr)"' if start else '')
    return [f'<path d="{d}" stroke="{NAVY}" stroke-opacity="0.85" stroke-width="2.2" fill="none"{attrs}/>']


def label(x, y, *lines, width=None):
    """Navy label on a white pill so it never sits on a line."""
    w = width or max(len(t) for t in lines) * 8.6 + 28
    h = 26 * len(lines) + 8
    out = [f'<rect x="{x - w / 2}" y="{y - 21}" width="{w}" height="{h}" rx="{min(h / 2, 15)}" fill="#ffffff" stroke="{LINE}"/>']
    out += [f'<text x="{x}" y="{y + i * 26}" text-anchor="middle" font-size="15.5" font-weight="650" fill="{NAVY}">{escape(t)}</text>' for i, t in enumerate(lines)]
    return out


def banner(y, title, text):
    return box(60, y, 1480, 84, title, [], 'tint', 17) + [
        f'<text x="800" y="{y + 64}" text-anchor="middle" font-size="16.5" fill="{TEXT}">{escape(text)}</text>']


def group(y, title, items, h=248):
    """One concern as a container: a titled tint box holding one white box per part."""
    pad, gap = 24, 16
    w = (1480 - 2 * pad - (len(items) - 1) * gap) / len(items)
    out = box(60, y, 1480, h, title, [], 'tint')
    for i, (t, lines) in enumerate(items):
        out += box(60 + pad + i * (w + gap), y + 62, w, h - 62 - pad, t, lines, title_size=16)
    return out


def footer(y, text):
    return [f'<rect x="740" y="{y - 30}" width="120" height="3" rx="1.5" fill="{NAVY}" fill-opacity="0.78"/>',
            f'<text x="800" y="{y}" text-anchor="middle" font-size="15" fill="{MUTED}">{escape(text)}</text>']


def diagram1():
    H = 1690
    o = head(H, 'Agentic setup · 01', 'How I work with my agents', 'Three surfaces to talk to agents, one where the results live')
    o += box(610, 170, 380, 86, 'Me', ['Tasks, context, approvals'], 'solid', 22)
    mid = [x + CW / 2 for x in XS]
    o += path(f'M800 256V292M{mid[0]} 292H{mid[3]}', end=False)
    tops = [('WhatsApp', ['Messages, voice notes, media', 'Always-on, on my phone']),
            ('T3 Code', ['Threads, approvals and diffs', 'One cockpit for every agent']),
            ('Web portals', ['Finance · Health · Rentals', 'Signalroom research']),
            ('Tern', ['Terminals that keep running', 'Watch and steer live work'])]
    mids = [('Messaging gateway', ['Identity checks, chat routing']),
            ('T3 server', ['Threads, worktrees, Git']),
            ('Caddy + sign-in', ['HTTPS, sign-in on private data']),
            ('Tern daemon', ['Owns panes, survives disconnects'])]
    hops = [('Message / reply',), ('ACP or native', 'agent protocol'), ('Authenticated API',), ('PTY / terminal I/O',)]
    bots = [('Hermes', ['Assistant loop on a server', 'Tools, skills and memory', 'Research, admin, schedules', 'Replies back to WhatsApp'], 'solid'),
            ('Agents in T3', ['Hermes  ↔  ACP', 'OMP  ↔  ACP', 'Claude Code  ↔  native SDK', 'Codex  ↔  app-server'], 'solid'),
            ('Domain data', ['Portfolio, health, messages', 'and property data', 'Mostly in Neon Postgres', 'Read by Hermes and the portals'], 'white'),
            ('Running programs', ['Builds, tests, servers', 'Agent CLIs in panes', 'Long jobs stay visible', 'Not a hop for T3 / ACP'], 'white')]
    for i, x in enumerate(XS):
        cx = mid[i]
        o += path(f'M{cx} 292V352')
        o += box(x, 352, CW, 124, *tops[i])
        o += path(f'M{cx} 476V520')
        o += box(x, 520, CW, 92, *mids[i], kind='tint')
        o += path(f'M{cx} 612V760')
        o += label(cx, 680 if len(hops[i]) == 1 else 668, *hops[i])
        t, ls, k = bots[i]
        o += box(x, 760, CW, 200, t, ls, k, note_last=(i == 2))
    o += path(f'M{mid[1]} 960V1010H{mid[2]}V966', dashed=True)
    o += label(800, 1016, 'Agents build, test and deploy the portals over SSH')
    o += path(f'M180 960V1070H1100V966')
    o += label(640, 1076, 'Hermes reads the same data to answer me and run its bots')
    o += box(60, 1130, 1480, 444, 'Shared capabilities', [], 'tint')
    o.append(f'<text x="800" y="1192" text-anchor="middle" font-size="16.5" fill="{TEXT}">Every agent uses these. Sharing one never extends an agent\'s permissions.</text>')
    shared = [('Skills', ['Playbooks in one Git library', 'How to deploy, how to write', 'Procedures, not access']),
              ('Tools', ['Browser, GitHub, databases', 'Message archive search', 'Enabled per agent']),
              ('Data store (Neon)', ['WhatsApp, email, SMS, Discord', 'Portfolio and health data', 'Separate schemas and roles']),
              ('Hindsight memory', ['Long-term, across sessions', 'Shared engineering bank', 'Personal bank kept apart']),
              ('1Password', ['One vault per agent', 'One shared by coding agents', 'Keys injected at run time'])]
    stages = [('Workshop (Mac mini)', ['Git repos, one shared build per project', 'Tern terminals run the long jobs', 'Agents claim files and take turns']),
              ('Test', ['Jobs run against a frozen commit', 'AWS servers start on demand, stop when idle', 'Nightly and release runs gate every release']),
              ('Deploy', ['GitHub CI builds each platform', 'Dev builds reach my laptop in minutes', 'Portals deploy from reviewed commits, with rollback'])]
    for row, y in ((shared, 1214), (stages, 1390)):
        w = (1480 - 48 - (len(row) - 1) * 16) / len(row)
        for i, (t, ls) in enumerate(row):
            o += box(84 + i * (w + 16), y, w, 160, t, ls, title_size=16)
    o += footer(1640, 'Logical routes, simplified for sharing.')
    return '\n'.join(o + ['</svg>'])


def diagram2():
    H = 1850
    o = head(H, 'Agentic setup · 02', 'Shared capabilities and reuse', 'Different agents reuse the same foundations without becoming the same agent')
    for x, n in zip(XS, ['Hermes', 'Claude Code', 'Codex', 'OMP (Oh My Pi)']):
        o += box(x, 176, CW, 128, n, ['Own session, config, permissions', 'Own model subscription'], 'solid')
        o += path(f'M{x + CW / 2} 304V360')
    o += box(60, 360, 1480, 88, 'Per-agent integration adapters', [], 'tint')
    o.append(f'<text x="800" y="428" text-anchor="middle" font-size="16.5" fill="{TEXT}">Skill discovery · MCP clients · plugins and hooks · CLI wrappers</text>')
    caps = [('Shared skills', ['SKILL.md playbooks + helpers', 'One versioned Git library', 'Installed per agent profile', 'Includes how to write', 'Procedures, not access'], 'white'),
            ('Shared tools', ['MCP servers + CLI tools', 'Browser, GitHub, databases', 'Message archive search', 'Portal deploy lanes', 'Enabled per agent'], 'white'),
            ('Data store (Neon)', ['Postgres in the cloud', 'WhatsApp, email, SMS, Discord', 'People and projects index', 'Portfolio and health data', 'Separate schemas and roles'], 'white'),
            ('Hindsight memory', ['Long-term, cross-session', 'Shared engineering bank', 'Recall · reflect · retain', 'Also stored in Neon', 'Personal bank kept apart'], 'white'),
            ('1Password vaults', ['One vault per agent', '+ one shared by coding agents', 'Caller identity, not shared', 'Injected at run time', 'No blanket key access'], 'dashed')]
    links = [('Load know-how', 'up'), ('Calls ↔ results', 'both'), ('Query / search', 'both'), ('Recall / retain', 'both'), ('Scoped injection', 'up')]
    cw5 = (1480 - 4 * 16) / 5
    for i, ((t, ls, k), (lt, d)) in enumerate(zip(caps, links)):
        x = 60 + i * (cw5 + 16)
        cx = x + cw5 / 2
        o += path(f'M{cx} 568V454' if d == 'up' else f'M{cx} 454V562', dashed=(k == 'dashed'), start=(d == 'both'))
        o += label(cx, 517, lt)
        o += box(x, 568, cw5, 220, t, ls, k, note_last=True)
    o += path('M500 788V960')
    o += label(500, 880, 'Edit files · run commands')
    o += group(960, 'Mac mini workshop', [
        ('Files', ['Git repos and worktrees', 'One staging checkout per project', 'One shared build per project']),
        ('Terminals (Tern)', ['Long builds, tests and servers', 'Delegated workers in panes', 'Visible, and I can step in']),
        ('Coordination', ['Agents claim the files they touch', 'Take turns on Git and builds', 'Leave each other notes']),
        ('Guard rails', ['OS and repo permissions apply', 'New behaviour ships switched off', 'Shared files ≠ safe concurrent edits'])])
    o += path('M800 1208V1272')
    o += label(800, 1244, 'Committed code goes to test and release')
    o += group(1272, 'Test, build and release pipeline', [
        ('Test queue', ['Jobs run against a frozen commit', 'AWS servers start on demand', 'and stop when idle']),
        ('Release gates', ['Nightly and release test runs', 'Must pass before anything ships', 'Failures block until fixed']),
        ('Game builds', ['GitHub CI builds each platform', 'Dev builds reach my laptop', 'in minutes, to play-test']),
        ('Portal deploys', ['From reviewed commits', 'Checked live after deploy', 'Old version kept for rollback'])])
    o.append(f'<text x="800" y="1592" text-anchor="middle" font-size="23" font-weight="800" letter-spacing="-0.4" fill="{INK}" fill-opacity="0.84">Skills tell agents how. Tools do. Neon holds the record. Hindsight remembers. 1Password holds the keys.</text>')
    for i, t in enumerate(["Sharing a skill, tool or memory bank never extends one agent's permissions to another.",
                           "Model subscriptions stay in each agent's own login; memory is recall, not live chat sync."]):
        o.append(f'<text x="800" y="{1636 + i * 32}" text-anchor="middle" font-size="17.5" fill="{MUTED}">{escape(t)}</text>')
    o += path('M520 1736H580')
    o.append(f'<text x="594" y="1742" font-size="16" fill="{TEXT}">Calls and data</text>')
    o += path('M860 1736H920', dashed=True)
    o.append(f'<text x="934" y="1742" font-size="16" fill="{TEXT}">Secret injection</text>')
    o += footer(1808, 'Logical reuse map. Availability depends on host, installed adapters, memory bank and vault scope.')
    return '\n'.join(o + ['</svg>'])


def diagram3():
    H = 1260
    o = head(H, 'Agentic setup · 03', 'How I run the work', 'One long-running session per big workstream. Subagents do the work underneath.')
    o += box(610, 170, 380, 86, 'Me', ['Goals, decisions, play-testing'], 'solid', 22)
    cw3 = (1480 - 2 * 16) / 3
    xs3 = [60 + i * (cw3 + 16) for i in range(3)]
    mid = [x + cw3 / 2 for x in xs3]
    o += path(f'M800 256V292M{mid[0]} 292H{mid[2]}', end=False)
    sessions = [('DuneCity session', ['Game development, run by OMP', 'Weeks of history and plans']),
                ('Agent ops session', ['Hermes, memory, skills and tooling', 'A standing improvement loop']),
                ('Short threads', ['Portal changes, research, this page', 'Opened for a job, closed when done'])]
    subs = [('Subagents', ['Integrator lands changes', 'Feature workers in parallel', 'Reviewers check the work', 'Tests run on AWS on demand']),
            ('Subagents', ['Finds what slows the agents down', 'Workers fix one bounded problem each', 'Parent checks the evidence first', 'Then rolls out the fix']),
            ('One agent, sometimes more', ['Usually one agent does the job', 'It can hand a task to another agent', 'Or message another session', 'Same shared layer underneath'])]
    for i, x in enumerate(xs3):
        cx = mid[i]
        o += path(f'M{cx} 292V350')
        o += box(x, 350, cw3, 124, *sessions[i], 'solid' if i < 2 else 'white')
        o += path(f'M{cx} 474V560')
        o += label(cx, 522, 'Spawns and steers' if i < 2 else 'Does the work')
        o += box(x, 560, cw3, 190, *subs[i])
        o += path(f'M{cx} 750V812')
    o += banner(812, 'Shared workspace on the Mac mini',
                'One checkout and one build per project. Agents claim the files they touch, take turns on Git and builds, and leave notes for each other.')
    o += banner(916, 'Visible in Tern, reported in one place',
                'Long jobs run in terminal panes I can watch or step into. The DuneCity session keeps one status record of what is done and what is waiting.')
    o.append(f'<text x="800" y="1090" text-anchor="middle" font-size="23" font-weight="800" letter-spacing="-0.4" fill="{INK}" fill-opacity="0.84">The session holds the context. Subagents hold the work.</text>')
    o.append(f'<text x="800" y="1132" text-anchor="middle" font-size="17.5" fill="{MUTED}">A long-running session plans, dispatches and tells me what changed; it doesn\'t get lost in the detail.</text>')
    o += footer(1220, 'Simplified. Session names are today\'s; they change as the work does.')
    return '\n'.join(o + ['</svg>'])


def shoot(svg_path, w, h, png_path):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    f'--window-size={w},{h}', f'--screenshot={png_path}', Path(svg_path).as_uri()],
                   check=True, capture_output=True)


def main():
    out = {'agentic-01-surfaces': (diagram1(), 1690), 'agentic-02-shared': (diagram2(), 1850),
           'agentic-03-sessions': (diagram3(), 1260)}
    for name, (svg, _) in out.items():
        (ROOT / 'assets' / f'{name}.svg').write_text(svg + '\n')
    if '--png' in sys.argv:
        for name, (_, h) in out.items():
            shoot(ROOT / 'assets' / f'{name}.svg', W, h, ROOT / 'assets' / f'{name}.png')


if __name__ == '__main__':
    main()
