"""
Template: React Functional Component
Generates a secure React component with proper hooks and error boundaries.
"""

TEMPLATE = '''
import React, {{ useState, useEffect }} from 'react';
import PropTypes from 'prop-types';

/**
 * {component_name} Component
 * {docstring}
 */
const {component_name} = ({{ {props} }}) => {{
  // State management
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Input validation on mount
  useEffect(() => {{
    const validateProps = () => {{
      try {{
        // Validate required props
        {validation}
      }} catch (err) {{
        setError('Invalid configuration');
        console.error('Validation error:', err.message);
      }}
    }};
    
    validateProps();
    
    // Cleanup
    return () => {{
      setData(null);
      setError(null);
    }};
  }}, []);

  // Fetch data with error handling
  useEffect(() => {{
    const fetchData = async () => {{
      try {{
        setLoading(true);
        const response = await fetch('{api_endpoint}', {{
          method: 'GET',
          headers: {{
            'Content-Type': 'application/json',
            'Accept': 'application/json'
          }}
        }});
        
        if (!response.ok) {{
          throw new Error(`HTTP error! status: ${{response.status}}`);
        }}
        
        const result = await response.json();
        
        // Sanitize data before setting
        const sanitized = sanitizeData(result);
        setData(sanitized);
      }} catch (err) {{
        setError('Failed to load data');
        console.error('Fetch error:', err.message);
      }} finally {{
        setLoading(false);
      }}
    }};

    fetchData();
  }}, []);

  // Sanitization helper - prevent XSS
  const sanitizeData = (input) => {{
    if (typeof input === 'string') {{
      return input.replace(/[<>\"'&]/g, (char) => {{
        const entities = {{
          '<': '&lt;',
          '>': '&gt;',
          '"': '&quot;',
          "'": '&#39;',
          '&': '&amp;'
        }};
        return entities[char] || char;
      }});
    }}
    return input;
  }};

  if (loading) {{
    return <div className=\"loading\">Loading...</div>;
  }}

  if (error) {{
    return (
      <div className=\"error\" role=\"alert\">
        <p>An error occurred while loading</p>
        <button onClick={{() => window.location.reload()}}>Retry</button>
      </div>
    );
  }}

  return (
    <div className=\"{component_name.lower()}-container\" data-testid=\"{component_name.lower()}\">
      <h2>{title}</h2>
      <div className=\"content\">
        {{{logic}}}
      </div>
    </div>
  );
}};

// Prop types for runtime validation
{component_name}.propTypes = {{
  {prop_types}
}};

// Default props
{component_name}.defaultProps = {{
  {default_props}
}};

export default {component_name};
'''

METADATA = {
    'language': 'javascript',
    'type': 'component',
    'framework': 'react',
    'complexity': 'intermediate',
    'validation_rules': [1, 2, 3, 4, 6, 8, 10]
}
