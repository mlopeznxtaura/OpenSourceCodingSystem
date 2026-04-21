"""
Test Suite: GUI Component Validation
Tests React components for proper structure and validation compliance.
"""

import pytest
from pathlib import Path


class TestComponentStructure:
    """Test GUI component structure and best practices."""
    
    def test_code_editor_exists(self):
        """Verify CodeEditor component exists."""
        component_path = Path(__file__).parent.parent / 'gui' / 'src' / 'components' / 'CodeEditor.jsx'
        assert component_path.exists()
        
    def test_validation_report_exists(self):
        """Verify ValidationReport component exists."""
        component_path = Path(__file__).parent.parent / 'gui' / 'src' / 'components' / 'ValidationReport.jsx'
        assert component_path.exists()
    
    def test_component_exports(self):
        """Verify component index exports all components."""
        index_path = Path(__file__).parent.parent / 'gui' / 'src' / 'components' / 'index.js'
        assert index_path.exists()
        
        content = index_path.read_text()
        assert 'CodeEditor' in content
        assert 'ValidationReport' in content
    
    def test_prop_types_defined(self):
        """Verify components use PropTypes for validation."""
        component_path = Path(__file__).parent.parent / 'gui' / 'src' / 'components' / 'CodeEditor.jsx'
        content = component_path.read_text()
        
        assert 'PropTypes' in content
        assert '.isRequired' in content
    
    def test_error_handling_in_components(self):
        """Verify components have error handling patterns."""
        component_path = Path(__file__).parent.parent / 'gui' / 'src' / 'components' / 'ValidationReport.jsx'
        content = component_path.read_text()
        
        # Should handle null/undefined report
        assert 'if (!report)' in content or 'if (!' in content


class TestTemplateRegistry:
    """Test template registry functionality."""
    
    def test_registry_loads_templates(self):
        """Verify template registry loads available templates."""
        import sys
        from pathlib import Path
        
        agent_path = str(Path(__file__).parent.parent / 'agent')
        sys.path.insert(0, agent_path)
        
        from templates import get_registry
        registry = get_registry()
        
        templates = registry.list_templates()
        assert len(templates) > 0
        
    def test_python_templates_exist(self):
        """Verify Python templates are available."""
        import sys
        from pathlib import Path
        
        agent_path = str(Path(__file__).parent.parent / 'agent')
        sys.path.insert(0, agent_path)
        
        from templates import get_registry
        registry = get_registry()
        
        python_templates = registry.list_templates('python')
        assert len(python_templates) > 0
    
    def test_javascript_templates_exist(self):
        """Verify JavaScript templates are available."""
        import sys
        from pathlib import Path
        
        agent_path = str(Path(__file__).parent.parent / 'agent')
        sys.path.insert(0, agent_path)
        
        from templates import get_registry
        registry = get_registry()
        
        js_templates = registry.list_templates('javascript')
        assert len(js_templates) > 0
    
    def test_template_metadata_complete(self):
        """Verify templates have complete metadata."""
        import sys
        from pathlib import Path
        
        agent_path = str(Path(__file__).parent.parent / 'agent')
        sys.path.insert(0, agent_path)
        
        from templates import get_registry
        registry = get_registry()
        
        for key in registry.list_templates():
            metadata = registry.get_metadata(key.split('_')[0], key.split('_', 1)[1])
            assert metadata is not None
            assert 'language' in metadata
            assert 'type' in metadata
            assert 'validation_rules' in metadata


class TestGitignore:
    """Test .gitignore configuration."""
    
    def test_models_ignored(self):
        """Verify models directory is in .gitignore."""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        content = gitignore_path.read_text()
        
        assert 'models/' in content
    
    def test_ollama_ignored(self):
        """Verify .ollama directory is in .gitignore."""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        content = gitignore_path.read_text()
        
        assert '.ollama/' in content
    
    def test_node_modules_ignored(self):
        """Verify node_modules is in .gitignore."""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        content = gitignore_path.read_text()
        
        assert 'node_modules/' in content
    
    def test_pycache_ignored(self):
        """Verify __pycache__ is in .gitignore."""
        gitignore_path = Path(__file__).parent.parent / '.gitignore'
        content = gitignore_path.read_text()
        
        assert '__pycache__/' in content


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
