# Quick Start Guide

Get started with Article Auto in 5 minutes!

## Step 1: Installation

**Linux/Mac:**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Windows CMD:**
```cmd
REM Create virtual environment
python -m venv venv
venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt
```

## Step 2: Configuration

Create a `.env` file in the project root:

**Linux/Mac:**
```bash
cp config/.env.example .env
```

**Windows CMD:**
```cmd
copy config\.env.example .env
```

Edit `.env` with your WordPress details:

```env
WORDPRESS_URL=https://yoursite.com
WORDPRESS_USERNAME=yourusername
WORDPRESS_PASSWORD=your-app-password-here
```

## Step 3: Generate Your First Article

**Linux/Mac:**
```bash
# Test WordPress connection first
python src/main.py test-wordpress

# Generate an article (saved locally, not published)
python src/main.py generate \
    --query "Python tips for beginners" \
    --template standard-article \
    --title "10 Python Tips Every Beginner Should Know"

# Check the output directory
ls output/
```

**Windows CMD:**
```cmd
REM Test WordPress connection first
python src/main.py test-wordpress

REM Generate an article (saved locally, not published)
python src/main.py generate ^
    --query "Python tips for beginners" ^
    --template standard-article ^
    --title "10 Python Tips Every Beginner Should Know"

REM Check the output directory
dir output
```

## Step 4: Publish to WordPress

**Linux/Mac:**
```bash
# Publish as draft
python src/main.py generate \
    --query "Python tips for beginners" \
    --template standard-article \
    --title "10 Python Tips Every Beginner Should Know" \
    --publish \
    --status draft \
    --categories "Programming" \
    --tags "python,tips,beginners"

# Publish immediately
python src/main.py generate \
    --query "Python tips for beginners" \
    --template standard-article \
    --title "10 Python Tips Every Beginner Should Know" \
    --publish \
    --status publish \
    --categories "Programming" \
    --tags "python,tips,beginners"
```

**Windows CMD:**
```cmd
REM Publish as draft
python src/main.py generate ^
    --query "Python tips for beginners" ^
    --template standard-article ^
    --title "10 Python Tips Every Beginner Should Know" ^
    --publish ^
    --status draft ^
    --categories "Programming" ^
    --tags "python,tips,beginners"

REM Publish immediately
python src/main.py generate ^
    --query "Python tips for beginners" ^
    --template standard-article ^
    --title "10 Python Tips Every Beginner Should Know" ^
    --publish ^
    --status publish ^
    --categories "Programming" ^
    --tags "python,tips,beginners"
```

## Using with Claude Code

When running in Claude Code, you can integrate WebSearch directly:

1. Use Claude Code's WebSearch tool to search
2. Pass results to the pipeline
3. Generate and publish articles

Example workflow in Claude Code:

```
1. Search: "best practices for Python development"
2. Generate article using standard-article template
3. Publish to WordPress as draft
4. Review and publish when ready
```

## Common Commands

**All platforms (same commands work on Linux/Mac/Windows):**
```bash
# List available templates
python src/main.py list-templates

# Validate configuration
python src/main.py validate-config

# Test WordPress connection
python src/main.py test-wordpress

# Generate with custom template
python src/main.py generate -q "topic" -t listicle

# Save without publishing
python src/main.py generate -q "topic" --no-publish
```

## Next Steps

1. Create custom templates in `templates/` directory
2. Modify `config/config.yaml` for your needs
3. Explore different template types
4. Automate with cron jobs or schedulers

## Troubleshooting

**Connection failed?**
- Check WordPress URL is correct
- Verify Application Password (not regular password!)
- Ensure XML-RPC is enabled

**Template not found?**
- Check template exists in `templates/` folder
- Use name without `.html` extension

**Import errors?**
- Activate virtual environment
- Run from project root directory
- Reinstall dependencies

Need help? Check the full README.md!
