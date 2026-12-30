#!/usr/bin/env python3
"""
KB Sync Script — Syncs LearningNotes KB to Docusaurus docs/
Organizes content by Diátaxis type: tutorials/, how-to/, reference/, examples/
Each type contains domain/topic subdirectories with the actual content.
"""

import os
import re
import subprocess
import sys
import yaml
import shutil
from pathlib import Path
from datetime import datetime

KB_SOURCE = Path("/home/tcharlopenclaw/Documents/LearningNotes/KB/")
DOCS_DIR  = Path("/home/tcharlopenclaw/code/kb/docs/")
SIDEBARS  = Path("/home/tcharlopenclaw/code/kb/sidebars.js")

# Diátaxis type mapping from filename prefix
# KB types: HOWTO, TUTORIAL, EXPLANATION, EXAMPLE — REFERENCE type is NOT used
# Note: 'explanation' and 'reference' both map to 'explanations' docs path
DIATAXIS_TYPES = {
    'tutorial': 'tutorials',
    'howto': 'how-to',
    'how-to': 'how-to',
    'reference': 'explanations',
    'explanation': 'explanations',
    'example': 'examples',
    'news': 'explanations',  # news articles become explanations
}

# Domain display names
DOMAIN_LABELS = {
    'ai-machine-learning': 'AI & Machine Learning',
    'cloud-infrastructure': 'Cloud & Infrastructure',
    'data-databases': 'Data & Databases',
    'developer-tools-practices': 'Developer Tools & Practices',
    'programming': 'Programming',
    'security-privacy': 'Security & Privacy',
}

# Track changes
added = []
updated = []
removed = []
errors = []
warnings = []


def sanitize_filename(name: str) -> str:
    """Convert filename to safe Docusaurus slug."""
    slug = name.replace(".md", "").replace(".mdx", "")
    slug = slug.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '-', slug)
    slug = re.sub(r'\s+', '-', slug)
    slug = re.sub(r'-{2,}', '-', slug)
    slug = slug.rstrip('-_.')
    if len(slug) > 80:
        slug = slug[:80].rsplit('-', 1)[0]
        slug = slug.rstrip('-_.')
    return slug


def sanitize_dirname(name: str) -> str:
    """Convert directory name to safe path segment."""
    slug = name.lower()
    slug = re.sub(r'[^a-z0-9\s/]', '', slug)
    slug = re.sub(r'\s+', '-', slug)
    slug = re.sub(r'-{2,}', '-', slug)
    slug = slug.rstrip('-_.')
    return slug


def detect_diataxis_type(filename: str) -> tuple:
    """Extract (docs_path, display_label) from filename prefix."""
    name = filename.lower().replace(".md", "").replace(".mdx", "")
    display_map = {
        'tutorial': ('tutorials', 'Tutorial'),
        'howto': ('how-to', 'How-to Guide'),
        'how-to': ('how-to', 'How-to Guide'),
        'reference': ('explanations', 'Explanation'),
        'explanation': ('explanations', 'Explanation'),
        'example': ('examples', 'Example'),
        'news': ('explanations', 'Explanation'),
    }
    for prefix, (docs_path, label) in display_map.items():
        if name.startswith(prefix + '-') or name.startswith(prefix + '_'):
            return docs_path, label
    return 'explanations', 'Explanation'  # default


def fix_yaml_frontmatter(content: str, meta: dict, diataxis_type: str) -> str:
    """Ensure proper YAML frontmatter for Docusaurus."""
    fm_pattern = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.DOTALL)
    match = fm_pattern.match(content)

    if match:
        body = content[match.end():]
        try:
            existing = yaml.safe_load(match.group(1))
            if not isinstance(existing, dict):
                existing = {}
        except:
            existing = {}
    else:
        body = content
        existing = {}

    # Use diataxis_label from meta if available, else fallback to diataxis_type
    diataxis_display = meta.get('diataxis_label', diataxis_type.replace('-', ' ').title())

    frontmatter = {
        'title': meta.get('title', ''),
        'diataxis': diataxis_display,
        'domain': meta.get('domain', ''),
        'topic': meta.get('topic', ''),
        'source': meta.get('source', ''),
    }

    if meta.get('source_url'):
        frontmatter['source_url'] = meta.get('source_url')
    pub_date = meta.get('date') or meta.get('updated') or meta.get('created')
    if pub_date:
        frontmatter['date'] = pub_date
    if meta.get('source_url'):
        kw = ['knowledge-base']
        topic_val = meta.get('topic', '')
        domain_val = meta.get('domain', '')
        if topic_val:
            kw.append(topic_val)
        if domain_val:
            kw.append(domain_val)
        kw.append(diataxis_type)
        frontmatter['keywords'] = kw

    # Use proper YAML serialization to avoid quoting issues
    yaml_str = yaml.dump(frontmatter, default_flow_style=False, allow_unicode=True, sort_keys=False)
    yaml_block = '---\n' + yaml_str + '---\n'
    return yaml_block + body


_AUTOURL_PREFIX = re.compile(r'(?:https?|ftp|mailto)://')
# '<' starts a real JSX/HTML tag only when followed by '</?name' and then
# whitespace, '/', or '>'. Prose like 'y<t)' or 'a<b,' is NOT a tag.
_TAG_START = re.compile(r'/?[a-zA-Z][a-zA-Z0-9.-]*(?:[\s/>]|$)')
_CODE_SPAN = re.compile(r'(`+)(?:(?!\1).)+?\1')
_BRACE_PAIR = re.compile(r'\{[^{}]*\}')
_STR_LITERALS = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"")
_IDENT_SPACE_IDENT = re.compile(r'[A-Za-z_$][\w$]*\s+[A-Za-z_$]')
_ROOT_IDENT = re.compile(r'(?<![.\w$])[A-Za-z_$][\w$]*')
# Inline $...$ math spans (LaTeX in arXiv notes). Opening '$' must not be
# escaped, followed by whitespace/$/digit (so currency like '$5' is safe).
_INLINE_MATH = re.compile(r'(?<!\\)\$(?![\s$\d])([^$\n]+?)(?<!\\)\$')
_JS_GLOBALS = {
    'Math', 'JSON', 'Object', 'Array', 'String', 'Number', 'Boolean', 'Date',
    'RegExp', 'Map', 'Set', 'WeakMap', 'WeakSet', 'Promise', 'BigInt', 'Intl',
    'Symbol', 'Infinity', 'NaN', 'undefined', 'null', 'true', 'false',
    'this', 'globalThis', 'process', 'console',
    'parseInt', 'parseFloat', 'isNaN', 'isFinite',
    'encodeURI', 'decodeURI', 'encodeURIComponent', 'decodeURIComponent',
}
_JS_KEYWORDS = {
    'new', 'typeof', 'instanceof', 'return', 'case', 'default', 'in', 'of',
    'void', 'delete', 'await', 'yield', 'function', 'class', 'extends',
    'let', 'const', 'var', 'if', 'else', 'for', 'while', 'do', 'switch',
    'try', 'catch', 'finally', 'throw', 'import', 'export', 'from', 'as',
    'async', 'null', 'undefined', 'true', 'false', 'this',
}


def _is_prose_expression(inner: str) -> bool:
    """Decide whether {inner} is prose rather than a real JS expression.

    Conservative: content is escaped to literal text unless it is clearly
    valid, self-contained JS (only known globals, no LaTeX backslashes,
    compiles as an expression). Prose such as LaTeX math '{n/M_0}' or
    '{\\Delta_0}' is escaped even when it happens to parse as JS, because
    referencing an undefined identifier crashes MDX SSG with a
    ReferenceError at render time.
    """
    s = inner.strip()
    if not s:
        return True
    if not all(0x20 <= ord(c) <= 0x7E for c in s):
        return True
    # Preserve MDX comments {/* ... */}.
    if s.startswith('/*') and s.endswith('*/'):
        return False
    masked = _STR_LITERALS.sub('', s)
    if masked.lstrip().startswith(':'):
        return True
    # Backslashes outside string literals: LaTeX macros (\\Delta, \\sqrt).
    if '\\' in masked:
        return True
    try:
        compile(s, '<mdx-expression>', 'eval')
    except SyntaxError:
        return True
    # A top-level comma means prose set notation ({4,8,16}); as JSX it would
    # compile to a sequence expression and silently render only the last value.
    depth = 0
    for ch in masked:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
        elif ch == ',' and depth == 0:
            return True
    # Any root identifier not in the JS-globals whitelist is an undefined
    # reference at MDX render time (e.g. math like {n/M_0} compiles fine
    # but throws ReferenceError: n is not defined during SSG).
    for m in _ROOT_IDENT.finditer(masked):
        if m.group(0) not in _JS_GLOBALS:
            return True
    for m in _IDENT_SPACE_IDENT.finditer(masked):
        first = m.group(0).split()[0]
        if first not in _JS_KEYWORDS:
            return True
    return False


def _escape_segment(seg: str) -> str:
    """Escape MDX-hostile < and { } in one plain-text segment."""
    def _angle(m):
        rest = seg[m.end():]
        # A '<' directly preceded by an identifier character (e.g. the
        # 'n' in 'Span<char>') is a generic-type reference or prose
        # comparison, not a JSX/HTML tag start — MDX would parse it as a
        # tag and fail on the mismatched closing tag. Escape it.
        prev = seg[m.start() - 1] if m.start() > 0 else ''
        if prev.isalnum() or prev == '_':
            return '&lt;'
        if _AUTOURL_PREFIX.match(rest) or _TAG_START.match(rest):
            return m.group(0)
        return '&lt;'
    seg = re.sub(r'(?<!")<', _angle, seg)
    # Curly braces inside $...$ math spans are always literal prose.
    seg = _INLINE_MATH.sub(
        lambda m: '$' + m.group(1).replace('{', '&#123;').replace('}', '&#125;') + '$',
        seg)
    seg = _BRACE_PAIR.sub(
        lambda m: ('&#123;' + m.group(0)[1:-1] + '&#125;')
        if _is_prose_expression(m.group(0)[1:-1]) else m.group(0),
        seg)
    return seg


def _escape_non_code(line: str) -> str:
    """Apply MDX escaping to a line, leaving inline code spans untouched."""
    out = []
    pos = 0
    for m in _CODE_SPAN.finditer(line):
        if m.start() > pos:
            out.append(_escape_segment(line[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    if pos < len(line):
        out.append(_escape_segment(line[pos:]))
    return ''.join(out)


def fix_mdx_issues(content: str) -> str:
    """Fix common MDX parsing issues.

    Frontmatter handling: only the LEADING frontmatter block (which opens on
    line 1 with '---' and closes on the next '---') is treated as frontmatter.
    Any later '---' line in the body is a horizontal rule (thematic break),
    NOT a frontmatter delimiter. Treating every '---' as a delimiter desyncs
    the state machine and causes body lines to be skipped (so raw '<' such as
    '<5 MiB' is never escaped and breaks MDX/JSX compilation).
    """
    lines = content.split('\n')
    fixed_lines = []
    in_code_block = False
    in_frontmatter = False

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            fixed_lines.append(line)
            continue
        if in_code_block:
            fixed_lines.append(line)
            continue
        if stripped == '---':
            # Only the leading '---' (line 0) opens frontmatter; the next
            # '---' while inside frontmatter closes it. Subsequent '---'
            # lines are body horizontal rules and are left untouched.
            if idx == 0:
                in_frontmatter = True
            elif in_frontmatter:
                in_frontmatter = False
            fixed_lines.append(line)
            continue
        if in_frontmatter:
            fixed_lines.append(line)
            continue
        # MDX does not support <scheme://...> angle-bracket autolinks:
        # micromark parses '<https://x>' as a JSX opening tag and fails.
        # Convert them to explicit [url](url) links. Skip '(<url>)' link
        # destinations, which CommonMark/MDX handle natively.
        fixed = re.sub(
            r'(?<!\()<((?:https?|ftp|mailto)://[^\>\s]+)>', r'[\1](\1)', line
        )
        # Escape MDX-hostile '<' and prose '{...}' outside inline code spans:
        # '<' stays literal unless it starts a plausible tag or scheme URL;
        # '{...}' becomes literal text when its content cannot be JS.
        fixed = _escape_non_code(fixed)
        fixed_lines.append(fixed)

    return '\n'.join(fixed_lines)


def rewrite_internal_links(content: str, rel_dest: Path, basename_map: dict, known_dirs: set = None) -> str:
    """Rewrite internal markdown links to correct docs-relative paths.

    KB source files live in a flat per-domain layout (e.g. programming/java/),
    but sync_kb() splits them into docs/<diataxis>/<domain>/<topic>/ based on
    the filename prefix. A bare-filename link that resolves within a single
    flat source directory therefore breaks once files land in different
    Diátaxis folders. This function resolves each internal link by basename
    (basenames are unique across the site) and rewrites it to the correct
    relative path from the file's new location.

    - rel_dest: the destination file's docs-relative path (e.g.
      'how-to/programming/java/foo.md').
    - basename_map: {basename: docs-relative-path} for every published file.

    External links (scheme:), site-absolute routes (/...), pure anchors
    (#...), image refs (basenames not in the map), and code blocks /
    frontmatter are left untouched. Already-correct links are left as-is so
    the operation is idempotent.

    Internal .md/.mdx links whose target is NOT published (e.g. it points at a
    private file that was filtered out of docs/) would become dead links on
    the site, so they are neutralized to plain text instead.
    """
    if '](' not in content:
        return content

    from_file = Path(rel_dest)
    from_dir = str(from_file.parent)  # e.g. 'how-to/programming/java' or '.'
    known = {str(p).replace(os.sep, '/') for p in basename_map.values()}
    if known_dirs is None:
        known_dirs = set()

    def resolve(url: str):
        """Return a replacement URL for `url`, or None to leave it unchanged."""
        if not url:
            return None
        # External scheme (http:, https:, mailto:, ...) -> leave alone.
        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', url):
            return None
        # Site-absolute route or pure anchor -> leave alone.
        if url.startswith('/') or url.startswith('#'):
            return None
        # Split off an optional anchor fragment.
        base = url
        anchor = ''
        if '#' in url:
            base, anchor = url.split('#', 1)
            anchor = '#' + anchor
        if not base:
            return None
        # Strip <...> wrapping if present.
        if base.startswith('<') and base.endswith('>'):
            base = base[1:-1]
        # If it already resolves to a real docs file, it's correct -> no change.
        cand = os.path.normpath(os.path.join(from_dir, base)).replace(os.sep, '/')
        if cand in known:
            return None
        # Otherwise resolve by basename and rewrite to the correct relative path.
        base_name = base.split('/')[-1]
        if base_name in basename_map:
            to_rel = basename_map[base_name]
            rel = os.path.relpath(to_rel, start=from_dir).replace(os.sep, '/')
            return rel + anchor

        # Directory links (trailing slash). The candidate resolved from this
        # file's directory is either already correct (no change) or the link
        # was written assuming a shallower layout — e.g.
        # '../../explanations/foo/bar/' from a file that is actually three
        # levels deep, which resolves to a double-prefixed, non-existent
        # path. In that case re-anchor the link at the docs root: drop the
        # leading '../' components and look the remainder up as a
        # docs-root directory, then rewrite to the correct relative path.
        # Only broken links are ever rewritten; already-correct links pass
        # through unchanged, so this is idempotent.
        if base.endswith('/') and known_dirs:
            cand_dir = cand.rstrip('/')
            if cand_dir in known_dirs:
                return None
            stripped = [p for p in base.split('/') if p not in ('..', '.', '')]
            if stripped:
                target_dir = '/'.join(stripped)
                if target_dir not in known_dirs:
                    # KB source directory names may contain hyphens or uppercase
                    # letters that sanitize_dirname() removes in docs/. Resolve
                    # the same directory link after applying those rules so the
                    # rewritten docs-relative link does not remain broken. Also
                    # sanitize the full resolved candidate to preserve its
                    # Diátaxis prefix when the source link omits that prefix.
                    sanitized_target_dir = '/'.join(
                        sanitize_dirname(p) for p in stripped
                    )
                    sanitized_cand_dir = '/'.join(
                        sanitize_dirname(p) for p in cand_dir.split('/')
                    )
                    for candidate in (sanitized_target_dir, sanitized_cand_dir):
                        if candidate in known_dirs:
                            target_dir = candidate
                            break
                if target_dir in known_dirs:
                    rel = os.path.relpath(target_dir, start=from_dir).replace(os.sep, '/')
                    if rel != base.rstrip('/'):
                        return rel + anchor
        return None

    def fix(m):
        text, raw = m.group(1), m.group(2)
        stripped = raw.strip()
        if not stripped:
            return m.group(0)
        # First whitespace-delimited token is the URL; the rest is an optional
        # "title" attribute (preserve it verbatim).
        sp = stripped.find(' ')
        url = stripped[:sp] if sp != -1 else stripped
        title = stripped[sp:] if sp != -1 else ''

        # Neutralize internal .md/.mdx links whose target is NOT published.
        # Such a link (e.g. to a private file filtered out of docs/) would be a
        # dead link on the site, so collapse it to its plain-text label.
        base_url = url.split('#', 1)[0].strip()
        if (re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', url) is None
                and not url.startswith('/')
                and not url.startswith('#')
                and re.search(r'\.(md|mdx)$', base_url, re.IGNORECASE)):
            target_name = base_url.split('/')[-1]
            if target_name not in basename_map:
                return text

        new_url = resolve(url)
        if new_url is None or new_url == url:
            return m.group(0)
        return f"[{text}]({new_url}{title})"

    lines = content.split('\n')
    out = []
    in_code_block = False
    in_frontmatter = False
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            out.append(line)
            continue
        if in_code_block:
            out.append(line)
            continue
        if stripped == '---':
            if idx == 0:
                in_frontmatter = True
            elif in_frontmatter:
                in_frontmatter = False
            out.append(line)
            continue
        if in_frontmatter:
            out.append(line)
            continue
        out.append(re.sub(r'\[([^\]]*)\]\(([^)]+)\)', fix, line))

    return '\n'.join(out)


def extract_title_from_content(content: str) -> str:
    """Extract title from first H1 heading."""
    fm_pattern = re.compile(r'^---\s*\n(.*?)\n---\s*\n', re.DOTALL)
    match = fm_pattern.match(content)
    body = content[match.end():] if match else content
    title_match = re.search(r'^#\s+(.+)$', body, re.MULTILINE)
    if title_match:
        return title_match.group(1).strip()
    return ""


def extract_yaml_metadata(content: str) -> tuple:
    """Extract metadata from YAML frontmatter.

    Returns (metadata, parse_ok). parse_ok is False when a frontmatter
    block exists but could not be parsed as a mapping — in that case
    visibility must be recovered from raw text (see
    extract_raw_visibility) instead of defaulting to 'public', which would
    publish explicitly-private content (fail-open leak).
    """
    fm_pattern = re.compile(r'^---\s*\n(.*?)\n---\s*', re.DOTALL)
    match = fm_pattern.match(content)
    if match:
        try:
            data = yaml.safe_load(match.group(1))
            if isinstance(data, dict):
                return data, True
            return {}, False
        except Exception:
            return {}, False
    return {}, True


def extract_raw_visibility(content: str) -> str:
    """Best-effort visibility recovery from raw frontmatter text.

    Used when YAML parsing fails (e.g. an unquoted `enriched:` free-text
    value containing ': ' breaks the whole mapping). Scans ONLY the
    frontmatter block for a `visibility:` key so body prose never
    influences the decision. Defaults to 'public' (backwards
    compatibility) when the key is absent.
    """
    fm_match = re.match(r'^---\s*\n(.*?)\n---\s*', content, re.DOTALL)
    if not fm_match:
        return 'public'
    m = re.search(r'^\s*visibility\s*:\s*["\']?([A-Za-z]+)', fm_match.group(1), re.MULTILINE)
    if m:
        return m.group(1).lower()
    return 'public'


def is_public_content(meta: dict) -> bool:
    """Check if content should be published based on visibility metadata.

    Visibility rules:
    - visibility: 'public' -> publish
    - visibility: 'private' -> skip
    - no visibility field -> default to 'public' for backwards compatibility
    - enriched_from contains private sources -> treat as private
    """
    visibility = meta.get('visibility', 'public').lower()

    # Explicit private -> skip
    if visibility == 'private':
        return False

    # Check if enriched_from contains private markers
    enriched_from = meta.get('enriched_from', [])
    if isinstance(enriched_from, list):
        for source in enriched_from:
            if isinstance(source, dict) and source.get('private'):
                return False
            if isinstance(source, str) and source.startswith('private:'):
                return False

    return True


def map_kb_to_docs_path(kb_file: Path) -> tuple:
    """Map a KB file path to docs/ destination organized by Diátaxis type."""
    rel = kb_file.relative_to(KB_SOURCE)
    parts = rel.parts

    if len(parts) < 1:
        return None, {}

    # Skip INDEX.md files
    if parts[-1] == 'INDEX.md':
        return None, {}

    # Read file and extract metadata
    try:
        content = kb_file.read_text(encoding='utf-8')
    except Exception as e:
        errors.append(f"Cannot read {kb_file}: {e}")
        return None, {}

    meta, meta_ok = extract_yaml_metadata(content)
    if not meta_ok:
        # Frontmatter block present but unparseable (e.g. an unquoted
        # free-text value containing ': '). Fail SAFE for visibility:
        # recover the value from raw frontmatter text instead of
        # defaulting to 'public', which would publish explicitly-private
        # content.
        raw_vis = extract_raw_visibility(content)
        meta['visibility'] = raw_vis
        warnings.append(
            f"UNPARSEABLE FRONTMATTER {kb_file.relative_to(KB_SOURCE)} "
            f"(visibility recovered from raw text: {raw_vis})"
        )
    title = meta.get('title', '') or extract_title_from_content(content)

    # Detect Diátaxis type from filename
    diataxis_path, diataxis_label = detect_diataxis_type(parts[-1])

    # Build domain/topic path
    if len(parts) >= 3:
        # Normal structure: Domain/Topic/file.md
        domain = sanitize_dirname(parts[0])
        topic = sanitize_dirname(parts[1])
    elif len(parts) == 2:
        # Root-level HOWTO/ or REFERENCE/ folder -> assign to 'general' domain
        domain = 'general'
        topic = ''
    else:
        domain = 'general'
        topic = ''

    slug = sanitize_filename(parts[-1])

    # Build docs path: docs/<diataxis-path>/<domain>[/<topic>]/<slug>.md
    if topic:
        dest_dir = DOCS_DIR / diataxis_path / domain / topic
    else:
        dest_dir = DOCS_DIR / diataxis_path / domain

    dest_file = dest_dir / f"{slug}.md"

    return dest_file, {
        'title': title,
        'domain': parts[0] if len(parts) >= 1 else 'General',
        'topic': parts[1] if len(parts) > 2 else '',
        'source': meta.get('source', ''),
        'source_url': meta.get('source_url', ''),
        'created': meta.get('created', meta.get('research_date', '')),
        'updated': meta.get('updated', ''),
        'date': meta.get('date', ''),
        'diataxis': diataxis_path,
        'diataxis_label': diataxis_label,
        'visibility': meta.get('visibility', 'public'),
        'enriched_from': meta.get('enriched_from', []),
    }


def sync_diagrams(new_files):
    """Convert .excalidraw diagrams referenced by published articles to static SVGs.

    Docusaurus cannot render raw .excalidraw JSON, so every image reference of
    the form ![...](foo.excalidraw) in a *published* (public) article is:
      1. converted to foo.svg next to the referencing article, and
      2. rewritten in the markdown to point at the SVG.

    Only diagrams referenced from public files are ever published, so private
    content never leaks diagram assets to the site. Returns the set of
    docs-relative paths of generated SVGs (used for stale-SVG cleanup).
    """
    draw_map = {
        f.name: f
        for f in KB_SOURCE.rglob("*.excalidraw")
        if ".kb-quarantine" not in f.relative_to(KB_SOURCE).parts
    }
    converter = Path(__file__).resolve().parent / "excalidraw-to-svg.py"

    generated = set()   # SVGs converted this run
    referenced = set()  # every .svg image ref found in published articles (keep-alive)

    for rel_dest, (kb_file, meta) in new_files.items():
        dest_file = DOCS_DIR / rel_dest
        if not dest_file.exists():
            continue
        content = dest_file.read_text(encoding="utf-8")

        # Collect .excalidraw image refs outside fenced code blocks.
        refs = set()
        in_code_block = False
        for line in content.split("\n"):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            for m in re.finditer(r'!\[[^\]]*\]\(([^)\s]+\.excalidraw)', line):
                refs.add(m.group(1))
            # Plain markdown links to .excalidraw (e.g. "See [foo.excalidraw](foo.excalidraw)")
            # must also be converted, otherwise they become broken links on the site.
            for m in re.finditer(r'(?<!\!)\[[^\]]*\]\(([^)\s]+\.excalidraw)', line):
                refs.add(m.group(1))
        # Already-converted SVG refs (from a previous run) must survive cleanup —
        # both image embeds and plain links.
        for m in re.finditer(r'!\[[^\]]*\]\(([^)\s]+\.svg)', content):
            ref_path = dest_file.parent / m.group(1)
            try:
                referenced.add(str(ref_path.relative_to(DOCS_DIR)))
            except ValueError:
                pass  # site-absolute or external ref — not a local file
        for m in re.finditer(r'(?<!\!)\[[^\]]*\]\(([^)\s]+\.svg)', content):
            ref_path = dest_file.parent / m.group(1)
            try:
                referenced.add(str(ref_path.relative_to(DOCS_DIR)))
            except ValueError:
                pass  # site-absolute or external ref — not a local file

        if not refs:
            continue

        changed = False
        for ref in sorted(refs):
            svg_ref = ref[: -len(".excalidraw")] + ".svg"
            out_path = dest_file.parent / svg_ref
            src = draw_map.get(Path(ref).name)
            if src is None:
                print(f"  DIAGRAM MISSING: {rel_dest} references {ref} but no .excalidraw found in KB")
                content = re.sub(r'(?m)^.*\(' + re.escape(ref) + r'\).*$', '', content)
                changed = True
                continue
            try:
                subprocess.run(
                    [sys.executable, str(converter), str(src), str(out_path)],
                    check=True, capture_output=True, text=True,
                )
                generated.add(str((dest_file.parent / svg_ref).relative_to(DOCS_DIR)))
            except Exception as e:
                print(f"  DIAGRAM ERROR converting {Path(ref).name}: {e}")
                content = re.sub(r'(?m)^.*\(' + re.escape(ref) + r'\).*$', '', content)
                changed = True
                continue
            # Rewrite the reference to point at the generated SVG.
            if ref in content:
                content = content.replace(f"]({ref})", f"]({svg_ref})")
                changed = True

        if changed:
            dest_file.write_text(content, encoding="utf-8")

    # Render inline fenced ```excalidraw blocks into static SVGs (fences that
    # kb-sync copied verbatim from the vault would otherwise ship as raw JSON).
    fences_script = Path(__file__).resolve().parent / "render-excalidraw-fences.py"
    if fences_script.exists():
        subprocess.run([sys.executable, str(fences_script), str(DOCS_DIR)],
                       check=False)

    # Remove stale SVGs no longer referenced by any published article.
    # Re-scan EVERY docs markdown (not just files synced this run) so SVGs
    # belonging to untouched articles are never treated as stale.
    keep = set(generated) | set(referenced)
    for md in DOCS_DIR.rglob("*.md"):
        txt = md.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'!?\[[^\]]*\]\(([^)\s]+\.svg)\)', txt):
            ref = m.group(1)
            if ref.startswith(("http://", "https://", "/")):
                continue
            try:
                keep.add(str((md.parent / ref).relative_to(DOCS_DIR)))
            except ValueError:
                pass
    for svg in DOCS_DIR.rglob("*.svg"):
        rel = str(svg.relative_to(DOCS_DIR))
        if rel not in keep:
            svg.unlink()
            print(f"  REMOVED (stale diagram): {rel}")

    return generated


def sync_kb():
    """Main sync function."""
    print("=" * 60)
    print("KB Sync — Organizing by Diátaxis type")
    print("=" * 60)

    # Collect all KB markdown files (quarantined vault files are excluded,
    # same convention as the Zookeeper scan)
    kb_files = [f for f in KB_SOURCE.rglob("*.md")
                if ".kb-quarantine" not in f.relative_to(KB_SOURCE).parts]
    print(f"\nFound {len(kb_files)} markdown files in KB source")

    # Get existing docs files
    existing_files = set()
    if DOCS_DIR.exists():
        existing_files = {p.relative_to(DOCS_DIR) for p in DOCS_DIR.rglob("*.md")}

    # Process each KB file
    new_files = {}
    skipped_private = []
    for kb_file in kb_files:
        dest_file, meta = map_kb_to_docs_path(kb_file)
        if dest_file is None:
            continue

        # Visibility filter: skip private content
        if not is_public_content(meta):
            skipped_private.append(str(kb_file.relative_to(KB_SOURCE)))
            print(f"  PRIVATE: {kb_file.relative_to(KB_SOURCE)} (visibility={meta.get('visibility', 'public')})")
            continue

        rel_dest = dest_file.relative_to(DOCS_DIR)
        new_files[rel_dest] = (kb_file, meta)

    # Build a basename -> docs-relative path map for internal link resolution.
    # Basenames are unique across the published site (verified), so a link can
    # be resolved by its target file's basename regardless of which Diátaxis
    # folder it ends up in.
    basename_map = {}
    for rel_dest in new_files:
        rel_str = str(rel_dest).replace(os.sep, '/')
        basename_map[rel_str.split('/')[-1]] = rel_str

    # Directory set for resolving links to folders (e.g. "See the
    # [MCP section](../../how-to/developertoolspractices/mcp/)"). Directory
    # links are not covered by basename_map (files only), so gather every
    # docs directory that will exist after this sync plus any that already
    # exist on disk.
    known_dirs = set()
    for rel_dest in new_files:
        known_dirs.add(str(Path(rel_dest).parent).replace(os.sep, '/'))
    for d in DOCS_DIR.rglob('*'):
        if d.is_dir():
            known_dirs.add(str(d.relative_to(DOCS_DIR)).replace(os.sep, '/'))

    # Second pass: write content. Always regenerate to catch frontmatter/YAML
    # fixes and internal-link rewrites.
    for rel_dest, (kb_file, meta) in new_files.items():
        dest_file = DOCS_DIR / rel_dest
        content = kb_file.read_text(encoding='utf-8')
        content = fix_yaml_frontmatter(content, meta, meta['diataxis'])
        content = fix_mdx_issues(content)
        content = rewrite_internal_links(content, rel_dest, basename_map, known_dirs)

        if dest_file.exists():
            existing_content = dest_file.read_text(encoding='utf-8')
            if content != existing_content:
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                dest_file.write_text(content, encoding='utf-8')
                updated.append(str(rel_dest))
                print(f"  UPDATED: {rel_dest}")
        else:
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            dest_file.write_text(content, encoding='utf-8')
            added.append(str(rel_dest))
            print(f"  ADDED:   {rel_dest}")

    # Convert referenced .excalidraw diagrams to static SVGs (Docusaurus-safe).
    sync_diagrams(new_files)

    # Remove stale files — QUARANTINE, never silently delete.
    # A docs/ file with no vault source may be intentional content written
    # directly into docs/ (e.g. by an enricher that bypasses the vault).
    # Sync #68 (2026-09-20) deleted 8 such arXiv notes as 'stale'; they were
    # only recoverable from git history. So instead of unlinking, move them to
    # .kb-quarantine/<date>/ where they can be inspected and either promoted
    # into the vault (source of truth) or deleted deliberately.
    import datetime
    quarantine_root = Path("/home/tcharlopenclaw/code/kb/.kb-quarantine") / datetime.date.today().isoformat()
    for old_rel in existing_files:
        if old_rel not in new_files:
            old_file = DOCS_DIR / old_rel
            if old_file.exists():
                dest = quarantine_root / old_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(old_file), str(dest))
                removed.append(str(old_rel))
                print(f"  QUARANTINED (no vault source — kept in .kb-quarantine/): {old_rel}")

    # Clean up empty directories
    for dirpath, dirnames, filenames in os.walk(DOCS_DIR, topdown=False):
        if not filenames and not dirnames:
            try:
                Path(dirpath).rmdir()
            except:
                pass

    print(f"\nSync complete: {len(added)} added, {len(updated)} updated, {len(removed)} removed")
    if skipped_private:
        print(f"  Skipped {len(skipped_private)} private file(s) (not published to website)")
    return len(added) + len(updated) > 0 or len(removed) > 0


def update_sidebars():
    """Update sidebars.js organized by Diátaxis type."""
    print("\nUpdating sidebar configuration (Diátaxis-first)...")

    # Diátaxis type ordering and labels
    diataxis_order = [
        ('tutorials', 'Tutorials', 'book-open'),
        ('how-to', 'How-to Guides', 'wrench'),
        ('explanations', 'Explanations', 'book'),
        ('examples', 'Examples', 'code'),
    ]

    categories = []
    for diataxis_type, label, _ in diataxis_order:
        type_dir = DOCS_DIR / diataxis_type
        if not type_dir.exists():
            continue

        items = []
        for domain_dir in sorted(type_dir.iterdir()):
            if not domain_dir.is_dir():
                continue

            domain_slug = domain_dir.name
            domain_label = DOMAIN_LABELS.get(domain_slug, domain_slug.replace('-', ' ').title())

            # Get subcategories (topics)
            topic_dirs = sorted([d for d in domain_dir.iterdir() if d.is_dir()])
            domain_files = sorted([str(f.relative_to(DOCS_DIR).with_suffix('')) for f in domain_dir.glob("*.md")])

            if topic_dirs:
                for topic_dir in topic_dirs:
                    topic_label = topic_dir.name.replace('-', ' ').title()
                    topic_files = sorted([str(f.relative_to(DOCS_DIR).with_suffix('')) for f in topic_dir.glob("*.md")])
                    if topic_files:
                        items.append({
                            'type': 'category',
                            'label': topic_label,
                            'slug': f"{diataxis_type}/{domain_slug}/{topic_dir.name}",
                            'items': topic_files,
                        })
                # Also add files directly in domain if any
                if domain_files:
                    items.extend(domain_files)
            elif domain_files:
                items.extend(domain_files)

        if items:
            categories.append({
                'type': 'category',
                'label': label,
                'slug': diataxis_type,
                'items': items,
            })

    # Build sidebar JS
    entries = []
    for cat in categories:
        lines = []
        lines.append("    {")
        lines.append("      type: 'category',")
        lines.append("      label: '%s'," % cat['label'])
        lines.append("      collapsed: true,")
        # Generated category index page so that links to a section folder
        # (e.g. '../../explanations/foo/bar' or '/how-to/') resolve to a
        # real landing page instead of a broken directory link.
        lines.append("      link: {type: 'generated-index', title: '%s', slug: '%s'}," % (cat['label'], cat['slug']))
        lines.append("      items: [")

        for item in cat['items']:
            if isinstance(item, dict):
                file_list = ', '.join(["'" + f + "'" for f in item['items']]) if item['items'] else ''
                lines.append("        {")
                lines.append("          type: 'category',")
                lines.append("          label: '%s'," % item['label'])
                lines.append("          link: {type: 'generated-index', title: '%s', slug: '%s'}," % (item['label'], item['slug']))
                lines.append("          items: [%s]," % file_list)
                lines.append("        },")
            else:
                lines.append("        '%s'," % item)

        lines.append("      ],")
        lines.append("    },")
        entries.append('\n'.join(lines))

    new_sidebars = """const sidebars = {
  main: [
"""
    if entries:
        new_sidebars += '\n'.join(entries) + '\n'
    new_sidebars += """  ],
};

export default sidebars;
"""

    SIDEBARS.write_text(new_sidebars)
    print(f"  Sidebar updated with {len(categories)} Diátaxis categories")


def count_by_type():
    """Count articles by Diátaxis type."""
    counts = {}
    for dirpath, dirnames, filenames in os.walk(DOCS_DIR):
        dp = Path(dirpath)
        rel = dp.relative_to(DOCS_DIR)
        top_level = rel.parts[0] if rel.parts else ''
        if top_level in ('tutorials', 'how-to', 'explanations', 'examples'):
            counts[top_level] = counts.get(top_level, 0) + sum(
                1 for fn in filenames if fn.endswith(('.md', '.mdx'))
            )
    return counts


def generate_whats_new():
    """Generate recent content list for homepage."""
    import json
    
    recent = []
    for dirpath, dirnames, filenames in os.walk(DOCS_DIR):
        dp = Path(dirpath)
        for f in filenames:
            if f.endswith('.md'):
                fp = dp / f
                rel = fp.relative_to(DOCS_DIR)
                parts = rel.parts
                if len(parts) >= 2:
                    diataxis_type = parts[0]
                    title_match = re.match(r'(tutorial|howto|how-to|explanation|example)-(.+)', f.replace('.md', ''))
                    if title_match:
                        title = title_match.group(2).replace('-', ' ').title()
                        type_label = diataxis_type.replace('how-to', 'How-to').replace('explanations', 'Explanation').title()
                        # Estimate reading time (200 words/min average)
                        try:
                            content = fp.read_text(encoding='utf-8')
                            words = len(content.split())
                            read_time = max(1, round(words / 200))
                        except:
                            read_time = 3
                        recent.append({
                            'title': title,
                            'type': type_label,
                            'link': '/' + '/'.join(parts).replace('.md', ''),
                            'time': f'{read_time} min read',
                            'mtime': fp.stat().st_mtime,
                        })
    
    # Sort by modification time (newest first), take top 6
    recent.sort(key=lambda x: x['mtime'], reverse=True)
    recent = recent[:6]
    
    # Remove mtime from output
    for r in recent:
        del r['mtime']
    
    # Write to JSON file for homepage to consume
    whats_new_path = Path('/home/tcharlopenclaw/code/kb/static/whats-new.json')
    with open(whats_new_path, 'w') as f:
        json.dump(recent, f, indent=2)
    
    return recent


if __name__ == "__main__":
    try:
        changed = sync_kb()
        update_sidebars()
        counts = count_by_type()
        total = sum(counts.values())
        print(f"\nContent by Diátaxis type:")
        for t, c in sorted(counts.items()):
            print(f"  {t}: {c}")
        print(f"  Total: {total}")
        
        # Generate what's new data
        recent = generate_whats_new()
        print(f"\nWhat's New ({len(recent)} items):")
        for r in recent:
            print(f"  [{r['type']}] {r['title']} ({r['time']})")

        if errors:
            print(f"\nErrors encountered: {len(errors)}")
            for e in errors:
                print(f"  - {e}")

        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  - {w}")

        print("\nSync complete.")
        sys.exit(0 if not errors else 1)
    except Exception as e:
        print(f"FATAL: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
