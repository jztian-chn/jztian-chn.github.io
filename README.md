# Jiuzhou Tian — Personal Academic Homepage

Static academic homepage hosted via GitHub Pages. All publishable web assets reside in `docs/`, while local snapshots and private workspace logs are excluded via `.gitignore`.

## Repository Structure

```text
.
├── docs/                     # Static site directory published to gh-pages
│   ├── index.html            # Main academic homepage
│   ├── .nojekyll             # Disables Jekyll processing on GitHub Pages
│   └── assets/
│       ├── portrait.png      # Profile illustration/photo
│       ├── css/style.css     # Stylesheet (editorial layout, responsive & print CV)
│       └── js/main.js        # Field-based publication filter, BibTeX toggle/copy, scroll-spy
├── content.md                # Structured Markdown source mirrored with docs/index.html
├── preview.py / preview.ps1  # Local HTTP preview server
├── deploy.py / deploy.ps1    # One-command deployment script for GitHub Pages
└── .gitignore                # Excludes local snapshots and private workspace files
```

## 1. Local Preview

Run a local HTTP server from the repository root:

```powershell
python preview.py
```

This opens `http://127.0.0.1:8080/` in your browser (use `--port 8090` to specify a custom port, or open `docs/index.html` directly).

## 2. Initial Setup & Publishing to GitHub Pages

1. Create an empty repository on GitHub (e.g., `<username>.github.io`).
2. Bind the remote repository and push:

```powershell
python deploy.py --repo-url "https://github.com/<username>/<repo>.git"
```

3. In GitHub **Settings → Pages → Build and deployment**:
   - **Source**: `Deploy from a branch`
   - **Branch**: `gh-pages`, folder `/ (root)`, then click **Save**.

> Note: To serve directly from `main` / `/docs` instead of the `gh-pages` branch, run `python deploy.py --mode main` and select `main` → `/docs` in GitHub Pages settings.

## 3. Maintenance & Updates

- **Edit content**: Update `content.md` and sync changes to `docs/index.html` (or edit `docs/index.html` directly).
- **Dry-run validation** (no commit or push):
  ```powershell
  python deploy.py --dry-run
  ```
- **Commit and deploy updates**:
  ```powershell
  python deploy.py -m "Update publications and profile"
  ```
