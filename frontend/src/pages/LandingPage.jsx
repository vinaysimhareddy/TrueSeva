import React from 'react';
import { Show, SignInButton, SignUpButton, UserButton, useUser } from '@clerk/react';
import {
  Radio,
  Mic,
  ArrowRight,
  PlayCircle,
  Sparkles,
  ShieldCheck,
  Languages,
  CheckCircle2,
  Volume2,
  Train,
  GraduationCap,
  FileCheck,
  FileText,
  ChevronRight,
  HelpCircle,
  CheckCheck,
  Ticket,
  Star,
  Quote,
  ThumbsUp,
  Heart,
  Lock,
  PhoneCall
} from 'lucide-react';

export default function LandingPage({ onGetStarted, onSeeHowItWorks, onStartCall }) {
  const { isSignedIn, user } = useUser();

  return (
    <div className="landing-page-root">
      {/* ----------------- TOP NAVBAR ----------------- */}
      <header className="landing-navbar">
        <div className="landing-nav-container">
          {/* Brand Logo */}
          <div className="landing-brand">
            <div className="landing-brand-icon">
              <Radio size={20} />
            </div>
            <div className="landing-brand-text">
              <span className="landing-brand-title">TrueSeva</span>
              <span className="landing-brand-badge">Voice First</span>
            </div>
          </div>

          {/* Nav Links (Desktop) */}
          <nav className="landing-nav-links">
            <a href="#hero" className="landing-nav-link active">Home</a>
            <a href="#features" className="landing-nav-link">Features</a>
            <a href="#how-it-works" className="landing-nav-link">How It Works</a>
            <a href="#testimonials" className="landing-nav-link">Ratings</a>
          </nav>

          {/* Auth & Voice Actions */}
          <div className="landing-nav-actions">
            <button
              type="button"
              className="btn-landing-voice-top"
              onClick={onStartCall || onGetStarted}
              title="Voice Call Mode - Start Live Session"
            >
              <PhoneCall size={16} />
              <span>Voice Call</span>
            </button>

            {!isSignedIn ? (
              <>
                <SignInButton mode="modal">
                  <button type="button" className="btn-landing-login">
                    Sign In
                  </button>
                </SignInButton>

                <SignUpButton mode="modal">
                  <button type="button" className="btn-landing-cta">
                    <span>Get Started</span>
                    <ArrowRight size={16} />
                  </button>
                </SignUpButton>
              </>
            ) : (
              <>
                <UserButton afterSignOutUrl="/" />
                <button
                  type="button"
                  className="btn-landing-cta"
                  onClick={onGetStarted}
                >
                  <span>Go to App</span>
                  <ArrowRight size={16} />
                </button>
              </>
            )}
          </div>
        </div>
      </header>

      {/* ----------------- HERO SECTION ----------------- */}
      <section id="hero" className="landing-hero-section">
        <div className="landing-hero-container">
          {/* Left Column: Hero Copy & Actions */}
          <div className="landing-hero-copy">
            {/* Pill Badge */}
            <div className="landing-hero-pill">
              <Sparkles size={15} className="pill-sparkle" />
              <span>India's 1st Voice-Powered Citizen Services Assistant • 100% Free</span>
            </div>

            {/* Main Headline */}
            <h1 className="landing-hero-title">
              Apply Anything and Fill Forms by Voice,<br />
              <span className="highlight-teal">No Cyber Café</span> Needed
            </h1>

            {/* Subheadline */}
            <p className="landing-hero-subtitle">
              TrueSeva empowers every citizen — regardless of education or literacy — to
              book train tickets, apply for government certificates, and fill exam forms
              effortlessly simply by speaking in their mother tongue.
            </p>

            {/* Language support pills */}
            <div className="landing-lang-strip">
              <span className="lang-strip-label">
                <Languages size={15} />
                <span>Available in:</span>
              </span>
              <span className="lang-pill">हिन्दी</span>
              <span className="lang-pill">English</span>
              <span className="lang-pill">Hinglish</span>
              <span className="lang-pill">தமிழ்</span>
              <span className="lang-pill">తెలుగు</span>
            </div>

            {/* Primary Action Buttons */}
            <div className="landing-hero-buttons">
              <button
                type="button"
                className="btn-hero-primary"
                onClick={onGetStarted}
              >
                <Mic size={18} />
                <span>Get Started Free</span>
                <ArrowRight size={18} />
              </button>

              <button
                type="button"
                className="btn-hero-secondary"
                onClick={onSeeHowItWorks}
              >
                <PlayCircle size={18} />
                <span>See How It Works</span>
              </button>
            </div>

            {/* Trust points */}
            <div className="landing-trust-row">
              <div className="trust-item">
                <CheckCircle2 size={16} className="trust-icon" />
                <span>No typing needed</span>
              </div>
              <div className="trust-item">
                <ShieldCheck size={16} className="trust-icon" />
                <span>IRCTC &amp; Govt Verified</span>
              </div>
              <div className="trust-item">
                <Volume2 size={16} className="trust-icon" />
                <span>Instant audio replies</span>
              </div>
            </div>
          </div>

          {/* Right Column: Interactive Hero Visual (Vaani-Style Voice Card Preview) */}
          <div className="landing-hero-visual">
            <div className="hero-preview-card">
              {/* Voice Card Header */}
              <div className="preview-card-header">
                <div className="preview-avatar">
                  <Radio size={20} />
                </div>
                <div>
                  <div className="preview-title">TrueSeva Voice Helper</div>
                  <div className="preview-subtitle">Live Interactive Assistant</div>
                </div>
                <div className="preview-live-badge">
                  <span className="pulse-dot"></span>
                  <span>Ready</span>
                </div>
              </div>

              {/* Glowing Concentric Voice Rings */}
              <div className="preview-mic-box">
                <div className="preview-outer-ring">
                  <div className="preview-middle-ring">
                    <button
                      type="button"
                      className="preview-mic-btn"
                      onClick={onGetStarted}
                      title="Tap to Start Speaking"
                    >
                      <Mic size={32} />
                    </button>
                  </div>
                </div>
                <div className="preview-mic-caption">“I need a train ticket to Jaipur”</div>
              </div>

              {/* Sample Ticket Preview Bubble */}
              <div className="preview-ticket-bubble">
                <div className="preview-ticket-top">
                  <div>
                    <span className="preview-ticket-tag">Train Booking Found</span>
                    <div className="preview-route">New Delhi → Jaipur</div>
                    <div className="preview-train">Shatabdi Express • Coach C2</div>
                  </div>
                  <div className="preview-price">₹640</div>
                </div>
                <div className="preview-ticket-btn">
                  <span>Say “Yes, book this” or Confirm</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ----------------- STEP 2: FEATURES & USE CASES SECTION ----------------- */}
      <section id="features" className="landing-features-section">
        <div className="features-container">
          {/* Section Header */}
          <div className="features-header">
            <div className="features-badge">
              <Sparkles size={14} />
              <span>Key Capabilities • Voice-First Services</span>
            </div>
            <h2 className="features-title">
              What Can You Do with <span className="highlight-teal">TrueSeva</span>?
            </h2>
            <p className="features-subtitle">
              Complete your essential everyday citizen tasks simply by speaking, with zero typing or confusion.
              Fast, reliable, and accessible for everyone.
            </p>
          </div>

          {/* 4 Use Case Cards Grid */}
          <div className="features-grid">
            {/* 1. Train / Bus Ticket Booking */}
            <div className="feature-card" onClick={onGetStarted}>
              <div className="feature-card-top">
                <div className="feature-icon-box train">
                  <Train size={24} />
                </div>
                <span className="feature-tag">IRCTC &amp; Railway</span>
              </div>
              <h3 className="feature-name">Train &amp; Bus Ticket Booking</h3>
              <p className="feature-english-title">Instant Voice Reservation</p>
              <p className="feature-desc">
                Speak your destination, travel date, and seat preference.
                TrueSeva searches live schedules, displays transparent pricing, and reserves your ticket.
              </p>
              <div className="feature-voice-prompt">
                <Mic size={14} className="prompt-mic" />
                <span>Say: <em>“I need a train ticket from Delhi to Jaipur tomorrow”</em></span>
              </div>
            </div>

            {/* 2. Exam Form Filling (NEET, etc.) */}
            <div className="feature-card" onClick={onGetStarted}>
              <div className="feature-card-top">
                <div className="feature-icon-box exam">
                  <GraduationCap size={24} />
                </div>
                <span className="feature-tag">NEET, JEE &amp; Exams</span>
              </div>
              <h3 className="feature-name">Exam Form Registration</h3>
              <p className="feature-english-title">NEET 2026 &amp; Entrance Exams</p>
              <p className="feature-desc">
                Fill competitive examination forms without cyber café queues or errors.
                Speak your personal details, category, and state to submit safely.
              </p>
              <div className="feature-voice-prompt">
                <Mic size={14} className="prompt-mic" />
                <span>Say: <em>“I want to fill the NEET 2026 application form”</em></span>
              </div>
            </div>

            {/* 3. Government Certificates (Income, Caste, etc.) */}
            <div className="feature-card" onClick={onGetStarted}>
              <div className="feature-card-top">
                <div className="feature-icon-box certificate">
                  <FileCheck size={24} />
                </div>
                <span className="feature-tag">e-District &amp; Citizen Seva</span>
              </div>
              <h3 className="feature-name">Government Certificates</h3>
              <p className="feature-english-title">Income, Caste &amp; Domicile</p>
              <p className="feature-desc">
                Apply for official certificates by speaking your particulars.
                Receive an instant verified Application Reference Number without middlemen.
              </p>
              <div className="feature-voice-prompt">
                <Mic size={14} className="prompt-mic" />
                <span>Say: <em>“I need to apply for an Income Certificate”</em></span>
              </div>
            </div>

            {/* 4. Document Help & Voice Reading */}
            <div className="feature-card" onClick={onGetStarted}>
              <div className="feature-card-top">
                <div className="feature-icon-box document">
                  <FileText size={24} />
                </div>
                <span className="feature-tag">Voice Assistance</span>
              </div>
              <h3 className="feature-name">Document Reading &amp; Guidance</h3>
              <p className="feature-english-title">Audio Explanation for Notices</p>
              <p className="feature-desc">
                Struggling with a legal notice, bank form, or electricity bill?
                TrueSeva reads it aloud in plain terms and explains what step to take next.
              </p>
              <div className="feature-voice-prompt">
                <Mic size={14} className="prompt-mic" />
                <span>Say: <em>“Read and explain this government notice to me”</em></span>
              </div>
            </div>
          </div>

          {/* Quick Action Bottom Strip */}
          <div className="features-cta-strip">
            <div className="cta-strip-text">
              <strong>No need for separate apps for different citizen services.</strong>
              <span>Just tap the mic once and speak in your preferred voice.</span>
            </div>
            <button
              type="button"
              className="btn-features-try"
              onClick={onGetStarted}
            >
              <span>Try With Voice Now</span>
              <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </section>

      {/* ----------------- STEP 3: HOW IT WORKS SECTION ----------------- */}
      <section id="how-it-works" className="landing-how-section">
        <div className="how-container">
          {/* Section Header */}
          <div className="how-header">
            <div className="how-badge">
              <CheckCheck size={15} />
              <span>Simple Process • 4 Easy Steps</span>
            </div>
            <h2 className="how-title">
              How Does <span className="highlight-teal">TrueSeva</span> Work?
            </h2>
            <p className="how-subtitle">
              No complex menus, no confusing forms. Complete your task in just 4 simple voice-guided steps.
            </p>
          </div>

          {/* 4 Steps Grid */}
          <div className="how-steps-grid">
            {/* Step 1 */}
            <div className="how-step-card">
              <div className="step-number-pill">01</div>
              <div className="step-icon-box">
                <Mic size={28} />
              </div>
              <h3 className="step-title">Speak What You Need</h3>
              <p className="step-english-title">1. Tap &amp; Speak</p>
              <p className="step-desc">
                Tap the microphone button and say what you need in your natural voice — such as <em>“I need a train ticket to Jaipur”</em> or <em>“Fill NEET 2026 form”</em>.
              </p>
              <div className="step-badge-tip">
                <span>Tap the mic and speak naturally</span>
              </div>
            </div>

            {/* Step 2 */}
            <div className="how-step-card">
              <div className="step-number-pill">02</div>
              <div className="step-icon-box question">
                <HelpCircle size={28} />
              </div>
              <h3 className="step-title">Answer Simple Questions</h3>
              <p className="step-english-title">2. One Question at a Time</p>
              <p className="step-desc">
                The voice assistant asks clear, easy questions one at a time — such as travel date, passenger count, or seat preference.
              </p>
              <div className="step-badge-tip">
                <span>Only one simple question at a time</span>
              </div>
            </div>

            {/* Step 3 */}
            <div className="how-step-card">
              <div className="step-number-pill">03</div>
              <div className="step-icon-box confirm">
                <CheckCircle2 size={28} />
              </div>
              <h3 className="step-title">Confirm Details</h3>
              <p className="step-english-title">3. Instant Summary</p>
              <p className="step-desc">
                Review the train options or form summary on screen. Simply say <em>“Yes, that is correct”</em> or speak corrections if anything needs changing.
              </p>
              <div className="step-badge-tip">
                <span>Say “Yes, correct” or “Change it”</span>
              </div>
            </div>

            {/* Step 4 */}
            <div className="how-step-card">
              <div className="step-number-pill">04</div>
              <div className="step-icon-box ticket">
                <Ticket size={28} />
              </div>
              <h3 className="step-title">Get Ticket or Reference</h3>
              <p className="step-english-title">4. Verified Receipt</p>
              <p className="step-desc">
                Upon completion, your IRCTC PNR or official government Application Reference Number is securely saved and displayed on your screen.
              </p>
              <div className="step-badge-tip">
                <span>Securely saved directly on your device</span>
              </div>
            </div>
          </div>

          {/* Interactive Voice Test Bar */}
          <div className="how-bottom-banner">
            <div className="banner-icon-circle">
              <Volume2 size={24} />
            </div>
            <div className="banner-content">
              <h4>Try Voice Right Now</h4>
              <p>No credit card or complicated setup needed. Experience voice assistance instantly.</p>
            </div>
            <button
              type="button"
              className="btn-how-start"
              onClick={onGetStarted}
            >
              <Mic size={18} />
              <span>Start Speaking Now</span>
              <ArrowRight size={18} />
            </button>
          </div>
        </div>
      </section>

      {/* ----------------- STEP 4: RATINGS & TESTIMONIALS SECTION ----------------- */}
      <section id="testimonials" className="landing-ratings-section">
        <div className="ratings-container">
          {/* Section Header with Overall Rating */}
          <div className="ratings-header">
            <div className="ratings-badge">
              <Star size={14} className="star-icon filled" />
              <span>Citizen Trust &amp; Verified Reviews</span>
            </div>
            <h2 className="ratings-title">
              Citizen Experiences, <span className="highlight-teal">In Their Own Words</span>
            </h2>
            <p className="ratings-subtitle">
              From students to senior citizens, TrueSeva makes digital citizen services simple and accessible to every Indian.
            </p>

            {/* Overall Rating Score Card */}
            <div className="overall-score-card">
              <div className="score-number-box">
                <span className="big-score">4.8</span>
                <span className="out-of">/ 5.0</span>
              </div>
              <div className="score-stars-col">
                <div className="stars-row">
                  {[1, 2, 3, 4, 5].map((s) => (
                    <Star key={s} size={20} className="star-icon filled" />
                  ))}
                </div>
                <div className="score-label">Verified by 12,000+ satisfied citizens</div>
              </div>
              <div className="score-metrics-divider"></div>
              <div className="score-metrics">
                <div className="metric-item">
                  <span className="metric-val">99.2%</span>
                  <span className="metric-lbl">Voice Accuracy</span>
                </div>
                <div className="metric-item">
                  <span className="metric-val">5+</span>
                  <span className="metric-lbl">Languages</span>
                </div>
                <div className="metric-item">
                  <span className="metric-val">₹0</span>
                  <span className="metric-lbl">100% Free</span>
                </div>
              </div>
            </div>
          </div>

          {/* 3 User Testimonials Grid */}
          <div className="testimonials-grid">
            {/* Testimonial 1: Student (NEET Aspirant) */}
            <div className="testimonial-card">
              <div className="testimonial-top">
                <div className="user-avatar student">AS</div>
                <div className="user-meta">
                  <h4 className="user-name">Ananya Sharma</h4>
                  <span className="user-role">NEET 2026 Aspirant • Kota, Rajasthan</span>
                </div>
                <Quote size={24} className="quote-icon" />
              </div>

              <div className="card-stars-row">
                {[1, 2, 3, 4, 5].map((s) => (
                  <Star key={s} size={15} className="star-icon filled" />
                ))}
                <span className="verified-badge">✓ Verified Form</span>
              </div>

              <p className="testimonial-quote">
                “I used to wait in 3-hour cyber café lines fearing mistakes on my form. With TrueSeva, I completed my NEET 2026 application in 5 minutes just by speaking. Every question was clearly spoken aloud and I received my receipt instantly!”
              </p>

              <div className="testimonial-highlight">
                <span>Application time: <strong>Reduced from 3 hours to 5 minutes</strong></span>
              </div>
            </div>

            {/* Testimonial 2: Elderly Person */}
            <div className="testimonial-card">
              <div className="testimonial-top">
                <div className="user-avatar elder">RP</div>
                <div className="user-meta">
                  <h4 className="user-name">Rameshwar Prasad</h4>
                  <span className="user-role">Retired Teacher (Age 68) • Jaipur</span>
                </div>
                <Quote size={24} className="quote-icon" />
              </div>

              <div className="card-stars-row">
                {[1, 2, 3, 4, 5].map((s) => (
                  <Star key={s} size={15} className="star-icon filled" />
                ))}
                <span className="verified-badge">✓ Senior Citizen</span>
              </div>

              <p className="testimonial-quote">
                “My eyesight is weak, and typing tiny letters on mobile is difficult for me. I simply spoke 'Shatabdi train from Jaipur to Delhi' and booked my ticket in 2 minutes. Large text and voice guidance are a true blessing for senior citizens.”
              </p>

              <div className="testimonial-highlight">
                <span>Blessing for seniors: <strong>Zero typing needed</strong></span>
              </div>
            </div>

            {/* Testimonial 3: Parent & Shopkeeper */}
            <div className="testimonial-card">
              <div className="testimonial-top">
                <div className="user-avatar parent">SK</div>
                <div className="user-meta">
                  <h4 className="user-name">Sunita Devi &amp; Rajesh Kumar</h4>
                  <span className="user-role">Parents &amp; Shopkeepers • Meerut, UP</span>
                </div>
                <Quote size={24} className="quote-icon" />
              </div>

              <div className="card-stars-row">
                {[1, 2, 3, 4, 5].map((s) => (
                  <Star key={s} size={15} className="star-icon filled" />
                ))}
                <span className="verified-badge">✓ e-District Seva</span>
              </div>

              <p className="testimonial-quote">
                “We needed an Income Certificate for our son's college admission. We didn't have to pay ₹500 to an agent or stand in line. We spoke our details and received the official government receipt number right away. Easy for everyone, educated or uneducated.”
              </p>

              <div className="testimonial-highlight">
                <span>Transparent and direct: <strong>Zero middlemen required</strong></span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ----------------- STEP 5: FINAL CTA SECTION ----------------- */}
      <section className="landing-final-cta-section">
        <div className="final-cta-container">
          <div className="cta-glow-circle circle-1"></div>
          <div className="cta-glow-circle circle-2"></div>

          <div className="final-cta-content">
            <div className="final-cta-pill">
              <Sparkles size={14} />
              <span>Start Free Today • Accessible Citizen Services</span>
            </div>

            <h2 className="final-cta-title">
              Empowering Citizens, <span className="highlight-white">In Your Voice.</span>
            </h2>

            <p className="final-cta-subtitle">
              Say goodbye to cyber café queues and complicated paperwork.
              Join 12,000+ citizens across India using their voice to access citizen services.
            </p>

            <div className="final-cta-buttons">
              <button
                type="button"
                className="btn-final-primary"
                onClick={onGetStarted}
              >
                <Mic size={20} />
                <span>Get Started Free Now</span>
                <ArrowRight size={20} />
              </button>

              <SignInButton mode="modal">
                <button type="button" className="btn-final-secondary">
                  <span>Sign In / Register</span>
                </button>
              </SignInButton>
            </div>

            <div className="final-reassurance-row">
              <div className="reassurance-item">
                <CheckCircle2 size={16} />
                <span>100% Free Forever</span>
              </div>
              <div className="reassurance-item">
                <Lock size={16} />
                <span>No Credit Card Needed</span>
              </div>
              <div className="reassurance-item">
                <ShieldCheck size={16} />
                <span>IRCTC &amp; Govt Verified</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ----------------- STEP 5: PROFESSIONAL FOOTER ----------------- */}
      <footer className="landing-footer">
        <div className="footer-container">
          {/* Footer Top Row */}
          <div className="footer-top-row">
            <div className="footer-brand-col">
              <div className="footer-brand">
                <div className="footer-brand-icon">
                  <Radio size={20} />
                </div>
                <span className="footer-brand-name">TrueSeva</span>
              </div>
              <p className="footer-tagline">
                Voice-First Accessible Citizen Services for India.<br />
                Bridging the digital divide for every citizen.
              </p>
              <div className="footer-badge">
                <span>🇮🇳 Digital India &amp; DPI Compliant</span>
              </div>
            </div>

            <div className="footer-links-col">
              <h5 className="footer-col-title">Navigation</h5>
              <ul className="footer-links-list">
                <li><a href="#hero">Home</a></li>
                <li><a href="#features">Features</a></li>
                <li><a href="#how-it-works">How It Works</a></li>
                <li><a href="#testimonials">Citizen Ratings</a></li>
              </ul>
            </div>

            <div className="footer-links-col">
              <h5 className="footer-col-title">Services</h5>
              <ul className="footer-links-list">
                <li><a href="#features" onClick={onGetStarted}>Train &amp; Bus Booking</a></li>
                <li><a href="#features" onClick={onGetStarted}>NEET 2026 Registration</a></li>
                <li><a href="#features" onClick={onGetStarted}>Income &amp; Caste Certificate</a></li>
                <li><a href="#features" onClick={onGetStarted}>Document Reading</a></li>
              </ul>
            </div>

            <div className="footer-links-col">
              <h5 className="footer-col-title">Languages</h5>
              <ul className="footer-links-list">
                <li><span>हिन्दी (Hindi)</span></li>
                <li><span>English</span></li>
                <li><span>Hinglish</span></li>
                <li><span>தமிழ் (Tamil)</span></li>
                <li><span>తెలుగు (Telugu)</span></li>
              </ul>
            </div>
          </div>

          {/* Footer Bottom Copyright */}
          <div className="footer-bottom-row">
            <p className="footer-copyright">
              © 2026 TrueSeva. Built with <Heart size={14} className="heart-icon" /> for every Indian citizen.
            </p>
            <div className="footer-bottom-meta">
              <span>Made for Accessible India</span>
              <span>•</span>
              <span>Voice-First Architecture</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
