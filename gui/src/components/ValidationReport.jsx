import React from 'react';
import PropTypes from 'prop-types';

/**
 * ValidationReport Component
 * Displays validation results for generated code.
 */
const ValidationReport = ({ report }) => {
  if (!report) return null;

  const getStatusIcon = (passed) => 
    passed ? '✓' : '✗';
  
  const getStatusClass = (passed) => 
    passed ? 'status-pass' : 'status-fail';

  return (
    <div className="validation-report" data-testid="validation-report">
      <h3>Validation Report</h3>
      <div className="validation-summary">
        <span className={`summary-badge ${report.all_passed ? 'pass' : 'fail'}`}>
          {report.all_passed ? 'All Checks Passed' : 'Issues Found'}
        </span>
      </div>
      
      <ul className="validation-list">
        {report.checks?.map((check, idx) => (
          <li key={idx} className="validation-item">
            <span className={`status-icon ${getStatusClass(check.passed)}`}>
              {getStatusIcon(check.passed)}
            </span>
            <span className="check-name">{check.name}</span>
            {check.message && (
              <span className="check-message">{check.message}</span>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
};

ValidationReport.propTypes = {
  report: PropTypes.shape({
    all_passed: PropTypes.bool,
    checks: PropTypes.arrayOf(
      PropTypes.shape({
        name: PropTypes.string,
        passed: PropTypes.bool,
        message: PropTypes.string
      })
    )
  })
};

ValidationReport.defaultProps = {
  report: null
};

export default ValidationReport;
