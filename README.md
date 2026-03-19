# Article Auto 🚀

Automated article generation and WordPress publishing tool. Search for information, generate articles from templates, and publish directly to WordPress.

## Features

- **Search Integration**: Uses Claude Code's built-in WebSearch for gathering information
- **GitHub Repository Support**: Generate articles from public or private GitHub repositories
- **Template-Based Generation**: Create articles using customizable Jinja2 templates
- **WordPress Publishing**: Automatically publish articles to WordPress via XML-RPC
- **Multiple Templates**: Standard articles, listicles, how-to guides, and more
- **CLI Interface**: Easy-to-use command-line interface
- **Flexible Configuration**: YAML and environment-based configuration

## Project Structure

```
article-auto/
├── src/
│   ├── search/           # Search service and result processing
│   ├── article/          # Article generation and templates
│   ├── wordpress/        # WordPress publishing
│   ├── workflow/         # Main pipeline orchestration
│   ├── config.py         # Configuration management
│   └── main.py           # CLI entry point
├── templates/            # Article templates
│   ├── standard-article.html
│   ├── listicle.html
│   └── how-to-guide.html
├── config/
│   ├── config.yaml       # Application configuration
│   └── .env.example      # Environment variables example
├── requirements.txt      # Python dependencies
└── README.md
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Willa-media/article-auto.git
cd article-auto
```

### 2. Create Virtual Environment

**Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

**Windows CMD:**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows PowerShell:**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Copy the example environment file and configure it:

**Linux/Mac:**
```bash
cp config/.env.example .env
```

**Windows CMD:**
```cmd
copy config\.env.example .env
```

Edit `.env` with your WordPress credentials:

```env
WORDPRESS_URL=https://your-wordpress-site.com
WORDPRESS_USERNAME=your-username
WORDPRESS_PASSWORD=your-app-password
```

**Note**: Use WordPress Application Passwords, not your regular password. Generate one in WordPress admin under Users → Profile → Application Passwords.

## Usage

### Basic Usage

Generate an article and save it locally:

```bash
python src/main.py generate --query "Python programming tips" --template standard-article
```

### Generate and Publish to WordPress

**Linux/Mac:**
```bash
python src/main.py generate \
    --query "Best practices for web development" \
    --template standard-article \
    --title "Web Development Best Practices" \
    --publish \
    --status draft \
    --categories "Development,Tutorial" \
    --tags "web,development,tips"
```

**Windows CMD:**
```cmd
python src/main.py generate ^
    --query "Best practices for web development" ^
    --template standard-article ^
    --title "Web Development Best Practices" ^
    --publish ^
    --status draft ^
    --categories "Development,Tutorial" ^
    --tags "web,development,tips"
```

### List Available Templates

```bash
python src/main.py list-templates
```

### Test WordPress Connection

```bash
python src/main.py test-wordpress
```

### Validate Configuration

```bash
python src/main.py validate-config
```

## CLI Commands

### `generate`

Generate an article from a search query.

**Options:**
- `--query, -q`: Search query for article content (required)
- `--template, -t`: Template name to use (default: standard-article)
- `--title`: Article title (optional)
- `--publish/--no-publish`: Publish to WordPress (default: no)
- `--status`: WordPress post status (draft, publish, pending, private)
- `--categories`: Comma-separated list of categories
- `--tags`: Comma-separated list of tags
- `--save/--no-save`: Save article to file (default: yes)
- `--output-dir`: Output directory for saved articles (default: output)

**Example (Linux/Mac):**

```bash
python src/main.py generate \
    --query "Machine learning basics" \
    --template how-to-guide \
    --title "Getting Started with Machine Learning" \
    --publish \
    --categories "Technology,AI" \
    --tags "ml,ai,tutorial"
```

**Example (Windows CMD):**

```cmd
python src/main.py generate ^
    --query "Machine learning basics" ^
    --template how-to-guide ^
    --title "Getting Started with Machine Learning" ^
    --publish ^
    --categories "Technology,AI" ^
    --tags "ml,ai,tutorial"
```

## Templates

The application comes with three built-in templates:

### 1. Standard Article (`standard-article`)

A traditional article format with:
- Title and metadata
- Introduction
- Main content sections
- Sources list
- Footer

### 2. Listicle (`listicle`)

A list-style article format with:
- Numbered items
- Brief descriptions
- Conclusion
- References

### 3. How-To Guide (`how-to-guide`)

A step-by-step guide format with:
- Requirements section
- Numbered steps
- Tips and best practices
- Additional resources

### Creating Custom Templates

Create a new `.html` file in the `templates/` directory using Jinja2 syntax:

```html
<!DOCTYPE html>
<html>
<body>
    <h1>{{ title }}</h1>
    <p>{{ search_summary }}</p>

    {% for snippet in search_results %}
    <p>{{ snippet }}</p>
    {% endfor %}

    {% if sources %}
    <ul>
    {% for source in sources %}
        <li><a href="{{ source.url }}">{{ source.title }}</a></li>
    {% endfor %}
    </ul>
    {% endif %}
</body>
</html>
```

**Available Template Variables:**

- `title`: Article title
- `author`: Author name
- `excerpt`: Article excerpt
- `search_summary`: Summary of search results
- `search_results`: List of search result snippets
- `sources`: List of source objects (title, url)
- `generated_date`: Generation date
- `current_year`: Current year
- Plus any custom variables passed in `article_config`

## Using with Claude Code

When using this application with Claude Code, you'll integrate the WebSearch tool directly:

```python
# 1. Use WebSearch tool in Claude Code
search_results = WebSearch(query="your search query")

# 2. Parse results with the search service
from src.search import SearchService
search_service = SearchService()
parsed = search_service.parse_search_results(search_results)
info = search_service.extract_key_information(parsed)

# 3. Generate article
from src.workflow import ArticlePipeline
pipeline = ArticlePipeline()
result = pipeline.run(
    search_query="your query",
    template_name="standard-article",
    publish=True
)
```

## Configuration

### config.yaml

```yaml
search:
  max_results: 10
  timeout: 30

article:
  template_directory: "templates"
  default_template: "standard-article"
  min_word_count: 500
  max_word_count: 3000

wordpress:
  default_status: "draft"
  default_category: "Articles"
  enable_comments: true

logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

### Environment Variables

```env
# WordPress
WORDPRESS_URL=https://your-site.com
WORDPRESS_USERNAME=your-username
WORDPRESS_PASSWORD=your-app-password

# Article Settings
DEFAULT_TEMPLATE=standard-article
MIN_WORD_COUNT=500
MAX_SEARCH_RESULTS=10

# WordPress Post Settings
DEFAULT_POST_STATUS=draft
DEFAULT_CATEGORY=Articles
```

## GitHub Private Repository Support

Article Auto can generate articles directly from GitHub repositories — including **private repos**.

### Setup

1. Generate a GitHub Personal Access Token:
   - Go to GitHub → Settings → Developer settings → Personal access tokens
   - Click **Generate new token**
   - Select scopes:
     - `repo` — for private repository access
     - `public_repo` — for public repositories only
   - Copy the generated token

2. Add the token to your `.env` file:
   ```env
   GITHUB_TOKEN=ghp_your_token_here
   ```

### Usage

Generate an article from a **public** repository:
```bash
python src/main.py generate \
    --query "project overview" \
    --github-repo "owner/repo" \
    --template standard-article
```

Generate an article from a **private** repository (requires `GITHUB_TOKEN`):
```bash
python src/main.py generate \
    --query "internal tool documentation" \
    --github-repo "myorg/private-repo" \
    --template how-to-guide \
    --publish \
    --status private
```

Include specific files alongside the README:
```bash
python src/main.py generate \
    --query "API reference" \
    --github-repo "owner/repo" \
    --github-files "docs/api.md,CHANGELOG.md" \
    --template standard-article
```

### What is fetched

| Data | Description |
|------|-------------|
| Repository description | Used as article summary |
| README | Primary content source |
| Topics/tags | Used for article context |
| Extra files | Any additional files specified via `--github-files` |

> **Note:** Private repositories require `GITHUB_TOKEN` with `repo` scope.
> Without a token, only public repositories are accessible.

## WordPress Setup

### Generate Application Password

1. Log into WordPress admin
2. Go to Users → Profile
3. Scroll to "Application Passwords"
4. Enter a name (e.g., "Article Auto")
5. Click "Add New Application Password"
6. Copy the generated password
7. Use this password in your `.env` file

### Required WordPress Plugins

- **XML-RPC**: Must be enabled (enabled by default in WordPress)
- **Application Passwords**: Built into WordPress 5.6+

### Permissions

Your WordPress user must have permission to:
- Create posts
- Publish posts
- Manage categories
- Manage tags

## Development

### Running Tests

```bash
pytest tests/
```

### Code Structure

- **Search Module** (`src/search/`): Handles search result processing
- **Article Module** (`src/article/`): Template engine and article generation
- **WordPress Module** (`src/wordpress/`): WordPress API integration
- **Workflow Module** (`src/workflow/`): Orchestrates the complete pipeline
- **Config Module** (`src/config.py`): Configuration management

## Troubleshooting

### WordPress Connection Failed

1. Verify XML-RPC is enabled on your WordPress site
2. Check that Application Passwords are enabled
3. Ensure your user has proper permissions
4. Try accessing `https://your-site.com/xmlrpc.php` in a browser

### Template Not Found

1. Check that the template exists in the `templates/` directory
2. Use the template name without `.html` extension
3. Run `python src/main.py list-templates` to see available templates

### Import Errors

1. Ensure you're running from the project root directory
2. Activate your virtual environment
3. Reinstall dependencies: `pip install -r requirements.txt`

## Example Workflow

Here's a complete example workflow:

**Linux/Mac:**
```bash
# 1. Validate configuration
python src/main.py validate-config

# 2. Test WordPress connection
python src/main.py test-wordpress

# 3. List available templates
python src/main.py list-templates

# 4. Generate and publish an article
python src/main.py generate \
    --query "Cloud computing trends 2024" \
    --template standard-article \
    --title "Top Cloud Computing Trends in 2024" \
    --publish \
    --status publish \
    --categories "Technology,Cloud" \
    --tags "cloud,computing,trends,2024"
```

**Windows CMD:**
```cmd
REM 1. Validate configuration
python src/main.py validate-config

REM 2. Test WordPress connection
python src/main.py test-wordpress

REM 3. List available templates
python src/main.py list-templates

REM 4. Generate and publish an article
python src/main.py generate ^
    --query "Cloud computing trends 2024" ^
    --template standard-article ^
    --title "Top Cloud Computing Trends in 2024" ^
    --publish ^
    --status publish ^
    --categories "Technology,Cloud" ^
    --tags "cloud,computing,trends,2024"
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation
- Review the example code

## Roadmap

- [ ] Add more template types
- [ ] Support for featured images
- [ ] Scheduled publishing
- [ ] Multiple WordPress site support
- [ ] AI-enhanced content generation
- [ ] SEO optimization tools
- [ ] Analytics integration

---

Built with ❤️ for automated content creation
