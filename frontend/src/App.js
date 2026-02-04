import React, { useState } from 'react';
import Editor from '@monaco-editor/react';
import axios from 'axios';
import './App.css';

const defaultCode = `#include <iostream>
using namespace std;

int main() {
    int arr[5] = {1, 2, 3, 4, 5};
    // Out of bounds access - will cause error
    cout << arr[10] << endl;
    return 0;
}`;

function App() {
  const [code, setCode] = useState(defaultCode);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleEditorChange = (value) => {
    setCode(value);
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await axios.post('http://localhost:8000/analyze', {
        code: code
      });

      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        'An error occurred while analyzing the code'
      );
    } finally {
      setLoading(false);
    }
  };

  const getResultColor = () => {
    if (!result) return 'border-gray-300';
    if (!result.error_detected) return 'border-green-500 bg-green-50';
    return 'border-yellow-500 bg-yellow-50';
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            C++ Error Analyzer
          </h1>
          <p className="text-gray-600">
            Analyze C++ code and get AI-powered error explanations
          </p>
        </div>

        {/* Editor Section */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="mb-4">
            <h2 className="text-xl font-semibold text-gray-700 mb-2">
              C++ Code Editor
            </h2>
          </div>

          <div className="border border-gray-300 rounded overflow-hidden">
            <Editor
              height="400px"
              defaultLanguage="cpp"
              theme="vs-dark"
              value={code}
              onChange={handleEditorChange}
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                lineNumbers: 'on',
                scrollBeyondLastLine: false,
                automaticLayout: true,
              }}
            />
          </div>

          <div className="mt-4">
            <button
              onClick={handleAnalyze}
              disabled={loading}
              className={`w-full py-3 px-6 rounded-lg font-semibold text-white transition-colors ${
                loading
                  ? 'bg-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 hover:bg-blue-700 active:bg-blue-800'
              }`}
            >
              {loading ? (
                <span className="flex items-center justify-center">
                  <svg
                    className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                    xmlns="http://www.w3.org/2000/svg"
                    fill="none"
                    viewBox="0 0 24 24"
                  >
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    ></circle>
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    ></path>
                  </svg>
                  Analyzing...
                </span>
              ) : (
                'Analyze Code'
              )}
            </button>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-500 rounded-lg p-6 mb-6">
            <h3 className="text-lg font-semibold text-red-800 mb-2">Error</h3>
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {/* Result Display */}
        {result && (
          <div className={`border-2 rounded-lg p-6 ${getResultColor()}`}>
            <h3 className="text-2xl font-semibold mb-4">
              {result.error_detected ? 'Error Detected' : 'Success'}
            </h3>

            {!result.error_detected ? (
              <div className="text-green-700">
                <p className="text-lg">{result.compiler_message}</p>
              </div>
            ) : (
              <div className="space-y-4">
                {result.error_type && (
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">Error Type:</h4>
                    <p className="text-gray-800 bg-white px-3 py-2 rounded">
                      {result.error_type}
                    </p>
                  </div>
                )}

                {result.line_number && (
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">Line Number:</h4>
                    <p className="text-gray-800 bg-white px-3 py-2 rounded">
                      {result.line_number}
                    </p>
                  </div>
                )}

                {result.compiler_message && (
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">Compiler Message:</h4>
                    <pre className="text-sm text-gray-800 bg-white px-3 py-2 rounded overflow-x-auto">
                      {result.compiler_message}
                    </pre>
                  </div>
                )}

                {result.explanation && (
                  <div>
                    <h4 className="font-semibold text-gray-700 mb-1">AI Explanation:</h4>
                    <div className="text-gray-800 bg-white px-4 py-3 rounded whitespace-pre-wrap">
                      {result.explanation}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Footer */}
        <div className="mt-8 text-center text-gray-600 text-sm">
          <p>Powered by CodeLlama and FastAPI</p>
        </div>
      </div>
    </div>
  );
}

export default App;
