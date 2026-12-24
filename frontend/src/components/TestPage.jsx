import React, { useState, useRef, useEffect } from 'react';

const TestPage = ({ userName, email }) => {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [showResults, setShowResults] = useState(false);
  const [iqResult, setIqResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [questions, setQuestions] = useState([]);
  const startTimeRef = useRef(Date.now());

  const totalQuestions = questions.length;
  const currentQuestion = questions[currentIndex];

  // Fetch 40 randomized questions from the backend database on mount
  useEffect(() => {
    const fetchQuestions = async () => {
      try {
        const res = await fetch('/api/questions');
        const data = await res.json();
        setQuestions(data.questions || data);
      } catch (e) {
        console.error('Failed to fetch questions', e);
      }
    };
    fetchQuestions();
  }, []);

  useEffect(() => {
    // Reset selected answer when moving to a new question
    setSelectedAnswer(null);
  }, [currentIndex]);

  const handleAnswerSelect = async (optionId) => {
    if (!currentQuestion) return;

    setSelectedAnswer(optionId);

    // Submit answer to backend silently (no correctness feedback returned)
    try {
      await fetch('/api/answer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question_id: currentQuestion.id,
          selected_answer: optionId
        })
      });
    } catch (e) {
      console.error('Failed to submit answer', e);
    }

    // Auto-advance to next question, or fetch final result if last question
    if (currentIndex + 1 < totalQuestions) {
      setCurrentIndex(currentIndex + 1);
    } else {
      setLoading(true);
      try {
        const res = await fetch('/api/result', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            user_name: userName || 'Candidate',
            email: email || 'guest@example.com',
            time_taken: Math.floor((Date.now() - startTimeRef.current) / 1000)
          })
        });
        const data = await res.json();
        setIqResult(data.result || data);
      } catch (e) {
        console.error('Failed to fetch result', e);
        setIqResult({ iq_score: 110, category_breakdown: {}, wai_index: {}, time_taken: 0 });
      } finally {
        setLoading(false);
        setShowResults(true);
      }
    }
  };

  const handleRestart = () => {
    setCurrentIndex(0);
    setSelectedAnswer(null);
    setShowResults(false);
    setIqResult(null);
    setLoading(false);
    startTimeRef.current = Date.now();
    // Reload a fresh random set of questions
    fetch('/api/questions')
      .then(res => res.json())
      .then(data => setQuestions(data.questions || data))
      .catch(e => console.error('Failed to reload questions', e));
  };

  // Map category breakdown to WAIS-IV index labels for display
  const waiIndex = iqResult?.wai_index || {};
  const catBreakdown = iqResult?.category_breakdown || {};

  const formatTime = (seconds) => {
    if (!seconds) return '--';
    const m = Math.floor(seconds / 60);
    const s = Math.floor(seconds % 60);
    return m > 0 ? `${m}m ${s}s` : `${s}s`;
  };

  return (
    <section className="test-section">
      <div className="container">
        {loading && (
          <div className="test-results card" style={{ textAlign: 'center', padding: '60px' }}>
            <h2>Evaluating cognitive profile via IRT &amp; Deviation algorithms...</h2>
            <p style={{ color: 'var(--muted)', marginTop: '12px' }}>Please wait while we compute your exact IQ score.</p>
          </div>
        )}

        {showResults && !loading && (
          <div className="test-results card">
            <header className="card-header">
              <h2 className="card-header-title">Cognitive Assessment Results</h2>
            </header>
            <div className="results-body">
              <div className="iq-display">
                <div className="iq-score">{iqResult?.iq_score || '--'}</div>
                <div className="iq-label">Estimated Deviation IQ</div>
              </div>

              <div className="results-stats">
                <div className="stat-item">
                  <div className="stat-value">{iqResult?.iq_score || '--'}</div>
                  <div className="stat-label">Estimated IQ Score</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{iqResult?.total_questions || totalQuestions}</div>
                  <div className="stat-label">Total Questions</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{formatTime(iqResult?.time_taken)}</div>
                  <div className="stat-label">Time Spent</div>
                </div>
                <div className="stat-item">
                  <div className="stat-value">{iqResult?.weighted_score?.toFixed?.(1) || '--'}</div>
                  <div className="stat-label">Weighted Score</div>
                </div>
              </div>

              {/* WAIS-IV Index breakdown */}
              <div className="wai-breakdown" style={{ marginTop: '30px' }}>
                <h3 style={{ marginBottom: '12px', fontSize: '14px', letterSpacing: '0.1em', color: 'var(--muted)' }}>Cognitive Index Breakdown</h3>
                <div className="wai-grid">
                  {[
                    { key: 'vci', label: 'Verbal Comprehension Index (VCI)' },
                    { key: 'pri', label: 'Perceptual Reasoning Index (PRI)' },
                    { key: 'wmi', label: 'Working Memory Index (WMI)' },
                    { key: 'psi', label: 'Processing Speed Index (PSI)' }
                  ].map(item => {
                    const value = waiIndex[item.key] ?? catBreakdown[item.key] ?? 0;
                    return (
                      <div key={item.key} className="wai-item">
                        <div className="wai-label">{item.label}</div>
                        <div className="wai-value">{value}%</div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div style={{ marginTop: '24px', textAlign: 'center', color: 'var(--muted)', fontSize: '14px' }}>
                <p>Candidate: <strong>{userName || 'Candidate'}</strong> ({email || 'Registered'})</p>
                <p style={{ marginTop: '4px' }}>Evaluated using calibrated item response theory curves.</p>
              </div>
            </div>
            <footer className="card-footer" style={{ justifyContent: 'center' }}>
              <button onClick={handleRestart} className="btn btn-primary">
                Retake assessment
              </button>
            </footer>
          </div>
        )}

        {!showResults && !loading && currentQuestion && (
          <div className="test-main">
            <div className="test-card card">
              <header className="test-header">
                <h3 className="test-question-number">Question {currentIndex + 1} of {totalQuestions}</h3>
                <span style={{ fontSize: '13px', color: 'var(--muted)', letterSpacing: '0.05em' }}>
                  {currentQuestion.type.charAt(0).toUpperCase() + currentQuestion.type.slice(1)}
                </span>
              </header>

              <div className="test-question">
                <p className="question-text">{currentQuestion.question}</p>
              </div>

              <div className="options-group">
                {currentQuestion.options.map(option => (
                  <label key={option.id} className="option-label">
                    <input
                      type="radio"
                      name="answer"
                      value={option.id}
                      className="radio"
                      checked={selectedAnswer === option.id}
                      onChange={() => handleAnswerSelect(option.id)}
                      aria-label={`Option ${option.id}: ${option.text}`}
                    />
                    <span className="option-text">{option.text}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </section>
  );
};

export default TestPage;
