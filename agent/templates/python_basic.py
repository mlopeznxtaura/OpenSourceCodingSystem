"""
Template: Python Basic Function
Generates a basic Python function with proper validation and error handling.
"""

TEMPLATE = '''
def {function_name}({parameters}):
    """{docstring}"""
    try:
        # Input validation
        {validation}
        
        # Main logic
        {logic}
        
        return {return_value}
    
    except Exception as e:
        # Log error internally (never expose to users)
        import logging
        logging.error(f"Error in {function_name}: {{e}}")
        raise ValueError("An error occurred while processing your request")
'''

METADATA = {
    'language': 'python',
    'type': 'function',
    'complexity': 'basic',
    'validation_rules': [1, 3, 4, 6]
}
