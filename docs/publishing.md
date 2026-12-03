# Publishing this project to GitHub (Kali Linux)

## Recommended repository settings

- Repository: `logistics-operations-analytics`
- Initial visibility: **Private** (review data, screenshots and PBIP files before making it public).
- Default branch: `main`
- Description: `Power BI logistics operations analytics: delivery, route, fleet, fuel, maintenance and safety KPIs.`
- Topics: `power-bi`, `dax`, `logistics`, `business-intelligence`, `data-analytics`, `data-quality`, `python`.

## 1. Install and configure Git

```bash
sudo apt update && sudo apt install -y git
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

## 2. Authenticate with GitHub (SSH key)

```bash
ssh-keygen -t ed25519 -C "you@example.com"
cat ~/.ssh/id_ed25519.pub
```

Copy the output into **GitHub → Settings → SSH and GPG keys → New SSH key**, then test:

```bash
ssh -T git@github.com
```

## 3. Create the empty repository

On github.com create `logistics-operations-analytics`, Private, **without** a README, license or `.gitignore`.

## 4. Review, commit and push

```bash
cd logistics-operations-analytics
git init -b main
git add .
git status --short            # review the staged files
git check-ignore -v data/raw/example.csv
git commit -m "Initial logistics operations analytics project"
git remote add origin git@github.com:<your-username>/logistics-operations-analytics.git
git push -u origin main
```

## Before making a repository public

- Confirm `data/raw/` contains no tracked files: `git ls-files data/`
- Confirm screenshots do not show customer names, employee personal data, fuel-card numbers, claim details, addresses or confidential values.
- Inspect PBIP/report metadata for embedded credentials, server names and private paths.
- Confirm you have permission to publish the dataset, report screenshots and any logos.
- Remove any accidental secrets from Git history; deleting a file in a later commit does not erase it from earlier commits.
