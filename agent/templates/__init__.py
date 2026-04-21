"""
Template Registry for NextAura Hybrid Code Generator
Provides access to all code templates organized by language and type.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import importlib.util


class TemplateRegistry:
    """Registry for managing code templates."""
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent
        self._templates: Dict[str, Dict[str, Any]] = {}
        self._load_templates()
    
    def _load_templates(self) -> None:
        """Load all template modules from the templates directory."""
        for template_file in self.templates_dir.glob('*.py'):
            if template_file.name == '__init__.py':
                continue
            
            try:
                spec = importlib.util.spec_from_file_location(
                    template_file.stem, 
                    template_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                if hasattr(module, 'TEMPLATE') and hasattr(module, 'METADATA'):
                    key = f"{module.METADATA.get('language', 'unknown')}_{module.METADATA.get('type', 'generic')}"
                    self._templates[key] = {
                        'template': module.TEMPLATE,
                        'metadata': module.METADATA,
                        'module_name': template_file.stem
                    }
            except Exception as e:
                print(f"Warning: Failed to load template {template_file}: {e}")
    
    def get_template(self, language: str, template_type: str) -> Optional[Dict[str, Any]]:
        """Get a template by language and type."""
        key = f"{language}_{template_type}"
        return self._templates.get(key)
    
    def list_templates(self, language: Optional[str] = None) -> List[str]:
        """List available templates, optionally filtered by language."""
        if language:
            return [k for k in self._templates.keys() if k.startswith(f"{language}_")]
        return list(self._templates.keys())
    
    def get_metadata(self, language: str, template_type: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific template."""
        template = self.get_template(language, template_type)
        return template['metadata'] if template else None


# Global registry instance
registry = TemplateRegistry()


def get_registry() -> TemplateRegistry:
    """Get the global template registry."""
    return registry
