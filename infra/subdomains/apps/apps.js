/**
 * InetConnector Apps Portal & PWA Logic
 */

let currentFilter = 'all';
let searchQuery = '';
let deferredPrompt = null;
let currentLang = 'de';

const i18nDict = {
  de: {
    page_title: "InetConnector Apps | Das zentrale KI- & Produktivitäts-Ökosystem",
    nav_all: "✨ Alle Apps (11)",
    nav_ai_compute: "⚡ KI & Compute",
    nav_security: "🛡️ Sicherheit & Privacy",
    nav_productivity: "🚀 Produktivität & Alltag",
    nav_storage: "💾 Lokale P2P-Tools",
    nav_developer: "💻 Developer & GitHub",
    search_placeholder: "App nach Name, Funktion oder Modell suchen...",
    no_results_title: "Keine App gefunden",
    no_results_desc: "Versuche einen anderen Suchbegriff oder setze den Filter zurück.",
    reset_filters: "Filter zurücksetzen",
    btn_open_app: "App öffnen ➜",
    meta_description: "Alle InetConnector Apps an einem Ort: ComputeMesh, LocalCode, Aegis Crash-Frühwarnsystem, Ancesora Genealogieplattform, CausaMind Market Predictor, Konzertsuche, Handover, Klartext, FritzShare, Zeitungskiosk, InetMind und GitHub.",
    meta_og_description: "Entdecke die Web-, Desktop- und Mobile-Apps von InetConnector: ComputeMesh, Market-Risk-Frühwarnung, Genealogie, CausaMind, Konzertsuche, lokale Tools und Open Source.",
    hero_pill: "InetConnector Suite 2026 • Web, Desktop & Mobile",
    hero_title: "Die zentrale Plattform für alle<br><span class=\"gradient-text\">InetConnector KI- &amp; Cloud-Apps</span>",
    hero_sub: "Greife blitzschnell auf dezentrale GPU-Infrastruktur, autonome Programmier-Agenten, Zero-Knowledge Datenschutz, smarte Alltagshelfer und Open-Source-Tools zu — 100% DSGVO-konform und werbefrei.",
    store_banner_title: "InetConnector Apps auf deinem Smartphone & Desktop",
    store_banner_desc: "Installiere die komplette App-Suite direkt als native Android-App via Play Store / APK oder als blitzschnelle Progressive Web App (PWA) auf jedem Gerät.",
    btn_playstore: "Google Play Store",
    btn_download_apk: "Android APK laden",
    btn_install_pwa: "PWA Installieren",
    metric_apps: "Ecosystem Apps",
    metric_gdpr: "DSGVO & EWR Hosting",
    metric_latency: "Lokale P2P Latenz",
    metric_opensource: "Source auf GitHub",
    sec_arch_title: "Ein einheitliches, dezentrales Ökosystem",
    sec_arch_sub: "Alle Apps arbeiten nahtlos zusammen — abgesichert durch Zero-Knowledge Kryptografie und gehostet im EWR.",
    arch_1_title: "Dezentrale Power",
    arch_1_desc: "ComputeMesh verteilt Inferenz- und Trainingsaufgaben direkt an GPUs weltweit mit automatischer Lastverteilung und Failover.",
    arch_2_title: "Systemischer Risikoschutz",
    arch_2_desc: "Aegis AI Risk Terminal überwacht Börsencrashs, Volatilitätsschocks, Liquiditätskrisen und systemische Marktrisiken in Echtzeit.",
    arch_3_title: "Überall Verfügbar",
    arch_3_desc: "Nativ im Google Play Store als Android TWA, als blitzschnelle PWA im Web und als Standalone Desktop-App.",
    footer_desc: "Zukunftsfähige KI-, Cloud- und Produktivitäts-Systeme. Dezentral, sicher und unabhängig entwickelt.",
    card_aegis_tagline: "KI-gestütztes Risk Terminal für Börsencrashs & Marktstress",
    card_aegis_desc: "Echtzeit-Frühwarnsystem für Volatilitätsschocks, Liquiditätskrisen und systemische Börsenrisiken mit Fragilitäts- und Trigger-Modell.",
    card_ancesora_tagline: "Moderne Genealogieplattform für Familienarchive",
    card_ancesora_desc: "Wissenschaftliche und barrierefreie Plattform für Personen, Quellen und interaktive Stammbäume.",
    card_today_tagline: "Konzerte heute und morgen in deiner Nähe",
    card_today_desc: "Finde Konzerte nach Ort, PLZ und Radius mit recherchierten Veranstaltungs- und Quellenangaben.",
    card_causamind_tagline: "Research-Signale und risikobewusste Trading-Pläne",
    card_causamind_desc: "Dashboard für gerankte Kauf-, Verkaufs- und Haltepläne mit Positionsgröße, Gültigkeitsfenster und Ausführungshinweisen.",
    card_mesh_tagline: "Dezentrales High-Speed GPU-Netzwerk & Serverless AI-Gateway",
    card_mesh_desc: "Verteilte Rechenleistung für Open-Source-LLMs mit OpenAI- und Ollama-kompatiblem Streaming.",
    card_localcode_tagline: "Autonome Entwickler-IDE mit dezentralen KI-Coding-Agenten",
    card_localcode_desc: "Lokale und Mesh-gestützte Code-Assistenten für Refactorings, Tests und Offline-Arbeit.",
    card_handover_tagline: "Digitale Wohnungsübergabe mit KI-gestützter Schadenserfassung",
    card_handover_desc: "Übergabeprotokolle mit Fotoerfassung, Raum-für-Raum-Checkliste, Messwerten und digitalen Unterschriften.",
    card_klartext_tagline: "Audio-Transkription und strukturierte Sprachanalyse",
    card_klartext_desc: "Sprachnotizen, Telefonate und Meetings werden in gegliederten Text mit Sprechertrennung, Zusammenfassungen und Aufgaben überführt.",
    card_nas_tagline: "Dateitransfer ins Heimnetzwerk und auf private NAS",
    card_nas_desc: "Fotos, Videos und Dokumente werden ohne Drittanbieter-Cloud direkt an FRITZ!Box- oder NAS-Speicher übertragen.",
    card_kiosk_tagline: "Digitaler Newsfeed und kuratiertes Themenradar",
    card_kiosk_desc: "Relevante Nachrichtenquellen werden in einer werbefreien Leseansicht gebündelt und nach Themen gefiltert.",
    card_mind_tagline: "Semantisches Wissensnetzwerk und Second-Brain-Speicher",
    card_mind_desc: "Gedanken, Dokumente und Ideen werden verknüpft; die semantische Suche zeigt Zusammenhänge.",
    card_github_tagline: "Offizielle Repositories, SDKs, ControlPlane und Open-Source-Tools",
    card_github_desc: "Quellcode, SDKs, ControlPlane-Komponenten und CLI-Tools der InetConnector-Projekte auf GitHub."
  },
  en: {
    page_title: "InetConnector Apps | The central AI and productivity ecosystem",
    nav_all: "✨ All apps (11)",
    nav_ai_compute: "⚡ AI & Compute",
    nav_security: "🛡️ Security & Privacy",
    nav_productivity: "🚀 Productivity & Everyday",
    nav_storage: "💾 Local P2P tools",
    nav_developer: "💻 Developer & GitHub",
    search_placeholder: "Search apps by name, function or model...",
    no_results_title: "No app found",
    no_results_desc: "Try another search term or reset the filter.",
    reset_filters: "Reset filters",
    btn_open_app: "Open App ➜",
    meta_description: "All InetConnector apps in one place: ComputeMesh, LocalCode, Aegis market-crash early warning, Ancesora genealogy, CausaMind Market Predictor, concert search, Handover, Klartext, FritzShare, Zeitungskiosk, InetMind and GitHub.",
    meta_og_description: "Explore InetConnector web, desktop and mobile apps for ComputeMesh, market-risk early warning, genealogy, CausaMind, concert search, local tools and open source.",
    hero_pill: "InetConnector Suite 2026 • Web, Desktop & Mobile",
    hero_title: "The Central Hub for all<br><span class=\"gradient-text\">InetConnector AI &amp; Cloud Apps</span>",
    hero_sub: "Instant access to decentralized GPU infrastructure, autonomous coding agents, zero-knowledge privacy, smart daily assistants, and open-source tools — 100% GDPR compliant and ad-free.",
    store_banner_title: "InetConnector Apps on your Phone & Desktop",
    store_banner_desc: "Install the complete app suite as a native Android app via Google Play Store / APK or as a blazing-fast Progressive Web App (PWA) on any device.",
    btn_playstore: "Google Play Store",
    btn_download_apk: "Download Android APK",
    btn_install_pwa: "Install PWA",
    metric_apps: "Ecosystem Apps",
    metric_gdpr: "GDPR & EEA Hosting",
    metric_latency: "Local P2P Latency",
    metric_opensource: "Source on GitHub",
    sec_arch_title: "A Unified, Decentralized Ecosystem",
    sec_arch_sub: "All applications work seamlessly together — secured by Zero-Knowledge cryptography and hosted inside the EEA.",
    arch_1_title: "Decentralized Power",
    arch_1_desc: "ComputeMesh routes inference and training workloads directly to GPUs worldwide with automatic load balancing and failover.",
    arch_2_title: "Systemic Crash & Risk Intelligence",
    arch_2_desc: "Aegis AI Risk Terminal monitors market crashes, volatility spikes, liquidity crises and systemic market risk in real time.",
    arch_3_title: "Available Everywhere",
    arch_3_desc: "Native in the Google Play Store as Android TWA, blazing fast PWA in any browser, and standalone desktop apps.",
    footer_desc: "Next-generation AI, cloud, and productivity systems. Decentralized, secure, and independently developed.",
    card_aegis_tagline: "AI-powered market crash risk terminal",
    card_aegis_desc: "Real-time early warning for volatility shocks, liquidity crises and systemic market risk using fragility and trigger signals.",
    card_ancesora_tagline: "Modern genealogy platform for family archives",
    card_ancesora_desc: "Research-oriented and accessible platform for people, sources and interactive family trees.",
    card_today_tagline: "Concerts today and tomorrow near you",
    card_today_desc: "Find concerts by city, postcode and radius with researched event and venue sources.",
    card_causamind_tagline: "Research signals and risk-aware trading plans",
    card_causamind_desc: "Dashboard for ranked buy, sell and hold plans with sizing, validity windows and execution guidance.",
    card_mesh_tagline: "Decentralized high-speed GPU network and serverless AI gateway",
    card_mesh_desc: "Distributed compute for open-source LLMs with OpenAI- and Ollama-compatible streaming.",
    card_localcode_tagline: "Autonomous developer IDE with decentralized coding agents",
    card_localcode_desc: "Local and mesh-assisted coding agents for refactoring, test generation and offline work.",
    card_handover_tagline: "Digital property handover with AI-assisted damage capture",
    card_handover_desc: "Handover records with photo capture, room-by-room checklists, meter readings and digital signatures.",
    card_klartext_tagline: "Audio transcription and structured speech analysis",
    card_klartext_desc: "Turn voice notes, calls and meetings into structured text with speaker separation, summaries and extracted tasks.",
    card_nas_tagline: "File transfer to your home network and private NAS",
    card_nas_desc: "Send photos, videos and documents directly to FRITZ!Box or NAS storage without a third-party cloud.",
    card_kiosk_tagline: "Digital news feed and curated topic radar",
    card_kiosk_desc: "Relevant news sources are combined in an ad-free reading view and filtered by topic.",
    card_mind_tagline: "Semantic knowledge network and connected second-brain storage",
    card_mind_desc: "Connect thoughts, documents and ideas; semantic search surfaces relationships between them.",
    card_github_tagline: "Official repositories, SDKs, ControlPlane and open-source tools",
    card_github_desc: "Explore InetConnector source code, SDKs, ControlPlane components and CLI tools on GitHub."
  }
};

// Register Service Worker
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js')
      .then((reg) => console.log('PWA Service Worker registered:', reg.scope))
      .catch((err) => console.warn('Service Worker registration failed:', err));
  });
}

// PWA Install Prompt Capture
window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault();
  deferredPrompt = e;
  const navBtn = document.getElementById('pwa-install-btn');
  const heroBtn = document.getElementById('hero-pwa-btn');
  if (navBtn) navBtn.style.display = 'inline-flex';
  if (heroBtn) heroBtn.style.display = 'inline-flex';
});

function triggerPWAInstall() {
  if (deferredPrompt) {
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then((choiceResult) => {
      if (choiceResult.outcome === 'accepted') {
        console.log('User accepted PWA installation');
      }
      deferredPrompt = null;
    });
  } else {
    alert(currentLang === 'de' 
      ? 'Um die PWA zu installieren, öffne das Browsermenü (⋮ oder Teilen) und wähle "Zum Startbildschirm hinzufügen" / "App installieren".' 
      : 'To install the PWA, open your browser menu (⋮ or Share) and select "Add to Home Screen" / "Install App".');
  }
}

// Search & Filtering
function setCategoryFilter(category, event) {
  if (event) event.preventDefault();
  currentFilter = category;

  // Update Pill Buttons
  document.querySelectorAll('.pill-btn').forEach(btn => {
    if (btn.getAttribute('data-filter') === category) {
      btn.classList.add('active');
    } else {
      btn.classList.remove('active');
    }
  });

  // Update Nav links
  document.querySelectorAll('.nav-filter-link').forEach(link => {
    if (link.getAttribute('data-filter') === category) {
      link.classList.add('active');
    } else {
      link.classList.remove('active');
    }
  });

  applyFilters();
}

function handleSearch(query) {
  searchQuery = (query || '').toLowerCase().trim();
  
  // Synchronize search inputs
  const quickInput = document.getElementById('quick-search-input');
  const mainInput = document.getElementById('main-search-input');
  const clearBtn = document.getElementById('clear-search-btn');

  if (quickInput && quickInput.value !== query) quickInput.value = query;
  if (mainInput && mainInput.value !== query) mainInput.value = query;

  if (clearBtn) {
    clearBtn.style.display = searchQuery.length > 0 ? 'block' : 'none';
  }

  applyFilters();
}

function clearSearch() {
  handleSearch('');
  setCategoryFilter('all');
}

function applyFilters() {
  const cards = document.querySelectorAll('.app-card');
  const noResults = document.getElementById('no-results');
  let visibleCount = 0;

  cards.forEach(card => {
    const categories = card.getAttribute('data-category') || '';
    const keywords = (card.getAttribute('data-keywords') || '') + ' ' + card.innerText.toLowerCase();

    const matchesCategory = (currentFilter === 'all') || categories.split(' ').includes(currentFilter);
    const matchesSearch = !searchQuery || keywords.includes(searchQuery);

    if (matchesCategory && matchesSearch) {
      card.style.display = 'flex';
      visibleCount++;
    } else {
      card.style.display = 'none';
    }
  });

  if (noResults) {
    noResults.style.display = visibleCount === 0 ? 'block' : 'none';
  }
}

// Language Switching
function toggleLanguage() {
  currentLang = currentLang === 'de' ? 'en' : 'de';
  const langBtn = document.getElementById('lang-toggle-btn');
  if (langBtn) {
    langBtn.innerText = currentLang === 'de' ? '🇩🇪 Deutsch' : '🇬🇧 English';
  }

  const dict = i18nDict[currentLang];
  if (!dict) return;

  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (dict[key]) {
      const attribute = el.getAttribute('data-i18n-attr');
      if (attribute) {
        el.setAttribute(attribute, dict[key]);
      } else {
        el.innerHTML = dict[key];
      }
    }
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const key = el.getAttribute('data-i18n-ph');
    if (dict[key]) el.setAttribute('placeholder', dict[key]);
  });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
  applyFilters();
});
