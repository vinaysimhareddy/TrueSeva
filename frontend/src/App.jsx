import React, { useState, useEffect, useRef } from 'react';
import { Show, SignInButton, SignUpButton, UserButton, OrganizationSwitcher, useUser, useClerk } from '@clerk/react';
import {
  sendChatMessage,
  fetchApplications,
  transcribeAudio,
  sendVoiceChat,
  syncUserWithBackend,
  createRazorpayOrder,
  verifyRazorpayPayment,
  extractDocumentData,
  confirmDocumentData,
  createChatSession,
  fetchChatHistory,
  fetchChatSessionMessages
} from './services/api';
import { speakText, stopSpeaking } from './utils/speechSynthesis';
import {
  playMicStartSound,
  playSuccessChime,
  playCelebrationChime,
  playCallConnectSound,
  playCallDisconnectSound
} from './utils/audioFeedback';
import {
  Mic,
  Volume2,
  VolumeX,
  Train,
  FileText,
  MessageSquare,
  Building2,
  Send,
  Clock,
  Armchair,
  Hand,
  Menu,
  PanelLeftClose,
  Users,
  CheckCircle2,
  Plus,
  Radio,
  FileCheck,
  Home,
  Settings,
  CreditCard,
  Scan,
  Briefcase,
  X,
  Camera,
  Image as ImageIcon,
  FileUp,
  Zap,
  Plane,
  Bus,
  Phone,
  PhoneCall,
  PhoneOff,
  MicOff,
  Sparkles,
  History
} from 'lucide-react';
import LandingPage from './pages/LandingPage';
import LanguageSelectionModal from './components/LanguageSelectionModal';
import SettingsModal from './components/SettingsModal';
import DocumentScannerModal from './components/DocumentScannerModal';
import ResumeUploadModal from './components/ResumeUploadModal';
import { getTranslation } from './i18n/translations';
import './App.css';

const LANGUAGES = [
  { code: 'hi', label: 'हिन्दी', fullName: 'Hindi' },
  { code: 'en', label: 'English', fullName: 'English' },
  { code: 'hinglish', label: 'Hinglish', fullName: 'Hinglish' },
  { code: 'ta', label: 'தமிழ்', fullName: 'Tamil' },
  { code: 'te', label: 'తెలుగు', fullName: 'Telugu' },
];

const BCP_MAP = {
  hi: 'hi-IN',
  en: 'en-IN',
  hinglish: 'hi-IN',
  ta: 'ta-IN',
  te: 'te-IN',
};

export default function App() {
  // View State: 'landing' (first page users see) | 'app' (assistant)
  const isDirectAppView = typeof window !== 'undefined' && (new URLSearchParams(window.location.search).get('view') === 'app' || localStorage.getItem('trueseva_test_view') === 'app');
  const [currentView, setCurrentView] = useState(isDirectAppView ? 'app' : 'landing');

  // Clerk User Auth Hooks
  const { isSignedIn, user, isLoaded } = useUser();
  const { openSignIn } = useClerk();

  // 1. UI Language state (for buttons, headings, sidebar, settings, etc.)
  const savedLang = typeof window !== 'undefined' ? localStorage.getItem('trueseva_app_language') : null;
  const [uiLanguage, setUiLanguage] = useState(savedLang || 'en');
  const currentLanguage = uiLanguage; // alias for UI components
  const [showLanguageModal, setShowLanguageModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [showDocModal, setShowDocModal] = useState(false);
  const [showResumeModal, setShowResumeModal] = useState(false);

  // 2. Voice Language state (strictly for chatbot conversation & speech synthesis)
  // Completely separate from UI language: detected dynamically from user's voice/text
  const [voiceLanguage, setVoiceLanguage] = useState('en');

  // 3. MongoDB Atlas Chat Sessions & History State
  const [sessionId, setSessionId] = useState(() => 'session_' + Math.random().toString(36).substring(2, 10));
  const [chatSessions, setChatSessions] = useState([]);

  // Track previous sign-in status to detect login / signup transition
  const prevSignedInRef = useRef(null);

  // Translation helper strictly for UI language
  const t = (key) => getTranslation(key, uiLanguage);

  const loadUserChatHistory = async (userId = user?.id) => {
    if (!userId) return;
    try {
      const list = await fetchChatHistory(userId);
      setChatSessions(list || []);
    } catch (err) {
      console.warn('Could not load chat history:', err);
    }
  };

  const handleStartNewChat = async (userId = user?.id) => {
    stopSpeaking();
    setIsSpeaking(false);
    setIsListening(false);
    setSpeechError('');
    setInterimText('');
    setCurrentState('INIT');
    setPendingValue(null);
    setCollectedData({});
    setFormType(null);
    setAttachment(null);
    setShowAttachMenu(false);
    setHasStartedChat(false);
    setMessages([]);

    try {
      const newSess = await createChatSession(userId || 'anonymous', 'New Chat');
      if (newSess?.session_id) {
        setSessionId(newSess.session_id);
      }
    } catch (err) {
      setSessionId(`session_${Date.now()}`);
    }

    if (userId) {
      loadUserChatHistory(userId);
    }
  };

  const handleOpenPastSession = async (pastSessionId) => {
    try {
      const data = await fetchChatSessionMessages(pastSessionId);
      if (data && data.messages) {
        setSessionId(pastSessionId);
        const formatted = data.messages.map((m, idx) => ({
          id: m._id || `msg-${idx}-${Date.now()}`,
          sender: m.role,
          text: m.display_text,
          speechText: m.spoken_text,
          spokenLanguage: m.detected_language || 'en',
          timestamp: m.timestamp ? new Date(m.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 'Earlier'
        }));
        setMessages(formatted);
        setHasStartedChat(formatted.length > 0);
        if (data.session) {
          setCurrentState(data.session.active_state || 'INIT');
          setFormType(data.session.active_flow || null);
          setCollectedData(data.session.context_slots || {});
        }
      }
    } catch (err) {
      console.warn('Failed to load past session:', err);
    }
  };

  const handleLanguageChange = (langCode) => {
    const finalLang = langCode || 'en';
    setUiLanguage(finalLang);
    localStorage.setItem('trueseva_app_language', finalLang);
    if (user?.id) {
      localStorage.setItem(`trueseva_lang_user_${user.id}`, finalLang);
      if (user.update) {
        user.update({
          unsafeMetadata: {
            ...user.unsafeMetadata,
            preferredLanguage: finalLang
          }
        }).catch((err) => console.warn('Could not save language to Clerk metadata:', err));
      }

      // Sync updated preferred language to MongoDB Atlas
      syncUserWithBackend({
        clerkUserId: user.id,
        name: user.fullName || `${user.firstName || ''} ${user.lastName || ''}`.trim(),
        firstName: user.firstName || '',
        lastName: user.lastName || '',
        email: user.primaryEmailAddress?.emailAddress || '',
        profileImage: user.imageUrl || '',
        preferredLanguage: finalLang
      });
    }
  };

  // Step 2 & Step 4: Language Selection ONLY After Authentication & Handling Returning Users
  useEffect(() => {
    if (!isLoaded) return;

    if (isSignedIn && user) {
      // Transition from not signed-in to signed-in
      const wasLoggedOut = prevSignedInRef.current === false;
      prevSignedInRef.current = true;

      const userLang = localStorage.getItem(`trueseva_lang_user_${user.id}`);
      const metaLang = user.unsafeMetadata?.preferredLanguage;
      const savedUserLang = userLang || metaLang;
      const activeLang = savedUserLang || uiLanguage || 'en';

      // Automatically sync user to MongoDB Atlas on login/signup
      syncUserWithBackend({
        clerkUserId: user.id,
        name: user.fullName || `${user.firstName || ''} ${user.lastName || ''}`.trim(),
        firstName: user.firstName || '',
        lastName: user.lastName || '',
        email: user.primaryEmailAddress?.emailAddress || '',
        profileImage: user.imageUrl || '',
        preferredLanguage: activeLang,
        createdAt: user.createdAt ? new Date(user.createdAt).toISOString() : new Date().toISOString()
      });

      if (savedUserLang) {
        // Returning user: use their previously saved language automatically for UI
        setUiLanguage(savedUserLang);
        localStorage.setItem('trueseva_app_language', savedUserLang);
        if (!userLang && metaLang) {
          localStorage.setItem(`trueseva_lang_user_${user.id}`, metaLang);
        }
        setShowLanguageModal(false);

        // If user just completed login, enter app in their saved language with a FRESH New Chat
        if (wasLoggedOut) {
          setCurrentView('app');
          handleStartNewChat(user.id);
        }
        loadUserChatHistory(user.id);
      } else {
        // New user / no language set yet: prompt language selection modal with a fresh New Chat
        if (wasLoggedOut) {
          setCurrentView('app');
          setShowLanguageModal(true);
          handleStartNewChat(user.id);
        }
        loadUserChatHistory(user.id);
      }
    } else {
      // Logged out: Always stay on Landing Page in English, unless in test view (?view=app or localStorage)
      prevSignedInRef.current = false;
      const isTestView = typeof window !== 'undefined' && (new URLSearchParams(window.location.search).get('view') === 'app' || localStorage.getItem('trueseva_test_view') === 'app');
      if (isTestView) {
        setCurrentView('app');
      } else {
        setCurrentView('landing');
      }
      setShowLanguageModal(false);
    }
  }, [isLoaded, isSignedIn, user]);

  const handleConfirmLanguage = (langCode) => {
    const finalLang = langCode || 'en';
    setUiLanguage(finalLang);
    localStorage.setItem('trueseva_app_language', finalLang);

    if (user?.id) {
      localStorage.setItem(`trueseva_lang_user_${user.id}`, finalLang);
      if (user.update) {
        user.update({
          unsafeMetadata: {
            ...user.unsafeMetadata,
            preferredLanguage: finalLang
          }
        }).catch((err) => console.warn('Could not save language to Clerk metadata:', err));
      }

      // Sync confirmed language to MongoDB Atlas
      syncUserWithBackend({
        clerkUserId: user.id,
        name: user.fullName || `${user.firstName || ''} ${user.lastName || ''}`.trim(),
        firstName: user.firstName || '',
        lastName: user.lastName || '',
        email: user.primaryEmailAddress?.emailAddress || '',
        profileImage: user.imageUrl || '',
        preferredLanguage: finalLang
      });
    }

    setShowLanguageModal(false);
    setCurrentView('app');
  };

  const handleGetStarted = (options = {}) => {
    const shouldStartCall = options?.startCall === true;
    if (!isSignedIn) {
      // User is not authenticated -> prompt Clerk authentication, NEVER show language popup
      if (openSignIn) {
        openSignIn();
      }
      return;
    }

    // Authenticated user entering app
    const savedUserLang = (user?.id && localStorage.getItem(`trueseva_lang_user_${user.id}`)) || user?.unsafeMetadata?.preferredLanguage;
    if (savedUserLang) {
      // Returning user -> automatically use previously saved language
      setUiLanguage(savedUserLang);
      localStorage.setItem('trueseva_app_language', savedUserLang);
      setShowLanguageModal(false);
    } else {
      // First-time user -> show language selection modal
      setShowLanguageModal(true);
    }
    setCurrentView('app');
    if (shouldStartCall) {
      setTimeout(() => {
        handleStartCall();
      }, 350);
    }
  };

  // Navigation & UI States - Default closed on mobile, open on desktop
  const [sidebarOpen, setSidebarOpen] = useState(
    typeof window !== 'undefined' ? window.innerWidth > 768 : true
  );
  const [voiceOutputEnabled, setVoiceOutputEnabled] = useState(true);
  const [selectedTaskIndex, setSelectedTaskIndex] = useState(0);

  // Audio & Speech States
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [speechError, setSpeechError] = useState('');
  const [interimText, setInterimText] = useState('');
  const [inputText, setInputText] = useState('');

  // Conversation & Form States
  const [currentState, setCurrentState] = useState('INIT');
  const [collectedData, setCollectedData] = useState({});
  const [pendingValue, setPendingValue] = useState(null);
  const [formType, setFormType] = useState(null);
  const [pastApplications, setPastApplications] = useState([]);
  const [isProcessingPayment, setIsProcessingPayment] = useState(false);
  const [paymentFeedback, setPaymentFeedback] = useState(null);

  // Call-Style Continuous Voice Mode State (Barge-In + Continuous Turns + Hands-Free)
  const [isCallActive, setIsCallActive] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [callDuration, setCallDuration] = useState(0);
  const isCallActiveRef = useRef(false);
  const isMutedRef = useRef(false);
  const isSpeakingRef = useRef(false);

  useEffect(() => {
    isCallActiveRef.current = isCallActive;
  }, [isCallActive]);

  useEffect(() => {
    isMutedRef.current = isMuted;
  }, [isMuted]);

  useEffect(() => {
    isSpeakingRef.current = isSpeaking;
  }, [isSpeaking]);

  // Call Duration Timer
  useEffect(() => {
    let interval = null;
    if (isCallActive) {
      interval = setInterval(() => {
        setCallDuration((prev) => prev + 1);
      }, 1000);
    } else {
      setCallDuration(0);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isCallActive]);

  const formatDuration = (secs) => {
    const mins = Math.floor(secs / 60);
    const rem = secs % 60;
    return `${mins.toString().padStart(2, '0')}:${rem.toString().padStart(2, '0')}`;
  };

  // ChatGPT-Style Attachment State
  const [attachment, setAttachment] = useState(null);
  const [showAttachMenu, setShowAttachMenu] = useState(false);
  const cameraInputRef = useRef(null);
  const photoInputRef = useRef(null);
  const docInputRef = useRef(null);

  // Opening Welcome Greeting Generator (No dummy tickets / mock lists)
  const getInitialGreeting = (lang = 'hi') => {
    if (lang === 'hi' || lang === 'hinglish') {
      return {
        id: 'welcome-bot-1',
        sender: 'assistant',
        text: 'नमस्ते! बोलिए… आप क्या करना चाहते हैं?\n• 🎟️ टिकट बुकिंग (Bus, Train, Flight)\n• ⚡ बिजली बिल भुगतान (Electricity Bill)\n• 📄 दस्तावेज़ / फ़ोटो ऑटो-फ़िल',
        speechText: 'नमस्ते! बोलिए, आप क्या करना चाहते हैं? टिकट बुकिंग, बिजली बिल, या दस्तावेज़ पढ़ना?',
        spokenLanguage: 'hi',
        timestamp: 'Just now'
      };
    } else if (lang === 'te') {
      return {
        id: 'welcome-bot-1',
        sender: 'assistant',
        text: 'నమస్కారం! చెప్పండి… మీరు ఏమి చేయాలనుకుంటున్నారు?\n• 🎟️ టికెట్ బుకింగ్ (Bus, Train, Flight)\n• ⚡ విద్యుత్ బిల్లు చెల్లింపు (Electricity Bill)\n• 📄 డాక్యుమెంట్ / ఫోటో ఆటో-ఫిల్',
        speechText: 'నమస్కారం! చెప్పండి, మీరు ఏమి చేయాలనుకుంటున్నారు? టికెట్ బుకింగ్, విద్యుత్ బిల్లు, లేదా డాక్యుమెంట్?',
        spokenLanguage: 'te',
        timestamp: 'Just now'
      };
    } else {
      return {
        id: 'welcome-bot-1',
        sender: 'assistant',
        text: 'Welcome to TrueSeva! Please speak… what would you like to do?\n• 🎟️ Ticket Booking (Bus, Train, Flight)\n• ⚡ Electricity Bill Payment\n• 📄 Document / Photo Auto-Fill',
        speechText: 'Welcome to TrueSeva! Please speak, what would you like to do? Ticket booking, electricity bill, or document auto-fill?',
        spokenLanguage: 'en',
        timestamp: 'Just now'
      };
    }
  };

  // Conversation Start Flag: True once first message/turn begins
  const [hasStartedChat, setHasStartedChat] = useState(false);

  // Dynamic Chat Messages History (Empty on new chat to show starter options)
  const [messages, setMessages] = useState([]);

  // Handle replaying last AI message
  const handleReplayLastVoice = () => {
    const lastBotMsg = [...messages].reverse().find(m => m.sender === 'assistant' && m.speechText);
    if (lastBotMsg) {
      speakText(lastBotMsg.speechText, lastBotMsg.spokenLanguage || voiceLanguage || 'en');
    } else {
      speakText('Boliye, aap kya karna chahte hain?', 'hi');
    }
  };

  // Handle ChatGPT-style attachment selection
  const handleAttachmentSelect = (e, type) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setShowAttachMenu(false);

    if (type === 'image') {
      const reader = new FileReader();
      reader.onload = (event) => {
        setAttachment({
          file,
          previewUrl: event.target.result,
          type: 'image',
          name: file.name,
          size: `${(file.size / 1024).toFixed(0)} KB`,
        });
      };
      reader.readAsDataURL(file);
    } else {
      setAttachment({
        file,
        previewUrl: null,
        type: 'document',
        name: file.name,
        size: `${(file.size / 1024).toFixed(0)} KB`,
      });
    }
    // reset input value so re-selecting same file fires change
    e.target.value = '';
  };

  const recognitionRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const mediaStreamRef = useRef(null);
  const chatBottomRef = useRef(null);
  const hasHandledSpeechRef = useRef(false);

  // Fetch past tasks from backend MongoDB Atlas
  const loadPastTasks = async () => {
    try {
      const data = await fetchApplications();
      setPastApplications(data || []);
    } catch (e) {
      console.warn('Could not load past applications:', e);
    }
  };

  useEffect(() => {
    loadPastTasks();
  }, []);

  // Auto scroll chat when user messages are added
  useEffect(() => {
    if (messages.length > 0 && chatBottomRef.current) {
      chatBottomRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isLoading, interimText]);

  // Speech Recognition Setup (Multilingual Voice-to-Text with Continuous Call Support)
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setSpeechError('Speech recognition is not supported in this browser. Please use Chrome.');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = isCallActive;
    recognition.interimResults = true;
    recognition.lang = BCP_MAP[voiceLanguage] || BCP_MAP[currentLanguage] || 'en-IN';

    recognition.onstart = () => {
      // If AI is speaking, user starting to speak acts as Barge-In!
      if (isSpeakingRef.current) {
        stopSpeaking();
        setIsSpeaking(false);
        isSpeakingRef.current = false;
      }
      setIsListening(true);
      setSpeechError('');
      setInterimText('');
      playMicStartSound();
    };

    recognition.onresult = (event) => {
      // Barge-in: if user talks while AI is speaking, immediately cut off AI speech!
      if (isSpeakingRef.current) {
        stopSpeaking();
        setIsSpeaking(false);
        isSpeakingRef.current = false;
      }

      let currentInterim = '';
      let finalTranscript = '';

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const item = event.results[i];
        if (item.isFinal) {
          finalTranscript += item[0].transcript;
        } else {
          currentInterim += item[0].transcript;
        }
      }

      setInterimText(currentInterim);

      if (finalTranscript && !hasHandledSpeechRef.current) {
        hasHandledSpeechRef.current = true;
        setInterimText('');
        handleUserSpokenMessage(finalTranscript.trim());
        stopRecording();
      }
    };

    recognition.onerror = (event) => {
      console.warn('Speech recognition error:', event.error);
      setIsListening(false);
      setInterimText('');

      if (event.error === 'not-allowed') {
        setSpeechError('Microphone permission denied. Please allow mic in browser settings.');
      } else if (event.error === 'no-speech') {
        // In call mode, silence between speech is normal - automatically keep connection open!
        if (isCallActiveRef.current && !isMutedRef.current && !isSpeakingRef.current) {
          setTimeout(() => {
            if (isCallActiveRef.current && !isMutedRef.current && !isSpeakingRef.current) {
              startRecording();
            }
          }, 300);
          return;
        }
        setSpeechError('No speech detected. Speak or tap mic.');
      } else if (event.error !== 'aborted') {
        setSpeechError(`Voice error: ${event.error}`);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      setInterimText('');
      // In call mode, if not muted and AI is not speaking, resume listening automatically
      if (isCallActiveRef.current && !isMutedRef.current && !isSpeakingRef.current) {
        setTimeout(() => {
          if (isCallActiveRef.current && !isMutedRef.current && !isSpeakingRef.current) {
            startRecording();
          }
        }, 200);
      }
    };

    recognitionRef.current = recognition;

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
      stopSpeaking();
    };
  }, [voiceLanguage, currentLanguage, isCallActive]);

  // Handle Speech Output (Voice-to-Voice + Call Continuation Loop)
  const speakBotMessage = (textToSpeak, langCode) => {
    if (!voiceOutputEnabled || !textToSpeak) return;
    stopSpeaking();
    setIsSpeaking(true);
    isSpeakingRef.current = true;

    speakText(textToSpeak, {
      lang: langCode || voiceLanguage || 'en',
      onStart: () => {
        setIsSpeaking(true);
        isSpeakingRef.current = true;
      },
      onEnd: () => {
        setIsSpeaking(false);
        isSpeakingRef.current = false;
        // In Call Mode: automatically resume listening for the citizen's next response!
        if (isCallActiveRef.current && !isMutedRef.current) {
          setTimeout(() => {
            if (isCallActiveRef.current && !isMutedRef.current && !isSpeakingRef.current) {
              startRecording();
            }
          }, 250);
        }
      },
      onError: () => {
        setIsSpeaking(false);
        isSpeakingRef.current = false;
        if (isCallActiveRef.current && !isMutedRef.current) {
          startRecording();
        }
      },
    });
  };

  // Call Mode Controls
  const handleStartCall = () => {
    setHasStartedChat(true);
    playCallConnectSound();
    setIsCallActive(true);
    isCallActiveRef.current = true;
    setIsMuted(false);
    isMutedRef.current = false;
    setSpeechError('');

    // If new session, speak friendly greeting in call then listen; otherwise start listening immediately
    if (messages.length === 0) {
      const openSpeech = voiceLanguage === 'hi'
        ? 'नमस्ते! बोलिए, आप क्या करना चाहते हैं? टिकट बुकिंग, बिजली बिल, या दस्तावेज़ ऑटो-फ़िल?'
        : 'Welcome to TrueSeva! Speak what you would like to do: Ticket Booking, Electricity Bill Payment, or Document Auto-Fill.';
      const openText = voiceLanguage === 'hi'
        ? 'नमस्ते! बोलिए… आप क्या करना चाहते हैं?\n• 🎟️ टिकट बुकिंग (Bus, Train, Flight)\n• ⚡ बिजली बिल भुगतान (Electricity Bill)\n• 📄 दस्तावेज़ / फ़ोटो ऑटो-फ़िल'
        : 'Welcome to TrueSeva! Please speak… what would you like to do?\n• 🎟️ Ticket Booking (Bus, Train, Flight)\n• ⚡ Electricity Bill Payment\n• 📄 Document / Photo Auto-Fill';
      const welcomeMsg = {
        id: `welcome-${Date.now()}`,
        sender: 'assistant',
        text: openText,
        speechText: openSpeech,
        spokenLanguage: voiceLanguage || 'en',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages([welcomeMsg]);
      speakBotMessage(openSpeech, voiceLanguage || 'en');
    } else {
      startRecording();
    }
  };

  const handleEndCall = () => {
    playCallDisconnectSound();
    setIsCallActive(false);
    isCallActiveRef.current = false;
    setIsMuted(false);
    isMutedRef.current = false;
    stopSpeaking();
    setIsSpeaking(false);
    isSpeakingRef.current = false;
    stopRecording();
  };

  const handleToggleMute = () => {
    const nextMuted = !isMuted;
    setIsMuted(nextMuted);
    isMutedRef.current = nextMuted;
    if (nextMuted) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const handleBargeIn = () => {
    stopSpeaking();
    setIsSpeaking(false);
    isSpeakingRef.current = false;
    startRecording();
  };

  // Handle Audio Upload to Groq Whisper STT endpoint
  const handleAudioUploadToGroq = async (audioBlob) => {
    setIsLoading(true);
    setInterimText('Transcribing with Groq Whisper...');

    try {
      const response = await sendVoiceChat({
        audioBlob,
        currentState,
        collectedData,
        pendingValue,
        formType,
        language: voiceLanguage,
        appLanguage: uiLanguage || 'en',
        sessionId,
        userId: user?.id || 'anonymous'
      });

      setIsLoading(false);
      setInterimText('');

      const userTranscript = response.transcript || interimText;
      if (userTranscript) {
        const userMsg = {
          id: `user-${Date.now()}`,
          sender: 'user',
          text: userTranscript,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages((prev) => [...prev, userMsg]);
      }

      setCurrentState(response.next_state);
      setPendingValue(response.pending_value || null);

      if (response.session_id) {
        setSessionId(response.session_id);
      }
      if (user?.id) {
        loadUserChatHistory(user.id);
      }

      // Track voice language separately from UI language
      if (response.language) {
        setVoiceLanguage(response.language);
      }

      if (response.form_type) {
        setFormType(response.form_type);
      }
      if (response.collected_data) {
        setCollectedData(response.collected_data);
      }

      if (response.application_number) {
        playCelebrationChime();
        loadPastTasks();
      } else if (response.next_state.includes('COLLECTING_') || response.status === 'success') {
        playSuccessChime();
      }

      const botText = response.speech_text || response.question_english || response.question_hindi;
      const botMsg = {
        id: `bot-${Date.now()}`,
        sender: 'assistant',
        text: botText,
        subtext: response.question_english && response.question_english !== botText ? response.question_english : '',
        speechText: response.speech_text || botText,
        spokenLanguage: response.language || voiceLanguage || 'en',
        options_data: response.options_data,
        ticket_data: response.ticket_data,
        application_number: response.application_number,
        form_type: response.form_type || formType,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, botMsg]);
      speakBotMessage(response.speech_text || botText, response.language || voiceLanguage || 'en');

      // Seamless Auto-Trigger: Open Razorpay checkout modal when ready to pay
      if (response.status === 'ready_to_pay' && response.ticket_data) {
        setTimeout(() => {
          handleRazorpayCheckout(response.ticket_data);
        }, 1200);
      }
    } catch (err) {
      setIsLoading(false);
      setInterimText('');
      console.warn('Groq voice-chat network error, fallback to chat:', err);
      if (interimText) {
        handleUserSpokenMessage(interimText);
      } else {
        setSpeechError('Could not process voice. Please tap the mic and try again.');
      }
    }
  };

  // Start Voice Recording with MediaRecorder
  const startRecording = async () => {
    stopSpeaking();
    setIsSpeaking(false);
    setSpeechError('');
    setInterimText('');
    hasHandledSpeechRef.current = false;

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.MediaRecorder) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaStreamRef.current = stream;
        audioChunksRef.current = [];

        let options = { mimeType: 'audio/webm' };
        if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
          options = { mimeType: 'audio/webm;codecs=opus' };
        } else if (MediaRecorder.isTypeSupported('audio/mp4')) {
          options = { mimeType: 'audio/mp4' };
        }

        const recorder = new MediaRecorder(stream, options);
        recorder.ondataavailable = (e) => {
          if (e.data && e.data.size > 0) {
            audioChunksRef.current.push(e.data);
          }
        };

        recorder.onstop = async () => {
          if (mediaStreamRef.current) {
            mediaStreamRef.current.getTracks().forEach((track) => track.stop());
            mediaStreamRef.current = null;
          }

          // If browser speech recognition already processed the utterance, skip duplicate upload
          if (hasHandledSpeechRef.current) {
            return;
          }

          const blob = new Blob(audioChunksRef.current, { type: options.mimeType });
          if (blob.size >= 100) {
            hasHandledSpeechRef.current = true;
            await handleAudioUploadToGroq(blob);
          }
        };

        recorder.start(250);
        mediaRecorderRef.current = recorder;
        setIsListening(true);
        playMicStartSound();

        // Also start browser speech recognition if supported for live interim preview
        if (recognitionRef.current) {
          try {
            recognitionRef.current.start();
          } catch (e) {}
        }
        return;
      } catch (err) {
        console.warn('MediaRecorder getUserMedia error:', err);
      }
    }

    // Fallback: browser speech recognition
    if (recognitionRef.current) {
      try {
        recognitionRef.current.start();
      } catch (e) {
        setSpeechError('Please allow microphone permissions to speak.');
      }
    }
  };

  const stopRecording = () => {
    setIsListening(false);
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
      mediaRecorderRef.current.stop();
    }
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch (e) {}
    }
  };

  // Toggle Microphone
  const handleToggleListening = () => {
    if (isListening) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  // Send Message to Backend
  const handleUserSpokenMessage = async (text) => {
    if (!text || text.trim().length === 0) return;
    setHasStartedChat(true);

    const userMsg = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: text,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setSpeechError('');

    try {
      const response = await sendChatMessage({
        transcript: text,
        currentState,
        collectedData,
        pendingValue,
        formType,
        language: voiceLanguage,
        appLanguage: uiLanguage || 'en',
        sessionId,
        userId: user?.id || 'anonymous',
      });

      setIsLoading(false);
      setCurrentState(response.next_state);
      setPendingValue(response.pending_value || null);

      if (response.session_id) {
        setSessionId(response.session_id);
      }
      if (user?.id) {
        loadUserChatHistory(user.id);
      }

      // Auto-detected spoken language from Grok/Backend
      const detectedSpokenLang = response.detected_language || response.language || voiceLanguage || 'en';
      setVoiceLanguage(detectedSpokenLang);

      if (response.form_type) {
        setFormType(response.form_type);
      }
      if (response.collected_data) {
        setCollectedData(response.collected_data);
      }

      if (response.application_number) {
        playCelebrationChime();
        loadPastTasks();
      } else if (response.next_state.includes('COLLECTING_') || response.status === 'success') {
        playSuccessChime();
      }

      // Screen Display Text strictly matches user's selected app UI language
      const displayText = response.display_text || response.question_english || response.question_hindi || response.speech_text;
      // Spoken Audio Text strictly spoken in detected spoken language
      const spokenAudio = response.spoken_text || response.speech_text || displayText;

      const botMsg = {
        id: `bot-${Date.now()}`,
        sender: 'assistant',
        text: displayText,
        subtext: response.question_english && response.question_english !== displayText ? response.question_english : '',
        speechText: spokenAudio,
        spokenLanguage: detectedSpokenLang,
        options_data: response.options_data,
        ticket_data: response.ticket_data,
        application_number: response.application_number,
        form_type: response.form_type || formType,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, botMsg]);
      speakBotMessage(spokenAudio, detectedSpokenLang);

      // Seamless Auto-Trigger: Open Razorpay checkout modal when ready to pay
      if (response.status === 'ready_to_pay' && response.ticket_data) {
        setTimeout(() => {
          handleRazorpayCheckout(response.ticket_data);
        }, 1200);
      }
    } catch (err) {
      setIsLoading(false);
      console.error('Failed to communicate with TrueSeva backend:', err);
      setSpeechError('Could not reach TrueSeva server. Please try again.');
    }
  };

  // Handle Text & Attachment Submission
  const handleTextSubmit = async (e) => {
    e.preventDefault();
    const currentAttach = attachment;
    if (!inputText.trim() && !currentAttach) return;
    setHasStartedChat(true);

    const textToSend = inputText.trim();
    setInputText('');
    setAttachment(null);

    if (currentAttach) {
      // User sent an attached document or photo
      const userMsg = {
        id: `user-${Date.now()}`,
        sender: 'user',
        text: textToSend ? `${textToSend} [Attached: ${currentAttach.name}]` : `Uploaded document: ${currentAttach.name}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, userMsg]);
      setIsLoading(true);

      try {
        // Stream file bytes directly to memory OCR endpoint (zero disk write)
        const result = await extractDocumentData({
          imageBlob: currentAttach.file,
          filename: currentAttach.name,
          language: voiceLanguage || currentLanguage
        });

        setIsLoading(false);
        handleDocumentExtracted(result);
      } catch (err) {
        setIsLoading(false);
        console.error('Failed in-memory document extraction:', err);
        handleUserSpokenMessage(textToSend || `Read document: ${currentAttach.name}`);
      }
      return;
    }

    handleUserSpokenMessage(textToSend);
  };

  // Reset / Start New Task
  const handleStartNewTask = () => {
    handleStartNewChat(user?.id);

    const taskGreetings = {
      en: 'Welcome to TrueSeva! Please speak what you want to do: Ticket Booking, Electricity Bill Payment, or Document Auto-Fill.',
      hi: 'नमस्ते! बोलिए आप क्या करना चाहते हैं? टिकट बुकिंग, बिजली बिल भुगतान, या दस्तावेज़ ऑटो-फ़िल?',
      te: 'నమస్కారం! మీరు ఏమి చేయాలనుకుంటున్నారో మాట్లాడండి: టికెట్ బుకింగ్, విద్యుత్ బిల్లు, లేదా డాక్యుమెంట్.',
      ta: 'வணக்கம்! டிக்கெட் முன்பதிவு, மின் கட்டணம், அல்லது ஆவண ஆட்டோ-ஃபில் என்ன வேண்டும் என்று பேசுங்கள்.',
      hinglish: 'Namaste! Boliye aap kya karna chahte hain? Ticket booking, bijli bill payment, ya document auto-fill?'
    };

    const speechText = taskGreetings[voiceLanguage] || taskGreetings['en'];
    speakBotMessage(speechText, voiceLanguage || 'en');
  };

  // Common Task Click Handler
  const handleCommonTask = (spokenText) => {
    setHasStartedChat(true);
    handleUserSpokenMessage(spokenText);
  };

  // Task preset handler matching voiceLanguage
  const handlePresetTask = (taskType) => {
    setHasStartedChat(true);
    if (taskType === 'doc') {
      setShowDocModal(true);
      return;
    }
    if (taskType === 'job') {
      const futureMsg = {
        id: `bot-future-${Date.now()}`,
        sender: 'assistant',
        text: '💼 Citizen Job Portal is currently labeled as [Future Scope]. For this live hackathon demo, please try Ticket Booking (Bus/Train/Flight), Electricity Bill Payment, or Document Reading.',
        speechText: 'Job Portal is in Future Scope. Please try Ticket Booking, Electricity Bill Payment, or Document Auto-Fill.',
        spokenLanguage: 'en',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages((prev) => [...prev, futureMsg]);
      speakBotMessage(futureMsg.speechText, 'en');
      return;
    }

    const taskPhrases = {
      train: {
        en: 'I want to book a ticket',
        hi: 'मुझे टिकट बुक करनी है',
        te: 'నాకు టికెట్ బుక్ చేయాలి',
        ta: 'எனக்கு டிக்கெட் முன்பதிவு செய்ய வேண்டும்',
        hinglish: 'Mujhe ticket book karni hai'
      },
      bill: {
        en: 'I want to pay electricity bill',
        hi: 'मुझे बिजली बिल भरना है',
        te: 'నేను విద్యుత్ బిల్లు చెల్లించాలి',
        ta: 'நான் மின் கட்டணம் செலுத்த வேண்டும்',
        hinglish: 'Mujhe bijli bill bharna hai'
      },
      doc: {
        en: 'Please read my document',
        hi: 'मेरा दस्तावेज़ पढ़कर सुनाएं',
        te: 'నా పత్రాన్ని చదివి వినిపించండి',
        ta: 'என் ஆவணத்தைப் படித்துக் காட்டுங்கள்',
        hinglish: 'Mera document padhkar sunayein'
      }
    };
    const phrase = taskPhrases[taskType]?.[voiceLanguage] || taskPhrases[taskType]?.['en'] || 'Help with citizen service';
    handleCommonTask(phrase);
  };

  // Quick confirm handler matching voiceLanguage
  const handleQuickConfirm = (isYes) => {
    if (isYes) {
      const yesPhrases = {
        en: 'Yes, that is correct',
        hi: 'हाँ सही है',
        te: 'అవును సరైనది',
        ta: 'ஆம் சரியானது',
        hinglish: 'Haan sahi hai'
      };
      handleCommonTask(yesPhrases[voiceLanguage] || 'Yes, that is correct');
    } else {
      const noPhrases = {
        en: 'No, that is incorrect',
        hi: 'नहीं गलत है',
        te: 'కాదు తప్పుగా ఉంది',
        ta: 'இல்லை தவறானது',
        hinglish: 'Nahi galat hai'
      };
      handleCommonTask(noPhrases[voiceLanguage] || 'No, that is incorrect');
    }
  };

  // Razorpay Standard Web Checkout Integration
  const handleRazorpayCheckout = async (targetTicket) => {
    if (isProcessingPayment) return;

    // 1. Verify Razorpay script is loaded
    if (typeof window.Razorpay === 'undefined') {
      alert('Razorpay Checkout SDK is still loading. Please check your internet connection or reload.');
      return;
    }

    // Determine ticket to book
    const ticketData = targetTicket || [...messages].reverse().find(m => m.ticket_data)?.ticket_data;
    if (!ticketData) {
      alert('No ticket details found to book.');
      return;
    }

    // 2. Parse fare amount into paise (Minimum 100 paise = ₹1.00)
    let fareAmount = 500;
    if (ticketData?.fare) {
      const numericStr = String(ticketData.fare).replace(/[^0-9.]/g, '');
      const parsed = parseFloat(numericStr);
      if (!isNaN(parsed) && parsed > 0) {
        fareAmount = parsed;
      }
    }
    const amountInPaise = Math.max(100, Math.round(fareAmount * 100));

    try {
      setIsProcessingPayment(true);
      setPaymentFeedback('Creating payment order with Razorpay...');

      // 3. Backend Call: POST /api/create-order
      const orderData = await createRazorpayOrder({
        amountPaise: amountInPaise,
        currency: 'INR',
        receipt: `rcpt_train_${Date.now()}`,
        notes: {
          train_name: ticketData.train_name || 'Express Train',
          route: ticketData.from_to || 'Citizen Route',
          seat: ticketData.seat || 'Standard'
        }
      });

      const keyId = orderData.key_id || import.meta.env.VITE_RAZORPAY_KEY_ID || 'rzp_test_U6M9OzPkbF9FI6';

      const isBill = ticketData.form_type === 'ELECTRICITY_BILL';
      const isBus = ticketData.mode === 'BUS';
      const isFlight = ticketData.mode === 'FLIGHT';

      // 4. Configure Razorpay Standard Checkout Modal
      const options = {
        key: keyId,
        amount: orderData.amount,
        currency: orderData.currency || 'INR',
        name: isBill ? 'TrueSeva Electricity Services' : isBus ? 'TrueSeva Bus Services' : isFlight ? 'TrueSeva Flight Services' : 'TrueSeva Rail Services',
        description: isBill ? `Bill Payment: ${ticketData.board_name || 'Electricity Board'}` : `Ticket Booking: ${ticketData.train_name || 'Travel Ticket'}`,
        order_id: orderData.order_id,
        image: '/vite.svg',
        prefill: {
          name: user?.fullName || 'Citizen Passenger',
          email: user?.primaryEmailAddress?.emailAddress || 'citizen@trueseva.in',
          contact: '9876543210'
        },
        notes: {
          service_type: isBill ? 'ELECTRICITY_BILL' : 'TRAVEL_TICKET',
          service_name: ticketData.train_name || ticketData.board_name || 'TrueSeva Service'
        },
        theme: {
          color: isBill ? '#D97706' : '#00685F'
        },
        handler: async function (response) {
          console.log('[Razorpay] Payment success from modal:', response);
          setPaymentFeedback('Verifying payment signature with server...');

          try {
            // 5. Backend Call: POST /api/verify-payment
            const verifyResult = await verifyRazorpayPayment({
              razorpayOrderId: response.razorpay_order_id,
              razorpayPaymentId: response.razorpay_payment_id,
              razorpaySignature: response.razorpay_signature,
              bookingDetails: {
                form_type: isBill ? 'ELECTRICITY_BILL' : 'TRAIN_TICKET',
                board_name: ticketData.board_name || 'Electricity Board',
                consumer_number: ticketData.consumer_number || '',
                consumer_name: user?.fullName || 'Citizen',
                train_name: ticketData.train_name || 'Express Train',
                source: ticketData.from_to?.split('→')[0]?.trim() || 'Origin',
                destination: ticketData.from_to?.split('→')[1]?.trim() || 'Destination',
                travel_date: ticketData.departure || 'Tomorrow',
                class_type: ticketData.seat || '3A',
                passenger_name: user?.fullName || 'Citizen Passenger',
                passengers: ticketData.passengers || 1,
                amount: orderData.amount / 100,
                pnr: isBill ? `EB-${response.razorpay_payment_id.slice(-6).toUpperCase()}` : `PNR${response.razorpay_payment_id.slice(-6).toUpperCase()}`,
                receipt_number: `EB-${response.razorpay_payment_id.slice(-6).toUpperCase()}`
              }
            });

            playCelebrationChime();

            const confirmedRef = isBill
              ? (verifyResult.receipt?.receipt_number || `EB-${response.razorpay_payment_id.slice(-6).toUpperCase()}`)
              : (verifyResult.booking?.pnr || `PNR${response.razorpay_payment_id.slice(-6).toUpperCase()}`);

            const successMsg = {
              id: `pay-success-${Date.now()}`,
              sender: 'assistant',
              text: isBill
                ? `⚡ Payment of ₹${orderData.amount / 100} Successful & Verified!\n• Receipt No: ${confirmedRef}\n• Board: ${ticketData.board_name || 'Electricity Board'}\n• Consumer No: ${ticketData.consumer_number || '1029384756'}\n• Payment ID: ${response.razorpay_payment_id}\n• Status: PAID & Verified\n• Delivery Status: Recorded in MongoDB Atlas (Official DISCOM settlement in Future Scope)`
                : `🎉 Payment of ₹${orderData.amount / 100} Successful & Verified!\n• Reference/PNR: ${confirmedRef}\n• Payment ID: ${response.razorpay_payment_id}\n• Order ID: ${response.razorpay_order_id}\n• Status: CONFIRMED\n• Delivery Status: Recorded in MongoDB Atlas (Live IRCTC/Airline dispatch in Future Scope)`,
              speechText: isBill
                ? `Electricity bill payment of rupees ${orderData.amount / 100} is successful and verified with receipt ${confirmedRef}. Recorded in MongoDB Atlas.`
                : `Payment successful! Your ticket has been confirmed with reference ${confirmedRef} and saved in MongoDB Atlas. Have a safe journey!`,
              spokenLanguage: voiceLanguage || 'en',
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
              ticket_data: {
                ...ticketData,
                status: 'CONFIRMED',
                pnr: confirmedRef,
                receipt_number: confirmedRef,
                payment_id: response.razorpay_payment_id,
                fare: `₹${orderData.amount / 100} (Paid)`
              }
            };

            setMessages(prev => {
              const updated = prev.map(m => {
                if (m.ticket_data) {
                  return {
                    ...m,
                    ticket_data: {
                      ...m.ticket_data,
                      status: 'CONFIRMED',
                      pnr: confirmedRef,
                      receipt_number: confirmedRef,
                      payment_id: response.razorpay_payment_id
                    }
                  };
                }
                return m;
              });
              return [...updated, successMsg];
            });

            speakText(successMsg.speechText, voiceLanguage || 'en');
            loadPastTasks();
            setIsProcessingPayment(false);
            setPaymentFeedback(null);
          } catch (vErr) {
            console.error('[Razorpay] Verification error:', vErr);
            setIsProcessingPayment(false);
            setPaymentFeedback(null);
            const failureMsg = {
              id: `pay-err-${Date.now()}`,
              sender: 'assistant',
              text: `⚠️ Payment signature verification failed: ${vErr.message || 'Signature mismatch'}. Payment ID: ${response.razorpay_payment_id}\nStatus remains PENDING_PAYMENT.`,
              speechText: 'Payment verification failed. Your booking status remains pending payment. Please try again.',
              spokenLanguage: voiceLanguage || 'en',
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            };
            setMessages(prev => [...prev, failureMsg]);
            speakText(failureMsg.speechText, voiceLanguage || 'en');
          }
        },
        modal: {
          ondismiss: function () {
            console.log('[Razorpay] Checkout modal dismissed by user');
            setIsProcessingPayment(false);
            setPaymentFeedback(null);
            const cancelMsg = {
              id: `pay-cancel-${Date.now()}`,
              sender: 'assistant',
              text: '⚠️ Payment was not completed. Your booking status remains PENDING_PAYMENT.\nYou can tap the button on the card below anytime to complete payment and confirm your booking.',
              speechText: 'Payment was not completed. You can tap the payment button anytime to retry.',
              spokenLanguage: voiceLanguage || 'en',
              timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            };
            setMessages((prev) => [...prev, cancelMsg]);
            speakBotMessage('Payment was not completed. You can tap the payment button anytime to retry.', voiceLanguage || 'en');
          }
        }
      };

      const rzpInstance = new window.Razorpay(options);
      rzpInstance.on('payment.failed', function (resp) {
        console.warn('[Razorpay] Payment failed:', resp.error);
        setIsProcessingPayment(false);
        setPaymentFeedback(null);
        const failMsg = {
          id: `pay-fail-${Date.now()}`,
          sender: 'assistant',
          text: `⚠️ Payment Failed: ${resp.error?.description || resp.error?.reason || 'Transaction could not be completed.'}\nStatus: PENDING_PAYMENT. You can tap 'Pay' to retry.`,
          speechText: 'Payment could not be completed. Your booking remains pending payment.',
          spokenLanguage: voiceLanguage || 'en',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        };
        setMessages((prev) => [...prev, failMsg]);
        speakBotMessage('Payment could not be completed. You can tap the payment button to retry.', voiceLanguage || 'en');
      });

      rzpInstance.open();
    } catch (err) {
      console.error('[Razorpay] Launch error:', err);
      setIsProcessingPayment(false);
      setPaymentFeedback(null);
      alert(`Could not initiate payment: ${err.message || 'Server error'}`);
    }
  };

  // Confirm booking action (from the big green button or voice)
  const handleBookTicketAction = (ticket) => {
    handleRazorpayCheckout(ticket);
  };

  // Handle Extracted Details from Document OCR (Aadhaar / ID)
  const handleDocumentExtracted = (result) => {
    if (!result || !result.data) return;
    const docData = result.data;

    // 1. Auto-fill form data with extracted citizen details
    setCollectedData((prev) => ({
      ...prev,
      full_name: docData.full_name || prev.full_name,
      dob: docData.dob || prev.dob,
      gender: docData.gender || prev.gender,
      state: docData.state || docData.district || prev.state,
      address: docData.address || prev.address,
    }));

    // 2. Play success chime
    playSuccessChime();

    // 3. Add bot message with extracted details
    const docMsg = {
      id: `doc-extract-${Date.now()}`,
      sender: 'assistant',
      text: result.text_confirmation,
      speechText: result.speech_confirmation,
      spokenLanguage: voiceLanguage || 'en',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      document_data: docData,
      extracted_text: result.extracted_text || '',
      extracted_fields: result.extracted_fields || docData,
    };

    setMessages((prev) => [...prev, docMsg]);

    // 4. Automatically speak confirmation prompt
    speakText(result.speech_confirmation, voiceLanguage || 'en');
  };

  // Handle Citizen Confirmation of Extracted Document Details
  const handleConfirmResponse = async (isConfirmed, targetDoc) => {
    if (!isConfirmed) {
      handleUserSpokenMessage('No, details are incorrect');
      return;
    }

    const docData = targetDoc || [...messages].reverse().find(m => m.document_data)?.document_data;
    if (docData) {
      try {
        const result = await confirmDocumentData({
          card_type: docData.card_type || 'Aadhaar Card',
          full_name: docData.full_name || collectedData.full_name || 'Citizen',
          dob: docData.dob || collectedData.dob || '',
          gender: docData.gender || collectedData.gender || '',
          state: docData.state || collectedData.state || '',
          masked_id: docData.masked_id || ''
        });

        playCelebrationChime();
        const appNum = result.application_number || `TRUESEVA-ID-${Date.now().toString().slice(-5)}`;

        const confirmMsg = {
          id: `doc-confirmed-${Date.now()}`,
          sender: 'assistant',
          text: `✅ Document Verified & Auto-Filled!\n• Reference No: ${appNum}\n• Name: ${docData.full_name}\n• ID: ${docData.masked_id || 'Masked'}\nYour citizen identity details have been confirmed and saved to MongoDB Atlas!`,
          speechText: `Document details verified and saved successfully with reference ${appNum}.`,
          spokenLanguage: voiceLanguage || 'en',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };

        setMessages((prev) => [...prev, confirmMsg]);
        speakText(confirmMsg.speechText, voiceLanguage || 'en');
        loadPastTasks();
      } catch (err) {
        console.warn('Could not confirm document data:', err);
        handleUserSpokenMessage('Yes, that is correct');
      }
      return;
    }

    handleUserSpokenMessage('Yes, that is correct');
  };

  // Handle Confirmed Job Application (Resume + Voice)
  const handleJobApplicationSubmitted = (appData) => {
    if (!appData) return;

    playCelebrationChime();

    const appNum = appData.application_number || `TRUESEVA-JOB-${Date.now().toString().slice(-5)}`;
    const jobTitle = appData.job_title || 'Public Citizen Employment';
    const candidate = appData.full_name || 'Citizen Candidate';

    const speechReply = `Congratulations ${candidate}! Your job application for ${jobTitle} has been submitted successfully to MongoDB Atlas with reference number ${appNum}.`;

    const jobMsg = {
      id: `job-app-${Date.now()}`,
      sender: 'assistant',
      text: `🎉 Job Application Submitted!\n• Reference No: ${appNum}\n• Position: ${jobTitle}\n• Department: ${appData.department || 'Panchayat & Rural Development'}\n• Candidate: ${candidate}\n• Status: SUBMITTED (Recorded in MongoDB Atlas)\n\nWe will update you via SMS / Call on next steps.`,
      speechText: speechReply,
      spokenLanguage: voiceLanguage || 'en',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      job_data: {
        application_number: appNum,
        job_title: jobTitle,
        department: appData.department || 'Panchayat & Rural Development',
        candidate_name: candidate,
        salary: appData.salary || '₹18,000 - ₹24,000 / month',
        status: 'SUBMITTED',
      },
    };

    setMessages((prev) => [...prev, jobMsg]);
    speakText(speechReply, voiceLanguage || 'en');
    loadPastTasks();
  };

  if (currentView === 'landing') {
    return (
      <LandingPage
        onGetStarted={() => handleGetStarted()}
        onStartCall={() => handleGetStarted({ startCall: true })}
        onSeeHowItWorks={() => {
          const el = document.getElementById('features') || document.getElementById('hero');
          if (el) el.scrollIntoView({ behavior: 'smooth' });
        }}
      />
    );
  }

  return (
    <div className="vaani-app-container">
      {/* Mobile Backdrop */}
      <div
        className={`sidebar-backdrop ${sidebarOpen ? 'active' : ''}`}
        onClick={() => setSidebarOpen(false)}
      />

      {/* ----------------- SIDEBAR (Exact Match Image 2) ----------------- */}
      <aside className={`vaani-sidebar ${sidebarOpen ? '' : 'closed'}`}>
        {/* Header */}
        <div className="sidebar-header">
          <div className="sidebar-brand">
            <div className="brand-icon-box">
              <Radio size={20} />
            </div>
            <span className="brand-name">Vaani</span>
          </div>
          <button
            type="button"
            className="sidebar-toggle-btn"
            onClick={() => setSidebarOpen(false)}
            title="Collapse Sidebar"
          >
            <PanelLeftClose size={18} />
          </button>
        </div>

        {/* Start New Task Button */}
        <button
          type="button"
          className="btn-start-task"
          onClick={handleStartNewTask}
        >
          <Plus size={18} />
          <span>{t('startNewTask')}</span>
        </button>

        {/* Active Services (3 Live Working Flows Only) */}
        <div className="past-tasks-section">
          <div className="section-label" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span>Live Services</span>
            <span style={{ fontSize: '10px', color: '#059669', background: '#DCFCE7', padding: '1px 6px', borderRadius: '4px', fontWeight: 700 }}>3 Active</span>
          </div>
          <div className="task-list">
            {/* Flow 1: Ticket Booking (Bus, Train, Flight) */}
            <button
              type="button"
              className={`task-item ${selectedTaskIndex === 0 ? 'active' : ''}`}
              onClick={() => {
                setSelectedTaskIndex(0);
                handlePresetTask('train');
              }}
            >
              <div className="task-icon-container" style={{ color: '#00685F' }}>
                <Train size={18} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <span style={{ fontWeight: 600 }}>Ticket Booking</span>
                <span style={{ fontSize: '11px', color: '#64748B' }}>Bus • Train • Flight</span>
              </div>
            </button>

            {/* Flow 2: Electricity Bill Payment */}
            <button
              type="button"
              className={`task-item ${selectedTaskIndex === 1 ? 'active' : ''}`}
              onClick={() => {
                setSelectedTaskIndex(1);
                handlePresetTask('bill');
              }}
            >
              <div className="task-icon-container" style={{ color: '#EAB308' }}>
                <Zap size={18} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <span style={{ fontWeight: 600 }}>Electricity Bill</span>
                <span style={{ fontSize: '11px', color: '#64748B' }}>State Board • Razorpay</span>
              </div>
            </button>

            {/* Flow 3: Document / Photo Auto-Fill */}
            <button
              type="button"
              className={`task-item ${selectedTaskIndex === 2 ? 'active' : ''}`}
              onClick={() => {
                setSelectedTaskIndex(2);
                setShowDocModal(true);
              }}
              style={{ background: 'rgba(13, 148, 136, 0.08)', borderColor: '#0D9488' }}
              title="Upload Aadhaar or ID Card to auto-fill"
            >
              <div className="task-icon-container" style={{ color: '#0D9488' }}>
                <Scan size={18} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <span style={{ fontWeight: 600, color: '#0F766E' }}>Document Auto-Fill</span>
                <span style={{ fontSize: '11px', color: '#0D9488' }}>Aadhaar / ID • Zero Retention</span>
              </div>
            </button>
          </div>
        </div>

        {/* Confirmed Records (Real Data from MongoDB Atlas) */}
        {pastApplications.length > 0 && (
          <div className="past-tasks-section" style={{ marginTop: '14px' }}>
            <div className="section-label">Your Bookings (MongoDB)</div>
            <div className="task-list">
              {pastApplications.slice(0, 4).map((app, idx) => (
                <div
                  key={app.application_number || idx}
                  className="task-item"
                  style={{ cursor: 'default' }}
                >
                  <div className="task-icon-container" style={{ color: '#059669' }}>
                    <CheckCircle2 size={16} />
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
                    <span style={{ fontSize: '12.5px', fontWeight: 600 }}>
                      {app.form_type === 'TRAIN_TICKET' ? 'Train Ticket' : app.form_type === 'ELECTRICITY_BILL' ? 'Electricity Bill' : 'Citizen Service'}
                    </span>
                    <span style={{ fontSize: '11px', color: '#047857', fontFamily: 'monospace' }}>
                      {app.application_number || 'Confirmed'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Chat History Section (Stored in MongoDB Atlas) */}
        {chatSessions.length > 0 && (
          <div className="past-tasks-section" style={{ marginTop: '14px' }}>
            <div className="section-label" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span>Chat History</span>
              <span style={{ fontSize: '10px', color: '#0369A1', background: '#E0F2FE', padding: '1px 6px', borderRadius: '4px', fontWeight: 700 }}>MongoDB</span>
            </div>
            <div className="task-list">
              {chatSessions.slice(0, 5).map((s) => (
                <button
                  type="button"
                  key={s.session_id}
                  className={`task-item ${sessionId === s.session_id ? 'active' : ''}`}
                  onClick={() => handleOpenPastSession(s.session_id)}
                  title={`Open chat from ${new Date(s.updated_at).toLocaleDateString()}`}
                >
                  <div className="task-icon-container" style={{ color: '#0284C7' }}>
                    <History size={16} />
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden', textAlign: 'left' }}>
                    <span style={{ fontSize: '12px', fontWeight: 600, whiteSpace: 'nowrap', textOverflow: 'ellipsis', overflow: 'hidden' }}>
                      {s.title || (s.active_flow ? s.active_flow.replace('_', ' ') : 'Conversation')}
                    </span>
                    <span style={{ fontSize: '10px', color: '#64748B' }}>
                      {new Date(s.updated_at).toLocaleDateString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Future Scope Section */}
        <div className="past-tasks-section" style={{ marginTop: '14px' }}>
          <div className="section-label" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span>Future Scope</span>
            <span className="future-scope-badge">Upcoming</span>
          </div>
          <div className="task-list">
            <button
              type="button"
              className="task-item future-scope-item"
              onClick={() => handlePresetTask('job')}
              title="Citizen Job Portal (Upcoming Future Scope)"
            >
              <div className="task-icon-container muted">
                <Briefcase size={16} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <span style={{ fontSize: '12.5px', color: '#64748B' }}>Job Portal Listings</span>
                <span style={{ fontSize: '10px', color: '#94A3B8' }}>Resume Match • Direct Apply</span>
              </div>
            </button>

            <button
              type="button"
              className="task-item future-scope-item"
              onClick={() => {
                const msg = {
                  id: `future-gov-${Date.now()}`,
                  sender: 'assistant',
                  text: '🏛️ Government Certificates & e-District integration is currently in [Future Scope]. For this live hackathon demo, please try Ticket Booking, Electricity Bill Payment, or Document Reading.',
                  speechText: 'Government Certificates is in Future Scope.',
                  spokenLanguage: 'en',
                  timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                };
                setMessages((prev) => [...prev, msg]);
              }}
              title="Government Certificates (Upcoming Future Scope)"
            >
              <div className="task-icon-container muted">
                <Building2 size={16} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column' }}>
                <span style={{ fontSize: '12.5px', color: '#64748B' }}>Govt Certificates</span>
                <span style={{ fontSize: '10px', color: '#94A3B8' }}>Income • Caste • Residence</span>
              </div>
            </button>
          </div>
        </div>

        {/* Sidebar Bottom (Hear Help Guide & Settings) */}
        <div className="sidebar-footer" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <button
            type="button"
            className="btn-help-guide"
            onClick={() => {
              speakBotMessage(
                t('helpGuideSpeech'),
                currentLanguage
              );
            }}
          >
            <Volume2 size={16} />
            <span>{t('hearHelpGuide')}</span>
          </button>

          <button
            type="button"
            className="btn-sidebar-settings"
            onClick={() => setShowSettingsModal(true)}
            title={t('settings')}
          >
            <Settings size={16} />
            <span>{t('settings')}</span>
          </button>
        </div>
      </aside>

      {/* ----------------- MAIN WORKSPACE (Exact Match Image 2) ----------------- */}
      <main className="vaani-main">
        {/* Top Header Bar */}
        <header className="main-top-bar">
          <div className="top-bar-left">
            {!sidebarOpen && (
              <button
                type="button"
                className="sidebar-toggle-btn"
                onClick={() => setSidebarOpen(true)}
                title="Open Sidebar"
              >
                <Menu size={20} />
              </button>
            )}
            <button
              type="button"
              className="sidebar-toggle-btn"
              onClick={() => setCurrentView('landing')}
              title="Back to Landing Page"
              style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '13px', fontWeight: 600 }}
            >
              <Home size={18} />
              <span className="hidden sm:inline">{t('home')}</span>
            </button>
            <h1 className="page-title">{t('pageTitle')}</h1>
          </div>

          <div className="top-bar-right">
            {/* Direct Header Voice Call Pill (Always visible & stable in top navbar) */}
            <button
              type="button"
              className={`top-bar-voice-pill ${isCallActive ? 'listening' : ''}`}
              onClick={isCallActive ? handleEndCall : handleStartCall}
              title={isCallActive ? 'End Live Voice Call' : 'Start Voice Call'}
            >
              {isCallActive ? <PhoneOff size={15} /> : <PhoneCall size={15} />}
              <span>{isCallActive ? `Call ${formatDuration(callDuration)}` : 'Voice Call'}</span>
            </button>

            {/* Voice On/Off Toggle Pill */}
            <button
              type="button"
              className={`voice-toggle-pill ${voiceOutputEnabled ? '' : 'muted'}`}
              onClick={() => {
                if (voiceOutputEnabled) stopSpeaking();
                setVoiceOutputEnabled(!voiceOutputEnabled);
              }}
            >
              {voiceOutputEnabled ? <Volume2 size={15} /> : <VolumeX size={15} />}
              <span>{voiceOutputEnabled ? t('voiceOn') : t('voiceOff')}</span>
            </button>

            {/* Language Selector */}
            <select
              value={currentLanguage}
              onChange={(e) => handleLanguageChange(e.target.value)}
              className="lang-dropdown"
            >
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label} ({l.fullName})
                </option>
              ))}
            </select>

            {/* Clerk Authentication Controls */}
            <Show when="signed-out">
              <SignInButton mode="modal">
                <button
                  type="button"
                  style={{
                    backgroundColor: 'var(--color-primary)',
                    color: '#fff',
                    border: 'none',
                    borderRadius: '8px',
                    padding: '6px 14px',
                    fontSize: '12.5px',
                    fontWeight: 600,
                    cursor: 'pointer'
                  }}
                >
                  {t('signIn')}
                </button>
              </SignInButton>
            </Show>

            <Show when="signed-in">
              <OrganizationSwitcher
                afterCreateOrganizationUrl="/"
                afterLeaveOrganizationUrl="/"
                afterSelectOrganizationUrl="/"
              />
              <UserButton afterSignOutUrl="/" />
            </Show>

            {/* Quick Settings Button */}
            <button
              type="button"
              className="sidebar-toggle-btn"
              onClick={() => setShowSettingsModal(true)}
              title={t('settings')}
            >
              <Settings size={18} />
            </button>
          </div>
        </header>

        {/* Stable Voice Call Bar on Top of Screen (Fixed, Pinned & Never Scrolls Away) */}
        <section className={`top-voice-hub-fixed ${isCallActive ? 'call-active' : ''}`}>
          <div className="top-voice-hub-container">
            <div className="top-voice-hub-main">
              {isCallActive ? (
                <button
                  type="button"
                  className="top-voice-mic-btn listening"
                  onClick={handleEndCall}
                  title="End Active Voice Call"
                  style={{ backgroundColor: '#DC2626' }}
                  aria-label="End Voice Call"
                >
                  <PhoneOff size={24} />
                </button>
              ) : (
                <button
                  type="button"
                  className={`top-voice-mic-btn ${isListening ? 'listening' : ''}`}
                  onClick={handleStartCall}
                  title="Start Live Voice Call Session"
                  aria-label="Start Voice Call"
                >
                  <PhoneCall size={24} />
                </button>
              )}

              <div className="top-voice-hub-info">
                <div className="top-voice-hub-title">
                  {isCallActive ? (
                    <>
                      <span className="call-timer-pill">
                        <span className="pulse-recording-dot" />
                        LIVE {formatDuration(callDuration)}
                      </span>
                      <span>
                        {isSpeaking
                          ? 'TrueSeva is Speaking...'
                          : isListening
                          ? (t('listening') || 'Listening to you...')
                          : isMuted
                          ? 'Microphone Muted'
                          : 'Voice Call Active'}
                      </span>
                    </>
                  ) : (
                    <>
                      <span>
                        {isListening
                          ? (t('listening') || 'Listening to your voice...')
                          : isSpeaking
                          ? 'TrueSeva is Speaking...'
                          : '“Boliye… aap kya karna chahte hain?”'}
                      </span>
                      {isListening && <span className="pulse-recording-dot" />}
                    </>
                  )}
                </div>

                <div className="top-voice-hub-sub">
                  {isCallActive ? (
                    interimText
                      ? `“${interimText}…”`
                      : isSpeaking
                      ? 'AI speaking • You can interrupt anytime by speaking or tapping Interrupt'
                      : isListening
                      ? 'Continuous Listening • Speak naturally in Hindi, English, Tamil, Telugu, etc.'
                      : isMuted
                      ? 'Microphone muted • Tap Unmute to speak'
                      : 'Hands-free voice call active'
                  ) : (
                    interimText
                      ? `“${interimText}…”`
                      : 'Call Mode • Continuous hands-free conversation with auto language detection'
                  )}
                </div>
              </div>
            </div>

            <div className="top-voice-hub-actions">
              {isCallActive ? (
                <>
                  {isSpeaking && (
                    <button
                      type="button"
                      className="btn-interrupt-call"
                      onClick={handleBargeIn}
                      title="Interrupt AI and speak immediately"
                    >
                      <Zap size={14} />
                      <span>Interrupt</span>
                    </button>
                  )}

                  <button
                    type="button"
                    className={`btn-mute-call ${isMuted ? 'muted' : ''}`}
                    onClick={handleToggleMute}
                    title={isMuted ? 'Unmute microphone' : 'Mute microphone'}
                  >
                    {isMuted ? <MicOff size={15} /> : <Mic size={15} />}
                    <span>{isMuted ? 'Unmute' : 'Mute'}</span>
                  </button>

                  <button
                    type="button"
                    className="btn-end-call"
                    onClick={handleEndCall}
                    title="End active voice call"
                  >
                    <PhoneOff size={15} />
                    <span>End Call</span>
                  </button>
                </>
              ) : (
                <>
                  <button
                    type="button"
                    className="btn-start-call"
                    onClick={handleStartCall}
                    title="Start Live Voice Call"
                  >
                    <PhoneCall size={16} />
                    <span>Start Voice Call</span>
                  </button>

                  <button
                    type="button"
                    className="btn-voice-action"
                    onClick={handleReplayLastVoice}
                    title="Replay last voice message"
                  >
                    <Volume2 size={15} />
                    <span>Replay</span>
                  </button>
                </>
              )}
            </div>
          </div>
        </section>

        {/* Scrollable Workspace Content */}
        <div className="workspace-scroll-area">
          <div className="workspace-content">
            {/* 2. Conversation Messages Stream */}
            <div className="conversation-messages-list">
              {messages.map((msg) => {
                const isUser = msg.sender === 'user';

                return (
                  <div
                    key={msg.id}
                    className={isUser ? 'user-message-row' : 'assistant-message-row'}
                  >
                    {isUser ? (
                      /* User Message Bubble */
                      <div className="user-bubble">
                        <Radio size={18} />
                        <span>{msg.text}</span>
                      </div>
                    ) : (
                      /* Assistant Message Bubble */
                      <div className="assistant-bubble-card">
                        {/* Listen Pill */}
                        <button
                          type="button"
                          className="btn-listen-voice"
                          onClick={() => speakBotMessage(msg.speechText || msg.text, msg.spokenLanguage || currentLanguage)}
                        >
                          <Volume2 size={14} />
                          <span>{t('listenPlayVoice')}</span>
                        </button>

                        {/* Assistant Text */}
                        <p className="assistant-text-content">{msg.text}</p>
                        {msg.subtext && (
                          <p className="assistant-subtext">{msg.subtext}</p>
                        )}

                        {/* Train Options Card (if present) */}
                        {msg.options_data && msg.options_data.trains && (
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '6px' }}>
                            <div style={{ fontSize: '13px', fontWeight: 700, color: '#0F172A' }}>
                              {t('availableTrains')} ({msg.options_data.route || 'Delhi → Jaipur'})
                            </div>
                            {msg.options_data.trains.map((tItem, idx) => (
                              <div
                                key={idx}
                                onClick={() => handleCommonTask(`${tItem.name} chuno`)}
                                style={{
                                  background: '#F8FAFC',
                                  border: '1px solid #E2E8F0',
                                  borderRadius: '12px',
                                  padding: '10px 14px',
                                  display: 'flex',
                                  justifyContent: 'space-between',
                                  alignItems: 'center',
                                  cursor: 'pointer'
                                }}
                              >
                                <div>
                                  <div style={{ fontWeight: 700, fontSize: '14px', color: '#0F172A' }}>
                                    {tItem.name}
                                  </div>
                                  <div style={{ fontSize: '12px', color: '#64748B' }}>
                                    {tItem.departure} • {tItem.classes && tItem.classes[0] ? tItem.classes[0].name : t('seatsAvailable')}
                                  </div>
                                </div>
                                <div style={{ fontWeight: 800, fontSize: '16px', color: '#00685F' }}>
                                  {tItem.classes && tItem.classes[0] ? tItem.classes[0].price : '₹640'}
                                </div>
                              </div>
                            ))}
                          </div>
                        )}

                        {/* Extracted Citizen ID Card Preview */}
                        {msg.document_data && (
                          <div style={{ marginTop: '12px', padding: '14px', borderRadius: '12px', border: '1px solid #99F6E4', background: '#F0FDFA', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #CCFBF1', paddingBottom: '8px', marginBottom: '10px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <span style={{ fontSize: '20px' }}>🆔</span>
                                <span style={{ fontWeight: '700', fontSize: '14px', color: '#134E4A' }}>
                                  {msg.document_data.card_type || 'Aadhaar Card'}
                                </span>
                              </div>
                              <span style={{ fontSize: '11px', background: '#DCFCE7', color: '#166534', padding: '2px 8px', borderRadius: '6px', fontWeight: '600' }}>
                                Zero Retention • Masked
                              </span>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px', fontSize: '12px' }}>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Full Name</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.full_name || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Date of Birth</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.dob || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Gender</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.gender || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>State / Region</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.state || msg.document_data.district || 'India'}</span>
                              </div>
                              {msg.document_data.consumer_number && (
                                <div>
                                  <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Consumer Number</span>
                                  <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.consumer_number}</span>
                                </div>
                              )}
                              {msg.document_data.bill_amount && (
                                <div>
                                  <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Bill Amount</span>
                                  <span style={{ fontWeight: '700', color: '#B45309' }}>₹{msg.document_data.bill_amount}</span>
                                </div>
                              )}
                            </div>

                            {msg.document_data.masked_id && (
                              <div style={{ marginTop: '8px', background: '#FFFFFF', padding: '6px 10px', borderRadius: '6px', border: '1px solid #E2E8F0', fontSize: '11px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ color: '#64748B' }}>Masked ID:</span>
                                <span style={{ fontFamily: 'monospace', fontWeight: '700', color: '#0F766E' }}>{msg.document_data.masked_id}</span>
                              </div>
                            )}

                            {msg.extracted_text && (
                              <div style={{ marginTop: '8px', padding: '8px 10px', background: '#FFFFFF', borderRadius: '6px', border: '1px solid #E2E8F0', fontSize: '11px', color: '#334155', maxHeight: '90px', overflowY: 'auto', whiteSpace: 'pre-line' }}>
                                <span style={{ fontWeight: '600', color: '#0F766E', display: 'block', marginBottom: '2px' }}>📄 Full Verbatim Text:</span>
                                {msg.extracted_text}
                              </div>
                            )}

                            <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
                              <button
                                type="button"
                                onClick={() => handleConfirmResponse(true)}
                                style={{ flex: 1, padding: '8px 12px', background: '#0F766E', color: '#FFFFFF', border: 'none', borderRadius: '8px', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}
                              >
                                ✓ Confirm Details
                              </button>
                              <button
                                type="button"
                                onClick={() => setShowDocModal(true)}
                                style={{ padding: '8px 12px', background: '#FFFFFF', color: '#475569', border: '1px solid #CBD5E1', borderRadius: '8px', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
                              >
                                Re-Scan
                              </button>
                            </div>
                          </div>
                        )}

                        {/* Extracted Job Application Card */}
                        {msg.job_data && (
                          <div style={{ marginTop: '12px', padding: '14px', borderRadius: '12px', border: '1px solid #FCD34D', background: '#FFFBEB', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #FDE68A', paddingBottom: '8px', marginBottom: '10px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <span style={{ fontSize: '20px' }}>💼</span>
                                <div>
                                  <span style={{ fontWeight: '700', fontSize: '14px', color: '#78350F', display: 'block' }}>
                                    {msg.job_data.job_title || 'Citizen Job Application'}
                                  </span>
                                  <span style={{ fontSize: '11px', color: '#92400E' }}>
                                    {msg.job_data.department || 'Panchayat & Rural Development'}
                                  </span>
                                </div>
                              </div>
                              <span style={{ fontSize: '11px', background: msg.job_data.status === 'SUBMITTED' ? '#DCFCE7' : '#FEF3C7', color: msg.job_data.status === 'SUBMITTED' ? '#166534' : '#B45309', padding: '3px 8px', borderRadius: '6px', fontWeight: '700' }}>
                                {msg.job_data.status === 'SUBMITTED' ? '✓ SUBMITTED' : 'READY TO APPLY'}
                              </span>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px', fontSize: '12px' }}>
                              <div>
                                <span style={{ color: '#78350F', display: 'block', fontSize: '11px', opacity: 0.8 }}>Candidate</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>
                                  {msg.job_data.candidate_name || user?.fullName || collectedData?.full_name || 'Citizen Candidate'}
                                </span>
                              </div>
                              <div>
                                <span style={{ color: '#78350F', display: 'block', fontSize: '11px', opacity: 0.8 }}>Salary / Stipend</span>
                                <span style={{ fontWeight: '700', color: '#047857' }}>
                                  {msg.job_data.salary || '₹18,000 - ₹24,000 / month'}
                                </span>
                              </div>
                            </div>

                            {msg.job_data.application_number && (
                              <div style={{ marginTop: '8px', background: '#FFFFFF', padding: '6px 10px', borderRadius: '6px', border: '1px solid #FDE68A', fontSize: '11px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ color: '#78350F' }}>Reference No:</span>
                                <span style={{ fontFamily: 'monospace', fontWeight: '700', color: '#B45309' }}>
                                  {msg.job_data.application_number}
                                </span>
                              </div>
                            )}

                            {msg.job_data.status !== 'SUBMITTED' && (
                              <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
                                <button
                                  type="button"
                                  onClick={() => handleConfirmResponse(true)}
                                  style={{ flex: 1, padding: '8px 12px', background: '#B45309', color: '#FFFFFF', border: 'none', borderRadius: '8px', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}
                                >
                                  ✓ Submit Application
                                </button>
                                <button
                                  type="button"
                                  onClick={() => setShowResumeModal(true)}
                                  style={{ padding: '8px 12px', background: '#FFFFFF', color: '#78350F', border: '1px solid #FCD34D', borderRadius: '8px', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
                                >
                                  Upload Resume
                                </button>
                              </div>
                            )}
                          </div>
                        )}

                        {/* Result Ticket / Bill Card (Exact Match Multi-Service Card) */}
                        {msg.ticket_data && (
                          <div className="vaani-ticket-card" style={msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? { borderLeft: '4px solid #D97706' } : {}}>
                            <div className="ticket-header-row">
                              <div className="ticket-header-left">
                                <div className="ticket-train-icon" style={msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? { background: '#FEF3C7', color: '#D97706' } : {}}>
                                  {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? (
                                    <Zap size={20} />
                                  ) : msg.ticket_data.mode === 'BUS' ? (
                                    <Bus size={20} />
                                  ) : msg.ticket_data.mode === 'FLIGHT' ? (
                                    <Plane size={20} />
                                  ) : (
                                    <Train size={20} />
                                  )}
                                </div>
                                <div>
                                  <div className="ticket-route-title">
                                    {msg.ticket_data.from_to || 'New Delhi → Jaipur'}
                                  </div>
                                  <div className="ticket-train-name">
                                    {msg.ticket_data.train_name || 'Shatabdi Express • Coach C2'}
                                  </div>
                                </div>
                              </div>
                              <div className="ticket-price" style={msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? { color: '#B45309' } : {}}>
                                {msg.ticket_data.fare || '₹640'}
                              </div>
                            </div>

                            <div className="ticket-details-box">
                              <div className="ticket-detail-item">
                                <span className="ticket-detail-icon">
                                  <Clock size={16} />
                                </span>
                                <div>
                                  <div className="ticket-detail-label">
                                    {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? 'Due Date' : t('departure')}
                                  </div>
                                  <div className="ticket-detail-value">
                                    {msg.ticket_data.departure || 'Tomorrow, 07:30 AM'}
                                  </div>
                                </div>
                              </div>

                              <div className="ticket-detail-item">
                                <span className="ticket-detail-icon">
                                  {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? <FileText size={16} /> : <Armchair size={16} />}
                                </span>
                                <div>
                                  <div className="ticket-detail-label">
                                    {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? 'Billing Cycle' : t('seat')}
                                  </div>
                                  <div className="ticket-detail-value">
                                    {msg.ticket_data.seat === 'Window Seat' ? t('windowSeat') : (msg.ticket_data.seat || t('windowSeat'))}
                                  </div>
                                </div>
                              </div>
                            </div>

                            {/* Big Green/Amber Button: Press Here to Pay */}
                            <button
                              type="button"
                              className="btn-press-to-book"
                              onClick={() => handleBookTicketAction(msg.ticket_data)}
                              disabled={isProcessingPayment || msg.ticket_data.status === 'CONFIRMED'}
                              style={
                                msg.ticket_data.status === 'CONFIRMED'
                                  ? { background: '#059669', cursor: 'default' }
                                  : isProcessingPayment
                                  ? { opacity: 0.7, cursor: 'wait' }
                                  : msg.ticket_data.form_type === 'ELECTRICITY_BILL'
                                  ? { background: '#D97706' }
                                  : {}
                              }
                            >
                              {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? <Zap size={18} /> : <Hand size={18} />}
                              <span>
                                {isProcessingPayment
                                  ? (paymentFeedback || 'Opening Razorpay...')
                                  : msg.ticket_data.status === 'CONFIRMED'
                                  ? (msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? '✓ Bill Paid & Confirmed' : `✓ ${t('ticketConfirmed')}`)
                                  : msg.ticket_data.form_type === 'ELECTRICITY_BILL'
                                  ? `Pay ${msg.ticket_data.fare || '₹1,280'} & Settle Bill`
                                  : msg.ticket_data.mode === 'BUS'
                                  ? `Pay ${msg.ticket_data.fare || '₹850'} & Book Bus Ticket`
                                  : msg.ticket_data.mode === 'FLIGHT'
                                  ? `Pay ${msg.ticket_data.fare || '₹3,450'} & Book Flight Ticket`
                                  : `Pay ${msg.ticket_data.fare || '₹500'} & Book Ticket`}
                              </span>
                            </button>

                            {msg.ticket_data.status === 'CONFIRMED' && (
                              <div style={{ marginTop: '10px', padding: '8px 12px', background: '#DCFCE7', border: '1px solid #86EFAC', borderRadius: '8px', color: '#14532D', fontSize: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                                  <span style={{ fontWeight: '700' }}>
                                    {msg.ticket_data.form_type === 'ELECTRICITY_BILL' ? 'Receipt:' : 'PNR:'}
                                  </span>
                                  <span style={{ fontFamily: 'monospace', fontWeight: 'bold' }}>
                                    {msg.ticket_data.receipt_number || msg.ticket_data.pnr || 'EB-202688'}
                                  </span>
                                </div>
                                {msg.ticket_data.payment_id && (
                                  <span style={{ fontSize: '11px', color: '#166534', background: '#BBF7D0', padding: '2px 6px', borderRadius: '4px' }}>
                                    Paid ({msg.ticket_data.payment_id.slice(-8)})
                                  </span>
                                )}
                              </div>
                            )}
                          </div>
                        )}

                        {/* Extracted Citizen ID Card Preview */}
                        {msg.document_data && (
                          <div style={{ marginTop: '12px', padding: '14px', borderRadius: '12px', border: '1px solid #99F6E4', background: '#F0FDFA', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #CCFBF1', paddingBottom: '8px', marginBottom: '10px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <span style={{ fontSize: '20px' }}>🆔</span>
                                <span style={{ fontWeight: '700', fontSize: '14px', color: '#134E4A' }}>
                                  {msg.document_data.card_type || 'Aadhaar Card'}
                                </span>
                              </div>
                              <span style={{ fontSize: '11px', background: '#DCFCE7', color: '#166534', padding: '2px 8px', borderRadius: '6px', fontWeight: '600' }}>
                                Zero Retention • Masked
                              </span>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px', fontSize: '12px' }}>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Full Name</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.full_name || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Date of Birth</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.dob || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Gender</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.gender || 'N/A'}</span>
                              </div>
                              <div>
                                <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>State / Region</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.state || msg.document_data.district || 'India'}</span>
                              </div>
                              {msg.document_data.consumer_number && (
                                <div>
                                  <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Consumer Number</span>
                                  <span style={{ fontWeight: '700', color: '#0F172A' }}>{msg.document_data.consumer_number}</span>
                                </div>
                              )}
                              {msg.document_data.bill_amount && (
                                <div>
                                  <span style={{ color: '#64748B', display: 'block', fontSize: '11px' }}>Bill Amount</span>
                                  <span style={{ fontWeight: '700', color: '#B45309' }}>₹{msg.document_data.bill_amount}</span>
                                </div>
                              )}
                            </div>

                            {msg.document_data.masked_id && (
                              <div style={{ marginTop: '8px', background: '#FFFFFF', padding: '6px 10px', borderRadius: '6px', border: '1px solid #E2E8F0', fontSize: '11px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ color: '#64748B' }}>Masked ID:</span>
                                <span style={{ fontFamily: 'monospace', fontWeight: '700', color: '#0F766E' }}>{msg.document_data.masked_id}</span>
                              </div>
                            )}

                            {msg.extracted_text && (
                              <div style={{ marginTop: '8px', padding: '8px 10px', background: '#FFFFFF', borderRadius: '6px', border: '1px solid #E2E8F0', fontSize: '11px', color: '#334155', maxHeight: '90px', overflowY: 'auto', whiteSpace: 'pre-line' }}>
                                <span style={{ fontWeight: '600', color: '#0F766E', display: 'block', marginBottom: '2px' }}>📄 Full Verbatim Text:</span>
                                {msg.extracted_text}
                              </div>
                            )}

                            <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
                              <button
                                type="button"
                                onClick={() => handleConfirmResponse(true)}
                                style={{ flex: 1, padding: '8px 12px', background: '#0F766E', color: '#FFFFFF', border: 'none', borderRadius: '8px', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}
                              >
                                ✓ Confirm Details
                              </button>
                              <button
                                type="button"
                                onClick={() => setShowDocModal(true)}
                                style={{ padding: '8px 12px', background: '#FFFFFF', color: '#475569', border: '1px solid #CBD5E1', borderRadius: '8px', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
                              >
                                Re-Scan
                              </button>
                            </div>
                          </div>
                        )}

                        {/* Extracted Job Application Card */}
                        {msg.job_data && (
                          <div style={{ marginTop: '12px', padding: '14px', borderRadius: '12px', border: '1px solid #FCD34D', background: '#FFFBEB', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #FDE68A', paddingBottom: '8px', marginBottom: '10px' }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                                <span style={{ fontSize: '20px' }}>💼</span>
                                <div>
                                  <span style={{ fontWeight: '700', fontSize: '14px', color: '#78350F', display: 'block' }}>
                                    {msg.job_data.job_title || 'Citizen Job Application'}
                                  </span>
                                  <span style={{ fontSize: '11px', color: '#92400E' }}>
                                    {msg.job_data.department || 'Panchayat & Rural Development'}
                                  </span>
                                </div>
                              </div>
                              <span style={{ fontSize: '11px', background: msg.job_data.status === 'SUBMITTED' ? '#DCFCE7' : '#FEF3C7', color: msg.job_data.status === 'SUBMITTED' ? '#166534' : '#B45309', padding: '3px 8px', borderRadius: '6px', fontWeight: '700' }}>
                                {msg.job_data.status === 'SUBMITTED' ? '✓ SUBMITTED' : 'READY TO APPLY'}
                              </span>
                            </div>

                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px', fontSize: '12px' }}>
                              <div>
                                <span style={{ color: '#78350F', display: 'block', fontSize: '11px', opacity: 0.8 }}>Candidate</span>
                                <span style={{ fontWeight: '700', color: '#0F172A' }}>
                                  {msg.job_data.candidate_name || user?.fullName || collectedData?.full_name || 'Citizen Candidate'}
                                </span>
                              </div>
                              <div>
                                <span style={{ color: '#78350F', display: 'block', fontSize: '11px', opacity: 0.8 }}>Salary / Stipend</span>
                                <span style={{ fontWeight: '700', color: '#047857' }}>
                                  {msg.job_data.salary || '₹18,000 - ₹24,000 / month'}
                                </span>
                              </div>
                            </div>

                            {msg.job_data.application_number && (
                              <div style={{ marginTop: '8px', background: '#FFFFFF', padding: '6px 10px', borderRadius: '6px', border: '1px solid #FDE68A', fontSize: '11px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ color: '#78350F' }}>Reference No:</span>
                                <span style={{ fontFamily: 'monospace', fontWeight: '700', color: '#B45309' }}>
                                  {msg.job_data.application_number}
                                </span>
                              </div>
                            )}

                            {msg.job_data.status !== 'SUBMITTED' && (
                              <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
                                <button
                                  type="button"
                                  onClick={() => handleConfirmResponse(true)}
                                  style={{ flex: 1, padding: '8px 12px', background: '#B45309', color: '#FFFFFF', border: 'none', borderRadius: '8px', fontSize: '12px', fontWeight: '600', cursor: 'pointer' }}
                                >
                                  ✓ Submit Application
                                </button>
                                <button
                                  type="button"
                                  onClick={() => setShowResumeModal(true)}
                                  style={{ padding: '8px 12px', background: '#FFFFFF', color: '#78350F', border: '1px solid #FCD34D', borderRadius: '8px', fontSize: '12px', fontWeight: '500', cursor: 'pointer' }}
                                >
                                  Upload Resume
                                </button>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}

              {isLoading && (
                <div style={{ fontSize: '13px', color: '#64748B', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <div style={{ width: '16px', height: '16px', borderRadius: '50%', border: '2px solid #00685F', borderTopColor: 'transparent', animation: 'spin 1s linear infinite' }} />
                  <span>{t('processing')}</span>
                </div>
              )}

              <div ref={chatBottomRef} />
            </div>

            {/* Quick Services Starter Options: Displayed ONLY on fresh new chat (!hasStartedChat && messages.length === 0) */}
            {!hasStartedChat && messages.length === 0 && (
              <div className="new-chat-starter-container">
                <div className="new-chat-hero-box">
                  <div className="new-chat-sparkle-pill">
                    <Sparkles size={14} />
                    <span>TrueSeva Voice Assistant</span>
                  </div>
                  <h2 className="new-chat-heading">“Boliye… aap kya karna chahte hain?”</h2>
                  <p className="new-chat-subheading">
                    Speak naturally or select a service below to get started. Hands-free voice call and zero typing needed.
                  </p>
                </div>

                <section className="common-tasks-card">
                  <div className="common-tasks-title">Quick Services • Starter Options</div>
                  <div className="common-tasks-grid">
                    <button
                      type="button"
                      className="common-task-item"
                      onClick={() => handlePresetTask('train')}
                    >
                      <div className="common-task-icon-box" style={{ color: '#00685F' }}>
                        <Train size={22} />
                      </div>
                      <span className="common-task-label">Book Tickets (Bus / Train / Flight)</span>
                    </button>

                    <button
                      type="button"
                      className="common-task-item"
                      onClick={() => handlePresetTask('bill')}
                    >
                      <div className="common-task-icon-box" style={{ color: '#EAB308' }}>
                        <Zap size={22} />
                      </div>
                      <span className="common-task-label">Pay Electricity Bill</span>
                    </button>

                    <button
                      type="button"
                      className="common-task-item"
                      onClick={() => handlePresetTask('doc')}
                    >
                      <div className="common-task-icon-box" style={{ color: '#0D9488' }}>
                        <Scan size={22} />
                      </div>
                      <span className="common-task-label">Auto-Fill from ID / Aadhaar</span>
                    </button>

                    <button
                      type="button"
                      className="common-task-item future-scope-item"
                      onClick={() => handlePresetTask('job')}
                    >
                      <div className="common-task-icon-box" style={{ color: '#94A3B8' }}>
                        <Briefcase size={22} />
                      </div>
                      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '2px' }}>
                        <span className="common-task-label" style={{ color: '#64748B' }}>Job Portal</span>
                        <span className="future-scope-badge">Upcoming</span>
                      </div>
                    </button>
                  </div>
                </section>
              </div>
            )}
          </div>
        </div>

        {/* 4. Bottom Input Bar (Fixed / Sticky like ChatGPT) */}
        <footer className="bottom-input-container">
          {/* Hidden File Inputs for ChatGPT Attachment Menu */}
          <input
            type="file"
            ref={cameraInputRef}
            accept="image/*"
            capture="environment"
            style={{ display: 'none' }}
            onChange={(e) => handleAttachmentSelect(e, 'image')}
          />
          <input
            type="file"
            ref={photoInputRef}
            accept="image/*"
            style={{ display: 'none' }}
            onChange={(e) => handleAttachmentSelect(e, 'image')}
          />
          <input
            type="file"
            ref={docInputRef}
            accept="application/pdf,image/*,.doc,.docx"
            style={{ display: 'none' }}
            onChange={(e) => handleAttachmentSelect(e, 'document')}
          />

          {/* Live Voice-to-Voice Feedback Banner (Sticky above input) */}
          {isListening && (
            <div className="bottom-voice-live-banner">
              <span className="pulse-recording-dot" />
              <span className="voice-status-badge">{t('listening') || 'Listening'}</span>
              {interimText ? (
                <span className="voice-interim-content">“{interimText}”</span>
              ) : (
                <span className="voice-interim-placeholder">{t('pressMicSub') || 'Listening... Speak now'}</span>
              )}
            </div>
          )}

          {speechError && (
            <div className="bottom-voice-error-banner">
              <span>{speechError}</span>
            </div>
          )}

          {currentState.includes('CONFIRM') && (
            <div className="quick-confirm-row">
              <button
                type="button"
                className="btn-quick-confirm"
                onClick={() => handleQuickConfirm(true)}
              >
                {t('yes')}
              </button>
              <button
                type="button"
                className="btn-quick-deny"
                onClick={() => handleQuickConfirm(false)}
              >
                {t('no')}
              </button>
            </div>
          )}

          {/* Attachment Preview Chip (Clean thumbnail / document pill before sending) */}
          {attachment && (
            <div className="attachment-chip-bar">
              <div className="attachment-preview-chip">
                {attachment.type === 'image' && attachment.previewUrl ? (
                  <img src={attachment.previewUrl} alt="Preview" className="attachment-chip-thumb" />
                ) : (
                  <div className="attachment-chip-icon">
                    <FileText size={18} />
                  </div>
                )}
                <div className="attachment-chip-info">
                  <span className="attachment-chip-name">{attachment.name} ({attachment.size})</span>
                  <span className="attachment-chip-badge">🔒 In-Memory • No Disk Storage</span>
                </div>
                <button
                  type="button"
                  className="attachment-chip-remove"
                  onClick={() => setAttachment(null)}
                  title="Remove attachment"
                >
                  <X size={16} />
                </button>
              </div>
            </div>
          )}

          <form onSubmit={handleTextSubmit} className="bottom-input-form">
            {/* ChatGPT-Style '+' Attachment Popover Menu */}
            <div className="chatgpt-attach-wrapper">
              <button
                type="button"
                className={`chatgpt-attach-btn ${showAttachMenu ? 'active' : ''}`}
                onClick={() => setShowAttachMenu(!showAttachMenu)}
                title="Attach photo or document (Aadhaar / ID / PDF)"
                aria-label="Attach file"
              >
                <Plus size={20} />
              </button>

              {showAttachMenu && (
                <div className="chatgpt-attach-popover">
                  <button
                    type="button"
                    className="attach-menu-item"
                    onClick={() => {
                      setShowAttachMenu(false);
                      if (cameraInputRef.current) cameraInputRef.current.click();
                      else setShowDocModal(true);
                    }}
                  >
                    <div className="attach-menu-icon" style={{ background: '#F0FDF4', color: '#16A34A' }}>
                      <Camera size={16} />
                    </div>
                    <span>Take Photo (Camera)</span>
                  </button>

                  <button
                    type="button"
                    className="attach-menu-item"
                    onClick={() => {
                      setShowAttachMenu(false);
                      if (photoInputRef.current) photoInputRef.current.click();
                      else setShowDocModal(true);
                    }}
                  >
                    <div className="attach-menu-icon" style={{ background: '#EFF6FF', color: '#2563EB' }}>
                      <ImageIcon size={16} />
                    </div>
                    <span>Upload Photo (Gallery)</span>
                  </button>

                  <button
                    type="button"
                    className="attach-menu-item"
                    onClick={() => {
                      setShowAttachMenu(false);
                      if (docInputRef.current) docInputRef.current.click();
                    }}
                  >
                    <div className="attach-menu-icon" style={{ background: '#FFFBEB', color: '#D97706' }}>
                      <FileUp size={16} />
                    </div>
                    <span>Upload Document (PDF)</span>
                  </button>
                </div>
              )}
            </div>

            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={t('inputPlaceholder')}
              className="bottom-text-input"
            />
            <button
              type="button"
              className={`bottom-mic-btn ${isListening ? 'active-listening' : ''}`}
              onClick={handleToggleListening}
              title={isListening ? t('tapToStop') : t('speakTooltip')}
              aria-label="Voice input"
            >
              <Mic size={20} />
              {isListening && <span className="mic-listening-pulse" />}
            </button>
            <button
              type="submit"
              disabled={!inputText.trim() && !attachment}
              className="bottom-send-btn"
              title={t('sendTooltip')}
            >
              <Send size={16} />
            </button>
          </form>
        </footer>
      </main>

      {/* Language Selection Modal */}
      <LanguageSelectionModal
        isOpen={showLanguageModal}
        initialLanguage={currentLanguage}
        onConfirmLanguage={handleConfirmLanguage}
      />

      {/* Step 3: Settings & Profile Modal */}
      <SettingsModal
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        currentLanguage={currentLanguage}
        onSelectLanguage={handleLanguageChange}
        voiceEnabled={voiceOutputEnabled}
        onToggleVoice={() => {
          if (voiceOutputEnabled) stopSpeaking();
          setVoiceOutputEnabled(!voiceOutputEnabled);
        }}
      />

      {/* Step 3: Document Scanner & Privacy Redaction Modal */}
      <DocumentScannerModal
        isOpen={showDocModal}
        onClose={() => setShowDocModal(false)}
        onExtracted={handleDocumentExtracted}
        language={voiceLanguage || currentLanguage}
      />

      {/* Step 4: Resume Upload & Job Application Modal */}
      <ResumeUploadModal
        isOpen={showResumeModal}
        onClose={() => setShowResumeModal(false)}
        onApplicationSubmitted={handleJobApplicationSubmitted}
        language={voiceLanguage || currentLanguage}
        candidateName={user?.fullName || collectedData?.full_name || ''}
      />
    </div>
  );
}
