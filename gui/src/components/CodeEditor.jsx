import React from 'react';
import PropTypes from 'prop-types';

/**
 * CodeEditor Component
 * Displays generated code with syntax highlighting and copy functionality.
 */
const CodeEditor = ({ code, language, onCopy }) => {
  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    if (onCopy) onCopy();
  };

  return (
    <div className="code-editor" data-testid="code-editor">
      <div className="code-editor-header">
        <span className="language-badge">{language}</span>
        <button 
          onClick={handleCopy} 
          className="copy-btn"
          aria-label="Copy code to clipboard"
        >
          Copy
        </button>
      </div>
      <pre className="code-block">
        <code>{code}</code>
      </pre>
    </div>
  );
};

CodeEditor.propTypes = {
  code: PropTypes.string.isRequired,
  language: PropTypes.string.isRequired,
  onCopy: PropTypes.func
};

CodeEditor.defaultProps = {
  onCopy: null
};

export default CodeEditor;
