"""Template engine for article generation using Jinja2."""

from pathlib import Path
from typing import Dict, Any, Optional
import logging
from jinja2 import Environment, FileSystemLoader, Template, TemplateNotFound

logger = logging.getLogger(__name__)


class TemplateEngine:
    """Template engine for generating articles from templates."""

    def __init__(self, template_directory: str = "templates"):
        """
        Initialize template engine.

        Args:
            template_directory: Directory containing article templates
        """
        self.template_dir = Path(template_directory)

        if not self.template_dir.exists():
            logger.warning(f"Template directory {self.template_dir} does not exist")
            self.template_dir.mkdir(parents=True, exist_ok=True)

        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True,
        )

        logger.info(f"TemplateEngine initialized with directory: {self.template_dir}")

    def list_templates(self) -> list:
        """
        List all available templates.

        Returns:
            List of template filenames
        """
        if not self.template_dir.exists():
            return []

        templates = [
            f.stem for f in self.template_dir.glob("*.html")
        ]
        return templates

    def load_template(self, template_name: str) -> Template:
        """
        Load a template by name.

        Args:
            template_name: Name of the template (without .html extension)

        Returns:
            Jinja2 Template object

        Raises:
            TemplateNotFound: If template doesn't exist
        """
        template_file = f"{template_name}.html"

        try:
            template = self.env.get_template(template_file)
            logger.info(f"Loaded template: {template_name}")
            return template
        except TemplateNotFound:
            logger.error(f"Template not found: {template_name}")
            raise

    def render(
        self,
        template_name: str,
        context: Dict[str, Any],
        default_values: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Render a template with given context.

        Args:
            template_name: Name of the template
            context: Dictionary of variables to pass to template
            default_values: Default values for missing context variables

        Returns:
            Rendered HTML content
        """
        # Merge default values with context
        render_context = {}
        if default_values:
            render_context.update(default_values)
        render_context.update(context)

        # Load and render template
        template = self.load_template(template_name)
        rendered = template.render(**render_context)

        logger.info(f"Rendered template: {template_name}")
        return rendered

    def render_string(self, template_string: str, context: Dict[str, Any]) -> str:
        """
        Render a template from a string.

        Args:
            template_string: Template content as string
            context: Dictionary of variables to pass to template

        Returns:
            Rendered HTML content
        """
        template = self.env.from_string(template_string)
        rendered = template.render(**context)

        logger.debug("Rendered template from string")
        return rendered

    def validate_template(self, template_name: str) -> bool:
        """
        Validate that a template exists and can be loaded.

        Args:
            template_name: Name of the template

        Returns:
            True if template is valid
        """
        try:
            self.load_template(template_name)
            return True
        except TemplateNotFound:
            return False

    def get_template_path(self, template_name: str) -> Path:
        """
        Get the full path to a template file.

        Args:
            template_name: Name of the template

        Returns:
            Path to the template file
        """
        return self.template_dir / f"{template_name}.html"
