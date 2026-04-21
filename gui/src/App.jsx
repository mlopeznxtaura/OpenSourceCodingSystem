import { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_BASE = '/api'

function App() {
  const [prompt, setPrompt] = useState('')
  const [language, setLanguage] = useState('python')
  const [framework, setFramework] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [history, setHistory] = useState([])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await axios.post(`${API_BASE}/generate`, {
        prompt,
        language,
        framework: framework || null
      })

      setResult(response.data)
      setHistory(prev => [response.data, ...prev].slice(0, 10))
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'An error occurred')
    } finally {
      setLoading(false)
    }
  }

  const copyToClipboard = (code) => {
    navigator.clipboard.writeText(code)
  }

  return (
    <div className="app">
      <header className="header">
        <h1>NextAura Code Generator</h1>
        <p>AI-powered hybrid code generation with bulletproof validation</p>
      </header>

      <main className="main">
        <form onSubmit={handleSubmit} className="form">
          <div className="form-group">
            <label htmlFor="prompt">Code Request:</label>
            <textarea
              id="prompt"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Describe the code you want to generate..."
              rows={5}
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="language">Language:</label>
              <select
                id="language"
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
                <option value="typescript">TypeScript</option>
                <option value="java">Java</option>
                <option value="go">Go</option>
                <option value="rust">Rust</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="framework">Framework (optional):</label>
              <input
                type="text"
                id="framework"
                value={framework}
                onChange={(e) => setFramework(e.target.value)}
                placeholder="e.g., FastAPI, React, Spring"
              />
            </div>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? 'Generating...' : 'Generate Code'}
          </button>
        </form>

        {error && (
          <div className="error">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        )}

        {result && (
          <div className="result">
            <div className="result-header">
              <h3>Generated Code</h3>
              <button onClick={() => copyToClipboard(result.code)}>
                Copy
              </button>
            </div>
            <pre className="code-block">
              <code>{result.code}</code>
            </pre>
            {result.validation_report && (
              <div className="validation">
                <h4>Validation Report</h4>
                <pre>{JSON.stringify(result.validation_report, null, 2)}</pre>
              </div>
            )}
          </div>
        )}

        {history.length > 0 && (
          <div className="history">
            <h3>Recent Generations</h3>
            <ul>
              {history.map((item, idx) => (
                <li key={idx}>
                  <small>{item.language}</small>
                  <p>{item.prompt?.substring(0, 50)}...</p>
                </li>
              ))}
            </ul>
          </div>
        )}
      </main>

      <footer className="footer">
        <p>NextAura Hybrid Code Generator v0.1.0</p>
      </footer>
    </div>
  )
}

export default App
