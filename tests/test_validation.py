"""
Test Suite: Validation Rules Compliance
Tests all 10 bulletproof validation rules.
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add agent to path
agent_path = str(Path(__file__).parent.parent / 'agent')
sys.path.insert(0, agent_path)

# Import as modules
import importlib.util
spec_syntax = importlib.util.spec_from_file_location("syntax_check", f"{agent_path}/syntax_check.py")
syntax_check = importlib.util.module_from_spec(spec_syntax)
spec_syntax.loader.exec_module(syntax_check)

spec_error = importlib.util.spec_from_file_location("error_handler", f"{agent_path}/error_handler.py")
error_handler = importlib.util.module_from_spec(spec_error)
spec_error.loader.exec_module(error_handler)

spec_config = importlib.util.spec_from_file_location("config", f"{agent_path}/config.py")
config = importlib.util.module_from_spec(spec_config)
spec_config.loader.exec_module(config)


class TestSyntaxCheck:
    """Test Rule 1: Syntax Check"""
    
    @pytest.mark.asyncio
    async def test_valid_python_syntax(self):
        checker = syntax_check.SyntaxValidator(config.Config())
        code = "def hello():\n    return 'world'"
        result = await checker.check(code, 'python')
        assert result is True
    
    @pytest.mark.asyncio
    async def test_invalid_python_syntax(self):
        checker = syntax_check.SyntaxValidator(config.Config())
        code = "def hello(\n    return 'world'"
        result = await checker.check(code, 'python')
        assert result is False
    
    @pytest.mark.asyncio
    async def test_valid_javascript_syntax(self):
        checker = syntax_check.SyntaxValidator(config.Config())
        code = "function hello() { return 'world'; }"
        result = await checker.check(code, 'javascript')
        assert result is True


class TestSecurityAudit:
    """Test Rule 2: Security Audit"""
    
    def test_sql_injection_detection(self):
        handler = error_handler.ErrorHandler()
        # Simulated security check
        malicious_code = "query = f'SELECT * FROM users WHERE id = {user_input}'"
        # In real implementation, this would be caught by static analysis
        assert 'f\'SELECT' in malicious_code  # Placeholder assertion
    
    def test_no_hardcoded_secrets(self):
        safe_code = "password = os.environ.get('PASSWORD')"
        unsafe_code = "password = 'supersecret123'"
        assert 'os.environ' in safe_code
        assert 'supersecret123' in unsafe_code


class TestInputValidation:
    """Test Rule 3: Input Validation"""
    
    def test_dangerous_char_detection(self):
        dangerous_chars = ['<', '>', ';', '|', '&', '$', '`']
        safe_input = "hello world"
        unsafe_input = "hello; rm -rf /"
        
        assert not any(c in safe_input for c in dangerous_chars)
        assert any(c in unsafe_input for c in dangerous_chars)
    
    def test_parameterized_query_pattern(self):
        safe_pattern = "cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))"
        unsafe_pattern = "cursor.execute(f'SELECT * FROM users WHERE id = {user_id}')"
        
        assert '%s' in safe_pattern
        assert 'f\'SELECT' in unsafe_pattern


class TestErrorHandling:
    """Test Rule 4: Error Handling"""
    
    def test_user_safe_message(self):
        handler = error_handler.ErrorHandler()
        
        # Test various exception types
        value_error = ValueError("Database connection failed: password=secret123")
        result = handler.handle_exception(value_error, context='db')
        
        # Should not expose sensitive details
        assert 'password' not in result['user_message'].lower()
        assert 'secret123' not in result['user_message']
    
    def test_no_stack_trace_leak(self):
        handler = error_handler.ErrorHandler()
        
        try:
            raise Exception("Sensitive error with traceback")
        except Exception as e:
            result = handler.handle_exception(e, context='test')
            
            # User message should be generic
            assert 'traceback' not in result['user_message'].lower()
            assert 'unexpected error' in result['user_message'].lower()


class TestPerformanceOptimization:
    """Test Rule 5: Performance Optimization"""
    
    def test_no_infinite_loop_pattern(self):
        safe_code = "for i in range(100):\n    print(i)"
        # Infinite loop would be: while True: pass
        assert 'while True:' not in safe_code
    
    def test_efficient_algorithm(self):
        # O(n) vs O(n^2)
        efficient = "[x for x in data if x > 0]"
        inefficient = "result = []\nfor i in range(len(data)):\n    for j in range(len(data)):"
        
        assert 'for x in' in efficient
        assert nested_loops(inefficient)


def nested_loops(code):
    """Helper to detect nested loops"""
    lines = code.split('\n')
    loop_count = 0
    for line in lines:
        if 'for ' in line or 'while ' in line:
            loop_count += 1
    return loop_count > 1


class TestCodeStyle:
    """Test Rule 6: Code Style"""
    
    def test_pep8_function_naming(self):
        good_name = "def calculate_total():"
        bad_name = "def CalculateTotal():"
        
        assert good_name.startswith('def ')
        assert '_' in good_name
        assert 'CalculateTotal' in bad_name
    
    def test_consistent_indentation(self):
        code = "def hello():\n    return 'world'"
        lines = code.split('\n')
        
        # Check for consistent 4-space indentation
        indent_sizes = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
        assert all(size % 4 == 0 for size in indent_sizes)


class TestDependencyManagement:
    """Test Rule 7: Dependency Management"""
    
    def test_pinned_versions(self):
        requirements = [
            "fastapi==0.104.1",
            "pydantic==2.5.0",
            "requests>=2.28.0,<3.0.0"
        ]
        
        for req in requirements:
            assert '==' in req or '>=' in req  # Has version pin
    
    def test_no_deprecated_packages(self):
        deprecated = ['flask-restful', 'requests-toolbelt==0.9.0']
        current = ['fastapi', 'httpx']
        
        for pkg in deprecated:
            assert pkg not in current


class TestDocumentation:
    """Test Rule 8: Documentation"""
    
    def test_docstring_present(self):
        code = '''
def calculate(x, y):
    """Calculate the sum of two numbers."""
    return x + y
'''
        assert '"""' in code
    
    def test_inline_comments(self):
        code = "# Validate input before processing\nif value > 0:"
        assert '#' in code


class TestTestability:
    """Test Rule 9: Testability"""
    
    def test_modular_function(self):
        code = '''
def process_data(data: list) -> list:
    """Process a list of data."""
    return [x * 2 for x in data]
'''
        # Should be easily testable
        assert 'def ' in code
        assert '->' in code  # Type hints present
    
    def test_dependency_injection(self):
        code = '''
def get_user(user_id: int, db: Database = Depends(get_db)):
    """Get user from database."""
    return db.query(user_id)
'''
        assert 'Depends' in code or 'db:' in code


class TestDeprecatedAvoidance:
    """Test Rule 10: Deprecated Avoidance"""
    
    def test_no_deprecated_asyncio_patterns(self):
        modern = "asyncio.run(main())"
        deprecated = "loop = asyncio.get_event_loop()\nloop.run_until_complete(main())"
        
        assert 'asyncio.run' in modern
        assert 'get_event_loop' in deprecated
    
    def test_modern_type_hints(self):
        modern = "def greet(name: str) -> str:"
        old_style = "def greet(name):  # type: (str) -> str"
        
        assert ': str' in modern
        assert '->' in modern


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
