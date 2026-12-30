import React from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import StartPage from './components/StartPage';
import TestPage from './components/TestPage';
import CognitiveWaveBackground from './components/CognitiveWaveBackground';
import './styles/App.css';
import './styles/WaveBackground.css';

const AppRoutes = () => {
  const navigate = useNavigate();

  const handleStart = (userName, email) => {
    navigate('/test', { state: { userName, email } });
  };

  const landing = (
    <>
      <CognitiveWaveBackground />
      <StartPage onStart={handleStart} />
    </>
  );

  return (
    <Routes>
      <Route path="/" element={landing} />
      <Route path="/test" element={<TestRoute />} />
      <Route path="*" element={landing} />
    </Routes>
  );
};

const TestRoute = () => {
  const { state } = useLocation();
  return (
    <>
      <CognitiveWaveBackground />
      <TestPage userName={state?.userName} email={state?.email} />
    </>
  );
};

const App = () => (<Router><AppRoutes /></Router>);
export default App;
