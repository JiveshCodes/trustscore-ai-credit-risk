import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import Chatbot from './components/Chatbot';

// Page components
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import CustomerManagement from './pages/CustomerManagement';
import LoanApplication from './pages/LoanApplication';
import PredictionHistory from './pages/PredictionHistory';
import Settings from './pages/Settings';

// New Enterprise Pages
import XAIAnalytics from './pages/XAIAnalytics';
import ModelMetrics from './pages/ModelMetrics';
import ReportsLibrary from './pages/ReportsLibrary';
import FeatureGuide from './pages/FeatureGuide';

// Animated page wrapper with route-based key for transitions
const AnimatedMain = ({ children }) => {
  const location = useLocation();
  return (
    <main
      key={location.pathname}
      className="flex-1 p-6 md:p-8 max-w-7xl w-full mx-auto animate-fade-in"
    >
      {children}
    </main>
  );
};

const Layout = ({ children }) => {
  return (
    <div className="min-h-screen w-full bg-gradient-to-br from-indigo-50/80 via-purple-50/60 to-pink-50/70 dark:from-slate-950 dark:via-indigo-950/40 dark:to-purple-950/40 transition-colors duration-300 relative overflow-x-hidden">
      {/* Vibrant Multi-Color Ambient Glow Orbs */}
      <div className="fixed top-[-10%] left-[15%] w-[650px] h-[650px] bg-gradient-to-tr from-brand-500/30 via-purple-500/25 to-pink-500/25 dark:from-brand-500/20 dark:via-purple-500/15 dark:to-pink-500/10 pointer-events-none -z-0 rounded-full blur-[120px] animate-pulse" />
      <div className="fixed bottom-[-10%] right-[10%] w-[600px] h-[600px] bg-gradient-to-bl from-cyan-400/30 via-indigo-500/25 to-purple-500/25 dark:from-cyan-500/15 dark:via-blue-500/15 dark:to-indigo-500/15 pointer-events-none -z-0 rounded-full blur-[130px] animate-pulse" />
      <div className="fixed top-[35%] right-[-5%] w-[500px] h-[500px] bg-gradient-to-l from-amber-400/25 via-rose-400/20 to-transparent dark:from-amber-500/15 dark:via-orange-500/10 pointer-events-none -z-0 rounded-full blur-[110px]" />
      <div className="fixed top-[60%] left-[-5%] w-[450px] h-[450px] bg-gradient-to-r from-emerald-400/20 via-teal-400/15 to-transparent dark:from-emerald-500/10 pointer-events-none -z-0 rounded-full blur-[120px]" />


      {/* Sidebar on desktop */}
      <Sidebar />
      
      {/* Main content wrapper */}
      <div className="flex flex-col md:pl-64 min-h-screen relative z-10">
        <Navbar />
        <AnimatedMain>
          {children}
        </AnimatedMain>
      </div>

      {/* Floating AI Assistant Chatbot */}
      <Chatbot />
    </div>
  );
};

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public routes */}
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          {/* Protected routes */}
          <Route 
            path="/" 
            element={
              <ProtectedRoute>
                <Layout><Dashboard /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/customers" 
            element={
              <ProtectedRoute>
                <Layout><CustomerManagement /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/evaluate" 
            element={
              <ProtectedRoute>
                <Layout><LoanApplication /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/history" 
            element={
              <ProtectedRoute>
                <Layout><PredictionHistory /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/xai" 
            element={
              <ProtectedRoute>
                <Layout><XAIAnalytics /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/analytics" 
            element={
              <ProtectedRoute>
                <Layout><ModelMetrics /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/reports" 
            element={
              <ProtectedRoute>
                <Layout><ReportsLibrary /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/guide" 
            element={
              <ProtectedRoute>
                <Layout><FeatureGuide /></Layout>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/settings" 
            element={
              <ProtectedRoute>
                <Layout><Settings /></Layout>
              </ProtectedRoute>
            } 
          />

          {/* Catch-all redirect */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
