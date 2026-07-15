import React, { createContext, useState, useEffect, useContext } from 'react';
import axios from 'axios';

const AuthContext = createContext(null);

// Configure backend API base URL
axios.defaults.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  // Configure token authorization header interceptor
  useEffect(() => {
    const requestInterceptor = axios.interceptors.request.use(
      (config) => {
        if (token) {
          config.headers['Authorization'] = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    const responseInterceptor = axios.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response && error.response.status === 401) {
          // Token expired or invalid
          logout();
        }
        return Promise.reject(error);
      }
    );

    return () => {
      axios.interceptors.request.eject(requestInterceptor);
      axios.interceptors.response.eject(responseInterceptor);
    };
  }, [token]);

  // Load and verify current user profile on app load
  useEffect(() => {
    const fetchUser = async () => {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const res = await axios.get('/api/v1/auth/me');
        setUser(res.data);
        setIsAuthenticated(true);
      } catch (err) {
        console.error('Failed to load user profile:', err);
        localStorage.removeItem('token');
        setToken(null);
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, [token]);

  // Login handler
  const login = async (email, password) => {
    try {
      const res = await axios.post('/api/v1/auth/login', { email, password });
      const { access_token } = res.data;
      localStorage.setItem('token', access_token);
      setToken(access_token);
      setIsAuthenticated(true);
      
      // Fetch user profile immediately with the fresh token
      const profileRes = await axios.get('/api/v1/auth/me', {
        headers: {
          Authorization: `Bearer ${access_token}`
        }
      });
      setUser(profileRes.data);
      return profileRes.data;
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Authentication failed. Please check your credentials.';
      throw new Error(errMsg);
    }
  };

  // Register handler
  const register = async (name, email, password, role) => {
    try {
      const res = await axios.post('/api/v1/auth/register', {
        name,
        email,
        password,
        role,
      });
      return res.data;
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Registration failed. Try again.';
      throw new Error(errMsg);
    }
  };

  // Logout handler
  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setIsAuthenticated(false);
  };

  const hasRole = (roles) => {
    if (!user) return false;
    if (typeof roles === 'string') {
      return user.role === roles;
    }
    return roles.includes(user.role);
  };

  // Multilingual Support
  const [language, setLanguageState] = useState(localStorage.getItem('language') || 'EN');
  const setLanguage = (val) => {
    localStorage.setItem('language', val);
    setLanguageState(val);
  };

  const translations = {
    EN: {
      dashboard: "Dashboard",
      customers: "Customers Directory",
      evaluate: "Evaluate Loan",
      history: "Predictions History",
      xai: "Explainable AI (XAI)",
      analytics: "Model Analytics",
      reports: "Reports Library",
      settings: "System Settings",
      portfolio_volume: "Portfolio Volume",
      customers_registered: "Customers Registered",
      evaluations_logged: "Evaluations Scored",
      avg_credit_score: "Avg Credit Score",
      decision_approval: "Decision Approval",
      default_risk_rate: "Default Risk Rate",
      timeline: "Evaluations Timeline",
      exposure: "Portfolio Risk Exposure",
      actions: "Actions",
      cancel: "Cancel",
      save: "Save",
      submit: "Submit",
      edit: "Edit",
      delete: "Delete",
      download: "Download",
      refresh: "Sync Registry",
      low_risk: "Low Risk",
      medium_risk: "Medium Risk",
      high_risk: "High Risk",
      pending: "Pending",
      live_telemetry: "Live Credit Desk Telemetry",
      portfolio_overview: "Platform Portfolio Overview",
      portfolio_desc: "Monitor asset distributions, risk thresholds, XAI scoring logs, and classifier analytics.",
      approved_vs_rejected: "Approved vs Rejected application trends (past 6 months)",
      risk_classifications_share: "Risk classifications share based on predictive output",
      loan_bracket_distribution: "Loan Bracket Distribution",
      exposure_grouped: "Exposure volume grouped by requested facility sizes",
      pipeline_validation_info: "Pipeline Validation Info",
      tuning_metadata: "Tuning metadata for active classifiers",
      auto_tuned_model: "Auto-Tuned Model",
      model_validation_f1: "Model Validation F1",
      roc_auc_target: "ROC-AUC Target",
      classifier_weights_desc: "Classifier weights are re-evaluated and saved dynamically upon custom pipeline runs."
    },
    ES: {
      dashboard: "Panel de Control",
      customers: "Directorio de Clientes",
      evaluate: "Evaluar Préstamo",
      history: "Historial de Predicciones",
      xai: "IA Explicable (XAI)",
      analytics: "Analítica del Modelo",
      reports: "Biblioteca de Informes",
      settings: "Configuración del Sistema",
      portfolio_volume: "Volumen de Cartera",
      customers_registered: "Clientes Registrados",
      evaluations_logged: "Evaluaciones Registradas",
      avg_credit_score: "Puntaje de Crédito Promedio",
      decision_approval: "Aprobación de Decisiones",
      default_risk_rate: "Tasa de Riesgo de Impago",
      timeline: "Cronología de Evaluaciones",
      exposure: "Exposición al Riesgo de Cartera",
      actions: "Acciones",
      cancel: "Cancelar",
      save: "Guardar",
      submit: "Enviar",
      edit: "Editar",
      delete: "Eliminar",
      download: "Descargar",
      refresh: "Sincronizar Registro",
      low_risk: "Bajo Riesgo",
      medium_risk: "Medio Riesgo",
      high_risk: "Alto Riesgo",
      pending: "Pendiente",
      live_telemetry: "Telemetría de Crédito en Vivo",
      portfolio_overview: "Resumen de Cartera de Plataforma",
      portfolio_desc: "Monitoree distribuciones de activos, umbrales de riesgo, registros de XAI y analítica.",
      approved_vs_rejected: "Tendencias de solicitudes aprobadas vs rechazadas (últimos 6 meses)",
      risk_classifications_share: "Participación de clasificaciones de riesgo basada en predicciones",
      loan_bracket_distribution: "Distribución de Tramos de Préstamo",
      exposure_grouped: "Volumen de exposición agrupado por tamaño de préstamo",
      pipeline_validation_info: "Información de Validación de Pipeline",
      tuning_metadata: "Metadatos de ajuste para clasificadores activos",
      auto_tuned_model: "Modelo Ajustado",
      model_validation_f1: "F1 de Validación del Modelo",
      roc_auc_target: "Objetivo ROC-AUC",
      classifier_weights_desc: "Los pesos del clasificador se reevalúan y guardan dinámicamente en ejecuciones de pipeline."
    },
    FR: {
      dashboard: "Tableau de Bord",
      customers: "Annuaire des Clients",
      evaluate: "Évaluer le Prêt",
      history: "Historique des Prédictions",
      xai: "IA Explicable (XAI)",
      analytics: "Analytique du Modèle",
      reports: "Bibliothèque de Rapports",
      settings: "Paramètres Système",
      portfolio_volume: "Volume du Portefeuille",
      customers_registered: "Clients Enregistrés",
      evaluations_logged: "Évaluations Enregistrées",
      avg_credit_score: "Score de Crédit Moyen",
      decision_approval: "Taux d'Approbation",
      default_risk_rate: "Taux de Risque de Défaut",
      timeline: "Chronologie des Évaluations",
      exposure: "Exposition au Risque",
      actions: "Actions",
      cancel: "Annuler",
      save: "Enregistrer",
      submit: "Soumettre",
      edit: "Modifier",
      delete: "Supprimer",
      download: "Télécharger",
      refresh: "Synchroniser le Registre",
      low_risk: "Risque Faible",
      medium_risk: "Risque Moyen",
      high_risk: "Risque Élevé",
      pending: "En Attente",
      live_telemetry: "Télémétrie de Bureau de Crédit en Direct",
      portfolio_overview: "Vue d'ensemble du Portefeuille",
      portfolio_desc: "Surveillez la distribution des actifs, les seuils de risque, les journaux XAI et l'analytique.",
      approved_vs_rejected: "Tendances des demandes approuvées vs rejetées (6 derniers mois)",
      risk_classifications_share: "Part des classifications de risques basée sur les prédictions",
      loan_bracket_distribution: "Distribution des Tranches de Prêt",
      exposure_grouped: "Volume d'exposition groupé par taille de prêt",
      pipeline_validation_info: "Validation du Pipeline",
      tuning_metadata: "Métadonnées de réglage pour les classificateurs actifs",
      auto_tuned_model: "Modèle Ajusté",
      model_validation_f1: "F1 de Validation du Modèle",
      roc_auc_target: "Cible ROC-AUC",
      classifier_weights_desc: "Les poids des classificateurs sont réévalués et enregistrés dynamiquement lors du pipeline."
    },
    HI: {
      dashboard: "डैशबोर्ड",
      customers: "ग्राहक निर्देशिका",
      evaluate: "ऋण मूल्यांकन",
      history: "पूर्वानुमान इतिहास",
      xai: "व्याख्यात्मक एआई (XAI)",
      analytics: "मॉडल विश्लेषिकी",
      reports: "रिपोर्ट लाइब्रेरी",
      settings: "सिस्टम सेटिंग्स",
      portfolio_volume: "पोर्टफोलियो मात्रा",
      customers_registered: "पंजीकृत ग्राहक",
      evaluations_logged: "समीक्षित आवेदन",
      avg_credit_score: "औसत क्रेडिट स्कोर",
      decision_approval: "निर्णय स्वीकृति",
      default_risk_rate: "डिफ़ॉल्ट जोखिम दर",
      timeline: "मूल्यांकन समयरेखा",
      exposure: "पोर्टफोलियो जोखिम एक्सपोजर",
      actions: "कार्रवाई",
      cancel: "रद्द करें",
      save: "सहेजें",
      submit: "जमा करें",
      edit: "संपादित करें",
      delete: "हटाएं",
      download: "डाउनलोड",
      refresh: "सिंक रजिस्ट्री",
      low_risk: "कम जोखिम",
      medium_risk: "मध्यम जोखिम",
      high_risk: "उच्च जोखिम",
      pending: "लंबित",
      live_telemetry: "सजीव क्रेडिट डेस्क टेलीमेट्री",
      portfolio_overview: "प्लैटफ़ॉर्म पोर्टफोलियो सिंहावलोकन",
      portfolio_desc: "परिसंपत्ति वितरण, जोखिम थ्रेसहोल्ड, XAI स्कोरिंग लॉग और क्लासिफायर एनालिटिक्स की निगरानी करें।",
      approved_vs_rejected: "स्वीकृत बनाम अस्वीकृत आवेदन प्रवृत्तियां (पिछले 6 महीने)",
      risk_classifications_share: "भविष्यवाणी आउटपुट पर आधारित जोखिम वर्गीकरण शेयर",
      loan_bracket_distribution: "ऋण ब्रैकेट वितरण",
      exposure_grouped: "अनुरोधित सुविधा आकारों द्वारा समूहीकृत एक्सपोजर मात्रा",
      pipeline_validation_info: "पाइपलाइन सत्यापन जानकारी",
      tuning_metadata: "सक्रिय क्लासिफायर के लिए ट्यूनिंग मेटाडेटा",
      auto_tuned_model: "ऑटो-ट्यून्ड मॉडल",
      model_validation_f1: "मॉडल सत्यापन F1",
      roc_auc_target: "ROC-AUC लक्ष्य",
      classifier_weights_desc: "कस्टम पाइपलाइन चलने पर क्लासिफायर वेट का पुनर्मूल्यांकन किया जाता है और गतिशील रूप से सहेजा जाता है।"
    }
  };

  const t = (key) => {
    return translations[language]?.[key] || translations['EN']?.[key] || key;
  };

  // Lender Profile Configurator
  const [lenderProfile, setLenderProfileState] = useState(() => {
    const saved = localStorage.getItem('lenderProfile');
    return saved ? JSON.parse(saved) : {
      name: "TrustScore AI Bank",
      type: "Retail Bank",
      branchCode: "HQ-NYC-01"
    };
  });

  const updateLenderProfile = (newProfile) => {
    localStorage.setItem('lenderProfile', JSON.stringify(newProfile));
    setLenderProfileState(newProfile);
  };

  const [currency, setCurrencyState] = useState(localStorage.getItem('currency') || 'USD');
  const currencySymbols = {
    USD: '$',
    EUR: '€',
    GBP: '£',
    INR: '₹'
  };

  const setCurrency = (val) => {
    localStorage.setItem('currency', val);
    setCurrencyState(val);
  };

  const formatCurrency = (amount) => {
    const symbol = currencySymbols[currency] || '$';
    const locale = currency === 'INR' ? 'en-IN' : 'en-US';
    return `${symbol}${parseFloat(amount || 0).toLocaleString(locale, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
  };

  return (
    <AuthContext.Provider value={{ 
      user, token, isAuthenticated, loading, login, register, logout, hasRole, 
      currency, setCurrency, formatCurrency, 
      language, setLanguage, t,
      lenderProfile, updateLenderProfile
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
