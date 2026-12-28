#!/usr/bin/env python3
"""Read-only project inventory. Standard library only. Never executes target code."""
import argparse, collections, json, os, sys

SKIP = {".git", "node_modules", "vendor", "venv", ".venv", "__pycache__", "dist", "build", "target", ".next", "Pods"}
LANG = {".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
        ".py": "Python", ".java": "Java", ".go": "Go", ".rs": "Rust", ".php": "PHP", ".rb": "Ruby", ".cs": "C#", ".kt": "Kotlin",
        ".swift": "Swift", ".c": "C", ".h": "C/C++ header", ".cpp": "C++", ".cc": "C++", ".hpp": "C++", ".vue": "Vue",
        ".svelte": "Svelte", ".dart": "Dart", ".scala": "Scala", ".ex": "Elixir", ".exs": "Elixir", ".sql": "SQL",
        ".sh": "Shell", ".ps1": "PowerShell", ".tf": "Terraform", ".html": "HTML", ".graphql": "GraphQL", ".proto": "Protobuf"}
MANIFESTS = {"package.json", "pyproject.toml", "setup.py", "Pipfile", "pom.xml", "build.gradle", "build.gradle.kts", "go.mod",
             "Cargo.toml", "composer.json", "Gemfile", "Package.swift", "CMakeLists.txt", "pubspec.yaml", "mix.exs"}
LOCKS = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "bun.lockb", "poetry.lock", "Pipfile.lock", "uv.lock",
         "go.sum", "Cargo.lock", "composer.lock", "Gemfile.lock", "packages.lock.json", "gradle.lockfile", "Package.resolved", "pubspec.lock", "mix.lock"}
AGENT_FILES = {"claude.md", "agents.md", ".cursorrules", ".mcp.json", "mcp.json"}


def categories(rel, name):
    low, p = name.lower(), "/" + rel.lower()
    if name in MANIFESTS or (low.startswith("requirements") and low.endswith(".txt")) or low.endswith(".csproj"):
        yield "manifests"
    if name in LOCKS:
        yield "lockfiles"
    if low.startswith(("dockerfile", "docker-compose", "compose.")) or low.endswith(".tf") or any(
            s in p for s in ("/k8s/", "/kubernetes/", "/helm/", "/charts/")) or low in {"serverless.yml", "nginx.conf", "vercel.json", "netlify.toml", "fly.toml"}:
        yield "deployment"
    if "/.github/workflows/" in p or low in {".gitlab-ci.yml", "jenkinsfile", "azure-pipelines.yml", "bitbucket-pipelines.yml"} or "/.circleci/" in p:
        yield "ci_cd"
    if low == ".env" or low.startswith(".env.") or low.endswith((".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".tfstate")):
        yield "sensitive_filenames"
    if low.endswith((".sql", ".rules", ".prisma")) or "/migrations/" in p:
        yield "data_layer"
    if low in AGENT_FILES:
        yield "agent_instruction_or_mcp_files"


def scan(root):
    out = {"root": root, "files": 0, "languages": collections.Counter(), "categories": collections.defaultdict(list),
           "not_reviewed_dirs": [], "symlinks": [], "binary_files": [], "large_files": [], "unreadable": []}
    def onerror(err):
        out["unreadable"].append(os.path.relpath(err.filename, root))
    for base, dirs, files in os.walk(root, followlinks=False, onerror=onerror):
        keep = []
        for d in sorted(dirs):
            full = os.path.join(base, d)
            rel = os.path.relpath(full, root)
            if os.path.islink(full):
                out["symlinks"].append(rel)
            elif d in SKIP:
                out["not_reviewed_dirs"].append(rel)
            else:
                keep.append(d)
        dirs[:] = keep
        for name in sorted(files):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if os.path.islink(full):
                out["symlinks"].append(rel)
                continue
            out["files"] += 1
            for c in categories(rel, name):
                out["categories"][c].append(rel)
            ext = os.path.splitext(name)[1].lower()
            if ext in LANG:
                out["languages"][LANG[ext]] += 1
            try:
                size = os.path.getsize(full)
                with open(full, "rb") as fh:
                    head = fh.read(4096)
            except OSError:
                out["unreadable"].append(rel)
                continue
            if b"\0" in head:
                out["binary_files"].append(rel)
            elif size > 1_000_000:
                out["large_files"].append(rel)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.path):
        sys.exit(f"error: not a directory: {a.path}")
    r = scan(os.path.abspath(a.path))
    if a.json:
        print(json.dumps(r, indent=2))
        return
    print(f"Files: {r['files']}")
    print("Languages: " + (", ".join(f"{k} {v}" for k, v in r["languages"].most_common()) or "none recognised"))
    sections = list(r["categories"].items()) + [(k, r[k]) for k in ("not_reviewed_dirs", "symlinks", "binary_files", "large_files", "unreadable")]
    for key, items in sections:
        if items:
            print(f"\n{key} ({len(items)}):")
            for item in items[:50]:
                print(f"  {item!r}")
            if len(items) > 50:
                print(f"  ... {len(items) - 50} more (use --json)")


if __name__ == "__main__":
    main()
