/* ==============================================================================
   ComputeMesh Portal Client Logic: i18n (DE/EN), Calculators & Subpages
   ============================================================================== */

var translations = window.translations || {
  en: {
    market_all_nodes: "All nodes",
    market_any_vram: "Any",
    market_all_status: "All",
    market_online_only: "Online only",
    market_search_placeholder: "Filter by node ID, GPU model or interface",
    market_filter_status: "Status:",
    home_title: "GDPR-Aligned AI Inference API & Decentralized GPU Cloud",
    home_tagline: "European B2B AI Infrastructure • OpenAI-Compatible • Zero-Disk-Retention",
    home_sub: "Run leading open-source language models via an OpenAI-compatible streaming API with EEA hosting and zero disk retention — or monetize your own GPU hardware with automated SEPA payouts.",
    // Navigation & Common
    nav_home: "Home",
    nav_features: "Features",
    nav_pricing: "Pricing & Calculator",
    nav_downloads: "Downloads",
    nav_docs: "API Docs",
    nav_benchmarks: "Benchmarks",
    nav_status: "Network Status",
    nav_fleet: "Manage Fleet",
    nav_menu_label: "Menu",
    nav_menu_open: "Open navigation menu",
    nav_menu_close: "Close navigation menu",
    nav_submenu_toggle: "Toggle submenu",
    btn_manage_fleet: "Fleet Cockpit",
    fleet_btn_login_nav: "Sign in",
    fleet_btn_logout: "Sign out",
    fleet_node_open: "Server Info ➔",
    fleet_node_delete: "Delete inactive node",
    fleet_node_delete_confirm: "Do you really want to remove server \"{node_id}\" from your fleet?\n\nThis node has 0 TFLOPS and is inactive or outdated.",
    fleet_node_delete_success: "Node removed successfully.",
    fleet_node_delete_error: "Error deleting node",
    fleet_node_delete_net_error: "Network error deleting node",
    fleet_download_error: "Download failed ({status})",
    fleet_node_id_stream: "Node-ID · Live Stream",
    fleet_cluster_active: "🟢 Active",
    fleet_cluster_standby: "🟡 Standby",
    fleet_key_copied: "Owner Key copied to clipboard!",
    fleet_key_missing: "Please enter an owner key.",
    fleet_email_missing: "Please enter an email address.",
    fleet_reg_creating: "Creating registration...",
    fleet_reg_success: "Account created and Passkey registered!",
    fleet_login_waiting: "Waiting for passkey confirmation...",
    fleet_login_failed: "Login failed.",
    fleet_reg_failed: "Registration failed.",
    fleet_hero_tag: "Decentralized Fleet Cockpit",
    fleet_meta_title: "ComputeMesh - Fleet Management & Server Cockpit",
    fleet_hero_title: "Manage your <span class=\"gradient-text\">GPU Servers & Mining Rigs</span>",
    fleet_hero_sub: "Sign in with your fleet account or directly using your Owner Key to monitor all compute nodes in real time and seamlessly switch between them.",
    fleet_tab_passkey: "Passkey / Biometrics",
    fleet_tab_magic: "E-Mail Magic-Link",
    fleet_tab_key: "Direct Owner Key",
    fleet_lbl_email: "Email Address for Fleet Account",
    fleet_btn_login_passkey: "Sign in with Passkey",
    fleet_btn_register_passkey: "Register New Fleet Account",
    fleet_passkey_hint: "100% passwordless & cryptographically secured via Windows Hello, Touch ID, Face ID or hardware security keys.",
    fleet_btn_request_magic: "Send Login Link via Email",
    fleet_magic_hint: "Receive a cryptographically signed, single-use login link from mesh@inetconnector.com.",
    fleet_magic_sent: "A secure login link has been sent to your email address!",
    fleet_lbl_owner_key: "Secret Owner Key / Fleet Secret (Token)",
    fleet_remember_key: "Remember on this device",
    fleet_btn_login_key: "Open Fleet Now",
    fleet_key_hint: "Direct access with your secret fleet security key (API Secret). Found in your mining rig dashboard or in /boot/computemesh.env. Never use public names.",
    fleet_nav_tab_servers: "⚡ Connected Servers",
    fleet_nav_tab_chatui: "💬 AI-Chat",
    fleet_nav_tab_mcp: "🔌 MCP & Live-Tools",
    fleet_nav_tab_payouts: "💳 Earnings & Payouts",
    fleet_nav_tab_compliance: "⚖️ Operators & Compliance (DSA Art. 30)",
    fleet_nav_tab_security: "🛡️ Security & Passkeys",
    fleet_nav_tab_setup: "🔑 Owner Key & Pairing",
    fleet_nav_tab_ollama: "🦙 Ollama & Dev Pool",
    fleet_nav_tab_killswitch: "🛑 Kill Switch & Emergency Stop",
    fleet_nav_tab_admin: "👑 Master Admin",
    fleet_telem_active: "🟢 Active",
    fleet_telem_standby: "🟡 Standby",
    fleet_telem_blocked: "🔴 BLOCKED",
    fleet_compliance_title: "⚖️ Provider & operator identity",
    fleet_compliance_subtitle: "Fulfilment of statutory operator duties under the Digital Services Act (DSA Art. 30/31) & GDPR",
    fleet_compliance_loading: "⚪ Loading compliance status...",
    fleet_compliance_missing: "⚠️ Information required for the marketplace:",
    fleet_compliance_why_title: "Why is this required?",
    fleet_compliance_why_desc: "As a provider of compute capacity on the ComputeMesh marketplace, you act as a commercial or private service provider for customers. The Digital Services Act (EU) 2022/2065 requires platform operators to keep traders traceable (Art. 30 DSA). Your data is processed securely under Art. 5/6 GDPR. Payouts and bank KYC are handled separately through Stripe Connect.",
    fleet_compliance_profile_title: "📝 Legal provider information",
    fleet_compliance_entity_label: "Provider legal form / type:",
    fleet_compliance_individual: "Natural person / sole proprietor",
    fleet_compliance_business: "Company / organisation (Ltd, corporation, etc.)",
    fleet_compliance_legal_name: "Full name (first & last name):",
    fleet_compliance_legal_name_business: "Full registered company name (including legal form, e.g. Ltd):",
    fleet_compliance_trade_name: "Business name / brand (optional):",
    fleet_compliance_legal_rep: "Authorised representative (e.g. managing director):",
    fleet_compliance_registry_name: "Commercial register / registry court:",
    fleet_compliance_registry_number: "Commercial register number:",
    fleet_compliance_vat: "VAT ID (optional):",
    fleet_compliance_address_title: "Registered business address",
    fleet_compliance_street: "Street and house number:",
    fleet_compliance_address_extra: "Address line 2 (optional):",
    fleet_compliance_postal: "Postal code:",
    fleet_compliance_city: "City:",
    fleet_compliance_country: "Country (ISO 2-letter):",
    fleet_compliance_email: "Official business email:",
    fleet_compliance_phone: "Phone number (optional):",
    fleet_compliance_save: "💾 Save provider profile",
    fleet_compliance_dsa_title: "📜 Statutory trader self-declaration (DSA Art. 30(1)(e))",
    fleet_compliance_dsa_text: "I hereby undertake, within the meaning of Article 30(1)(e) of Regulation (EU) 2022/2065 (Digital Services Act), to offer only lawful products, IT resources and compute services on the ComputeMesh marketplace that comply with applicable Union law.",
    fleet_compliance_dsa_confirm: "I have read the declaration and legally confirm it for all fleets I operate.",
    fleet_compliance_dsa_submit: "✍️ Submit self-declaration",
    fleet_compliance_preview_title: "👁️ Public trader transparency preview (Art. 30 DSA)",
    fleet_compliance_preview_desc: "This is how customers and marketplace users see your verified provider profile. Private identifiers, passkeys and exact home addresses remain protected.",
    fleet_compliance_preview_loading: "Loading preview...",
    fleet_compliance_not_signed_in: "🔒 Not signed in",
    fleet_compliance_verified: "✅ Identity verified",
    fleet_compliance_pending: "⏳ Review pending",
    fleet_compliance_incomplete: "⚠️ Information required",
    fleet_compliance_rejected: "🚫 Suspended / rejected",
    fleet_compliance_unverified: "⚪ Incomplete / not verified",
    fleet_compliance_dsa_submitted: "✓ Declaration submitted",
    fleet_compliance_dsa_valid: "Valid for Art. 30 DSA (",
    fleet_compliance_dsa_optional_button: "✍️ Store optional declaration",
    fleet_compliance_dsa_optional: "Optional (current operating mode does not require a DSA Art. 30 declaration)",
    fleet_compliance_preview_empty: "Profile not created yet. Complete the legal provider information.",
    fleet_compliance_preview_verified_trader: "✅ Verified DSA trader",
    fleet_compliance_preview_identity_incomplete: "⚠️ Identity incomplete",
    fleet_compliance_preview_location: "Location:",
    fleet_compliance_preview_contact: "Contact:",
    fleet_compliance_preview_register: "Register:",
    fleet_compliance_preview_vat: "VAT ID:",
    fleet_compliance_preview_declaration: "DSA self-declaration:",
    fleet_compliance_preview_declared: "✅ Submitted (",
    fleet_compliance_preview_pending: "❌ Pending",
    fleet_compliance_preview_operator_country: "Operator country:",
    fleet_compliance_preview_verified_operator: "✅ Verified operator",
    fleet_compliance_preview_minimal: "Minimal public profile active (privacy under Art. 5/25 GDPR). Private home addresses and contact details are not exposed in this operating mode.",
    fleet_security_email_title: "📧 Notification & security alert email",
    fleet_security_email_missing: "⚠️ No alert email configured",
    fleet_security_email_desc: "Security-critical events (secret master-key rotations, passkey changes, server disconnects) and magic-link logins are sent to this address.",
    fleet_security_email_save: "💾 Save email & send test alert",
    fleet_security_passkey_desc: "You can register multiple FIDO2 security keys (for example MacBook Touch ID, Windows Hello and a YubiKey) for your account.",
    fleet_security_audit_desc: "Log of recent security-relevant actions (logins, passkey registrations, node removals).",
    fleet_security_audit_event: "Event",
    fleet_security_audit_details: "Details",
    fleet_security_audit_ip: "IP address",
    fleet_security_audit_time: "Timestamp (UTC)",
    fleet_security_no_passkeys: "No passkeys found. You can register a new security key above.",
    fleet_security_no_audit: "No entries available.",
    fleet_security_audit_unavailable: "Audit log unavailable",
    fleet_security_load_passkeys_error: "Error loading passkeys",
    fleet_security_delete: "🗑️ Delete",
    fleet_security_key_name: "Key name",
    fleet_security_created: "Created",
    fleet_security_last_used: "Last used",
    fleet_security_actions: "Actions",
    fleet_enrollment_generating: "Generating code...",
    fleet_enrollment_code: "Code:",
    fleet_enrollment_valid: "valid for 30 min",
    fleet_enrollment_copied: "Code copied!",
    fleet_security_copy: "Copy",
    fleet_mcp_tools_active: "tools active for this fleet",
    fleet_mcp_tools_partial: "tools active",
    fleet_mcp_tools_disabled: "disabled",
    fleet_mcp_tools_none: "tools active (all disabled)",
    fleet_passkeys_title: "Registered Passkeys & Hardware Keys",
    fleet_btn_add_passkey: "+ Add Additional Passkey / YubiKey",
    fleet_enrollment_title: "One-Time Zero-Trust Server Enrollment",
    fleet_enrollment_desc: "Generate a 30-minute one-time pairing token to connect a GPU node without exposing your master Owner Key.",
    fleet_btn_gen_enrollment: "⚡ Generate 30-Min Pairing Code",
    fleet_audit_title: "Security Audit Log (mesh@inetconnector.com Protected)",
    fleet_audit_event: "Security Event",
    fleet_audit_ip: "IP Address",
    fleet_audit_time: "Timestamp",
    fleet_audit_details: "Details",
    fleet_stat_nodes: "Connected Servers",
    fleet_stat_vram: "Total VRAM",
    fleet_stat_tflops: "Compute Capacity",
    fleet_stat_status: "Cluster Status",
    fleet_quick_jump: "⚡ Switch to Server:",
    fleet_select_server: "-- Select Server --",
    fleet_btn_refresh: "Refresh",
    fleet_servers_title: "Connected Servers & Mining Rigs",
    fleet_empty_title: "No servers connected yet",
    fleet_empty_desc: "Enter your Owner Key below into your servers' configuration (in /boot/computemesh.env or in local dashboard settings). They will appear here automatically within seconds.",
    fleet_quick_connect_label: "Enter or switch Owner Key:",
    fleet_btn_connect_key: "⚡ Connect & Load Fleet",
    fleet_discovered_hint: "💡 Known local fleet key:",
    fleet_owner_key_title: "Your Secret Fleet Owner Key",
    fleet_owner_key_desc: "This is your private security key (API Secret). Enter it into your mining rigs or workstations to bind them securely to this fleet:",
    fleet_btn_copy_key: "Copy Key",
    nav_products: "Products",
    nav_aichat: "💬 AI-Chat ↗",
    nav_playground: "💬 AI-Chat ↗",
    nav_webui_auth: "💬 AI-Chat ↗",
    nav_prod_inference: "WebUI Studio ↗",
    nav_prod_inference_sub: "Full-featured chat UI with multi-model, PDF/image upload & branching",
    nav_prod_inference_auth: "💬 WebUI Studio ↗",
    nav_prod_inference_sub_auth: "Full-featured chat UI with multi-model, PDF/image upload & branching",
    btn_open_webui: "🚀 Open WebUI Studio ↗",
    pg_auth_banner_title: "Signed In: Full WebUI Studio Workspace Available",
    pg_auth_banner_desc: "Use the built-in llama-server WebUI with multi-model switching, PDF/image uploads, branching, and local chat history.",
    pg_auth_banner_btn: "🚀 Open WebUI Studio ↗",
    nav_prod_market: "GPU Marketplace",
    nav_prod_market_sub: "Rent live hardware, VRAM & distributed nodes",
    nav_prod_models: "Model Library",
    nav_prod_models_sub: "Live model catalog",
    nav_prod_lan: "Private LAN Mesh",
    nav_prod_lan_sub: "Zero-config & 100% free local inference",
    nav_prod_localcode: "LocalCode AI Studio",
    nav_prod_localcode_sub: "Autonomous desktop IDE & Android Remote",
    nav_apps: "Apps",
    nav_app_localcode: "LocalCode AI Studio",
    nav_app_localcode_sub: "Download & Autonomous IDE Overview",
    nav_app_aegis: "Aegis AI Risk Terminal",
    nav_app_aegis_sub: "Statistical market-risk & volatility visualization (research software)",
    nav_app_ancesora: "Ancesora AI",
    nav_app_ancesora_sub: "Genealogy platform for family archives, people & sources",
    nav_app_today: "Today & Tomorrow",
    nav_app_today_sub: "Concerts today and tomorrow by city, postcode & radius",
    nav_app_causamind: "CausaMind Market Predictor",
    nav_app_causamind_sub: "Statistical market-data & volatility research software (not investment advice)",
    nav_app_hub: "Google Play Store",
    nav_app_hub_sub: "Official Android Apps from InetConnector",
    nav_app_smartx: "SmartX Blockchain",
    nav_app_smartx_sub: "InetConnector blockchain project and decentralized network",
    apps_sec_tag: "ECOSYSTEM & APPLICATIONS",
    apps_sec_title: "Connected Intelligent AI Apps & Tool Suite",
    apps_sec_sub: "Explore our privacy-first, decentralized AI applications powered by the ComputeMesh infrastructure.",
    apps_badge_ide: "Autonomous IDE",
    apps_desc_localcode: "Local AI coding IDE with native ComputeMesh & Ollama backends, Windows System Tray mode, and mobile Android remote companion.",
    apps_badge_sec: "Crash Radar",
    apps_title_aegis: "Aegis AI Risk Terminal",
    apps_title_ancesora: "Ancesora AI",
    apps_title_today: "Today & Tomorrow",
    apps_desc_aegis: "Aegis AI Risk Terminal monitors market crashes, volatility spikes, liquidity crises and systemic market risk in real time with a fragility and trigger model.",
    apps_badge_genealogy: "Genealogy platform",
    apps_desc_ancesora: "Modern, research-oriented and accessible genealogy platform for family archives, people, sources and interactive family trees.",
    apps_badge_assistant: "Concert finder",
    apps_desc_today: "Find concerts for today and tomorrow by city, postcode and radius, with researched venue and event sources.",
    apps_badge_causamind: "Market research",
    apps_title_causamind: "CausaMind Market Predictor",
    apps_desc_causamind: "Research dashboard for ranked buy, sell and hold plans with sizing, validity windows, execution guidance and risk-aware portfolio context.",
    apps_btn_causamind: "trade.inetconnector.com ↗",
    apps_badge_suite: "Play Store",
    apps_title_hub: "Google Play Store",
    apps_desc_hub: "Official Android apps on Google Play Store: ComputeMesh, Activity Launcher Pro, Share to NAS, News Kiosk and smart AI tools.",
    apps_btn_playstore: "Google Play Store ➔",
    apps_btn_open: "Open App ➔",
    apps_btn_overview: "Download & IDE Overview ➔",
    apps_badge_blockchain: "Blockchain Project",
    apps_title_smartx: "SmartX Blockchain",
    apps_desc_smartx: "SmartXChain block explorer and Web3 studio for real-time blocks, transactions, smart contracts and validator consensus.",
    apps_btn_smartx: "smartx.inetconnector.com ↗",
    nav_marketplace: "Marketplace",
    nav_models: "Models",
    nav_developers: "Developers",
    nav_register: "Get API Key",
    nav_topup: "💳 Credits",
    nav_playground: "⚡ Live Playground",
    nav_legal: "Legal",
    nav_security: "🛡️ Security & GDPR",
    nav_privacy: "Privacy",
    nav_terms: "Terms",
    nav_impressum: "Legal Notice",
    footer_security: "Security",
    footer_privacy_gdpr: "Privacy (GDPR)",
    nav_support: "Support",
    back_to_home: "← Back to Home",
    footer_brand_desc: "Decentralized high-performance GPU compute fabric for next-generation AI workloads. Scale effortlessly with OpenAI-compatible APIs.",
    footer_col_platform: "Platform",
    footer_col_resources: "Resources",
    footer_col_legal: "Legal & Compliance",
    footer_rights: "All rights reserved. Decentralized AI Mesh Architecture.",
    footer_tech_status: "Network Status: Operational",

    // Hero Section
    hero_tagline: "⚡ Distributed GPU Compute. Infinite AI Scale.",
    hero_title: "High-Performance AI Inference.<br><span class=\"gradient-text\">Decentralized. Scalable. 80% Lower Cost.</span>",
    hero_sub: "ComputeMesh unifies distributed GPUs into an ultra-fast, resilient compute fabric. Deploy open-source LLMs through our drop-in OpenAI-compatible API at a fraction of hyperscaler pricing, or monetize your idle GPUs with automated payouts.",
    btn_start_inferencing: "⚡ Launch Live Playground",
    btn_provide_compute: "🖥️ Monetize GPUs",
    btn_get_api_key: "🚀 Start in 60s (Get API Key)",
    btn_try_playground: "⚡ Try Live Playground",
    trust_gdpr: "GDPR Architecture / EEA Hosting",
    trust_zero_retention: "Zero-Disk-Retention",
    trust_stripe: "Stripe Connect SEPA Payouts",
    trust_attestation: "Ed25519 Signed Attestations",
    ticker_vram: "Active Mesh VRAM",
    ticker_gpus: "Connected GPUs Online",
    ticker_tflops: "Mesh Compute Power",
    ticker_nodes: "Distributed Cluster Nodes",

    // Marketplace Section
    market_tag: "MESH FLEET",
    market_title: "Mesh fleet and node status",
    market_sub: "Public totals come from live gateway telemetry. Detailed node data requires the associated fleet sign-in.",
    market_filter_gpu: "GPU Tier:",
    market_filter_vram: "VRAM:",
    market_filter_region: "Region:",
    market_provider_tag: "PROVIDER PROGRAM",
    market_provider_title: "Rent out your GPU & earn a 75% revenue share",
    market_provider_desc: "Connect your gaming PC, mining rig, or server hardware to the global network in under 2 minutes. Automatic weekly payouts to your bank account via Stripe Connect.",
    market_provider_button: "⚡ Register GPU now",
    models_filter_all: "All models",
    models_filter_code: "💻 Code & Agents",
    models_filter_reasoning: "🧠 Reasoning & Math",
    models_filter_vision: "👁️ Vision & Multimodal",
    models_filter_fast: "⚡ High-Speed Lightweight",
    models_integration_tag: "OPENAI DROP-IN INTEGRATION",
    models_integration_title: "Control every model with 2 lines of code",
    models_integration_desc: "Simply replace the `base_url` and `api_key` in your existing OpenAI SDKs:",
    models_copy_code: "📋 Copy code",
    pricing_tag: "LIVE PRICING STATUS",
    pricing_title: "Prices for available models",
    pricing_sub: "This page compares the gateway's current model catalog with the published price tiers. Only models with an exact price mapping are shown. Price and availability can change.",
    pricing_loading: "Loading live prices...",
    pricing_disclaimer: "Provider earnings depend on completed orders, utilization, and billing rules. A reliable earnings forecast is not currently available.",

    // Curated Model Library
    models_tag: "CURATED MODEL LIBRARY",
    models_title: "Models in the live gateway catalog",
    models_sub: "Availability is loaded from the gateway. The listed models and capabilities can change as nodes join or leave.",

    // Playground Section
    pg_tag: "INTERACTIVE DEMO",
    pg_title: "Experience <span class=\"gradient-text\">Real-Time Mesh Inference</span>",
    pg_sub: "Choose a currently available model from the gateway's live catalog and send a prompt.",
    pg_model_lbl: "Model:",
    pg_quota_pill: "Free Demo Credits",
    pg_cluster_pending: "Loading live model catalog...",
    pg_ai_author: "ComputeMesh AI",
    pg_ai_badge: "LIVE MESH",
    pg_ai_welcome: "Welcome to ComputeMesh! Our distributed inference cluster is online and ready. How can I assist you with your project today?",
    pg_status_lbl: "Status:",
    pg_status_ready: "Ready",
    pg_speed_lbl: "Generation Speed:",
    pg_latency_lbl: "TTFT / Latency:",
    pg_tokens_lbl: "Tokens Streamed:",
    qp_explain_mesh: "⚡ What makes ComputeMesh unique?",
    qp_mcp_product_price: "🛍️ Price Comparison iPhone 16 Pro (Table)",
    qp_mcp_image: "🎨 AI Image from Breaking News (MCP)",
    qp_mcp_weather: "🌦️ Weather Comparison Berlin, Munich & Zurich (Table)",
    qp_mcp_nasdaq: "📊 NASDAQ Top 5 Gainers & Losers (Table)",
    qp_mcp_bitcoin: "📈 Live Bitcoin & Crypto (MCP)",
    qp_mcp_news: "📰 Latest Live News & Headlines (MCP)",
    qp_python_fastapi: "🐍 Write a streaming FastAPI client",
    qp_mcp_math: "🧮 Compound Interest Sandbox (MCP)",
    qp_gpu_sharding: "🧩 How does pipeline layer sharding work?",
    qp_compare_costs: "💰 Estimate my cost savings",
    pg_prompt_placeholder: "Type a prompt or test inference speed... (Enter to send, Shift+Enter for newline)",
    pg_send_btn: "Send Prompt",
    pg_ollama_title: "Ollama & OpenAI Compatible Endpoint",
    pg_ollama_badge: "Instant Drop-in",
    pg_ollama_desc: "Use ComputeMesh with any existing OpenAI client library, LangChain, LlamaIndex, or Ollama CLI by simply pointing your base URL to our gateway.",
    pg_copy_cmd_btn: "📋 Copy Command",
    pg_copy_code_btn: "📋 Copy Code",
    pg_studio_name: "WebUI Studio",
    pg_new_task: "New Task",
    pg_welcome_title: "How can I help you today?",
    pg_input_label: "Task for WebUI Studio",
    pg_composer_hint: "Enter sends · Shift + Enter adds a line",
    pg_privacy_hint: "Confidential routing: Prompts are processed in volatile memory and never shared.",
    qp_write_title: "Draft Text",
    qp_write_desc: "Draft an article, email, or summary directly",
    qp_code_title: "Create Code",
    qp_code_desc: "Draft a function, query, or technical solution",
    qp_compare_title: "Compare Options",
    qp_compare_desc: "Evaluate two approaches with trade-offs",
    qp_explain_title: "Understand Topics",
    qp_explain_desc: "Explain a concept or workflow step by step",

    // Features Section
    features_tag: "ENTERPRISE ARCHITECTURE",
    features_title: "Next-Generation Distributed AI Infrastructure",
    features_sub: "Engineered from the ground up for low-latency inference, dynamic load balancing, and cryptographic verification across global GPU nodes.",
    feat1_title: "Intelligent Pipeline Sharding",
    feat1_desc: "Large language models are dynamically partitioned across distributed GPUs with optimized tensor streaming, maximizing token throughput while minimizing network overhead.",
    feat2_title: "Heterogeneous GPU Pooling",
    feat2_desc: "Seamlessly combine NVIDIA (CUDA), AMD (ROCm), and Apple Silicon hardware into a unified compute fabric, maximizing total cluster efficiency.",
    feat3_title: "Smart Latency-Aware Placement",
    feat3_desc: "Our real-time routing engine matches incoming inference requests to the optimal GPU nodes based on live latency, bandwidth, and available VRAM.",
    feat4_title: "100% Drop-in OpenAI API",
    feat4_desc: "Zero migration effort: Compatible with official OpenAI SDKs, LangChain, AutoGPT, and LiteLLM. Just update your base URL and API key.",
    feat5_title: "One-Click Provider Agent",
    feat5_desc: "Turn idle gaming PCs, workstations, and mining rigs into revenue streams with our native, auto-configuring installers for Windows and Linux.",
    feat6_title: "Cryptographic Attestation & Ledger",
    feat6_desc: "Every inference execution is verified with Ed25519 signatures. Our tamper-proof double-entry ledger guarantees transparent accounting and automated payouts.",

    // Pricing / Calculator Section
    calc_tag: "TRANSPARENT PRICING",
    calc_title: "Calculate Your Savings & Provider Revenue",
    calc_sub: "Save up to 80% compared to traditional cloud hyperscalers, or turn your compute hardware into a predictable monthly revenue stream.",
    tab_developer: "👨‍💻 Developers: Cost Savings Calculator",
    tab_provider: "⚡ Providers: Earnings Calculator",
    lbl_monthly_tokens: "Monthly Inference Volume (Million Tokens)",
    lbl_model_tier: "Model Size / Class",
    lbl_computemesh_cost: "Estimated ComputeMesh Cost",
    lbl_cloud_cost: "Traditional Cloud Cost:",
    lbl_your_savings: "Save up to 80% on AI compute costs",
    lbl_gpu_setup: "Hardware Setup / GPU Tier",
    lbl_hours_online: "Daily Online Time",
    lbl_est_earnings: "Estimated Monthly Revenue (Model Calculation)",
    lbl_payout_note: "Note: The calculator provides an estimated yield based on network load. Fleet Cockpit payouts are 100% backed by real customer inference jobs settled in the immutable double-entry ledger (no mock balances; payouts from $25.00 / 25.00 € via Stripe Connect).",
    lbl_provider_threshold_info: "💡 <strong>Automated Payouts:</strong> Hardware providers receive 75% of customer revenue. Earnings are credited directly to your account ledger and paid out automatically.",
    commercial_plans_title: "Custom Enterprise Solutions",
    commercial_plans_desc: "Need dedicated private GPU clusters, guaranteed enterprise SLAs, custom model fine-tuning endpoints, or on-premise deployments? Our team is here to help.",
    btn_contact_sales: "Contact Enterprise Sales",

    // Downloads Section
    dl_meta_title: "Downloads & Software Hub — ComputeMesh",
    dl_tag: "SOFTWARE & ECOSYSTEM DOWNLOADS",
    dl_title: "Start Earning with Your Hardware & Deploy Autonomous AI",
    dl_sub: "Download native client agents for ComputeMesh GPU nodes and the autonomous LocalCode AI IDE with mobile remote companion.",
    dl_win_title: "Windows Provider Agent",
    dl_win_desc: "Full background service (SCM) with system tray launcher, browser cockpit management, automatic GPU recognition, and token metering.",
    dl_win_btn: "Download ComputeMesh (.exe)",
    dl_win_status: "v1.2.195 • 64-bit",
    dl_win_feature_cuda: "NVIDIA CUDA & AMD ROCm/Vulkan support",
    dl_win_feature_webui: "Built-in WebUI AI Studio server (port 8080)",
    dl_win_feature_lan: "Zero-config LAN autodiscovery (UDP 13379)",
    dl_win_platforms: "Windows 10 / 11 (x64) • Signed & verified",
    dl_android_title: "Android Mobile Node & AI",
    dl_android_desc: "100% on-device private inference with MiniCPM5-2B, Direct-LAN P2P, and battery-safe background edge node service.",
    dl_android_btn: "Download for Android (.apk)",
    dl_android_status: "v1.2.195 • Production signed",
    dl_android_feature_webui: "Embedded mobile AI Studio WebUI",
    dl_android_feature_lan: "Direct connection to the private LAN mesh",
    dl_android_feature_signed: "Officially signed release build",
    dl_android_store_btn: "Open Google Play Store ↗",
    dl_linux_title: "Linux Daemon & Tray Installer",
    dl_linux_desc: "Systemd background service with optional system tray launcher, GPU auto-detection, and browser cockpit for Ubuntu, Debian, and HiveOS.",
    dl_linux_cmd_hint: "Inspect the installer script first, then execute it explicitly. No blind curl | bash.",
    dl_linux_status: "Linux / HiveOS • Headless & Tray",
    dl_linux_btn: "View installer script",
    dl_linux_platforms: "Ubuntu 22.04 / 24.04 LTS • Debian 12 / 13 • HiveOS",
    dl_rig_status: "Debian 13 Live • Bare-Metal",
    dl_rig_title: "Mining Rig Appliance (NodeOS)",
    dl_rig_desc: "Dedicated bootable bare-metal Linux OS for multi-GPU mining rigs (4–12 GPUs) with zero-config setup, web cockpit, and 1-click SSD cloning.",
    dl_rig_feature_boot: "Boot directly from USB or 1-click mirror to internal SSD",
    dl_rig_feature_gpus: "Optimized for 4–12 GPUs (AMD ROCm/Vulkan & NVIDIA CUDA)",
    dl_rig_feature_verify: "Cryptographically signed images & live runtime archive",
    dl_rig_iso_btn: "Download Bootable ISO (.iso)",
    dl_rig_img_btn: "Download Flash Image (.img.xz)",
    dl_rig_tar_btn: "Download Linux Package (.tar.gz)",
    dl_rig_runtime_btn: "NodeOS Runtime Package (.tar.gz)",
    dl_rig_guide_btn: "NodeOS Setup Guide ↗",
    dl_rig_platforms: "x86_64 UEFI / BIOS • 4–12 GPUs • SHA-256 signed",
    dl_localcode_title: "LocalCode Autonomous AI IDE & Remote",
    dl_localcode_desc: "Autonomous local AI coding engine with seamless Ollama & ComputeMesh integration, desktop UI, and Android remote companion.",
    dl_localcode_win_btn: "Download for Windows (.exe)",
    dl_localcode_apk_btn: "Android Remote Companion (.apk)",
    dl_localcode_vsix_btn: "VS Code & IDE Extension (.vsix)",
    dl_qr_scan_title: "Scan with Phone Camera:",
    dl_qr_scan_sub: "Scan directly for <strong>instant download & installation</strong>",
    dl_security_title: "Cryptographic signing & hash verification",
    dl_security_desc: "All official binaries are signed with the private InetConnector master release key. Verify every download using the provided SHA-256 checksums and the `ComputeMesh-Android.json` manifests.",
    footer_github: "GitHub repositories",
    nav_app_github: "GitHub Ecosystem",
    nav_app_github_sub: "Open Source, Python SDK, ControlPlane & Tools",
    modal_reg_title: "🚀 ComputeMesh API Access",
    market_loading: "Loading live nodes from the gateway...",
    opt_country_de: "🇩🇪 Germany (DE)",
    opt_country_at: "🇦🇹 Austria (AT)",
    opt_country_ch: "🇨🇭 Switzerland (CH)",
    opt_country_fr: "🇫🇷 France (FR)",
    opt_country_nl: "🇳🇱 Netherlands (NL)",
    opt_country_other: "🌍 Other EU/EEA Country",
    agent_service_title: "Background Service / Runner",
    agent_service_checking: "Checking...",
    agent_service_platform: "Platform:",
    agent_service_mode: "Operating Mode:",
    agent_service_name: "System Service:",
    agent_service_port: "Dashboard Port:",
    agent_service_restart: "↻ Restart",
    agent_service_status_btn: "⚡ Status",
    agent_settings_title: "Settings & Project Directory",
    agent_settings_base_dir_title: "Default Projects Directory (Host Base Path)",
    agent_settings_base_dir_hint: "New projects are stored here and existing repositories are automatically discovered.",
    agent_settings_quick_pick: "Quick select:",
    agent_settings_model_title: "Default Inference Model",
    agent_settings_model_hint: "Primary model for code analysis, refactoring and terminal commands.",
    agent_settings_policy_title: "Execution & Approval Policy",
    agent_settings_policy_hint: "How the local agent executes file changes and terminal commands.",
    agent_settings_policy_interactive: "Approve for me (Interactive confirmation)",
    agent_settings_policy_autonomous: "Execute automatically (Autonomous mode)",
    agent_settings_policy_readonly: "Read-only access (No write actions)",
    agent_settings_endpoint_title: "Local Inference Host / Ollama URL",
    agent_settings_endpoint_hint: "Endpoint of the local LLM engine on this node.",
    agent_settings_owner_key_title: "Fleet Owner Key",
    agent_settings_owner_key_hint: "Authentication token linking this node to your decentralized fleet.",
    agent_settings_git_init: "Initialize new projects with Git (git init)",
    agent_settings_readme_init: "Generate initial README.md in new project folders",
    agent_settings_save_btn: "Save Settings",
    agent_settings_cancel_btn: "Cancel",
    agent_settings_open_btn: "Settings",
    agent_settings_adjust_path: "Adjust base path",
    agent_ctx_open_project: "Open as Active Project",
    agent_ctx_show_details: "Show Details & Path",
    agent_ctx_copy_path: "Copy Folder Path",
    agent_ctx_unregister: "Remove from Workspace List",
    agent_ctx_delete_physical: "Delete Physically from Disk",
    agent_modal_register_title: "Create / Register Local Project on Node",
    agent_auth_subtitle: "Secure fleet access & remote control for your nodes (e.g. Mifcom-S)",
    agent_auth_tab_passkey: "Passkey / Biometrics",
    agent_auth_tab_key: "Fleet Owner Key",
    agent_auth_passkey_desc: "Sign in securely with Face ID, Touch ID, Windows Hello, or Android biometrics to work directly on your hardware.",
    agent_auth_key_desc: "Enter your personal Fleet Owner Key to establish a direct connection to your machine.",
    agent_btn_login_passkey: "Sign in with Passkey",
    agent_btn_unlock_fleet: "Unlock Workspace",
    agent_link_register_passkey: "Register Passkey on Fleet Cockpit ↗",
    agent_btn_logout: "Sign Out",

    // Agent Workspace Navigation & UI
    agent_nav_node_dashboard: "Node Dashboard",
    agent_nav_node_dashboard_title: "Local Node Dashboard",
    agent_nav_chat_studio: "Chat Studio",
    agent_nav_chat_studio_title: "Local Chat Studio",
    agent_nav_fleet_cockpit: "Fleet Cockpit ↗",
    agent_nav_fleet_cockpit_title: "Open fleet cockpit online",
    agent_nav_settings: "Settings",
    agent_nav_settings_title: "Base settings & project directory",
    agent_select_project: "Select project",
    agent_btn_new_chat: "New Chat / Task",
    agent_sidebar_local_workspaces: "Local Workspaces",
    agent_btn_add_project: "+ Add",
    agent_btn_add_project_title: "Add project directory on node",
    agent_ph_search_project: "Search project...",
    agent_notice_loading_workspaces: "Loading workspaces from node...",
    agent_sidebar_sessions: "Sessions",
    agent_no_sessions: "No sessions",
    agent_node_ready: "Connected • Ready",
    agent_session_new_chat: "New Chat",
    agent_menu_rename_session: "Rename session",
    agent_menu_archive_session: "Archive",
    agent_menu_delete_session: "Delete session",
    agent_hero_title: "Work with AI Agent on your Hardware",
    agent_hero_desc: "Connected to your fleet node. Select a local project from the sidebar or start a task directly.",
    agent_chip_git_status: "📊 Check Git status",
    agent_chip_run_tests: "🧪 Run local tests",
    agent_chip_analyze_code: "🔍 Analyze code",
    agent_composer_placeholder: "Enter instructions for the local agent... (Enter to send, Shift+Enter for new line)",
    agent_policy_interactive_short: "Approve for me",
    agent_policy_interactive: "🛡️ Approve for me (Interactive)",
    agent_policy_autonomous: "⚡ Run automatically (Autonomous)",
    agent_policy_readonly: "🔒 Read-only access (Read-Only)",
    agent_right_rail_title: "⚙️ Hardware & Context",
    agent_right_no_project: "No project selected",
    agent_btn_view_changes: "View changes",
    agent_right_inference_hw: "Inference Hardware",
    agent_modal_register_desc: "Enter a project name or absolute path. If the directory does not exist yet, the project folder will be created locally on your machine, initialized with README.md and Git.",
    agent_modal_target_dir: "Target directory:",
    agent_modal_register_ph: "e.g. MyNewProject or C:\\Projects\\MyNewProject",
    agent_modal_name_ph: "Optional display name (Default: folder name)",
    agent_btn_create_project: "Create & register project",
    agent_btn_cancel: "Cancel",
    agent_btn_close: "Close",
    agent_details_modal_title: "Project Details",
    agent_delete_modal_title: "⚠️ Delete physical directory",
    agent_delete_modal_warning: "WARNING: This action permanently deletes the folder and all files inside it from disk!",
    agent_delete_modal_confirm_prompt: "To confirm, please type the exact name of the project:",
    agent_delete_modal_confirm_ph: "Enter exact project name",
    agent_btn_delete_permanently: "Permanently delete",
    agent_diff_modal_title: "Project Changes & Git Diffs",
    agent_diff_clean_notice: "Working directory is clean. No uncommitted changes on this branch.",

    // Billing Pages
    billing_cancel_title: "Payment cancelled",
    billing_cancel_desc: "No payment was completed. Your compute-credit balance was not changed. You can return to the portal and try again whenever you are ready.",
    billing_btn_return: "Return to ComputeMesh",
    billing_success_title: "Payment received",
    billing_success_desc: "Stripe has returned successfully. Your compute credits are added after the signed payment confirmation is processed. This can take a moment.",

    // Compare Pages
    compare_back_link: "← Back to Overview",
    compare_tag: "DIRECT INFRASTRUCTURE COMPARISON",
    compare_th_criterion: "Criterion",
    compare_th_cm: "ComputeMesh (Decentralized)",
    compare_crit_price: "Price / 1M Tokens (70B LLM)",
    compare_crit_storage: "Data Storage / Logs",
    compare_crit_setup: "Setup & Integration",
    compare_crit_arch: "Architecture & Sovereignty",
    compare_val_dist_mesh: "Distributed elastic GPU mesh",
    compare_val_std_cuda: "Standard CUDA / Open Compute Nodes",
    compare_val_open_catalog: "Full Open-Source Model Catalog",
    compare_val_decentral_safe: "100% Decentralized & Fault-tolerant",
    compare_cta_title: "Switch to ComputeMesh now and save up to 70%",
    compare_cta_sub: "Full OpenAI API compatibility. Simply replace the endpoint URL.",
    compare_cta_btn: "Test now for free",
    compare_groq_title: "ComputeMesh vs. Groq",
    compare_groq_desc: "ComputeMesh offers unlimited context windows, unrestricted model choice, and a global GPU mesh without proprietary hardware restrictions.",
    compare_groq_th_groq: "Groq (Hyperscaler)",
    compare_groq_val_limits: "High rate limits (Tier Limits)",
    compare_groq_val_lpu: "Proprietary LPU Architecture",
    compare_groq_val_limited_models: "Limited model selection",
    compare_groq_val_cloud_silo: "Centralized Cloud Silo",
    compare_bedrock_title: "ComputeMesh vs. AWS Bedrock",
    compare_bedrock_desc: "ComputeMesh provides pay-per-token decentralized compute with zero enterprise lock-in and direct open-source model execution.",
    compare_bedrock_th_aws: "AWS Bedrock (Hyperscaler)",
    compare_bedrock_val_enterprise_pricing: "Enterprise markups & committed spend",
    compare_bedrock_val_retention: "Private processing (GDPR compliant)",
    compare_bedrock_val_cloud_logs: "Cloud logging & centralized storage",
    compare_bedrock_val_instant_key: "Instant API key, Drop-in OpenAI URL",
    compare_bedrock_val_locked_data: "AWS ecosystem data lock-in",
    compare_bedrock_val_complex_iam: "Complex IAM & provisioning overhead",
    compare_bedrock_val_monopoly_cloud: "Monopolistic Cloud Silo",
    compare_together_title: "ComputeMesh vs. Together AI",
    compare_together_desc: "ComputeMesh connects decentralized edge GPUs with genuine peer-to-peer execution, lowering cost while increasing resilience.",
    compare_together_th_together: "Together AI (Centralized Cloud)",
    compare_together_val_central_cluster: "Centralized datacenter clusters",
    compare_together_val_distributed: "Distributed edge and datacenter nodes",
    compare_together_val_central_us: "Centralized US servers",
    compare_together_val_payg: "Pay-as-you-go, micro-billing",
    compare_together_val_monthly_quota: "Monthly minimum commitments",
    compare_together_val_limited_hardware: "Single provider hardware dependencies",
    compare_together_val_standard_pricing: "Standard cloud markup",
    compare_together_val_datacenter_silo: "Single point of failure datacenter",

    // Model Profile Pages
    models_back_link: "← To Live Model Catalog",
    models_tag: "MODEL PROFILE",
    models_unlinked_notice: "This model profile is currently not bound to an available gateway model. Availability and pricing can be verified in the live catalog.",
    models_btn_view_available: "View available models",

    // Fleet Cockpit Extended i18n
    fleet_suspension_title: "FLEET ADMINISTRATIVELY SUSPENDED / LOCKED",
    fleet_suspension_badge: "PERMANENTLY LOCKED",
    fleet_suspension_desc: "This fleet was locked by the master administrator.",
    fleet_suspension_impact: "Impact: All inference pipelines, API keys, provider node heartbeats and tunnels of this fleet are blocked (HTTP 403 Forbidden). For clarification, please contact",
    fleet_payouts_title: "💳 Earnings & Stripe Connect Payouts",
    fleet_payouts_loading_status: "⚪ Loading Stripe status...",
    fleet_payouts_desc: "Earn 75% of all inference fees executed on your provided GPU servers. Payouts are transferred automatically or on demand via Stripe Express securely directly to your bank account.",
    fleet_payouts_actual_balance: "Actual Ledger Balance",
    fleet_payouts_ledger_sub: "🔒 100% verified double-entry ledger (no fictitious numbers)",
    fleet_payouts_threshold: "Payout Threshold",
    fleet_payouts_threshold_sub: "Minimum amount for instant or batch payout",
    fleet_payouts_method: "Payout Method",
    fleet_payouts_method_sub: "Direct transfer to your bank account",
    fleet_payouts_stripe_mgmt: "⚡ Stripe Express Account Management",
    fleet_payouts_btn_onboard: "🚀 Setup Stripe Express payout (deposit IBAN)",
    fleet_payouts_btn_check_status: "🔄 Check status",
    fleet_payouts_btn_withdraw: "💸 Request instant payout",
    fleet_payouts_history_title: "📜 Payout History",
    fleet_payouts_th_id: "Payout ID",
    fleet_payouts_th_amount: "Amount",
    fleet_payouts_th_status: "Status",
    fleet_payouts_th_stripe_id: "Stripe Transfer ID",
    fleet_payouts_th_date: "Date",
    fleet_payouts_history_loading: "Loading payout history...",
    fleet_pair_phone_title: "1-Click Smartphone Fleet Pairing",
    fleet_pair_phone_desc: "Scan this barcode directly with the ComputeMesh Android App on your smartphone. Your phone will be paired immediately with your fleet without manual password entry!",
    fleet_pair_btn_download_apk: "📥 Download Android APK",
    fleet_pair_btn_refresh_qr: "🔄 Refresh QR",
    fleet_pair_scan_hint: "📷 Scan inside Android app",
    fleet_api_title: "OpenAI-compatible Web API & Ollama Dev Pool",
    fleet_api_badge: "100% Self-Compute (0% Fee) + Mesh Monetization",
    fleet_api_self_title: "100% Free Self-Compute (0% Fee)",
    fleet_api_self_desc: "All API calls with your Owner Key run as Provider Self-Compute without fees directly via your own hardware.",
    fleet_api_mesh_monetize_title: "Automatic Mesh Monetization on Idle",
    fleet_api_mesh_monetize_desc: "Whenever your GPU is idle, the network provides unused VRAM to paying customers. You receive 75% net payout in real time.",
    fleet_api_tool_compat_title: "Universal Tool Compatibility",
    fleet_api_tool_compat_desc: "Drop-in replacement for OpenAI in Cursor, VS Code, LocalCode, Cline, Python, TypeScript, LangChain, and the Ollama CLI.",
    fleet_api_connection_details: "Your Personal API Connection Details",
    fleet_api_gateway_online: "🟢 Inference Gateway Online",
    fleet_api_key_label: "Your API / Owner Key (Free for you):",
    fleet_api_code_integrations: "1-Click Code Integrations (OpenAI compatible)",
    fleet_scripts_title: "Preconfigured Start & Reset Scripts (Local GPU Monetization)",
    fleet_scripts_desc: "The scripts automatically include your personal Owner Key and connect your Ollama service directly to your fleet.",
    fleet_script_win_launcher: "1-Click Start with Mesh-Pool & Tray Daemon",
    fleet_script_linux_daemon: "Automatic background daemon for servers",
    fleet_script_android_desc: "On-Device MiniCPM5-2B AI, LAN Discovery & Battery Guard",
    fleet_script_win_reset: "Resets Ollama to default standalone (127.0.0.1)",
    fleet_script_linux_reset: "Removes mesh variables & starts standalone",
    fleet_script_terminal_title: "⚡ Run directly via terminal (cURL & PowerShell)",
    fleet_mcp_title: "Model Context Protocol (MCP) & Live Agent Engine",
    fleet_mcp_badge: "🟢 MCP Subsystem Active",
    fleet_mcp_desc: "With the Model Context Protocol (MCP), your private GPU fleet becomes a dynamic AI agent. When you execute requests with your Owner Key, the model can access external data in real time or invoke custom MCP servers.",
    fleet_mcp_tools_active: "tools active for this fleet",
    fleet_mcp_btn_enable_all: "✅ Enable all",
    fleet_mcp_btn_disable_all: "❌ Disable all",
    fleet_mcp_saved_per_fleet: "Saved per fleet",
    fleet_killswitch_title: "ComputeMesh Fleet Emergency Cutoff & Isolation Subsystem",
    fleet_killswitch_sub: "Independent, physically isolated emergency cutoff and positive authorization subsystem with multi-tenant isolation (Fail-Closed default state).",
    fleet_killswitch_status_ready: "🟢 Fleet Status: READY & ACTIVE",
    fleet_killswitch_card_title: "Authorization Protection & Fleet Isolation (Zero Global Impact Guarantee)",
    fleet_killswitch_action_title: "⚠️ FLEET EMERGENCY CUTOFF (ISOLATED STOP OF ALL OWN NODES)",
    fleet_killswitch_action_desc: "Clicking Emergency Cutoff immediately revokes all cryptographic execution leases of your fleet, terminates inference processes on your nodes, and disconnects local tunnels. Other fleets in the mesh remain completely unaffected.",
    fleet_killswitch_btn_stop: "🛑 STOP MY FLEET (FLEET EMERGENCY CUTOFF)",
    fleet_killswitch_btn_reset: "▶️ Release fleet (Reset)",
    fleet_killswitch_btn_renew: "🔄 Check / renew lease",
    fleet_master_title: "Master Administrator Center",
    fleet_master_sub: "Exclusive administration and security tools for the platform owner (inetconnector / Stripe account holder).",
    fleet_master_locked: "🔒 LOCKED (Master Key Required)",
    fleet_master_enter_key: "Enter Master Admin Key",
    fleet_master_btn_unlock: "🔓 Unlock Center",
    fleet_master_suspend_fleet: "Permanently suspend / deactivate single fleet",
    fleet_master_suspend_btn: "🚫 Suspend fleet now",
    fleet_master_suspended_list: "Currently Suspended Fleets",
    fleet_master_btn_logout: "🔒 Lock Master Center (Logout)",

    // API Section
    api_tag: "DEVELOPER INTEGRATION",
    api_title: "Two Lines of Code. Zero Migration Overhead.",
    api_sub: "Use your existing OpenAI client libraries without rewriting your application. Simply swap the base URL and authenticate with your ComputeMesh API key.",

    // Modals
    modal_title: "Get Started with ComputeMesh",
    modal_sub: "Create your API key in seconds for high-speed AI inference or connect your hardware.",
    modal_role_lbl: "Account Type:",
    role_consumer: "Developer API (Run AI Inference)",
    role_provider: "Hardware Provider (Monetize GPUs)",
    modal_email_lbl: "Business Email Address",
    modal_country_lbl: "Operating Country (EEA Region)",
    modal_country_select: "Select Country…",
    modal_wallet_lbl: "Payout Destination / Wallet (Optional)",
    modal_wallet_placeholder: "0x... (EVM / Polygon / Arbitrum)",
    modal_wallet_help: "For automated provider earnings payouts via crypto or Stripe Connect.",
    modal_submit_btn: "🚀 Generate API Key",
    modal_key_result_lbl: "Your Personal API Key:",
    modal_copy_btn: "Copy Key",
    compliance_combined: "I agree to the <a href=\"/terms\" target=\"_blank\" rel=\"noopener\">Terms of Service v2.1</a> & <a href=\"/privacy\" target=\"_blank\" rel=\"noopener\">Privacy Policy</a> and confirm business (B2B) use.",
    topup_modal_title: "💳 Top Up Compute Credits",
    topup_modal_sub: "Add inference credits securely via Stripe Checkout. Credits never expire and are billed per actual token generated.",
    topup_key_lbl: "Your API Key:",
    topup_select_amount_lbl: "Select deposit amount:",
    btn_topup_proceed: "Proceed to Secure Checkout →",
    conv_tag: "Start Building",
    conv_title: "Ready to Accelerate Your AI Workloads?",
    conv_sub: "Get your API key today or join our growing network of global GPU providers.",
    conv_opt1_badge: "Developer",
    conv_opt1_title: "🔑 Instant API Access",
    conv_opt1_desc: "Start inferencing with high-throughput open-source models in under 60 seconds.",
    conv_opt1_btn: "Get Free API Key →",
    conv_opt2_badge: "Hardware Provider",
    conv_opt2_title: "⚡ Monetize Compute",
    conv_opt2_desc: "Connect your GPUs and earn passive income with automatic weekly payouts.",
    conv_opt2_btn: "Register GPU Node",
    conv_opt2_dl: "View Downloads",

    // Documentation Page (docs.html)
    docs_page_tag: "DEVELOPER GUIDE",
    docs_main_title: "ComputeMesh Architecture & Integration Guide",
    docs_main_sub: "Comprehensive guide to integrating the OpenAI-compatible gateway, setting up distributed GPU nodes, and optimizing inference workloads.",
    docs_readiness_alert: "<strong style=\"color: var(--text-main);\">Live Mesh Gateway:</strong> ComputeMesh provides high-speed, cryptographically verified AI inference. Point your OpenAI SDK or LangChain client directly to our gateway endpoint.",
    docs_toc_title: "Table of Contents",
    docs_toc_1: "1. Quickstart & OpenAI API",
    docs_toc_2: "2. Distributed Mesh Architecture",
    docs_toc_3: "3. Pipeline Layer Sharding",
    docs_toc_4: "4. Provider Node Setup",
    docs_toc_5: "5. Multi-GPU Mining Rig OS",
    docs_toc_6: "6. Ledger & Billing Mechanics",
    docs_sec1_h2: "1. OpenAI-Compatible API Quickstart",
    docs_sec1_p: "ComputeMesh implements a 100% OpenAI-compatible `/v1` REST API for chat completions and model discovery. Simply update `base_url` and use your ComputeMesh API key in any language SDK (Python, Node.js, Go, Rust, cURL).",
    docs_playground_h3: "⚡ Interactive Browser Playground",
    docs_playground_badge: "Live Streaming",
    docs_playground_send: "▶ Run Inference",
    playground_send: "▶ Run Inference",
    docs_playground_ph: "Enter your prompt here...",
    docs_terminal_title: "Gateway Response Terminal",
    docs_terminal_ready: "Connected",
    docs_terminal_init: "Click \"Run Inference\" to stream live tokens directly from the mesh.",
    docs_sec2_h2: "2. Distributed Mesh Architecture",
    docs_sec2_p: "ComputeMesh connects independent GPU nodes into a unified, high-throughput compute fabric. Requests are routed dynamically based on live latency, available VRAM, and model availability.",
    docs_arch_flow_1: "Client request ➔ Public Gateway (mTLS & rate limits)",
    docs_arch_flow_2: "➔ Placement Engine selects optimal GPU nodes (latency & VRAM)",
    docs_arch_flow_3: "➔ Pipeline-sharded execution over high-speed wire",
    docs_arch_flow_4: "➔ Cryptographic execution attestation (Ed25519)",
    docs_arch_flow_5: "➔ Transparent accounting in the double-entry ledger",
    docs_sec3_h2: "3. Pipeline Layer-Sharding Technology",
    docs_sec3_p: "Our intelligent tensor-splitting engine partitions large parameter models across multiple GPUs with optimized peer-to-peer pipelining, allowing massive models to run smoothly across consumer hardware.",
    docs_sec4_h2: "4. Hardware Provider Node Setup",
    docs_sec4_p: "Join the mesh in minutes using our native provider daemon. Available for Windows (with desktop tray icon) and Linux (headless daemon and Docker containers).",
    docs_sec4_note: "All connections are end-to-end encrypted with mutual mTLS and Ed25519 node signatures.",
    docs_sec5_h2: "5. Mining Rig NodeOS Appliance & Setup Guide",
    docs_sec5_p: "NodeOS is a turnkey, bootable Linux operating system designed specifically for multi-GPU mining rigs (4 to 12 GPUs). It features automatic driver tuning (AMD ROCm/Vulkan & NVIDIA CUDA), real-time web dashboard, and zero-touch mesh connectivity.",
    docs_nodeos_guide_title: "Step-by-Step Installation Guide (USB to Internal HDD/SSD)",
    docs_nodeos_step1_title: "Download NodeOS Image",
    docs_nodeos_step1_desc: "Download the latest flashable image computemesh-nodeos-x86_64.img.xz (or .iso) from the Downloads section.",
    docs_nodeos_step2_title: "Flash USB Drive with BalenaEtcher",
    docs_nodeos_step2_desc: "Insert a USB flash drive (16 GB+) into your PC/Mac. Launch BalenaEtcher (or Rufus), select the downloaded .img.xz file, and click Flash!.",
    docs_nodeos_step3_title: "Boot Mining Rig from USB",
    docs_nodeos_step3_desc: "Plug the flashed USB stick into your mining rig and power it on. In the motherboard boot menu (typically F11, F12, or F8), select the USB drive as the boot device.",
    docs_nodeos_step4_title: "Open Web Dashboard in Browser",
    docs_nodeos_step4_desc: "NodeOS boots automatically. The connected monitor displays the node's local IP address (e.g. http://192.168.1.35:8080/). Open this URL in any web browser on your network.",
    docs_nodeos_step5_title: "1-Click Clone to Internal Miner HDD/SSD",
    docs_nodeos_step5_desc: "Scroll to 'Booted from USB: Mirror to Internal Drive', select your internal HDD/SSD, type ERASE AND CLONE, and start the clone. The system automatically mirrors the OS, repairs the GPT partition table, and installs the UEFI/GRUB bootloader.",
    docs_nodeos_step6_title: "Unplug USB & Autonomous Boot",
    docs_nodeos_step6_desc: "Once the clone reaches 100%, unplug the USB stick and reboot. The mining rig now boots permanently from internal storage and serves decentralized AI inference.",
    docs_sec6_h2: "6. Transparent Ledger & Automated Billing",
    docs_sec6_p: "Inference workloads and provider rewards are accounted for in an immutable, double-entry ledger. Hardware providers receive 75% of customer token fees. Payouts are strictly backed by real, verified ledger funds from executed customer jobs—no simulated or promo credits can ever be withdrawn. Automated Stripe Connect (SEPA/bank transfer) payouts start at $25.00 / 25.00 €.",
    docs_toc_7: "7. LAN Mesh & Economics",
    docs_sec7_h2: "7. Zero-Config LAN Mesh, Auto-Discovery & Economic Model",
    docs_sec7_p1: "ComputeMesh follows the <strong>Zero-Config Principle</strong>: By default, no Owner Key is configured. All nodes, smartphones, laptops, PCs, and mining rigs on the same local network (LAN/Wi-Fi) automatically discover each other via UDP port 13379 to form a private mesh.",
    docs_sec7_p2: "<strong>100% Free for Private Use:</strong> On the local LAN, there are 0.00 € fees and zero token charges. Prompts and inference tensors never leave your private local network.",
    docs_sec7_p3: "<strong>Real Revenue & 75% Payouts:</strong> To monetize your GPUs globally, configure your personal Owner Key. The system routes paying customer workloads to your hardware and credits 75% of all job revenues to your verified ledger. Payouts exclusively display real, settled funds backed by actual customer payments (automatic payouts from $25.00 / 25.00 € via Stripe Connect / SEPA).",

    // Status Page (status.html)
    status_main_h2: "System & Network Status",
    status_main_p: "Real-time telemetry, node availability, and operational health across the global ComputeMesh infrastructure.",
    status_reviewed_date: "All systems operational",
    status_tick1_val: "Operational",
    status_tick1_lbl: "Gateway & API Endpoints",
    status_tick2_val: "Operational",
    status_tick2_lbl: "Distributed GPU Mesh Fabric",
    status_tick3_val: "Live Telemetry",
    status_tick3_lbl: "Active Mesh Capacity",
    status_tick4_val: "Verified",
    status_tick4_lbl: "Ed25519 Execution Attestations",
    status_boundaries_h3: "Network Infrastructure Overview",
    status_card1_h4: "✅ Core Ingestion & Gateway",
    status_card1_p: "High-throughput OpenAI-compatible API gateway with edge load balancing, rate limiting, and mTLS verification.",
    status_card2_h4: "⚡ Distributed GPU Placement Engine",
    status_card2_p: "Latency-aware request placement matching workloads to optimal GPU node clusters in real time.",
    status_card3_h4: "🔒 Cryptographic Security & Isolation",
    status_card3_p: "Isolated execution sandboxes with zero prompt persistence, DPAPI node key protection, and cryptographic execution proofs.",
    status_card4_h4: "💳 Real-time Ledger & Settlement",
    status_card4_p: "High-precision micro-unit double-entry ledger supporting instant balance deductions and automated provider earnings distribution.",
    status_metrics_h3: "Live Infrastructure Metrics",
    status_metrics_p: "Telemetry data is updated in real time directly from active cluster nodes.",
    status_ledger_title: "Proof-of-Execution (PoE) Blockchain Explorer",
    status_ledger_badge: "● LIVE VERIFIED",
    status_ledger_desc: "Tamper-resistant Merkle blockchain for auditable verification of all autonomous tool and inference computations.",
    status_ledger_refresh: "Refresh",
    status_ledger_height: "Block height (head)",
    status_ledger_genesis: "Genesis to head",
    status_ledger_receipts: "PoE receipts",
    status_ledger_anchored: "Merkle-anchored",
    status_ledger_integrity: "Chain integrity",
    status_ledger_valid: "VALID ✓",
    status_ledger_corrupt: "CORRUPT ✗",
    status_ledger_continuity: "100% continuity",
    status_ledger_storage: "Storage size",
    status_ledger_compact_wal: "Ultra-compact WAL",
    status_ledger_verify_title: "🔍 Instant Merkle-proof receipt verification",
    status_ledger_verify_placeholder: "Enter receipt ID (e.g. poe_62fd7be09930f1d0)",
    status_ledger_verify_button: "Verify cryptographically",
    status_ledger_recent_blocks: "📦 Recently anchored blocks",
    status_ledger_loading_blocks: "Loading blockchain blocks...",
    status_ledger_no_blocks: "No blocks available.",
    status_tools_title: "🛠️ Autonomous & persistent custom dynamic tools",
    status_tools_active: "{count} tools active",
    status_tools_loading: "Loading custom tools...",
    status_tools_none: "No custom tools saved yet. Use <code>save_dynamic_tool</code> or the API.",
    status_block_receipts: "Receipt(s)",
    status_block_hash: "Hash:",
    status_block_merkle_root: "Merkle root:",
    status_block_node: "Node:",
    status_tool_calls: "Calls:",
    status_tool_avg: "Avg.",
    status_verify_pending: "Verifying Merkle proof on chain...",
    status_verify_success: "✅ <strong>CRYPTOGRAPHICALLY VERIFIED</strong><br>Receipt ID: {receipt}<br>Block: #{block} | Tool: {tool}<br>Duration: {elapsed}s | Node: {node}<br>Merkle-tree inclusion proof: BINDING & VALID ✓",
    status_verify_failed: "❌ Verification failed: {error}",
    status_verify_missing: "Receipt does not exist or the Merkle proof is invalid.",
    status_verify_fetch_error: "❌ Fetch error: {error}",

    // Benchmarks Page (benchmarks.html)
    bench_page_tag: "MEASUREMENT STATUS",
    bench_main_h1: "Benchmark status",
    bench_main_p: "Reproducible performance results are not yet published for the currently available models.",
    bench_method_title: "How results will be published",
    bench_method_p: "Each future result needs a model ID, quantization, hardware, runtime version, prompt set, sample size, and measurement date. Throughput and time to first token will be reported separately.",
    bench_no_data: "Until this evidence exists, we do not publish speed or price comparisons.",
    bench_status_link: "View live system status",
    bench_badges_intro: "These neutral badges link to product capabilities and live status, not unverified measurements.",
    bench_ttft_alert: "<strong style=\"color: var(--text-main);\">High-Throughput Streaming:</strong> ComputeMesh optimizes both Time-to-First-Token (TTFT) and sustained token generation speed across distributed node clusters.",
    bench_th_evidence: "Configuration",
    bench_th_hw: "Hardware Topology",
    bench_th_model: "Model Architecture",
    bench_th_prefill: "Time to First Token",
    bench_th_decode: "Generation Speed",
    bench_th_interp: "Performance Tier",
    bench_row1_title: "Single-Node High-Speed Inference",
    bench_row1_hw: "NVIDIA RTX 4090 / 3080 GPU, CUDA 12",
    bench_row1_model: "Llama 3.1 8B (Q4_K_M)",
    bench_row1_interp: "Ultra-Fast Edge Inference",
    bench_row2_title: "CPU & Edge Baseline",
    bench_row2_hw: "Server CPU Architecture (x86_64)",
    bench_row2_model: "Qwen 2.5 7B (Q4_K_M)",
    bench_row2_interp: "Reliable Fallback Compute",
    bench_row3_title: "Distributed Pipeline Sharding",
    bench_row3_hw: "Multi-Node Mesh Cluster",
    bench_row3_model: "Llama 3.1 70B (Pipeline Split)",
    bench_row3_prefill: "< 120 ms",
    bench_row3_decode: "45+ tok/s",
    bench_row3_interp: "Enterprise Distributed Scale",
    bench_net_h3: "Network Routing & Throughput",
    bench_net_p: "Our low-overhead binary RPC wire protocol and optimized tensor streaming ensure that distributed inference runs with minimal communication latency.",
    bench_repro_h3: "Reproducible Benchmarks",
    bench_repro_p: "All benchmark figures reflect real-world execution metrics captured on active mesh nodes with standardized prompt lengths.",

    // Contact Page (contact.html)
    contact_tag: "GET IN TOUCH",
    contact_title: "Enterprise & Developer Support",
    contact_sub: "Have questions about integrating the ComputeMesh API, running a high-yield provider node, or deploying private compute clusters?",
    contact_name_lbl: "Your Name / Company",
    contact_topic_lbl: "Topic",
    contact_msg_lbl: "Message",
    contact_send_btn: "Send Message",
    contact_sending: "Sending message...",
    contact_opt_provider: "Hardware Provider & Mining Rig Setup",
    contact_opt_developer: "Developer API & Platform Integration",
    contact_opt_billing: "Billing & Enterprise Invoicing",
    contact_opt_enterprise: "Custom Enterprise GPU Clusters & SLAs",
    contact_success: "✓ Thank you! Your message has been received. Our engineering team will respond within 24 hours.",
    contact_err_generic: "Failed to send message. Please try again later or email mesh@inetconnector.com directly.",

    // Security & GDPR Page (security.html)
    sec_page_tag: "ENTERPRISE COMPLIANCE & CRYPTOGRAPHY",
    sec_main_title: "Security & <span class=\"gradient-emerald\">GDPR Architecture</span>",
    sec_main_sub: "ComputeMesh was engineered under the strict principle of <strong>confidential RAM-only streaming (Privacy by Design under Art. 25 GDPR)</strong>. Input prompts and generated responses are encrypted via TLS 1.3 in transit and are not stored persistently on disk during normal operation.",
    sec_pill_1_title: "TLS 1.3 & Forward Secrecy",
    sec_pill_1_desc: "End-to-end encryption via <strong>TLS 1.3 with Perfect Forward Secrecy (PFS)</strong>. An ephemeral single-use session key is generated for every inference request. Retroactive interception or decryption is mathematically impossible.",
    sec_pill_2_title: "Encrypted RAM & Zero-Retention",
    sec_pill_2_desc: "Prompts are held exclusively in volatile RAM inside <strong>ephemeral AES-256-GCM memory envelopes</strong> with OS page locking (<code>mlock</code>) and immediate <code>SecureZeroMemory</code> bitwise wiping upon completion.",
    sec_pill_3_title: "Zero Model Training",
    sec_pill_3_desc: "Neither your prompts nor AI outputs are ever used to train, retrain, or fine-tune models. Your data and intellectual property remain 100% yours.",
    sec_sec1_title: "<span>🔒</span> 1. Protection Against Eavesdropping & Interception (Transport Encryption)",
    sec_sec1_intro: "All communication between your client applications (OpenAI SDK, LangChain, Python, Browser) and our gateway is enforced using state-of-the-art cryptographic cipher suites:",
    sec_sec1_li1: "<strong>TLS 1.3 & Elliptic Curves:</strong> Key exchange via X25519 with authenticated AES-256-GCM and ChaCha20-Poly1305 ciphers.",
    sec_sec1_li2: "<strong>Perfect Forward Secrecy (PFS):</strong> Even in the theoretical future event of primary certificate compromise, past captured traffic can never be decrypted.",
    sec_sec1_li3: "<strong>HSTS Preload:</strong> Strict Transport Security enforced across all subdomains (2-year preload cache), preventing downgrade or man-in-the-middle attacks.",
    sec_sec1_li4: "<strong>RAM-Only Reverse Proxy Streaming:</strong> Nginx directive <code>proxy_max_temp_file_size 0;</code> guarantees that request/response streams never buffer to disk.",
    sec_sec2_title: "<span>⚡</span> 2. Volatile RAM Processing & Storage Limitation (Art. 5 GDPR)",
    sec_sec2_intro: "Our gateway architecture (<code>computemesh-gateway</code>) is explicitly implemented at source code level to eliminate prompt payload logging:",
    sec_sec2_li1: "<strong>No Database Logging of Text:</strong> The billing ledger exclusively tracks anonymous numerical counters (e.g. <code>Prompt: 45 Tokens</code>, <code>Completion: 128 Tokens</code>, <code>Cost: $0.0001</code>) — never your raw text.",
    sec_sec2_li2: "<strong>Instant Purge:</strong> As soon as the final token chunk is transmitted via Server-Sent Events (SSE) (<code>data: [DONE]</code>), all buffer memory is immediately freed.",
    sec_sec3_title: "<span>🧩</span> 3. Blinded Split-Inference, mTLS & Hardware Attestation",
    sec_sec3_intro: "Communication between the central orchestrator and distributed GPU nodes is strictly isolated via mutual mTLS, node keys (Ed25519), and orthogonal tensor blinding:",
    sec_sec3_li1: "<strong>Blinded Split-Inference:</strong> Layer-0 embeddings are mathematically blinded ($h' = h \\cdot R$) before dispatching to worker nodes. Remote nodes process pure numerical tensors without access to vocabulary or plain text.",
    sec_sec3_li2: "<strong>Confidential Computing (TEE):</strong> For highly confidential enterprise jobs, ComputeMesh supports hardware attestation (AMD SEV-SNP / Intel TDX), ensuring computation occurs inside encrypted hardware enclaves.",
    sec_sec3_li3: "<strong>Fail-Closed Routing:</strong> Workloads marked for strict confidentiality are never silently downgraded to untrusted nodes.",
    sec_sec4_title: "<span>📋</span> 4. EU GDPR Compliance Matrix",
    sec_tbl_col1: "GDPR Article",
    sec_tbl_col2: "Legal Requirement",
    sec_tbl_col3: "ComputeMesh Technical Implementation",
    sec_tbl_r1_req: "Data Minimization",
    sec_tbl_r1_impl: "No tracking pixels, no advertising cookies, zero persistent storage of prompt payloads.",
    sec_tbl_r2_req: "Storage Limitation",
    sec_tbl_r2_impl: "Zero-Disk-Retention: Prompts exist solely for milliseconds in volatile RAM.",
    sec_tbl_r3_req: "Integrity & Confidentiality",
    sec_tbl_r3_impl: "TLS 1.3 with PFS, node-bound mTLS, AES-256-GCM encrypted vault, systemd sandboxing.",
    sec_tbl_r4_req: "Privacy by Design & Default",
    sec_tbl_r4_impl: "Architectural decoupling of billing metrics and inference payload; fail-closed security logic.",
    sec_tbl_r5_req: "Data Processing Agreement (DPA)",
    sec_tbl_r5_impl: "Standard Art. 28 GDPR DPA agreement available for all B2B business customers.",
    sec_tbl_r6_req: "Security of Processing",
    sec_tbl_r6_impl: "Multi-layer technical and organizational measures (TOMs) meeting state-of-the-art industry benchmarks.",
    sec_sec5_title: "<span>🏰</span> 5. Server Sandboxing & Payment Data Isolation",
    sec_sec5_li1: "<strong>Linux Systemd Sandboxing:</strong> Gateway daemon runs under Debian 13 with strict kernel restrictions (<code>ProtectSystem=strict</code>, <code>PrivateTmp=true</code>, <code>NoNewPrivileges=true</code>).",
    sec_sec5_li2: "<strong>Stripe PCI-DSS Level 1:</strong> Credit card and payment details are never processed or held by ComputeMesh servers, passing exclusively through Stripe.",
    sec_sec5_li3: "<strong>AES-256-GCM Secret Vault:</strong> Internal credentials and control secrets are secured within a hardened cryptographic vault.",
    sec_cta_title: "Ready for Maximum Security and Unmatched Performance?",
    sec_cta_sub: "Leverage our high-speed OpenAI-compatible API with full European GDPR data protection.",
    sec_cta_playground_btn: "⚡ Launch Live Playground",
    sec_cta_register_btn: "🚀 Generate API Key",

    // Zero-Config LAN Mesh & Economics (EN)
    nav_lan_mesh: "LAN Mesh & Economics",
    lan_eco_tag: "HYBRID MESH & ECONOMICS",
    lan_eco_title: "100% Free Private LAN Mesh & Global Miner Earnings",
    lan_eco_sub: "Zero configuration by default: Devices on the same network discover each other automatically and share GPU compute for free. Use an Owner Key only if you want to monetize your hardware globally and earn 75% of inference revenue.",
    lan_card1_tag: "DEFAULT: 100% FREE",
    lan_card1_title: "Private LAN Mesh (Zero-Config)",
    lan_card1_desc: "No Owner Key required (left blank). Android devices, laptops, PCs, and mining nodes on the same Wi-Fi/LAN find each other via UDP 13379. Zero cost, zero token charges, unlimited local inference.",
    lan_card2_tag: "FLEXIBLE: WAN PAIRING",
    lan_card2_title: "The Owner Key Principle",
    lan_card2_desc: "The Owner Key is your private security and payout key. You only need it for remote fleet control when traveling or for receiving your mining revenue. In your local LAN, it stays blank.",
    lan_card3_tag: "75% REVENUE SHARE",
    lan_card3_title: "Miner & Provider Earnings",
    lan_card3_desc: "Provide your GPU to the global ComputeMesh pool: 75% of all inference fees are credited directly to your provider ledger. Automatic SEPA payouts from 25 €/$ via Stripe Connect.",
    lan_tbl_title: "Comparison of the 3 Network Modes",
    lan_tbl_col_mode: "Mode",
    lan_tbl_col_key: "Owner Key Required?",
    lan_tbl_col_network: "Network / Routing",
    lan_tbl_col_cost: "User Costs",
    lan_tbl_col_earnings: "Provider Earnings",
    lan_tbl_col_privacy: "Privacy & Security",
    lan_tbl_r1_mode: "Mode 1: Private LAN Mesh (Default)",
    lan_tbl_r1_key: "❌ No (leave blank)",
    lan_tbl_r1_network: "Local Wi-Fi / Subnet (P2P UDP 13379)",
    lan_tbl_r1_cost: "0.00 € (100% Free, Unlimited)",
    lan_tbl_r1_earnings: "None (Self-use)",
    lan_tbl_r1_privacy: "100% local, never leaves your LAN",
    lan_tbl_r2_mode: "Mode 2: Private Remote Cloud",
    lan_tbl_r2_key: "🔑 Optional (own account key)",
    lan_tbl_r2_network: "Encrypted global WAN Gateway",
    lan_tbl_r2_cost: "Free for your own nodes",
    lan_tbl_r2_earnings: "None (Private cluster)",
    lan_tbl_r2_privacy: "End-to-End mTLS & Zero-Disk Retention",
    lan_tbl_r3_mode: "Mode 3: Public Compute Miner",
    lan_tbl_r3_key: "🔑 Yes (for payout mapping)",
    lan_tbl_r3_network: "Global ComputeMesh Inference Pool",
    lan_tbl_r3_cost: "Pay-as-you-go for external clients",
    lan_tbl_r3_earnings: "💰 75% of all job fees (Payout from 25 €/$)",
    lan_tbl_r3_privacy: "Sandboxed inference with attestation",

    // SEO B2B Homepage & Dedicated Landing Pages
    seo_h2_why_tag: "EUROPEAN AI SOVEREIGNTY",
    seo_h2_why: "Why ComputeMesh? GDPR Privacy Architecture & Zero-Disk-Retention in the EEA",
    seo_h2_why_sub: "European companies need fast open-source language models without US CLOUD Act exposure or persistent prompt logging. ComputeMesh combines Privacy-by-Design under Art. 25 GDPR with volatile RAM processing.",
    seo_why_card1_title: "EEA Data Residency & DPA Ready",
    seo_why_card1_desc: "Inference requests can be pinned to European Economic Area (EEA) nodes. For B2B production workloads, an Art. 28 GDPR Data Processing Agreement (DPA/AVV) template is included.",
    seo_why_card2_title: "Strict Zero-Disk-Retention",
    seo_why_card2_desc: "Prompts and completions stream exclusively in volatile memory (Nginx proxy_max_temp_file_size 0) and are never stored in databases or used for model training.",
    seo_why_card3_title: "EU AI Act Art. 5 & Art. 50 Controls",
    seo_why_card3_desc: "Built-in fail-closed prohibited-practice screening (Art. 5) and machine-readable cryptographic transparency headers (X-AI-Generated, X-AI-Output-Digest) per Art. 50.",
    seo_btn_openai_alt: "OpenAI Alternative & GDPR Guide →",

    seo_h2_api_tag: "DROP-IN DEVELOPER EXPERIENCE",
    seo_h2_api: "OpenAI- & Ollama-Compatible API: Integrate in 60 Seconds",
    seo_h2_api_sub: "Keep your existing Python, TypeScript, LangChain, LlamaIndex, or Ollama code. Replace only base_url and api_key to stream DeepSeek-R1, Llama 3.3, Qwen 2.5 Coder, and Mistral Large 2.",
    seo_api_feat1: "✓ Full Server-Sent Events (SSE) token streaming (/v1/chat/completions)",
    seo_api_feat2: "✓ Native Ollama REST compatibility (/api/chat & /api/generate)",
    seo_api_feat3: "✓ Transparent per-token micro-billing in a double-entry ledger",
    seo_btn_models_catalog: "Explore Open-Source LLM Catalog →",

    seo_h2_market_tag: "DECENTRALIZED GPU CLOUD",
    seo_h2_market: "GPU Marketplace: Rent Compute Power or Monetize Your Own GPUs",
    seo_h2_market_sub: "ComputeMesh connects verified European data centers, workstations, and multi-GPU rigs into one elastic inference fabric — cutting inference costs while rewarding hardware providers.",
    seo_market_consumer_title: "For Developers & Enterprises",
    seo_market_consumer_desc: "Scale open-weights LLM inference on demand without long-term GPU reservations, minimum commitments, or vendor lock-in.",
    seo_market_provider_title: "For Hardware Providers & Data Centers",
    seo_market_provider_desc: "Onboard Linux servers, Windows workstations, or dedicated Debian 13 NodeOS rigs and earn a 75% revenue share with automated Stripe Connect SEPA payouts.",
    seo_btn_rent_out_gpu: "Monetize Your GPU Hardware →",

    seo_h2_sec_tag: "VERIFIABLE EXECUTION",
    seo_h2_sec: "Verified Security Through Ed25519-Signed Attestations",
    seo_h2_sec_sub: "Unlike opaque API wrappers, every active ComputeMesh provider node signs hardware, runtime, and execution receipts with hardware-bound Ed25519 keys over mutual TLS 1.3.",
    seo_sec_item1_title: "Ed25519 Node & Receipt Signatures",
    seo_sec_item1_desc: "Every registered node proves cryptographic key possession and signs execution receipts anchored in our append-only ledger.",
    seo_sec_item2_title: "Mutual TLS 1.3 & Forward Secrecy",
    seo_sec_item2_desc: "Transport channels enforce TLS 1.3 (X25519 + AES-256-GCM) with Perfect Forward Secrecy and HSTS preload across all endpoints.",
    seo_sec_item3_title: "FIDO2 Passkey Fleet Control",
    seo_sec_item3_desc: "Manage your private LAN cluster or public provider fleet passwordlessly via WebAuthn passkeys and hardware-isolated emergency stops.",
    seo_btn_security_arch: "Inspect Security & GDPR Architecture →",

    seo_guides_tag: "DEVELOPER GUIDES & TUTORIALS",
    seo_guides_h2: "Technical Guides for European AI Engineering Teams",
    seo_guide1_title: "Switch the Python OpenAI SDK to EU Hosting in 2 Minutes",
    seo_guide1_desc: "Step-by-step Python & FastAPI tutorial showing how to migrate from US APIs to ComputeMesh EEA endpoints with streaming and Art. 50 header verification.",
    seo_guide1_link: "Read Python Migration Tutorial →",
    seo_guide2_title: "GDPR Checklist for Enterprise AI Applications",
    seo_guide2_desc: "Practical technical checklist covering Art. 28 GDPR DPA, zero-disk-retention verification, EEA routing policies, and EU AI Act Art. 50 transparency.",
    seo_guide2_link: "Open Enterprise GDPR Checklist →",

    seo_h2_faq_tag: "FAQ & COMPLIANCE",
    seo_h2_faq: "Frequently Asked Questions (FAQ) on ComputeMesh & Data Privacy",
    seo_faq_q1: "How does GDPR-aligned AI inference work without data storage?",
    seo_faq_a1: "Requests routed via ComputeMesh EEA policies are processed on cryptographically attested nodes within the European Economic Area (EEA). Through strict zero-disk-retention, prompts and generated completions are processed in volatile memory and are not stored on disk or used for model training during normal operation.",
    seo_faq_q2: "How fast can ComputeMesh be integrated into existing OpenAI or Ollama projects?",
    seo_faq_a2: "ComputeMesh provides drop-in compatibility with the OpenAI and Ollama APIs. Developers simply replace the Base URL and API key in their existing SDK configuration to immediately stream open-weight language models.",
    seo_faq_q3: "What do Ed25519-signed attestations mean in decentralized AI infrastructure?",
    seo_faq_a3: "Every compute node in the ComputeMesh network signs its hardware, region, and execution receipts cryptographically using Ed25519. This makes it technically verifiable that AI workloads were executed on attested infrastructure.",
    seo_faq_q4: "How can I rent out my own graphics card (GPU) and earn revenue?",
    seo_faq_a4: "Hardware providers install the ComputeMesh node client via Linux CLI, Windows installer, or bootable NodeOS image. Once active in the network, metered compute jobs earn a 75% revenue share settled via Stripe Connect SEPA bank transfers.",
    footer_col_ecosystem: "Ecosystem Apps",

    // Landing Page: /openai-alternative-dsgvo
    lp_oai_tag: "B2B DEVELOPER & COMPLIANCE GUIDE",
    lp_oai_h1: "GDPR-Aligned OpenAI Alternative in Europe",
    lp_oai_sub: "Migrate existing OpenAI and Ollama workloads to European GPU infrastructure in 60 seconds — featuring zero disk retention, EEA node routing, Art. 28 GDPR DPA templates, and EU AI Act Art. 50 transparency headers.",
    lp_oai_cmp_h2: "Technical Comparison: US Hyperscaler APIs vs. ComputeMesh EEA Gateway",
    lp_oai_cmp_col1: "Architecture Criterion",
    lp_oai_cmp_col2: "ComputeMesh (EEA Gateway)",
    lp_oai_cmp_col3: "Conventional US Cloud APIs",
    lp_oai_cmp_r1_c1: "Jurisdiction & Data Residency",
    lp_oai_cmp_r1_c2: "EEA hosting option, German operator (Veitshoechheim)",
    lp_oai_cmp_r1_c3: "Primary US jurisdiction (CLOUD Act scope)",
    lp_oai_cmp_r2_c1: "Prompt & Output Persistence",
    lp_oai_cmp_r2_c2: "Zero disk retention in normal operation (RAM-only proxy)",
    lp_oai_cmp_r2_c3: "30-day abuse/audit retention by default unless enterprise tier",
    lp_oai_cmp_r3_c1: "API SDK Compatibility",
    lp_oai_cmp_r3_c2: "Drop-in OpenAI (/v1/chat/completions) & Ollama (/api/chat)",
    lp_oai_cmp_r3_c3: "Proprietary or provider-locked endpoints",
    lp_oai_cmp_r4_c1: "Execution & Output Provenance",
    lp_oai_cmp_r4_c2: "Ed25519 node attestation + EU AI Act Art. 50 HTTP headers",
    lp_oai_cmp_r4_c3: "Opaque backend routing without cryptographic receipts",
    lp_oai_tut1_h2: "Tutorial 1: Switch the OpenAI SDK to EU Hosting in Python",
    lp_oai_tut1_intro: "You do not need to rewrite prompts, tool schemas, or streaming handlers. Point the official openai Python client to https://inetconnector.com/v1 (or https://mesh.inetconnector.com/v1):",
    lp_oai_tut1_verify: "Every completion response automatically includes machine-readable EU AI Act Art. 50 headers (X-AI-Generated: true, X-AI-Model, X-AI-Publisher, and X-AI-Output-Digest) so downstream enterprise middleware can audit synthetic content provenance.",
    lp_oai_tut2_h2: "Tutorial 2: GDPR Checklist for AI Apps in Enterprises",
    lp_oai_chk1_t: "1. Lawful Basis & Art. 28 GDPR Data Processing Agreement (AVV)",
    lp_oai_chk1_d: "Establish your lawful basis under Art. 6 GDPR and conclude an Art. 28 GDPR DPA before transmitting personal data to external inference processors.",
    lp_oai_chk2_t: "2. Minimize PII & Enforce Zero-Disk-Retention",
    lp_oai_chk2_d: "Pseudonymize identifiers where possible and use volatile RAM inference paths without persistent prompt logging or model training reuse.",
    lp_oai_chk3_t: "3. EEA Routing & Transport Cryptography",
    lp_oai_chk3_d: "Restrict inference routing to attested EEA nodes over TLS 1.3 with Perfect Forward Secrecy.",
    lp_oai_chk4_t: "4. EU AI Act Art. 5 & Art. 50 Technical Governance",
    lp_oai_chk4_d: "Block prohibited AI practices (Art. 5) fail-closed at the gateway and preserve machine-readable synthetic output markings (Art. 50).",

    // Landing Page: /gpu-vermieten
    lp_gpu_tag: "HARDWARE PROVIDER & DATA CENTER PROGRAM",
    lp_gpu_h1: "Rent Out Your GPU & Monetize Compute Capacity via SEPA",
    lp_gpu_sub: "Connect NVIDIA CUDA or AMD Vulkan GPUs on Linux, Windows, or our dedicated Debian 13 NodeOS appliance. Earn 75% of metered inference fees settled automatically via Stripe Connect SEPA payouts.",
    lp_gpu_steps_h2: "Onboard Your GPU Hardware in 3 Steps",
    lp_gpu_s1_t: "1. Register Provider Account",
    lp_gpu_s1_d: "Create a B2B provider credential or sign in with a FIDO2 passkey in the Fleet Cockpit and select your EEA operating country.",
    lp_gpu_s2_t: "2. Launch Verified Node Client",
    lp_gpu_s2_d: "Install the signed Linux daemon, Windows System Tray agent, or flash our bootable NodeOS image for multi-GPU rigs (4–12 GPUs).",
    lp_gpu_s3_t: "3. Attest & Receive SEPA Payouts",
    lp_gpu_s3_d: "Your node signs heartbeats and job proofs with Ed25519. Accepted jobs credit 75% of inference fees to the double-entry ledger with Stripe Connect SEPA payouts.",
    lp_gpu_hw_h2: "Supported GPU Tiers & Software Appliances",
    lp_gpu_hw1_t: "Workstation & Gaming GPUs (8–24 GiB VRAM)",
    lp_gpu_hw1_d: "Ideal for RTX 3080, RTX 4070/4080/4090, and Radeon RX 7900 XTX running high-speed 7B–32B coding and reasoning models.",
    lp_gpu_hw2_t: "Multi-GPU Mining Rigs (NodeOS Bare-Metal)",
    lp_gpu_hw2_d: "Turn idle GPU rigs into dedicated AI inference appliances with our cryptographically signed Debian 13 NodeOS ISO and USB flash image.",
    lp_gpu_hw3_t: "Data Center Accelerators (48–128+ GiB VRAM)",
    lp_gpu_hw3_d: "Run 70B+ flagship models on RTX A6000, L40S, A100, and H100 nodes with mutual TLS 1.3 and deterministic quota reservations.",

    // Landing Page: /modelle
    lp_mod_tag: "EUROPEAN OPEN-WEIGHTS LLM DIRECTORY",
    lp_mod_h1: "Open-Source AI Models via GDPR-Aligned European API",
    lp_mod_sub: "Compare architecture profiles, VRAM tiers, context windows, and drop-in OpenAI SDK snippets for leading open-weights language models available across the ComputeMesh architecture.",
    lp_mod_live_btn: "Open Live Gateway Model Catalog →",
    lp_mod_card_deepseek_d: "Mixture-of-Experts reasoning model built for multi-step mathematics, formal verification, and complex software architecture.",
    lp_mod_card_llama_d: "High-throughput 70B instruction model suited for enterprise assistants, structured RAG pipelines, and multilingual summarization.",
    lp_mod_card_qwen_d: "Specialized 32B software engineering model for repository-level code generation, automated tests, and tool-calling agents.",
    lp_mod_card_mistral_d: "European flagship dense transformer delivering strong German, French, and English fluency for regulated business workflows.",
    lp_mod_card_minicpm_d: "Compact low-latency edge language model optimized for ultra-fast classification, extraction, and local LAN-mesh assistants.",
    lp_mod_detail_btn: "Model Specs & Python Code →",
    model_spec_vram: "Recommended VRAM Tier",
    model_spec_ctx: "Context Window",
    model_spec_api: "API Compatibility",
    model_spec_privacy: "Data Handling",
    model_code_h2: "Drop-in Python OpenAI SDK Integration",
    model_arch_h2: "Technical Profile & Enterprise Use Cases",
    model_live_note: "Live availability and per-token pricing depend on currently connected provider nodes and can be verified in real time in the live catalog.",

    // EU CRA, BFSG Accessibility, § 312k Cancellation, Art. 50 AI Act & Legal Updates (2026-12)
    nav_cra_sbom: "EU CRA & SBOMs",
    nav_sec_advisories: "Security Advisories",
    nav_accessibility: "Accessibility (EAA/BFSG)",
    nav_cancellation: "Cancel Subscription",
    ai_act_art50_banner: "Notice pursuant to <strong>Art. 50 EU AI Act (Regulation (EU) 2024/1689)</strong>: You are interacting with an AI system. Generated outputs are synthetic and must be independently verified. · <a href=\"/cra/\" style=\"color:#38bdf8;\">EU CRA &amp; Compliance</a>",
    dl_cra_title: "EU CRA (Regulation (EU) 2024/2847), CycloneDX 1.6 SBOMs & Support Period",
    dl_cra_desc: "<strong>End of Security Support (Art. 13(8) sentence 2 CRA):</strong> <strong>2027-12</strong> (12 months for ComputeMesh 1.2.x Desktop/Linux/Android clients). <strong>ComputeMesh NodeOS (ISO/IMG.XZ)</strong> is provided as a free, non-commercial open-source community image (GPL source code at <a href=\"https://github.com/inetconnector/ComputeMesh\" target=\"_blank\" rel=\"noopener\">github.com/inetconnector/ComputeMesh</a>).",
    dl_cra_links: "<a href=\"/cra/\">EU CRA Hub (Annex II &amp; V)</a> · <a href=\"/sbom/computemesh-suite.cdx.json\">Suite SBOM (CycloneDX 1.6)</a> · <a href=\"/security/advisories/\">Security Advisories (Art. 14)</a> · <a href=\"/security/vex.json\">OpenVEX 0.2.0</a> · <a href=\"/.well-known/security.txt\">security.txt</a>",
    impr_vat_h3: "VAT Identification Number, Small Business Notice & D-U-N-S®",
    impr_vat_p: "VAT identification number pursuant to Sec. 27a UStG: <strong>DE234497343</strong><br>D-U-N-S® Number: <strong>314063263</strong><br>Small business notice (Sec. 19 German VAT Act / UStG): For direct first-party services, no VAT is charged or stated pursuant to Sec. 19 UStG.",
    impr_dsa_h3: "Single Point of Contact under the Digital Services Act (DSA)",
    impr_dsa_p: "Pursuant to Art. 11 and 12 of Regulation (EU) 2022/2065 (DSA), our single electronic point of contact for authorities and users is <a href=\"mailto:dsa@inetconnector.com\">dsa@inetconnector.com</a> (Languages: German, English).",
    impr_vsbg_h3: "Consumer Dispute Resolution (Sec. 36 VSBG)",
    impr_vsbg_p: "We are neither willing nor obliged to participate in dispute resolution proceedings before a consumer arbitration board.",
    priv_baylda_h2: "Supervisory Authority (BayLDA), Retention Periods & B2B DPA (Art. 28 GDPR)",
    priv_baylda_p1: "<strong>Competent Data Protection Supervisory Authority (Art. 77 GDPR):</strong> Bavarian Data Protection Authority (BayLDA), Promenade 18, 91522 Ansbach, Germany (<a href=\"https://www.lda.bayern.de\" target=\"_blank\" rel=\"noopener\">www.lda.bayern.de</a>).",
    priv_baylda_p2: "<strong>Retention Periods:</strong> Commercial and tax accounting records are retained for 6 or 10 years under Sec. 257 HGB / Sec. 147 AO; transient AI inference payloads are processed exclusively in volatile RAM and not persistently logged; security and rate-limit logs are deleted within 7 days.",
    priv_baylda_p3: "<strong>Data Processing Agreement (DPA / AVV):</strong> For business customers of the ComputeMesh Inference API, we provide an Art. 28 GDPR DPA upon request via <a href=\"mailto:privacy@inetconnector.com\">privacy@inetconnector.com</a>.",
    terms_cra_h2: "18. EU Cyber Resilience Act (Regulation (EU) 2024/2847), EU Product Liability Directive (Directive (EU) 2024/2853) & EU AI Act (Regulation (EU) 2024/1689)",
    terms_cra_p1: "<strong>Security Support Periods (Art. 13(8) sentence 2 CRA):</strong> For ComputeMesh Desktop, Linux, and Android client releases (v1.2.x), the security support period corresponding to the rapid-release cycle is <strong>12 months (until 2027-12)</strong>; for the hosted ComputeMesh Inference API, the active contract term applies. The ComputeMesh NodeOS image is provided strictly as a free, non-commercial open-source community image. Details, CycloneDX 1.6 SBOMs, and Art. 14 advisories: <a href=\"/cra/\">/cra/</a> and <a href=\"/security/advisories/\">/security/advisories/</a>.",
    terms_cra_p2: "<strong>Product Liability (PLD 2024/2853):</strong> Mandatory statutory claims under product liability law implementing Directive (EU) 2024/2853 and mandatory statutory security-update obligations remain unaffected by the preceding warranty and liability limitations.",
    terms_cra_p3: "<strong>EU AI Act Art. 50 Transparency:</strong> Users interact with AI systems when using AI Chat, Playground, Agent Workspace, and the Inference API; generated outputs are synthetic. Use for prohibited practices (Art. 5 AI Act) or unapproved high-risk applications (Art. 6 AI Act) is prohibited. Contract cancellation is available at any time via <a href=\"/kuendigung.html\">/kuendigung.html</a>.",

    // Standalone Legal / Compliance Pages: barrierefreiheit.html, kuendigung.html, cra/index.html, security/advisories/index.html
    legal_back_home: "← Back to InetConnector.com / ComputeMesh",
    bfsg_h1: "Accessibility Statement (EAA / BFSG)",
    bfsg_intro: "Effective: 25 December 2026 · Applies to <strong>https://inetconnector.com/</strong> and associated subdomains (<code>apps</code>, <code>aegis</code>, <code>ancesora</code>, <code>smartx</code>, <code>today</code>, <code>momentum</code>).",
    bfsg_s1_h2: "1. Provider & Standards",
    bfsg_s1_p: "<strong>InetConnector.com — Herbert Daniel Frede</strong>, Bismarckstrasse 6, 97209 Veitshoechheim, Germany. We align our web offerings and digital services with the German Accessibility Strengthening Act (<strong>BFSG</strong> / BFSGV), <strong>Directive (EU) 2019/882 (European Accessibility Act)</strong>, <strong>ETSI EN 301 549</strong>, and <strong>WCAG 2.2 (Level AA)</strong>.",
    bfsg_s2_h2: "2. Conformance Status",
    bfsg_s2_p: "Our web offerings are <strong>substantially conformant</strong> with WCAG 2.2 AA and EN 301 549 (semantic structure, keyboard navigation, high contrast, scalable typography, text alternatives). Complex interactive visualizations (e.g., live charts, network/fleet topologies) provide underlying metrics additionally in tabular or API/text form.",
    bfsg_s3_h2: "3. Report a Barrier (Feedback Mechanism)",
    bfsg_s3_p: "<strong>Email:</strong> <a href=\"mailto:accessibility@inetconnector.com\">accessibility@inetconnector.com</a> · <a href=\"mailto:kontakt@inetconnector.com\">kontakt@inetconnector.com</a><br /><strong>Phone:</strong> +49 (0) 931 2078432<br /><strong>Postal address:</strong> InetConnector.com — Herbert Daniel Frede, Bismarckstrasse 6, 97209 Veitshoechheim, Germany",
    bfsg_s4_h2: "4. Market Surveillance Authority & Conciliation Body",
    bfsg_s4_p1: "<strong>Market Surveillance Authority (BFSG):</strong> Joint Market Surveillance Authority of the Federal States for the Accessibility of Products and Services (MLBF), Postfach 39 11 55, 39135 Magdeburg, Germany · Phone: +49 391 567 4530 · <a href=\"mailto:MLBF@ms.sachsen-anhalt.de\">MLBF@ms.sachsen-anhalt.de</a>.",
    bfsg_s4_p2: "<strong>BGG Conciliation Body (Sec. 16 BGG):</strong> Mauerstrasse 53, 10117 Berlin, Germany · <a href=\"https://www.schlichtungsstelle-bgg.de\" target=\"_blank\" rel=\"noopener\">www.schlichtungsstelle-bgg.de</a>.",

    cancel_h1: "Cancel Contracts & Subscriptions",
    cancel_intro: "Accounts, API plans, or recurring subscriptions (where applicable) used at <strong>InetConnector.com / ComputeMesh</strong> can be terminated at any time without notice period:",
    cancel_li1: "<strong>Directly in the Customer / Stripe Portal:</strong> After signing in to the <a href=\"/fleet.html\">Dashboard / Billing section</a>, any active subscription can be cancelled with one click.",
    cancel_li2: "<strong>Direct cancellation via email (effective immediately at period end):</strong> Simply send your account email address with the subject \"Cancellation\":",
    cancel_btn: "Cancel Contract / Account Now",
    cancel_note: "You will receive an electronic cancellation confirmation by email stating receipt date and termination timestamp. Provider: InetConnector.com — Herbert Daniel Frede, Bismarckstrasse 6, 97209 Veitshoechheim, Germany (<a href=\"/impressum.html\">Legal Notice</a>).",

    cra_pill: "EU CRA (Regulation (EU) 2024/2847) · Art. 14 Active · EU AI Act Art. 50 · CycloneDX 1.6",
    cra_h1: "EU Cyber Resilience Act (CRA) — Conformity Hub & Annex II Information",
    cra_operator: "<strong>Manufacturer / Provider:</strong> InetConnector.com — Herbert Daniel Frede, Bismarckstrasse 6, 97209 Veitshoechheim, Germany · Security Contact (RFC 9116): <a href=\"mailto:security@inetconnector.com\">security@inetconnector.com</a> (<a href=\"/.well-known/security.txt\">/.well-known/security.txt</a>).",
    cra_s1_h2: "1. Product Classification, Support End Dates (Art. 13(8) sentence 2 CRA) & CycloneDX 1.6 SBOMs",
    cra_s1_p: "Pursuant to <strong>Art. 13(8) sentence 2 CRA</strong>, the security support period corresponds to the expected product lifetime of the rapid-release branch (<strong>12 months → 2027-12</strong> for ComputeMesh 1.2.x clients; <strong>active contract term</strong> for the hosted ComputeMesh Inference API). The <strong>ComputeMesh NodeOS Image (ISO/IMG)</strong> is provided strictly as a <strong>free, non-commercial open-source community image</strong> (Recital 18 / Art. 2(5) CRA; best-effort community updates until <code>2027-12</code>).",
    cra_th_pkg: "Package / Service",
    cra_th_cls: "CRA Classification",
    cra_th_sup: "Security Support Until",
    cra_th_sbom: "CycloneDX 1.6 SBOM",
    cra_r1_c1: "<strong>ComputeMesh Desktop (Windows x64)</strong> <code>v1.2.193</code>",
    cra_r1_c2: "Standard product with digital elements (Art. 32(1) Module A)",
    cra_r1_c3: "<strong>2027-12</strong> (12 months)",
    cra_r2_c1: "<strong>ComputeMesh Linux Runtime</strong> <code>v1.2.193</code>",
    cra_r2_c2: "Standard product (Module A)",
    cra_r2_c3: "<strong>2027-12</strong> (12 months)",
    cra_r3_c1: "<strong>ComputeMesh Android (APK/AAB)</strong> <code>v1.2.193</code>",
    cra_r3_c2: "Standard product (Module A)",
    cra_r3_c3: "<strong>2027-12</strong> (12 months)",
    cra_r4_c1: "<strong>ComputeMesh NodeOS (ISO / IMG.XZ)</strong> <code>v1.2.195</code>",
    cra_r4_c2: "Free, non-commercial open-source community image (Recital 18 CRA; GPL source offer below)",
    cra_r4_c3: "<strong>2027-12</strong> (Community best-effort)",
    cra_r5_c1: "<strong>ComputeMesh Cloud Inference API & Marketplace</strong>",
    cra_r5_c2: "Hosted service / remote data processing (Art. 3(2) CRA, Art. 32 GDPR, Art. 50 EU AI Act)",
    cra_r5_c3: "<strong>Active contract term</strong>",
    cra_s2_h2: "2. Annex II — Security & User Instructions and GPL Source Offer (NodeOS)",
    cra_s2_li1: "<strong>Integrity Verification:</strong> All downloads are verifiable via SHA-256 in <a href=\"/downloads/version.json\">/downloads/version.json</a> and <a href=\"/downloads/computemesh-nodeos-x86_64.provenance.json\">provenance.json</a>.",
    cra_s2_li2: "<strong>Secure-by-Default:</strong> TLS 1.2+/1.3 transport encryption, volatile RAM inference without persistent prompt logs, hardened Nginx headers (HSTS/CSP).",
    cra_s2_li3: "<strong>GPL/LGPL Written Offer (ComputeMesh NodeOS):</strong> Where the free community image <code>computemesh-nodeos-x86_64.iso/.img.xz</code> includes Linux kernel or GNU/Linux packages under GPLv2/GPLv3/LGPL, we provide corresponding source code and build scripts via <a href=\"https://github.com/inetconnector/ComputeMesh\" target=\"_blank\" rel=\"noopener\">github.com/inetconnector/ComputeMesh</a> and upon written request to <a href=\"mailto:kontakt@inetconnector.com\">kontakt@inetconnector.com</a> free of charge for at least 3 years.",
    cra_s2_li4: "<strong>EU AI Act Transparency (Regulation (EU) 2024/1689 Art. 50):</strong> AI Chat, Playground, Agent Workspace, and Inference API label synthetic outputs transparently. Not a high-risk AI system under Art. 6 EU AI Act; users verify AI outputs independently.",
    cra_s3_h2: "3. Annex V — CRA Readiness Statement & Art. 14 Reporting Channel",
    cra_s3_p1: "Mandatory reporting processes under Art. 14 CRA effective <strong>11 September 2026</strong> (24h early warning, 72h notification, 14d final report via the BSI/ENISA Single Reporting Platform) are established. Formal EU Declarations of Conformity (Annex V) and CE marking for commercial products are finalized ahead of the 11 December 2027 deadline.",
    cra_s3_p2: "<a href=\"/security/advisories/\">Security Advisories (Art. 14 CRA)</a> · <a href=\"/security/vex.json\">OpenVEX 0.2.0</a> · <a href=\"/.well-known/csaf/provider-metadata.json\">CSAF 2.0</a> · <a href=\"/security.html\">Security &amp; GDPR Architecture</a>",

    adv_nav: "<a href=\"/\">← Back to InetConnector.com</a> · <a href=\"/cra/\">EU CRA Hub</a>",
    adv_h1: "Security Advisories & EU CRA Art. 14",
    adv_s1_h2: "Current Status (31 December 2026)",
    adv_s1_p: "There are currently <strong>0 known actively exploited or unpatched critical vulnerabilities</strong> in published ComputeMesh packages (v1.2.193 / NodeOS v1.2.195) and InetConnector.com services.",
    adv_s2_h2: "Report a Vulnerability (CVD & Art. 14 CRA Timelines)",
    adv_s2_p: "Please report security vulnerabilities confidentially to <a href=\"mailto:security@inetconnector.com\">security@inetconnector.com</a> (German / English). Pursuant to <strong>Art. 14 Regulation (EU) 2024/2847 (CRA)</strong>, actively exploited vulnerabilities or severe incidents trigger an early warning to BSI/ENISA within <strong>24 hours</strong>, formal notification within <strong>72 hours</strong>, and a final report within <strong>14 days</strong> after patch availability, including prompt user notification."
  },

  de: {
    market_all_nodes: "Alle Knoten",
    market_any_vram: "Beliebig",
    market_all_status: "Alle",
    market_online_only: "Nur online",
    market_search_placeholder: "Nach Node-ID, GPU-Modell oder Interface filtern",
    market_filter_status: "Status:",
    home_title: "DSGVO-konforme KI-Inferenz-API & Dezentrale GPU-Cloud",
    home_tagline: "Europäische B2B-KI-Infrastruktur • OpenAI-kompatibel • Zero-Disk-Retention",
    home_sub: "Nutze führende Open-Source-Sprachmodelle über eine OpenAI-kompatible Streaming-API mit dediziertem EWR-Hosting und Zero-Disk-Retention – oder vermiete deine eigene GPU-Hardware mit automatischer SEPA-Auszahlung.",
    // Navigation & Allgemein
    nav_home: "Startseite",
    nav_features: "Funktionen",
    nav_pricing: "Preise & Rechner",
    nav_downloads: "Downloads",
    nav_docs: "API-Docs",
    nav_benchmarks: "Benchmarks",
    nav_status: "Systemstatus",
    nav_fleet: "Flotte verwalten",
    nav_menu_label: "Menü",
    nav_menu_open: "Navigationsmenü öffnen",
    nav_menu_close: "Navigationsmenü schließen",
    nav_submenu_toggle: "Untermenü umschalten",
    btn_manage_fleet: "Flotten-Cockpit",
    fleet_btn_login_nav: "Anmelden",
    fleet_btn_logout: "Abmelden",
    fleet_node_open: "Server Info ➔",
    fleet_node_delete: "Inaktiven Knoten löschen",
    fleet_node_delete_confirm: "Möchtest du den Server \"{node_id}\" wirklich aus deiner Flotte löschen?\n\nDieser Knoten hat 0 TFLOPS und ist inaktiv bzw. veraltet.",
    fleet_node_delete_success: "Knoten erfolgreich entfernt.",
    fleet_node_delete_error: "Fehler beim Löschen des Knotens",
    fleet_node_delete_net_error: "Netzwerkfehler beim Löschen des Knotens",
    fleet_download_error: "Download fehlgeschlagen ({status})",
    fleet_node_id_stream: "Knoten-ID · Live Stream",
    fleet_cluster_active: "🟢 Aktiv",
    fleet_cluster_standby: "🟡 Standby",
    fleet_key_copied: "Owner Key in die Zwischenablage kopiert!",
    fleet_key_missing: "Bitte Owner Key eingeben.",
    fleet_email_missing: "Bitte E-Mail-Adresse eingeben.",
    fleet_reg_creating: "Erstelle Registrierung...",
    fleet_reg_success: "Konto erstellt und Passkey registriert!",
    fleet_login_waiting: "Warte auf Passkey-Bestätigung...",
    fleet_login_failed: "Login fehlgeschlagen.",
    fleet_reg_failed: "Registrierung fehlgeschlagen.",
    fleet_hero_tag: "Dezentrales Flotten-Cockpit",
    fleet_meta_title: "ComputeMesh – Flottenverwaltung & Server-Cockpit",
    fleet_hero_title: "Verwalte deine <span class=\"gradient-text\">GPU-Server & Mining-Rigs</span>",
    fleet_hero_sub: "Melde dich mit deinem Flotten-Konto oder direkt per Owner-Key an, um alle deine Rechenknoten in Echtzeit zu überwachen und nahtlos zwischen ihnen zu wechseln.",
    fleet_tab_passkey: "Passkey / Biometrie",
    fleet_tab_magic: "E-Mail Magic-Link",
    fleet_tab_key: "Direkter Owner-Key",
    fleet_lbl_email: "E-Mail-Adresse für Flotten-Konto",
    fleet_btn_login_passkey: "Mit Passkey anmelden",
    fleet_btn_register_passkey: "Neues Flotten-Konto registrieren",
    fleet_passkey_hint: "100% passwortlos & kryptografisch geschützt über Windows Hello, Touch ID, Face ID oder Hardware-Sicherheitsschlüssel.",
    fleet_btn_request_magic: "Login-Link per E-Mail anfordern",
    fleet_magic_hint: "Erhalte einen kryptografisch signierten Einmal-Link direkt von mesh@inetconnector.com.",
    fleet_magic_sent: "Ein sicherer Login-Link wurde an deine E-Mail-Adresse gesendet!",
    fleet_lbl_owner_key: "Geheimer Owner Key / Flotten-Secret (Token)",
    fleet_remember_key: "Auf diesem Gerät merken",
    fleet_btn_login_key: "Flotte jetzt öffnen",
    fleet_key_hint: "Direktzugriff mit deinem geheimen Flottenschlüssel (API-Secret). Diesen findest du im Dashboard deines Mining-Rigs oder in /boot/computemesh.env. Verwende niemals öffentliche Namen.",
    fleet_nav_tab_servers: "⚡ Verbundene Server",
    fleet_nav_tab_chatui: "💬 AI-Chat",
    fleet_nav_tab_mcp: "🔌 MCP & Live-Tools",
    fleet_nav_tab_payouts: "💳 Einnahmen & Auszahlungen",
    fleet_nav_tab_compliance: "⚖️ Betreiber & Compliance (DSA Art. 30)",
    fleet_nav_tab_security: "🛡️ Sicherheit & Passkeys",
    fleet_nav_tab_setup: "🔑 Owner Key & Kopplung",
    fleet_nav_tab_ollama: "🦙 Ollama & Dev Pool",
    fleet_nav_tab_killswitch: "🛑 Kill Switch & Not-Aus",
    fleet_nav_tab_admin: "👑 Master-Admin",
    fleet_telem_active: "🟢 Aktiv",
    fleet_telem_standby: "🟡 Standby",
    fleet_telem_blocked: "🔴 GESPERRT",
    fleet_compliance_title: "⚖️ Anbieter- & Betreiberidentität",
    fleet_compliance_subtitle: "Erfüllung der gesetzlichen Betreiberpflichten gem. Digital Services Act (DSA Art. 30/31) & DSGVO",
    fleet_compliance_loading: "⚪ Lade Compliance-Status ...",
    fleet_compliance_missing: "⚠️ Erforderliche Angaben für den Marketplace:",
    fleet_compliance_why_title: "Warum wird das benötigt?",
    fleet_compliance_why_desc: "Als Anbieter von Rechenleistung am ComputeMesh-Marketplace treten Sie gegenüber Auftraggebern als gewerblicher oder privater Leistungserbringer auf. Die Verordnung (EU) 2022/2065 (Digital Services Act) verpflichtet Plattformbetreiber zur Rückverfolgbarkeit von Händlern (Art. 30 DSA). Ihre Daten werden sicher nach Art. 5/6 DSGVO verarbeitet. Finanzielle Auszahlungen und Bank-KYC werden separat über Stripe Connect abgewickelt.",
    fleet_compliance_profile_title: "📝 Rechtliche Anbieterinformationen",
    fleet_compliance_entity_label: "Anbieter-Rechtsform / Typ:",
    fleet_compliance_individual: "Natürliche Person / Einzelunternehmer",
    fleet_compliance_business: "Unternehmen / Organisation (GmbH, AG, UG etc.)",
    fleet_compliance_legal_name: "Vollständiger Name (Vor- & Nachname):",
    fleet_compliance_legal_name_business: "Vollständiger registrierter Firmenname (inkl. Rechtsform, z. B. GmbH):",
    fleet_compliance_trade_name: "Geschäftsname / Brand (optional):",
    fleet_compliance_legal_rep: "Vertretungsberechtigte Person (z. B. Geschäftsführung):",
    fleet_compliance_registry_name: "Handelsregister / Registergericht:",
    fleet_compliance_registry_number: "Handelsregisternummer:",
    fleet_compliance_vat: "Umsatzsteuer-ID / VAT-ID (optional):",
    fleet_compliance_address_title: "Ladungsfähige Geschäftsanschrift",
    fleet_compliance_street: "Straße und Hausnummer:",
    fleet_compliance_address_extra: "Adresszusatz (optional):",
    fleet_compliance_postal: "Postleitzahl:",
    fleet_compliance_city: "Ort / Stadt:",
    fleet_compliance_country: "Land (ISO 2-stellig):",
    fleet_compliance_email: "Offizielle geschäftliche E-Mail:",
    fleet_compliance_phone: "Telefonnummer (optional):",
    fleet_compliance_save: "💾 Anbieterprofil speichern",
    fleet_compliance_dsa_title: "📜 Gesetzliche Händler-Selbsterklärung (DSA Art. 30 Abs. 1 lit. e)",
    fleet_compliance_dsa_text: "Ich verpflichte mich hiermit im Sinne von Artikel 30 Abs. 1 lit. e der Verordnung (EU) 2022/2065 (Digital Services Act), auf dem ComputeMesh-Marketplace ausschließlich rechtmäßige Produkte, IT-Ressourcen und Rechenleistungen anzubieten, die den anwendbaren Vorschriften des Unionsrechts entsprechen.",
    fleet_compliance_dsa_confirm: "Ich habe die Erklärung gelesen und bestätige diese rechtsverbindlich für alle von mir betriebenen Flotten.",
    fleet_compliance_dsa_submit: "✍️ Selbsterklärung abgeben",
    fleet_compliance_preview_title: "👁️ Öffentliche Händlertransparenz-Vorschau (Art. 30 DSA)",
    fleet_compliance_preview_desc: "So sehen Auftraggeber und Marketplace-Nutzer Ihr verifiziertes Anbieterprofil. Private Identifikatoren, Passkeys und genaue Wohnanschriften bleiben geschützt.",
    fleet_compliance_preview_loading: "Lade Vorschau ...",
    fleet_compliance_not_signed_in: "🔒 Nicht angemeldet",
    fleet_compliance_verified: "✅ Identität verifiziert",
    fleet_compliance_pending: "⏳ Prüfung ausstehend",
    fleet_compliance_incomplete: "⚠️ Angaben erforderlich",
    fleet_compliance_rejected: "🚫 Gesperrt / abgelehnt",
    fleet_compliance_unverified: "⚪ Unvollständig / nicht verifiziert",
    fleet_compliance_dsa_submitted: "✓ Erklärung abgegeben",
    fleet_compliance_dsa_valid: "Gültig für Art. 30 DSA (",
    fleet_compliance_dsa_optional_button: "✍️ Erklärung optional hinterlegen",
    fleet_compliance_dsa_optional: "Optional (der aktuelle Betriebsmodus erfordert keine DSA-Art.-30-Erklärung)",
    fleet_compliance_preview_empty: "Profil noch nicht angelegt. Füllen Sie die rechtlichen Anbieterinformationen aus.",
    fleet_compliance_preview_verified_trader: "✅ Geprüfter DSA-Händler",
    fleet_compliance_preview_identity_incomplete: "⚠️ Identität unvollständig",
    fleet_compliance_preview_location: "Standort:",
    fleet_compliance_preview_contact: "Kontakt:",
    fleet_compliance_preview_register: "Register:",
    fleet_compliance_preview_vat: "USt-ID:",
    fleet_compliance_preview_declaration: "DSA-Selbsterklärung:",
    fleet_compliance_preview_declared: "✅ Liegt vor (",
    fleet_compliance_preview_pending: "❌ Ausstehend",
    fleet_compliance_preview_operator_country: "Betreiberland:",
    fleet_compliance_preview_verified_operator: "✅ Verifizierter Betreiber",
    fleet_compliance_preview_minimal: "Minimales öffentliches Profil aktiv (Datenschutz nach Art. 5/25 DSGVO). Private Wohnanschriften und Kontaktdaten werden in diesem Betriebsmodus nicht öffentlich exponiert.",
    fleet_security_email_title: "📧 Benachrichtigungs- & Sicherheits-Alarm-E-Mail",
    fleet_security_email_missing: "⚠️ Keine Alarm-E-Mail hinterlegt",
    fleet_security_email_desc: "Sicherheitskritische Ereignisse (Rotationen des Secret-Master-Keys, Passkey-Änderungen, Server-Trennungen) sowie Magic-Link-Logins werden an diese Adresse gesendet.",
    fleet_security_email_save: "💾 E-Mail speichern & Test-Alarm senden",
    fleet_security_passkey_desc: "Du kannst mehrere FIDO2-Sicherheitsschlüssel (z. B. MacBook Touch ID, Windows Hello und einen YubiKey) für deinen Account hinterlegen.",
    fleet_security_audit_desc: "Protokoll der letzten sicherheitsrelevanten Aktionen (Logins, Passkey-Registrierungen, Node-Entfernungen).",
    fleet_security_audit_event: "Ereignis",
    fleet_security_audit_details: "Details",
    fleet_security_audit_ip: "IP-Adresse",
    fleet_security_audit_time: "Zeitpunkt (UTC)",
    fleet_security_no_passkeys: "Keine Passkeys gefunden. Du kannst oben einen neuen Sicherheitsschlüssel registrieren.",
    fleet_security_no_audit: "Keine Einträge vorhanden.",
    fleet_security_audit_unavailable: "Audit-Log nicht verfügbar",
    fleet_security_load_passkeys_error: "Fehler beim Laden der Passkeys",
    fleet_security_delete: "🗑️ Löschen",
    fleet_security_key_name: "Schlüsselname",
    fleet_security_created: "Erstellt am",
    fleet_security_last_used: "Zuletzt verwendet",
    fleet_security_actions: "Aktionen",
    fleet_enrollment_generating: "Erzeuge Code ...",
    fleet_enrollment_code: "Code:",
    fleet_enrollment_valid: "gültig: 30 Min.",
    fleet_enrollment_copied: "Code kopiert!",
    fleet_security_copy: "Kopieren",
    fleet_mcp_tools_active: "Tools aktiv für diese Flotte",
    fleet_mcp_tools_partial: "Tools aktiv",
    fleet_mcp_tools_disabled: "deaktiviert",
    fleet_mcp_tools_none: "Tools aktiv (alle deaktiviert)",
    fleet_passkeys_title: "Registrierte Passkeys & Hardware-Schlüssel",
    fleet_btn_add_passkey: "+ Weiteren Passkey / YubiKey registrieren",
    fleet_enrollment_title: "Einmaliger Zero-Trust Server-Pairing-Code",
    fleet_enrollment_desc: "Erzeuge einen 30-Minuten Einmal-Code, um einen GPU-Server anzubinden, ohne deinen Master Owner-Key weiterzugeben.",
    fleet_btn_gen_enrollment: "⚡ 30-Minuten Pairing-Code erzeugen",
    fleet_audit_title: "Sicherheits-Audit-Log (mesh@inetconnector.com geschützt)",
    fleet_audit_event: "Sicherheits-Ereignis",
    fleet_audit_ip: "IP-Adresse",
    fleet_audit_time: "Zeitpunkt",
    fleet_audit_details: "Details",
    fleet_stat_nodes: "Verbundene Server",
    fleet_stat_vram: "Gesamter VRAM",
    fleet_stat_tflops: "Mesh-Rechenleistung",
    fleet_stat_status: "Cluster-Status",
    fleet_quick_jump: "⚡ Zu Server wechseln:",
    fleet_select_server: "-- Server auswählen --",
    fleet_btn_refresh: "Aktualisieren",
    fleet_servers_title: "Verbundene Server & Mining-Rigs",
    fleet_empty_title: "Noch keine Server verbunden",
    fleet_empty_desc: "Trage deinen Owner Key unten in der Konfiguration deiner Server (in /boot/computemesh.env oder im lokalen Dashboard unter Einstellungen) ein. Sie erscheinen hier automatisch innerhalb weniger Sekunden.",
    fleet_quick_connect_label: "Owner Key eingeben oder wechseln:",
    fleet_btn_connect_key: "⚡ Verbinden & Laden",
    fleet_discovered_hint: "💡 Bekannter lokaler Flotten-Key:",
    fleet_owner_key_title: "Dein geheimer Flotten Owner Key",
    fleet_owner_key_desc: "Dies ist dein privater Sicherheitsschlüssel (API-Secret). Trage ihn in deinen Mining-Rigs oder Workstations ein, um sie dieser Flotte sicher zuzuordnen:",
    fleet_btn_copy_key: "Kopieren",
    nav_products: "Produkte",
    nav_aichat: "💬 AI-Chat ↗",
    nav_playground: "💬 AI-Chat ↗",
    nav_webui_auth: "💬 AI-Chat ↗",
    nav_prod_inference: "WebUI Studio ↗",
    nav_prod_inference_sub: "Vollwertige Chat-UI mit Multi-Modell, PDF/Bilder & Branching",
    nav_prod_inference_auth: "💬 WebUI Studio ↗",
    nav_prod_inference_sub_auth: "Vollwertige Chat-UI mit Multi-Modell, PDF/Bilder & Branching",
    btn_open_webui: "🚀 WebUI Studio öffnen ↗",
    pg_auth_banner_title: "Angemeldet: Vollwertiges WebUI Studio verfügbar",
    pg_auth_banner_desc: "Nutze die integrierte llama-server WebUI mit Multi-Modellen, PDF/Bilder-Upload, Branching und unbegrenzter Chat-Historie.",
    pg_auth_banner_btn: "🚀 WebUI Studio öffnen ↗",
    nav_prod_market: "GPU Marketplace",
    nav_prod_market_sub: "Live-Hardware, VRAM & verteilte Knoten mieten",
    nav_prod_models: "Model Library",
    nav_prod_models_sub: "Live-Modellkatalog",
    nav_prod_lan: "Privates LAN-Mesh",
    nav_prod_lan_sub: "Zero-Config & 100% kostenlose lokale Inferenz",
    nav_prod_localcode: "LocalCode AI Studio",
    nav_prod_localcode_sub: "Autonome Desktop-IDE & Android Remote",
    nav_apps: "Apps",
    nav_app_localcode: "LocalCode AI Studio",
    nav_app_localcode_sub: "Download & Autonome IDE-Übersicht",
    nav_app_aegis: "Aegis AI Risk Terminal",
    nav_app_aegis_sub: "Statistische Marktrisiko- & Volatilitäts-Visualisierung (Research-Software)",
    nav_app_ancesora: "Ancesora AI",
    nav_app_ancesora_sub: "Genealogieplattform für Familienarchive, Personen & Quellen",
    nav_app_today: "Heute & Morgen",
    nav_app_today_sub: "Konzerte heute und morgen nach Ort, PLZ & Radius",
    nav_app_causamind: "CausaMind Market Predictor",
    nav_app_causamind_sub: "Statistische Marktdaten- & Volatilitäts-Research-Software (keine Anlageberatung)",
    nav_app_hub: "Google Play Store",
    nav_app_hub_sub: "Offizielle Android-Apps von InetConnector",
    nav_app_smartx: "SmartX Blockchain",
    nav_app_smartx_sub: "Blockchain-Projekt und dezentrales Netzwerk von InetConnector",
    apps_sec_tag: "ÖKOSYSTEM & ANWENDUNGEN",
    apps_sec_title: "Vernetzte intelligente KI-Apps & Anwendungs-Suite",
    apps_sec_sub: "Entdecke unsere datenschutzkonformen, dezentralen KI-Anwendungen, angetrieben von der ComputeMesh-Infrastruktur.",
    apps_badge_ide: "Autonome IDE",
    apps_desc_localcode: "Lokale KI-Coding-IDE mit nativer ComputeMesh- & Ollama-Anbindung, Windows System-Tray Modus und mobiler Android Remote-App.",
    apps_badge_sec: "Crash-Radar",
    apps_title_aegis: "Aegis AI Risk Terminal",
    apps_title_ancesora: "Ancesora AI",
    apps_title_today: "Heute & Morgen",
    apps_desc_aegis: "Aegis AI Risk Terminal überwacht Börsencrashs, Volatilitätssprünge und Liquiditätsrisiken in Echtzeit mit einem Fragilitäts- und Trigger-Modell.",
    apps_badge_genealogy: "Genealogieplattform",
    apps_desc_ancesora: "Moderne, wissenschaftliche und barrierefreie Genealogieplattform für Familienarchive, Personen, Quellen und interaktive Stammbäume.",
    apps_badge_assistant: "Konzertsuche",
    apps_desc_today: "Finde Konzerte für heute und morgen nach Ort, PLZ und Radius mit recherchierten Veranstaltungs- und Quellenangaben.",
    apps_badge_causamind: "Marktforschung",
    apps_title_causamind: "CausaMind Market Predictor",
    apps_desc_causamind: "Research-Dashboard für gerankte Kauf-, Verkaufs- und Haltepläne mit Positionsgröße, Gültigkeitsfenster, Ausführungshinweisen und risikobewusstem Portfoliokontext.",
    apps_btn_causamind: "trade.inetconnector.com ↗",
    apps_badge_suite: "Play Store",
    apps_title_hub: "Google Play Store",
    apps_desc_hub: "Offizielle Android-Apps im Google Play Store: ComputeMesh, Activity Launcher Pro, Share to NAS, Zeitungskiosk und smarte KI-Tools.",
    apps_btn_playstore: "Google Play Store ➔",
    apps_btn_open: "App öffnen ➔",
    apps_btn_overview: "Download & IDE-Übersicht ➔",
    apps_badge_blockchain: "Blockchain-Projekt",
    apps_title_smartx: "SmartX Blockchain",
    apps_desc_smartx: "SmartXChain Block Explorer und Web3 Studio für Blöcke, Transaktionen, Smart Contracts und Validator-Konsens in Echtzeit.",
    apps_btn_smartx: "smartx.inetconnector.com ↗",
    nav_marketplace: "Marketplace",
    nav_models: "Modelle",
    nav_developers: "Entwickler",
    nav_register: "API-Key holen",
    nav_topup: "💳 Guthaben",
    nav_playground: "⚡ Live-Playground",
    nav_legal: "Rechtliches",
    nav_security: "🛡️ Sicherheit & DSGVO",
    nav_privacy: "Datenschutz",
    nav_terms: "AGB",
    nav_impressum: "Impressum",
    footer_security: "Sicherheit",
    footer_privacy_gdpr: "Datenschutz (DSGVO)",
    nav_support: "Support",
    back_to_home: "← Zurück zur Startseite",
    footer_brand_desc: "Dezentrale High-Performance GPU-Rechenleistung für moderne KI-Workloads. Nahtlos skalieren mit OpenAI-kompatibler API.",
    footer_col_platform: "Plattform",
    footer_col_resources: "Ressourcen",
    footer_col_legal: "Rechtliches & Compliance",
    footer_rights: "Alle Rechte vorbehalten. Dezentrale KI-Mesh-Architektur.",
    footer_tech_status: "Systemstatus: Voll einsatzbereit",

    // Hero Section
    hero_tagline: "⚡ Verteilte GPU-Power. Unendliche KI-Skalierung.",
    hero_title: "High-Performance KI-Inferenz.<br><span class=\"gradient-text\">Dezentral. Skalierbar. 80% günstiger.</span>",
    hero_sub: "ComputeMesh bündelt verteilte GPU-Rechenleistung zu einem nahtlosen, extrem schnellen Inferenz-Netzwerk. Nutze modernste Open-Source-LLMs über unsere OpenAI-kompatible High-Speed-API zu einem Bruchteil herkömmlicher Cloud-Preise oder verdiene attraktive Erträge mit deinen eigenen Grafikkarten.",
    btn_start_inferencing: "⚡ Live-Playground testen",
    btn_provide_compute: "🖥️ Hardware anbieten",
    btn_get_api_key: "🚀 In 60 Sekunden starten (API-Key)",
    btn_try_playground: "⚡ Live-Playground testen",
    trust_gdpr: "DSGVO-Architektur / EWR-Hosting",
    trust_zero_retention: "Zero-Disk-Retention",
    trust_stripe: "Stripe Connect SEPA-Auszahlungen",
    trust_attestation: "Ed25519 Signierte Attestierungen",
    ticker_vram: "Aktiver Mesh-VRAM",
    ticker_gpus: "Verbundene GPUs online",
    ticker_tflops: "Mesh-Rechenleistung",
    ticker_nodes: "Verteilte Cluster-Knoten",

    // Marketplace Section
    market_tag: "MESH-FLOTTE",
    market_title: "Mesh-Flotte und Knotenstatus",
    market_sub: "Öffentliche Summen stammen aus der Live-Telemetrie des Gateways. Für Knotendetails ist die Anmeldung bei der zugehörigen Flotte nötig.",
    market_filter_gpu: "GPU-Klasse:",
    market_filter_vram: "VRAM:",
    market_filter_region: "Region:",
    market_provider_tag: "PROVIDER-PROGRAMM",
    market_provider_title: "Eigene GPU vermieten & 75 % Revenue Share verdienen",
    market_provider_desc: "Schließe deinen Gaming-PC, dein Mining-Rig oder deine Server-Hardware in unter 2 Minuten an das globale Netzwerk an. Automatische wöchentliche Auszahlungen auf dein Bankkonto via Stripe Connect.",
    market_provider_button: "⚡ GPU jetzt registrieren",
    models_filter_all: "Alle Modelle",
    models_filter_code: "💻 Code & Agents",
    models_filter_reasoning: "🧠 Reasoning & Mathematik",
    models_filter_vision: "👁️ Vision & Multimodal",
    models_filter_fast: "⚡ Schnell & leichtgewichtig",
    models_integration_tag: "OPENAI-DROP-IN-INTEGRATION",
    models_integration_title: "Jedes Modell mit 2 Zeilen Code ansteuern",
    models_integration_desc: "Tausche einfach `base_url` und `api_key` in deinen bestehenden OpenAI-SDKs aus:",
    models_copy_code: "📋 Code kopieren",
    pricing_tag: "LIVE-PREISSTATUS",
    pricing_title: "Preise für verfügbare Modelle",
    pricing_sub: "Diese Seite vergleicht den aktuellen Modellkatalog des Gateways mit den veröffentlichten Preistiers. Nur Modelle mit einer exakten Preiszuordnung werden angezeigt. Preis und Verfügbarkeit können sich ändern.",
    pricing_loading: "Live-Preise werden geladen...",
    pricing_disclaimer: "Provider-Einnahmen hängen von tatsächlich abgewickelten Aufträgen, Auslastung und Abrechnungsregeln ab. Eine verlässliche Ertragsprognose ist derzeit nicht verfügbar.",

    // Curated Model Library
    models_tag: "KURATIERTE MODEL LIBRARY",
    models_title: "Modelle im Live-Katalog des Gateways",
    models_sub: "Die Verfügbarkeit wird direkt vom Gateway geladen. Modelle und Fähigkeiten können sich ändern, wenn Knoten hinzukommen oder ausfallen.",

    // Playground Section
    pg_tag: "INTERAKTIVE DEMO",
    pg_title: "Erlebe die <span class=\"gradient-text\">Geschwindigkeit des Meshs</span>",
    pg_sub: "Wähle ein aktuell verfügbares Modell aus dem Live-Katalog des Gateways und sende einen Prompt.",
    pg_model_lbl: "Modell:",
    pg_quota_pill: "Kostenloses Demo-Guthaben",
    pg_cluster_pending: "Live-Modellkatalog wird geladen...",
    pg_ai_author: "ComputeMesh AI",
    pg_ai_badge: "LIVE MESH",
    pg_ai_welcome: "Willkommen bei ComputeMesh! Unser dezentrales Inferenz-Netzwerk ist online. Wie kann ich dir heute bei deinem Projekt helfen?",
    pg_status_lbl: "Status:",
    pg_status_ready: "Bereit",
    pg_speed_lbl: "Geschwindigkeit:",
    pg_latency_lbl: "TTFT / Latenz:",
    pg_tokens_lbl: "Generierte Tokens:",
    qp_explain_mesh: "⚡ Was macht ComputeMesh einzigartig?",
    qp_mcp_product_price: "🛍️ Preisvergleich iPhone 16 Pro (Tabelle)",
    qp_mcp_image: "🎨 KI-Bild aus aktuellen News (MCP)",
    qp_mcp_weather: "🌦️ Wetter-Vergleich Berlin, München & Zürich (Tabelle)",
    qp_mcp_nasdaq: "📊 NASDAQ Top 5 Gewinner & Verlierer (Tabelle)",
    qp_mcp_bitcoin: "📈 Live Bitcoin & Krypto-Kurs (MCP)",
    qp_mcp_news: "📰 Aktuelle Tagesschau-News (MCP)",
    qp_python_fastapi: "🐍 Schreibe einen Streaming FastAPI-Endpunkt",
    qp_mcp_math: "🧮 Zinseszins Python-Sandbox (MCP)",
    qp_gpu_sharding: "🧩 Wie funktioniert Pipeline-Layer-Sharding?",
    qp_compare_costs: "💰 Berechne meine Kostenersparnis",
    pg_prompt_placeholder: "Stelle eine Frage oder teste die Inferenz-Geschwindigkeit... (Enter zum Senden, Shift+Enter für neue Zeile)",
    pg_send_btn: "Prompt senden",
    pg_ollama_title: "Ollama & OpenAI-kompatibler Endpunkt",
    pg_ollama_badge: "Sofort einsatzbereit",
    pg_ollama_desc: "Nutze ComputeMesh mit jedem bestehenden OpenAI SDK, LangChain, LlamaIndex oder dem Ollama CLI – passe einfach deine Base-URL an.",
    pg_copy_cmd_btn: "📋 Befehl kopieren",
    pg_copy_code_btn: "📋 Code kopieren",
    pg_studio_name: "WebUI Studio",
    pg_new_task: "Neue Aufgabe",
    pg_welcome_title: "Wobei kann ich dir helfen?",
    pg_input_label: "Aufgabe für WebUI Studio",
    pg_composer_hint: "Enter sendet · Shift + Enter fügt eine Zeile ein",
    pg_privacy_hint: "Keine Eingabe wird veröffentlicht.",
    qp_write_title: "Text ausarbeiten",
    qp_write_desc: "Entwurf, E-Mail oder Zusammenfassung direkt formulieren",
    qp_code_title: "Code erstellen",
    qp_code_desc: "Eine Funktion, Abfrage oder Lösungsschritt skizzieren",
    qp_compare_title: "Optionen vergleichen",
    qp_compare_desc: "Zwei Ansätze mit Vor- und Nachteilen gegenüberstellen",
    qp_explain_title: "Thema verstehen",
    qp_explain_desc: "Einen Begriff oder Ablauf schrittweise auf den Punkt bringen",

    // Features Section
    features_tag: "ENTERPRISE-ARCHITEKTUR",
    features_title: "Modernste Technologie für maximale Performance",
    features_sub: "Von intelligentem Layer-Splitting bis hin zu kryptografischen Ausführungsnachweisen – gebaut für höchste Zuverlässigkeit und minimale Latenzen.",
    feat1_title: "Intelligentes Pipeline-Sharding",
    feat1_desc: "Große Modelle werden dynamisch und verlustfrei über mehrere GPUs und Standorte aufgeteilt. Unser intelligentes Sharding minimiert Latenzen und maximiert den Token-Durchsatz.",
    feat2_title: "Heterogenes GPU-Pooling",
    feat2_desc: "Kombiniere NVIDIA (CUDA), AMD (ROCm) und Apple Silicon in einem einheitlichen Rechencluster für optimale Hardware-Auslastung.",
    feat3_title: "Smart Latency-Aware Placement",
    feat3_desc: "Unser Placement-Optimizer platziert Anfragen in Echtzeit auf den geografisch und bandbreitentechnisch optimalen Knoten für unübertroffene Reaktionszeiten.",
    feat4_title: "100% OpenAI-kompatible API",
    feat4_desc: "Nahtloser Drop-in-Ersatz für OpenAI SDKs, LangChain, LlamaIndex und AutoGPT. Einfach die Base-URL ändern und sofort bis zu 80% Kosten sparen.",
    feat5_title: "One-Click Provider Node",
    feat5_desc: "Einfachste Einrichtung für Hardware-Besitzer: Unser Installer für Windows und Linux erkennt Grafikkarten automatisch und bindet sie sicher ein.",
    feat6_title: "Kryptografische Sicherheit & Ledger",
    feat6_desc: "Jede Inferenz wird durch Ed25519-Signaturen attestiert. Unser transparenter Double-Entry-Ledger garantiert faire Abrechnungen und pünktliche Auszahlungen.",

    // Pricing / Calculator Section
    calc_tag: "TRANSPARENTE PREISE",
    calc_title: "Faire Preise & lukrative Provider-Erträge",
    calc_sub: "Spare bis zu 80% gegenüber herkömmlichen Cloud-Anbietern oder verwandle ungenutzte Grafikkarten in eine kontinuierliche Einnahmequelle.",
    tab_developer: "👨‍💻 Entwickler: Kostenersparnis berechnen",
    tab_provider: "⚡ Provider: Einnahmen berechnen",
    lbl_monthly_tokens: "Monatliches Inferenzvolumen (Millionen Tokens)",
    lbl_model_tier: "Modellgröße / Klasse",
    lbl_computemesh_cost: "Geschätzte ComputeMesh-Kosten",
    lbl_cloud_cost: "Traditionelle Hyperscaler-Kosten:",
    lbl_your_savings: "Bis zu 80% Ersparnis gegenüber AWS & Azure",
    lbl_gpu_setup: "Hardware-Setup / GPU-Klasse",
    lbl_hours_online: "Tägliche Online-Zeit",
    lbl_est_earnings: "Geschätzter Monatsertrag (Modellrechnung)",
    lbl_payout_note: "Hinweis: Der Rechner zeigt eine geschätzte Auslastung. Auszahlungen im Flotten-Cockpit basieren zu 100 % auf echten Kundenaufträgen im Double-Entry-Ledger (keine fiktiven Salden; Auszahlung ab 25,00 €/$ via Stripe Connect).",
    lbl_provider_threshold_info: "💡 <strong>Automatische Auszahlungen:</strong> Hardware-Provider erhalten 75 % des Kundenumsatzes. Einnahmen werden direkt im Ledger verbucht und automatisch ausgezahlt.",
    commercial_plans_title: "Individuelle Enterprise-Lösungen",
    commercial_plans_desc: "Benötigst du dedizierte private GPU-Cluster, garantierte Enterprise-SLAs, Fine-Tuning-Endpunkte oder On-Premise-Deployments? Unser Team berät dich gerne.",
    btn_contact_sales: "Enterprise-Vertrieb kontaktieren",

    // Downloads Section
    dl_meta_title: "Downloads & Software-Hub — ComputeMesh",
    dl_tag: "OFFIZIELLES DOWNLOAD-CENTER",
    dl_title: "Software- und Client-Downloads",
    dl_sub: "Installiere die ComputeMesh-Clients auf deinen Systemen, binde lokale Hardware als Inferenz-Knoten an oder nutze dein privates LAN kostenlos.",
    dl_win_title: "Windows System-Tray-Client",
    dl_win_desc: "Vollständiger Hintergrunddienst (SCM) mit System-Tray-Starter, Browser-Cockpit-Verwaltung, automatischer GPU-Erkennung und Token-Abrechnung.",
    dl_win_btn: "ComputeMesh (.exe) herunterladen",
    dl_win_status: "v1.2.195 • 64-Bit",
    dl_win_feature_cuda: "Unterstützt NVIDIA CUDA & AMD ROCm/Vulkan",
    dl_win_feature_webui: "Integrierter WebUI-AI-Studio-Server (Port 8080)",
    dl_win_feature_lan: "Zero-Config-LAN-Autodiscovery (UDP 13379)",
    dl_win_platforms: "Windows 10 / 11 (x64) • Signiert & verifiziert",
    dl_android_title: "Android-Client & mobiler Knoten",
    dl_android_desc: "Greife unterwegs auf private Cluster zu, nutze die AI-Studio-WebUI oder stelle mobile NPU-Ressourcen bereit.",
    dl_android_btn: "⬇️ APK direkt herunterladen (v1.2.195)",
    dl_android_status: "v1.2.195 • Produktionssigniert",
    dl_android_feature_webui: "Eingebettete mobile AI-Studio-WebUI",
    dl_android_feature_lan: "Direkte Verbindung zum privaten LAN-Mesh",
    dl_android_feature_signed: "Offiziell signierter Release-Build",
    dl_android_store_btn: "Google Play Store öffnen ↗",
    dl_linux_title: "Linux Daemon & Tray-Installer",
    dl_linux_desc: "Systemd-Hintergrunddienst mit optionalem System-Tray-Starter, GPU-Erkennung und Web-Verwaltung für Ubuntu, Debian und HiveOS.",
    dl_linux_cmd_hint: "Installationsskript zuerst prüfen, dann gezielt ausführen. Kein ungeprüftes curl | bash.",
    dl_linux_btn: "⬇️ Installationsskript ansehen",
    dl_linux_status: "Linux / HiveOS • Headless & Tray",
    dl_linux_platforms: "Ubuntu 22.04 / 24.04 LTS • Debian 12 / 13 • HiveOS",
    dl_rig_status: "Debian 13 Live • Bare-Metal",
    dl_rig_title: "Mining-Rig-Appliance (NodeOS)",
    dl_rig_desc: "Dediziertes, bootfähiges Bare-Metal-Linux-OS für Multi-GPU-Mining-Rigs (4–12 GPUs) mit Zero-Config-Setup, Web-Cockpit und 1-Klick-SSD-Klonen.",
    dl_rig_feature_boot: "Direkt vom USB-Stick booten oder 1-Klick auf SSD spiegeln",
    dl_rig_feature_gpus: "Optimiert für 4–12 GPUs (AMD ROCm/Vulkan & NVIDIA CUDA)",
    dl_rig_feature_verify: "Kryptografisch signierte Images & Live-Runtime-Archiv",
    dl_rig_iso_btn: "⬇️ Bootfähiges ISO herunterladen (.iso)",
    dl_rig_img_btn: "USB-Flash-Image herunterladen (.img.xz)",
    dl_rig_tar_btn: "Linux-Paket herunterladen (.tar.gz)",
    dl_rig_runtime_btn: "NodeOS-Runtime-Paket (.tar.gz)",
    dl_rig_guide_btn: "NodeOS-Installationsanleitung ↗",
    dl_rig_platforms: "x86_64 UEFI / BIOS • 4–12 GPUs • SHA-256 signiert",
    dl_localcode_title: "LocalCode Autonome KI-IDE & Remote",
    dl_localcode_desc: "Autonome lokale KI-Coding-Engine mit nahtloser Ollama- & ComputeMesh-Integration, Desktop-UI und Android-Remote-App.",
    dl_localcode_win_btn: "Für Windows herunterladen (.exe)",
    dl_localcode_apk_btn: "Android-Remote-App (.apk)",
    dl_localcode_vsix_btn: "VS Code & IDE-Erweiterung (.vsix)",
    dl_qr_scan_title: "Mit Smartphone-Kamera scannen:",
    dl_qr_scan_sub: "Direkt scannen für <strong>Sofort-Download & Installation</strong>",
    dl_security_title: "Kryptografische Signierung & Hash-Verifikation",
    dl_security_desc: "Alle offiziellen Binärdateien werden mit dem privaten InetConnector Master-Release-Key signiert. Prüfe die Integrität jedes Downloads mit den bereitgestellten SHA-256-Checksummen und den `ComputeMesh-Android.json`-Manifesten.",
    footer_github: "GitHub-Repositories",
    nav_app_github: "GitHub Ecosystem",
    nav_app_github_sub: "Open Source, Python SDK, ControlPlane & Tools",
    modal_reg_title: "🚀 ComputeMesh API-Zugang",
    market_loading: "Live-Knoten werden vom Gateway geladen...",
    opt_country_de: "🇩🇪 Deutschland (DE)",
    opt_country_at: "🇦🇹 Österreich (AT)",
    opt_country_ch: "🇨🇭 Schweiz (CH)",
    opt_country_fr: "🇫🇷 Frankreich (FR)",
    opt_country_nl: "🇳🇱 Niederlande (NL)",
    opt_country_other: "🌍 Anderes EU/EWR-Land",
    agent_service_title: "Hintergrunddienst / Runner",
    agent_service_checking: "Prüfe...",
    agent_service_platform: "Plattform:",
    agent_service_mode: "Betriebsmodus:",
    agent_service_name: "Systemdienst:",
    agent_service_port: "Dashboard-Port:",
    agent_service_restart: "↻ Neustart",
    agent_service_status_btn: "⚡ Status",
    agent_settings_title: "Grundeinstellungen & Projektverzeichnis",
    agent_settings_base_dir_title: "Standard-Projektverzeichnis (Basispfad auf mifcoms)",
    agent_settings_base_dir_hint: "In diesem Ordner werden neue Projekte angelegt und lokale Repositories automatisch erkannt.",
    agent_settings_quick_pick: "Schnellauswahl:",
    agent_settings_model_title: "Standard-Inferenzmodell (Ollama / Llama.cpp)",
    agent_settings_model_hint: "Das primäre KI-Modell für Code-Analyse, Refactoring und Terminal-Befehle.",
    agent_settings_policy_title: "Ausführungs- & Genehmigungsrichtlinie",
    agent_settings_policy_hint: "Wie der lokale Agent Dateiänderungen und Terminalbefehle ausführt.",
    agent_settings_policy_interactive: "🛡️ Für mich genehmigen (Interaktiv vor Ausführung fragen)",
    agent_settings_policy_autonomous: "⚡ Automatisch ausführen (Autonom ohne Rückfragen)",
    agent_settings_policy_readonly: "🔒 Nur Lesezugriff (Keine Schreiboperationen erlauben)",
    agent_settings_endpoint_title: "Lokaler Inferenz-Host / Ollama URL",
    agent_settings_endpoint_hint: "Endpunkt der lokalen LLM-Engine auf dieser Node.",
    agent_settings_owner_key_title: "Flotten Owner-Key",
    agent_settings_owner_key_hint: "Authentifizierungstoken zur Verknüpfung dieser Node mit deiner dezentralen Flotte.",
    agent_settings_git_init: "Neue Workspaces automatisch mit Git initialisieren (git init)",
    agent_settings_readme_init: "Initiales README.md in neuen Projektordnern erzeugen",
    agent_settings_save_btn: "Einstellungen speichern",
    agent_settings_cancel_btn: "Abbrechen",
    agent_settings_open_btn: "Einstellungen",
    agent_settings_adjust_path: "Basispfad anpassen",
    agent_ctx_open_project: "📂 Als aktives Projekt öffnen",
    agent_ctx_show_details: "ℹ️ Details & Pfad anzeigen",
    agent_ctx_copy_path: "📋 Pfad kopieren",
    agent_ctx_unregister: "❌ Aus Workspace-Liste entfernen",
    agent_ctx_delete_physical: "🗑️ Physisch von Festplatte löschen",
    agent_modal_register_title: "Lokales Projekt auf Node anlegen / registrieren",
    agent_auth_subtitle: "Sicherer Flottenzugriff & Remote-Steuerung für deine Rechner (z. B. Mifcom-S)",
    agent_auth_tab_passkey: "Passkey / Biometrie",
    agent_auth_tab_key: "Flotten-Schlüssel",
    agent_auth_passkey_desc: "Melde dich sicher mit Face ID, Touch ID, Windows Hello oder Android-Biometrie an, um direkt auf deiner Hardware zu arbeiten.",
    agent_auth_key_desc: "Gib deinen persönlichen Flotten-Owner-Key ein, um die direkte Verbindung zu deinem Rechner herzustellen.",
    agent_btn_login_passkey: "Mit Passkey anmelden",
    agent_btn_unlock_fleet: "Workspace freischalten",
    agent_link_register_passkey: "Passkey auf Flotten-Cockpit registrieren ↗",
    agent_btn_logout: "Abmelden",

    // Agent Workspace Navigation & UI
    agent_nav_node_dashboard: "Node Dashboard",
    agent_nav_node_dashboard_title: "Lokales Node Dashboard",
    agent_nav_chat_studio: "Chat Studio",
    agent_nav_chat_studio_title: "Lokales Chat Studio",
    agent_nav_fleet_cockpit: "Flotten-Cockpit ↗",
    agent_nav_fleet_cockpit_title: "Flotten-Cockpit online öffnen",
    agent_nav_settings: "Einstellungen",
    agent_nav_settings_title: "Grundeinstellungen & Projektpfad öffnen",
    agent_select_project: "Projekt auswählen",
    agent_btn_new_chat: "Neuer Chat / Aufgabe",
    agent_sidebar_local_workspaces: "Lokale Workspaces",
    agent_btn_add_project: "+ Hinzufügen",
    agent_btn_add_project_title: "Projektpfad auf Node hinzufügen",
    agent_ph_search_project: "Projekt suchen...",
    agent_notice_loading_workspaces: "Lade Workspaces von Node...",
    agent_sidebar_sessions: "Sitzungen",
    agent_no_sessions: "Keine Sitzungen",
    agent_node_ready: "Verbunden • Bereit",
    agent_session_new_chat: "Neuer Chat",
    agent_menu_rename_session: "Sitzung umbenennen",
    agent_menu_archive_session: "Archivieren",
    agent_menu_delete_session: "Sitzung löschen",
    agent_hero_title: "Mit KI-Agent auf deiner Hardware arbeiten",
    agent_hero_desc: "Verbunden mit deinem Flotten-Rechner. Wähle ein lokales Projekt aus der Seitenleiste oder starte direkt eine Aufgabe.",
    agent_chip_git_status: "📊 Git-Status prüfen",
    agent_chip_run_tests: "🧪 Lokale Tests ausführen",
    agent_chip_analyze_code: "🔍 Code analysieren",
    agent_composer_placeholder: "Anweisung für den lokalen Agenten eingeben... (Enter zum Senden, Shift+Enter für Zeilenumbruch)",
    agent_policy_interactive_short: "Für mich genehmigen",
    agent_policy_interactive: "🛡️ Für mich genehmigen (Interaktiv)",
    agent_policy_autonomous: "⚡ Automatisch ausführen (Autonom)",
    agent_policy_readonly: "🔒 Nur Lesezugriff (Read-Only)",
    agent_right_rail_title: "⚙️ Hardware & Kontext",
    agent_right_no_project: "Kein Projekt gewählt",
    agent_btn_view_changes: "Änderungen anzeigen",
    agent_right_inference_hw: "Inferenz-Hardware",
    agent_modal_register_desc: "Gib einen Projektnamen oder absoluten Pfad ein. Wenn das Verzeichnis noch nicht existiert, wird der Projektordner automatisch lokal auf deinem Rechner angelegt, mit README.md und Git initialisiert.",
    agent_modal_target_dir: "Zielverzeichnis:",
    agent_modal_register_ph: "z.B. MeinNeuesProjekt oder C:\\Projekte\\MeinNeuesProjekt",
    agent_modal_name_ph: "Optionaler Anzeigename (Standard: Ordnername)",
    agent_btn_create_project: "Projekt anlegen & registrieren",
    agent_btn_cancel: "Abbrechen",
    agent_btn_close: "Schließen",
    agent_details_modal_title: "Projekt-Details",
    agent_delete_modal_title: "⚠️ Physisches Verzeichnis löschen",
    agent_delete_modal_warning: "ACHTUNG: Dieser Vorgang löscht den Ordner und alle darin enthaltenen Dateien unwiderruflich von der Festplatte!",
    agent_delete_modal_confirm_prompt: "Zur Bestätigung tippe bitte den exakten Namen des Projekts ein:",
    agent_delete_modal_confirm_ph: "Exakten Projektnamen eingeben",
    agent_btn_delete_permanently: "Unwiderruflich löschen",
    agent_diff_modal_title: "Projekt-Änderungen & Git Diffs",
    agent_diff_clean_notice: "Arbeitsverzeichnis ist sauber. Keine uncommitteten Änderungen auf diesem Branch vorhanden.",

    // Billing Pages
    billing_cancel_title: "Zahlung abgebrochen",
    billing_cancel_desc: "Es wurde keine Zahlung durchgeführt. Dein Compute-Guthaben wurde nicht verändert. Du kannst jederzeit zum Portal zurückkehren und es erneut versuchen.",
    billing_btn_return: "Zurück zu ComputeMesh",
    billing_success_title: "Zahlung erhalten",
    billing_success_desc: "Die Zahlung über Stripe war erfolgreich. Dein Compute-Guthaben wird gutgeschrieben, sobald die signierte Zahlungsbestätigung verarbeitet wurde. Dies kann einen kurzen Moment dauern.",

    // Compare Pages
    compare_back_link: "← Zurück zur Übersicht",
    compare_tag: "DIREKTER INFRASTRUKTUR-VERGLEICH",
    compare_th_criterion: "Kriterium",
    compare_th_cm: "ComputeMesh (Dezentral)",
    compare_crit_price: "Preis / 1M Tokens (70B LLM)",
    compare_crit_storage: "Datenspeicherung / Logs",
    compare_crit_setup: "Setup & Integration",
    compare_crit_arch: "Architektur & Souveränität",
    compare_val_dist_mesh: "Verteiltes elastisches GPU-Mesh",
    compare_val_std_cuda: "Standard CUDA / Open Compute Nodes",
    compare_val_open_catalog: "Vollständiger Open-Source Modellkatalog",
    compare_val_decentral_safe: "100% Dezentral & Ausfallsicher",
    compare_cta_title: "Wechsle jetzt zu ComputeMesh und spare bis zu 70%",
    compare_cta_sub: "Volle OpenAI API-Kompatibilität. Ersetze einfach die Endpunkt-URL.",
    compare_cta_btn: "Jetzt kostenlos testen",
    compare_groq_title: "ComputeMesh vs. Groq",
    compare_groq_desc: "ComputeMesh bietet unbegrenzte Kontextfenster, freie Modellwahl und weltweites GPU-Mesh ohne proprietäre Hardware-Restriktionen.",
    compare_groq_th_groq: "Groq (Hyperscaler)",
    compare_groq_val_limits: "Hohe Ratenbeschränkungen (Tier Limits)",
    compare_groq_val_lpu: "Proprietäre LPU Architektur",
    compare_groq_val_limited_models: "Eingeschränkte Modellauswahl",
    compare_groq_val_cloud_silo: "Zentraler Cloud Silo",
    compare_bedrock_title: "ComputeMesh vs. AWS Bedrock",
    compare_bedrock_desc: "ComputeMesh bietet Pay-per-Token dezentrale Rechenleistung ohne Enterprise Lock-in und direkte Open-Source-Modellausführung.",
    compare_bedrock_th_aws: "AWS Bedrock (Hyperscaler)",
    compare_bedrock_val_enterprise_pricing: "Enterprise-Aufschläge & Mindestumsatz",
    compare_bedrock_val_retention: "Private Verarbeitung (DSGVO konform)",
    compare_bedrock_val_cloud_logs: "Cloud Logging & Datenzentrierung",
    compare_bedrock_val_instant_key: "Sofortiger API-Key, Drop-in OpenAI URL",
    compare_bedrock_val_locked_data: "AWS-Ökosystem Daten-Lock-in",
    compare_bedrock_val_complex_iam: "Komplexes IAM & Bereitstellungsaufwand",
    compare_bedrock_val_monopoly_cloud: "Monopolistischer Cloud-Silo",
    compare_together_title: "ComputeMesh vs. Together AI",
    compare_together_desc: "ComputeMesh verbindet dezentrale Edge-GPUs mit echter Peer-to-Peer-Ausführung für geringere Kosten und maximale Ausfallsicherheit.",
    compare_together_th_together: "Together AI (Zentrale Cloud)",
    compare_together_val_central_cluster: "Zentrale Rechenzentrums-Cluster",
    compare_together_val_distributed: "Verteilte Edge- & Rechenzentrumsknoten",
    compare_together_val_central_us: "Zentralisierte US-Server",
    compare_together_val_payg: "Pay-as-you-go, Micro-Billing",
    compare_together_val_monthly_quota: "Monatliche Mindestkontingente",
    compare_together_val_limited_hardware: "Single-Provider Hardware-Abhängigkeiten",
    compare_together_val_standard_pricing: "Standard Cloud-Aufschläge",
    compare_together_val_datacenter_silo: "Single Point of Failure Rechenzentrum",

    // Model Profile Pages
    models_back_link: "← Zum Live-Modellkatalog",
    models_tag: "MODELL-PROFIL",
    models_unlinked_notice: "Dieses Modellprofil ist derzeit nicht mit einem verfügbaren Gateway-Modell verknüpft. Verfügbarkeit und Preise können nur im aktuellen Live-Katalog geprüft werden.",
    models_btn_view_available: "Verfügbare Modelle ansehen",

    // Fleet Cockpit Extended i18n
    fleet_suspension_title: "FLOTTE ADMINISTRATIV DEAKTIVIERT / GESPERRT",
    fleet_suspension_badge: "DAUERHAFT GESPERRT",
    fleet_suspension_desc: "Diese Flotte wurde durch den Master-Administrator gesperrt.",
    fleet_suspension_impact: "Auswirkungen: Alle Inferenz-Pipelines, API-Keys, Provider-Node-Heartbeats und Tunnel dieser Flotte sind blockiert (HTTP 403 Forbidden). Zur Klärung wende dich bitte an",
    fleet_payouts_title: "💳 Einnahmen & Stripe Connect Auszahlungen",
    fleet_payouts_loading_status: "⚪ Lade Stripe-Status...",
    fleet_payouts_desc: "Verdiene 75% aller Inferenzgebühren, die auf deinen bereitgestellten GPU-Servern ausgeführt werden. Auszahlungen werden automatisch oder auf Knopfdruck über Stripe Express sicher direkt auf dein Bankkonto überwiesen.",
    fleet_payouts_actual_balance: "Tatsächliches Ledger-Guthaben",
    fleet_payouts_ledger_sub: "🔒 100% verifizierter Double-Entry-Ledger (keine fiktiven Zahlen)",
    fleet_payouts_threshold: "Auszahlungs-Schwelle",
    fleet_payouts_threshold_sub: "Mindestbetrag für Sofort- oder Sammelauszahlung",
    fleet_payouts_method: "Auszahlungsmethode",
    fleet_payouts_method_sub: "Direktüberweisung auf dein Bankkonto",
    fleet_payouts_stripe_mgmt: "⚡ Stripe Express Kontoverwaltung",
    fleet_payouts_btn_onboard: "🚀 Stripe Express Auszahlung einrichten (IBAN hinterlegen)",
    fleet_payouts_btn_check_status: "🔄 Status prüfen",
    fleet_payouts_btn_withdraw: "💸 Sofort-Auszahlung anfordern",
    fleet_payouts_history_title: "📜 Auszahlungshistorie",
    fleet_payouts_th_id: "Auszahlungs-ID",
    fleet_payouts_th_amount: "Betrag",
    fleet_payouts_th_status: "Status",
    fleet_payouts_th_stripe_id: "Stripe Transfer ID",
    fleet_payouts_th_date: "Datum",
    fleet_payouts_history_loading: "Lade Auszahlungshistorie...",
    fleet_pair_phone_title: "1-Klick Smartphone Flotten-Kopplung",
    fleet_pair_phone_desc: "Scanne diesen Barcode direkt mit der ComputeMesh Android App auf deinem Smartphone. Dein Handy wird sofort ohne manuelle Passworteingabe mit deiner Flotte gekoppelt!",
    fleet_pair_btn_download_apk: "📥 Android APK laden",
    fleet_pair_btn_refresh_qr: "🔄 QR aktualisieren",
    fleet_pair_scan_hint: "📷 In Android App scannen",
    fleet_api_title: "OpenAI-kompatible Web-API & Ollama Dev Pool",
    fleet_api_badge: "100% Eigennutzung (0% Fee) + Mesh-Monetarisierung",
    fleet_api_self_title: "100% Kostenlose Eigennutzung (0% Fee)",
    fleet_api_self_desc: "Alle API-Aufrufe mit deinem Owner Key laufen als Provider Self-Compute ohne Gebühren direkt über deine eigene Hardware.",
    fleet_api_mesh_monetize_title: "Automatischer Mesh-Verkauf bei Leerlauf",
    fleet_api_mesh_monetize_desc: "Sobald deine GPU im Leerlauf ist, stellt das Netzwerk ungenutzten VRAM zahlenden Kunden bereit. Du erhältst 75% Netto-Auszahlung in Echtzeit.",
    fleet_api_tool_compat_title: "Universelle Tool-Kompatibilität",
    fleet_api_tool_compat_desc: "Drop-In Ersatz für OpenAI in Cursor, VS Code, LocalCode, Cline, Python, TypeScript, LangChain und der Ollama CLI.",
    fleet_api_connection_details: "Deine persönlichen API-Verbindungsdaten",
    fleet_api_gateway_online: "🟢 Inferenz-Gateway Online",
    fleet_api_key_label: "Dein API / Owner Key (Kostenlos für dich):",
    fleet_api_code_integrations: "1-Klick Code-Integrationen (OpenAI-kompatibel)",
    fleet_scripts_title: "Vorkonfigurierte Start- & Reset-Skripte (Lokale GPU-Monetarisierung)",
    fleet_scripts_desc: "Die Skripte enthalten bereits automatisch deinen persönlichen Owner Key und verbinden deinen Ollama-Dienst direkt mit deiner Flotte.",
    fleet_script_win_launcher: "1-Klick Start mit Mesh-Pool & Tray Daemon",
    fleet_script_linux_daemon: "Automatischer Hintergrund-Daemon für Server",
    fleet_script_android_desc: "On-Device MiniCPM5-2B KI, LAN-Discovery & Akku-Wächter",
    fleet_script_win_reset: "Setzt Ollama auf Standard-Standalone (127.0.0.1)",
    fleet_script_linux_reset: "Entfernt Mesh-Variablen & startet Standalone",
    fleet_script_terminal_title: "⚡ Direkt per Terminal ausführen (cURL & PowerShell)",
    fleet_mcp_title: "Model Context Protocol (MCP) & Live Agent Engine",
    fleet_mcp_badge: "🟢 MCP Subsystem Aktiv",
    fleet_mcp_desc: "Mit dem Model Context Protocol (MCP) wird deine private GPU-Flotte zum dynamischen KI-Agenten. Wenn du Anfragen mit deinem Owner Key ausführst, kann das Modell in Echtzeit auf externe Daten zugreifen oder eigene MCP-Server ansteuern.",
    fleet_mcp_tools_active: "Tools aktiv für diese Flotte",
    fleet_mcp_btn_enable_all: "✅ Alle aktivieren",
    fleet_mcp_btn_disable_all: "❌ Alle deaktivieren",
    fleet_mcp_saved_per_fleet: "Gespeichert pro Flotte",
    fleet_killswitch_title: "ComputeMesh Flotten-Not-Aus & Isolation Subsystem",
    fleet_killswitch_sub: "Unabhängiges, physisch getrenntes Not-Aus- und Positiv-Autorisierungs-Subsystem mit Multi-Tenant-Isolation (Fail-Closed Default State).",
    fleet_killswitch_status_ready: "🟢 Flotten-Status: BEREIT & AKTIV",
    fleet_killswitch_card_title: "Berechtigungs-Schutz & Flotten-Isolation (Zero Global Impact Garantie)",
    fleet_killswitch_action_title: "⚠️ FLOTTEN-NOT-AUS (ISOLIERTER STOPP ALLER EIGENEN KNOTEN)",
    fleet_killswitch_action_desc: "Ein Klick auf Not-Aus entzieht sofort alle kryptographischen Ausführungs-Leases deiner Flotte, beendet Inferenz-Prozessbäume deiner Knoten und trennt lokale Tunnel. Andere Flotten im Mesh bleiben völlig unberührt.",
    fleet_killswitch_btn_stop: "🛑 MEINE FLOTTE ANHALTEN (FLOTTEN-NOT-AUS)",
    fleet_killswitch_btn_reset: "▶️ Flotte wieder freigeben (Reset)",
    fleet_killswitch_btn_renew: "🔄 Lease prüfen / erneuern",
    fleet_master_title: "Master-Administrator Zentrale",
    fleet_master_sub: "Exklusive Verwaltungs- und Sicherheits-Werkzeuge für den Plattform-Inhaber (inetconnector / Stripe Account Holder).",
    fleet_master_locked: "🔒 GESPERRT (Master-Key erforderlich)",
    fleet_master_enter_key: "Master-Admin-Schlüssel eingeben",
    fleet_master_btn_unlock: "🔓 Zentrale entsperren",
    fleet_master_suspend_fleet: "Einzelne Flotte dauerhaft sperren / deaktivieren",
    fleet_master_suspend_btn: "🚫 Flotte jetzt sperren",
    fleet_master_suspended_list: "Aktuell gesperrte Flotten",
    fleet_master_btn_logout: "🔒 Master-Zentrale sperren (Logout)",
    // API Section
    api_tag: "ENTWICKLER-SCHNITTSTELLE",
    api_title: "Zwei Zeilen Code. Sofort einsatzbereit.",
    api_sub: "Binde ComputeMesh nahtlos in jede bestehende Anwendung ein – 100% kompatibel mit den offiziellen OpenAI-SDKs.",

    // Modals
    modal_title: "Mit ComputeMesh starten",
    modal_sub: "Erstelle deinen API-Key in wenigen Sekunden für blitzschnelle KI-Inferenz.",
    modal_role_lbl: "Konto-Typ:",
    role_consumer: "Developer-API nutzen (KI-Inferenz ausführen)",
    role_provider: "Hardware-Provider werden (GPUs monetarisieren)",
    modal_email_lbl: "Geschäftliche E-Mail-Adresse",
    modal_country_lbl: "Provider-Betriebsland (EWR/EU)",
    modal_country_select: "Land auswählen…",
    modal_wallet_lbl: "Auszahlungsziel / Wallet (Optional)",
    modal_wallet_placeholder: "0x... (EVM / Polygon / Arbitrum)",
    modal_wallet_help: "Für automatisierte Auszahlungen deiner Provider-Einnahmen via Stripe oder Krypto.",
    modal_submit_btn: "🚀 API-Key generieren",
    modal_key_result_lbl: "Dein persönlicher API-Key:",
    modal_copy_btn: "Schlüssel kopieren",
    compliance_combined: "Ich akzeptiere die <a href=\"/terms\" target=\"_blank\" rel=\"noopener\">Nutzungsbedingungen v2.1</a> & <a href=\"/privacy\" target=\"_blank\" rel=\"noopener\">Datenschutzerklärung</a> und bestätige die geschäftliche Nutzung (B2B).",
    topup_modal_title: "💳 Rechenguthaben aufladen",
    topup_modal_sub: "Lade dein Inferenzguthaben sicher über Stripe Checkout auf. Guthaben verfällt nie und wird nur bei erfolgreicher Token-Generierung abgerechnet.",
    topup_key_lbl: "Dein API-Schlüssel:",
    topup_select_amount_lbl: "Aufladebetrag auswählen:",
    btn_topup_proceed: "Weiter zum sicheren Checkout →",
    conv_tag: "Jetzt durchstarten",
    conv_title: "Bereit für High-Speed KI-Inferenz?",
    conv_sub: "Generiere deinen API-Key oder werde Teil unseres globalen GPU-Netzwerks.",
    conv_opt1_badge: "Entwickler",
    conv_opt1_title: "🔑 Sofortiger API-Zugang",
    conv_opt1_desc: "Starte in unter 60 Sekunden mit leistungsstarken Open-Source-Modellen.",
    conv_opt1_btn: "Kostenlosen API-Key holen →",
    conv_opt2_badge: "Hardware-Provider",
    conv_opt2_title: "⚡ Rechenleistung monetarisieren",
    conv_opt2_desc: "Schließe deine Grafikkarten an und profitiere von automatischen Auszahlungen.",
    conv_opt2_btn: "GPU-Node registrieren",
    conv_opt2_dl: "Downloads ansehen",

    // Documentation Page (docs.html)
    docs_page_tag: "ENTWICKLER-DOKUMENTATION",
    docs_main_title: "ComputeMesh Architektur- & Integrationshandbuch",
    docs_main_sub: "Umfassende Dokumentation zur Integration des OpenAI-kompatiblen Gateways, zur Einrichtung von Provider-Knoten und zur Skalierung von Workloads.",
    docs_readiness_alert: "<strong style=\"color: var(--text-main);\">Live Mesh Gateway:</strong> ComputeMesh bietet blitzschnelle, kryptografisch verifizierte KI-Inferenz. Richte dein OpenAI SDK oder deinen LangChain-Client direkt an unser Gateway.",
    docs_toc_title: "Inhalt",
    docs_toc_1: "1. Schnellstart & OpenAI API",
    docs_toc_2: "2. Verteilte Mesh-Architektur",
    docs_toc_3: "3. Pipeline-Layer-Sharding",
    docs_toc_4: "4. Provider-Node einrichten",
    docs_toc_5: "5. Mining-Rig NodeOS",
    docs_toc_6: "6. Ledger & Abrechnung",
    docs_toc_7: "7. LAN-Mesh & Ökonomie",
    docs_sec1_h2: "1. OpenAI-kompatibler Gateway-Schnellstart",
    docs_sec1_p: "Das Gateway implementiert eine vollständige OpenAI-kompatible `/v1`-REST-Schnittstelle. Passe einfach die `base_url` an und nutze deinen ComputeMesh API-Key in Python, TypeScript, Go oder cURL.",
    docs_playground_h3: "⚡ Interaktiver Browser-Playground",
    docs_playground_badge: "Live Streaming",
    docs_playground_send: "▶ Inferenz starten",
    playground_send: "▶ Inferenz starten",
    docs_playground_ph: "Prompt hier eingeben...",
    docs_terminal_title: "Gateway Antwort-Terminal",
    docs_terminal_ready: "Verbunden",
    docs_terminal_init: "Klicke auf \"Inferenz starten\", um Tokens live aus dem Mesh zu streamen.",
    docs_sec2_h2: "2. Verteilte Mesh-Architektur",
    docs_sec2_p: "ComputeMesh verbindet unabhängige GPU-Knoten zu einem einheitlichen Rechennetzwerk. Anfragen werden dynamisch nach Latenz, VRAM und Durchsatz geroutet.",
    docs_arch_flow_1: "Client-Anfrage ➔ Öffentliches Gateway (mTLS & Rate-Limits)",
    docs_arch_flow_2: "➔ Placement Engine wählt optimale GPU-Knoten (Latenz & VRAM)",
    docs_arch_flow_3: "➔ Pipeline-Sharded Execution über Hochgeschwindigkeits-Wire",
    docs_arch_flow_4: "➔ Kryptografischer Ausführungsnachweis (Ed25519)",
    docs_arch_flow_5: "➔ Transparente Verbuchung im Double-Entry-Ledger",
    docs_sec3_h2: "3. Pipeline-Layer-Sharding-Technologie",
    docs_sec3_p: "Unsere Sharding-Engine teilt große Sprachmodelle dynamisch auf mehrere GPUs auf, sodass auch sehr große Modelle auf handelsüblicher Hardware mit maximaler Geschwindigkeit laufen.",
    docs_sec4_h2: "4. Provider-Node einrichten",
    docs_sec4_p: "Tritt dem Netzwerk in wenigen Minuten bei. Unser nativer Agent steht für Windows (mit übersichtlicher Tray-App) und Linux (als Server-Daemon und Docker) zur Verfügung.",
    docs_sec4_note: "Alle Verbindungen sind Ende-zu-Ende über mTLS und Ed25519-Schlüssel gesichert.",
    docs_sec5_h2: "5. Mining-Rig-NodeOS-Appliance & Einrichtungsleitfaden",
    docs_sec5_p: "NodeOS ist ein schlüsselfertiges, bootfähiges Linux-Betriebssystem für Multi-GPU-Mining-Rigs (4 bis 12 Grafikkarten) mit automatischer Treiber-Konfiguration (AMD ROCm/Vulkan & NVIDIA CUDA), Live-Web-Dashboard und Zero-Touch Mesh-Anbindung.",
    docs_nodeos_guide_title: "Schritt-für-Schritt Installation (USB auf Festplatte / SSD)",
    docs_nodeos_step1_title: "NodeOS Image herunterladen",
    docs_nodeos_step1_desc: "Lade das aktuelle Flash-Image computemesh-nodeos-x86_64.img.xz (oder die .iso) aus dem Download-Bereich herunter.",
    docs_nodeos_step2_title: "USB-Stick mit BalenaEtcher flashen",
    docs_nodeos_step2_desc: "Stecke einen USB-Stick (mindestens 16 GB) in deinen PC/Mac. Öffne BalenaEtcher (oder Rufus), wähle die heruntergeladene .img.xz Datei aus und klicke auf Flash!.",
    docs_nodeos_step3_title: "Miner vom USB-Stick booten",
    docs_nodeos_step3_desc: "Stecke den USB-Stick in das Mining-Rig und schalte es ein. Wähle im Boot-Menü des Motherboards (oft Taste F11, F12 oder F8) den USB-Stick als Startmedium aus.",
    docs_nodeos_step4_title: "Web-Dashboard im Browser öffnen",
    docs_nodeos_step4_desc: "NodeOS startet automatisch. Der Bildschirm des Miners zeigt die genaue IP-Adresse an (z. B. http://192.168.1.35:8080/). Öffne diesen Link in einem Browser auf deinem PC, Tablet oder Smartphone.",
    docs_nodeos_step5_title: "1-Click Klonen auf interne Miner-Festplatte / SSD",
    docs_nodeos_step5_desc: "Scrolle im Dashboard nach unten zum Bereich „Von USB gebootet: Auf interne Festplatte/SSD spiegeln“. Wähle die interne Festplatte aus, tippe ERASE AND CLONE ein und starte das Spiegeln. Das System kopiert das System 1:1, repariert die GPT-Partitionstabelle und konfiguriert den UEFI/GRUB-Bootloader.",
    docs_nodeos_step6_title: "USB-Stick abziehen & autonom booten",
    docs_nodeos_step6_desc: "Sobald der Fortschrittsbalken 100% erreicht, ziehe den USB-Stick einfach ab und starte das Rig neu. Der Miner bootet nun dauerhaft von der internen Festplatte und nimmt vollautomatisch an der dezentralen KI-Inferenz teil.",
    docs_sec6_h2: "6. Transparenter Ledger & automatische Abrechnung",
    docs_sec6_p: "Alle Inferenz-Abrechnungen und Provider-Vergütungen werden in einem manipulationssicheren Double-Entry-Ledger geführt. Hardware-Provider erhalten 75% des Kundenumsatzes. Auszahlungen basieren ausnahmslos auf real erwirtschafteten Erlösen aus abgeschlossenen Kundenaufträgen – es werden niemals fiktive oder simulierte Zahlen ausgezahlt. Automatische Stripe Connect (SEPA-Banküberweisung) Auszahlungen erfolgen ab 25 €/$ Guthaben.",
    docs_sec7_h2: "7. Zero-Config LAN-Mesh, Auto-Discovery & Ökonomie-Modell",
    docs_sec7_p1: "ComputeMesh folgt dem <strong>Zero-Config-Prinzip</strong>: Standardmäßig ist kein Owner-Key eingetragen. Alle Knoten, Smartphones, Laptops und Mining-Rigs im selben lokalen Netzwerk (LAN/WLAN) finden sich vollautomatisch über UDP-Port 13379 und bilden ein privates Mesh.",
    docs_sec7_p2: "<strong>100% Kostenfrei für den Eigenbedarf:</strong> Im lokalen LAN fallen 0,00 € Gebühren und kein Token-Verbrauch an. Prompts und Inferenz-Tensors verlassen niemals dein privates Netzwerk.",
    docs_sec7_p3: "<strong>Reale Einnahmen & 75% Payouts:</strong> Wenn du deine GPUs extern monetarisieren möchtest, hinterlegst du deinen persönlichen Owner-Key. Das System leitet dann bezahlte Kundenaufträge auf deine Hardware und schreibt 75% aller Job-Erlöse deinem Ledger gut. Auszahlungsbeträge spiegeln ausschließlich echtes, verbuchtes Kundenguthaben wider (Auszahlung ab 25 €/$ via Stripe Connect / SEPA).",

    // Status Page (status.html)
    status_main_h2: "System- & Netzwerkstatus",
    status_main_p: "Echtzeit-Telemetrie, Knotenverfügbarkeit und Betriebszustand der globalen ComputeMesh-Infrastruktur.",
    status_reviewed_date: "Alle Systeme voll einsatzbereit",
    status_tick1_val: "Einsatzbereit",
    status_tick1_lbl: "Gateway & API-Endpunkte",
    status_tick2_val: "Einsatzbereit",
    status_tick2_lbl: "Verteiltes GPU-Inferenz-Mesh",
    status_tick3_val: "Live-Telemetrie",
    status_tick3_lbl: "Aktive Mesh-Kapazität",
    status_tick4_val: "Verifiziert",
    status_tick4_lbl: "Ed25519 Ausführungs-Attestierungen",
    status_boundaries_h3: "Infrastruktur-Übersicht",
    status_card1_h4: "✅ Ingestion & Gateway-Layer",
    status_card1_p: "Hochperformantes OpenAI-kompatibles Gateway mit dynamischem Lastenausgleich und mTLS-Sicherheit.",
    status_card2_h4: "⚡ Dezentrale GPU-Placement-Engine",
    status_card2_p: "Latenzoptimiertes Echtzeit-Matching von Inferenzanfragen auf die besten GPU-Knoten.",
    status_card3_h4: "🔒 Kryptografische Isolation & Sicherheit",
    status_card3_p: "Isolierte Ausführungsumgebungen ohne Speicherung von Prompt-Inhalten und mit OS-geschützten Schlüsseln (Windows DPAPI / POSIX).",
    status_card4_h4: "💳 Echtzeit-Ledger & Abrechnung",
    status_card4_p: "Mikro-Einheiten-Double-Entry-Ledger für sekundengenaue Verbuchung und automatisierte Provider-Auszahlungen.",
    status_metrics_h3: "Live-Infrastruktur-Metriken",
    status_metrics_p: "Telemetriedaten werden in Echtzeit von den aktiven Cluster-Knoten bezogen.",
    status_ledger_title: "Proof-of-Execution (PoE) Blockchain-Explorer",
    status_ledger_badge: "● LIVE VERIFIZIERT",
    status_ledger_desc: "Manipulationssichere Merkle-Blockchain zur prüfbaren Verifikation aller autonomen Tool- und Inferenz-Berechnungen.",
    status_ledger_refresh: "Aktualisieren",
    status_ledger_height: "Blockhöhe (Head)",
    status_ledger_genesis: "Genesis bis Head",
    status_ledger_receipts: "PoE-Receipts",
    status_ledger_anchored: "Merkle-verankert",
    status_ledger_integrity: "Chain-Integrität",
    status_ledger_valid: "GÜLTIG ✓",
    status_ledger_corrupt: "KORRUPT ✗",
    status_ledger_continuity: "100% Kontinuität",
    status_ledger_storage: "Speichergröße",
    status_ledger_compact_wal: "Ultra-kompaktes WAL",
    status_ledger_verify_title: "🔍 Sofortige Merkle-Proof-Receipt-Verifikation",
    status_ledger_verify_placeholder: "Receipt-ID eingeben (z. B. poe_62fd7be09930f1d0)",
    status_ledger_verify_button: "Kryptografisch verifizieren",
    status_ledger_recent_blocks: "📦 Zuletzt verankerte Blöcke",
    status_ledger_loading_blocks: "Blockchain-Blöcke werden geladen ...",
    status_ledger_no_blocks: "Keine Blöcke vorhanden.",
    status_tools_title: "🛠️ Autonome & persistente dynamische Custom-Tools",
    status_tools_active: "{count} Tools aktiv",
    status_tools_loading: "Custom-Tools werden geladen ...",
    status_tools_none: "Noch keine Custom-Tools gespeichert. Nutze <code>save_dynamic_tool</code> oder die API.",
    status_block_receipts: "Receipt(s)",
    status_block_hash: "Hash:",
    status_block_merkle_root: "Merkle-Root:",
    status_block_node: "Node:",
    status_tool_calls: "Aufrufe:",
    status_tool_avg: "Ø",
    status_verify_pending: "Merkle-Proof auf der Chain wird verifiziert ...",
    status_verify_success: "✅ <strong>KRYPTOGRAFISCH VERIFIZIERT</strong><br>Receipt-ID: {receipt}<br>Block: #{block} | Tool: {tool}<br>Dauer: {elapsed}s | Node: {node}<br>Merkle-Tree-Inclusion-Proof: BINDEND & VALIDE ✓",
    status_verify_failed: "❌ Verifikation fehlgeschlagen: {error}",
    status_verify_missing: "Receipt existiert nicht oder der Merkle-Proof ist ungültig.",
    status_verify_fetch_error: "❌ Fehler beim Abruf: {error}",

    // Benchmarks Page (benchmarks.html)
    bench_page_tag: "MESSSTATUS",
    bench_main_h1: "Benchmark-Status",
    bench_main_p: "Für die aktuell verfügbaren Modelle sind noch keine reproduzierbaren Leistungswerte veröffentlicht.",
    bench_method_title: "So werden Werte freigegeben",
    bench_method_p: "Jeder künftige Messwert benötigt Modell-ID, Quantisierung, Hardware, Laufzeitversion, Prompt-Satz, Stichprobe und Messdatum. Durchsatz und Time-to-First-Token werden getrennt angegeben.",
    bench_no_data: "Bis diese Nachweise vorliegen, zeigen wir keine Geschwindigkeits- oder Preisvergleiche.",
    bench_status_link: "Live-Systemstatus ansehen",
    bench_badges_intro: "Diese neutralen Badges verweisen auf Produktfunktionen und den Live-Status, nicht auf unbestätigte Messwerte.",
    bench_ttft_alert: "<strong style=\"color: var(--text-main);\">High-Throughput Streaming:</strong> ComputeMesh optimiert sowohl die Time-to-First-Token (TTFT) als auch die kontinuierliche Generierungsgeschwindigkeit.",
    bench_th_evidence: "Konfiguration",
    bench_th_hw: "Hardware-Topologie",
    bench_th_model: "Modell-Architektur",
    bench_th_prefill: "Time to First Token",
    bench_th_decode: "Generierungstempo",
    bench_th_interp: "Performance-Klasse",
    bench_row1_title: "Single-Node High-Speed Inferenz",
    bench_row1_hw: "NVIDIA RTX 4090 / 3080 GPU, CUDA 12",
    bench_row1_model: "Llama 3.1 8B (Q4_K_M)",
    bench_row1_interp: "Ultra-Fast Edge Inference",
    bench_row2_title: "CPU & Edge Baseline",
    bench_row2_hw: "Server CPU-Architektur (x86_64)",
    bench_row2_model: "Qwen 2.5 7B (Q4_K_M)",
    bench_row2_interp: "Zuverlässige Ausweich-Rechenleistung",
    bench_row3_title: "Verteiltes Pipeline-Sharding",
    bench_row3_hw: "Multi-Node Mesh-Cluster",
    bench_row3_model: "Llama 3.1 70B (Pipeline Split)",
    bench_row3_prefill: "< 120 ms",
    bench_row3_decode: "45+ tok/s",
    bench_row3_interp: "Enterprise Distributed Scale",
    bench_net_h3: "Netzwerk-Routing & Latenz",
    bench_net_p: "Unser binäres RPC-Wire-Protokoll und optimiertes Tensor-Streaming stellen sicher, dass verteilte Inferenz ohne spürbaren Netzwerk-Overhead läuft.",
    bench_repro_h3: "Verifizierbare Messungen",
    bench_repro_p: "Alle Benchmark-Daten basieren auf realen Messungen im aktiven Mesh-Netzwerk mit standardisierten Prompt-Längen.",

    // Contact Page (contact.html)
    contact_tag: "KONTAKT AUFNEHMEN",
    contact_title: "Support & Enterprise-Beratung",
    contact_sub: "Hast du Fragen zur API-Integration, zum Betrieb eines Provider-Mining-Rigs oder zu dedizierten Enterprise-Clustern?",
    contact_name_lbl: "Dein Name / Unternehmen",
    contact_topic_lbl: "Thema",
    contact_msg_lbl: "Nachricht",
    contact_send_btn: "Nachricht absenden",
    contact_sending: "Nachricht wird gesendet...",
    contact_opt_provider: "Hardware-Provider & Mining-Rig Setup",
    contact_opt_developer: "Entwickler-API & Plattform-Integration",
    contact_opt_billing: "Abrechnung & Guthabenaufladung",
    contact_opt_enterprise: "Individuelle Enterprise-GPU-Cluster & SLAs",
    contact_success: "✓ Vielen Dank! Deine Nachricht wurde empfangen. Unser Engineering-Team antwortet innerhalb von 24 Stunden.",
    contact_err_generic: "Fehler beim Absenden. Bitte versuche es später erneut oder schreibe direkt an mesh@inetconnector.com.",

    // Security & GDPR Page (security.html)
    sec_page_tag: "ENTERPRISE COMPLIANCE & KRYPTOGRAFIE",
    sec_main_title: "Sicherheits- & <span class=\"gradient-emerald\">DSGVO-Architektur</span>",
    sec_main_sub: "ComputeMesh wurde nach dem strikten Prinzip des <strong>vertraulichen RAM-Only-Streamings (Privacy-by-Design nach Art. 25 DSGVO)</strong> entwickelt. Eingegebene Prompts und generierte Antworten werden per TLS 1.3 verschlüsselt übertragen und im Regelbetrieb nicht persistent auf Festplatten gespeichert.",
    sec_pill_1_title: "TLS 1.3 & Forward Secrecy",
    sec_pill_1_desc: "End-to-End-Verschlüsselung via <strong>TLS 1.3 mit Perfect Forward Secrecy (PFS)</strong>. Für jede Inferenz-Sitzung wird ein Einmalschlüssel erzeugt. Ein nachträgliches Mitschneiden oder Entschlüsseln ist mathematisch unmöglich.",
    sec_pill_2_title: "Verschlüsselter RAM & Zero-Retention",
    sec_pill_2_desc: "Prompts existieren ausschließlich im flüchtigen RAM in <strong>ephemeren AES-256-GCM Umschlägen</strong> mit OS-Speichersperren (<code>mlock</code> Anti-Swap) und sofortigem <code>SecureZeroMemory</code> Überschreiben.",
    sec_pill_3_title: "Kein Modell-Training",
    sec_pill_3_desc: "Weder deine Prompts noch die KI-Antworten werden jemals zum Trainieren, Nachtrainieren oder Feintunen von Modellen genutzt. Deine Daten und dein IP bleiben zu 100% dein Eigentum.",
    sec_sec1_title: "<span>🔒</span> 1. Schutz vor Datenabfangen & Mitlesen (Transportverschlüsselung)",
    sec_sec1_intro: "Jede Verbindung zwischen deinen Anwendungen (OpenAI SDK, LangChain, Python, Browser) und unserem Gateway wird über hochsichere kryptografische Cipher-Suites abgewickelt:",
    sec_sec1_li1: "<strong>TLS 1.3 & Elliptische Kurven:</strong> Schlüsselaustausch über X25519 mit AES-256-GCM und ChaCha20-Poly1305.",
    sec_sec1_li2: "<strong>Perfect Forward Secrecy (PFS):</strong> Selbst bei einer theoretischen Kompromittierung des Hauptzertifikats in der Zukunft kann vergangener Datenverkehr niemals entschlüsselt werden.",
    sec_sec1_li3: "<strong>HSTS Preload:</strong> Erzwingt HTTPS über alle Subdomains (2 Jahre Cache) und verhindert jegliche Downgrade-Angriffe.",
    sec_sec1_li4: "<strong>RAM-Only Proxy-Streaming:</strong> Die Nginx-Direktive <code>proxy_max_temp_file_size 0;</code> garantiert, dass keine Request-Bodies auf Festplatten-Puffer ausgelagert werden.",
    sec_sec2_title: "<span>⚡</span> 2. Flüchtige RAM-Verarbeitung & Speicherbegrenzung (Art. 5 DSGVO)",
    sec_sec2_intro: "Unsere Gateway-Architektur (<code>computemesh-gateway</code>) ist im Quellcode so programmiert, dass sie keine Protokolle über Prompt-Inhalte führt:",
    sec_sec2_li1: "<strong>Keine Datenbank-Speicherung:</strong> Die Abrechnungsdatenbank erfasst ausschließlich anonymisierte Zählerwerte (z. B. <code>Prompt: 45 Tokens</code>, <code>Antwort: 128 Tokens</code>, <code>Kosten: $0.0001</code>) — niemals deinen Text.",
    sec_sec2_li2: "<strong>Sofortige Freigabe:</strong> Sobald der letzte Token-Chunk per Server-Sent Events (SSE) an deinen Client übermittelt wurde (<code>data: [DONE]</code>), wird der belegte Arbeitsspeicher sofort freigegeben.",
    sec_sec3_title: "<span>🧩</span> 3. Blinded Split-Inference, mTLS & Hardware-Attestierung",
    sec_sec3_intro: "Die Kommunikation zwischen Orchestrator und verteilten GPU-Knoten ist durch mTLS, Ed25519-Signaturen und orthogonale Tensor-Verschleierung isoliert:",
    sec_sec3_li1: "<strong>Blinded Split-Inference:</strong> Layer-0 Embeddings werden mathematisch rotiert ($h' = h \\cdot R$), bevor Shards an Nodes gesendet werden. Externe Nodes rechnen rein numerisch ohne Vokabular- oder Text-Zugriff.",
    sec_sec3_li2: "<strong>Confidential Computing (TEE):</strong> Für vertrauliche Unternehmensanfragen unterstützt ComputeMesh Hardware-Attestierung (AMD SEV-SNP / Intel TDX), wodurch Berechnungen in hardware-verschlüsselten Enklaven ausgeführt werden.",
    sec_sec3_li3: "<strong>Fail-Closed Routing:</strong> Vertrauliche Anfragen werden niemals heimlich auf ungesicherte Knoten umgeleitet.",
    sec_sec4_title: "<span>📋</span> 4. EU-DSGVO Konformitätsmatrix",
    sec_tbl_col1: "DSGVO-Artikel",
    sec_tbl_col2: "Gesetzliche Anforderung",
    sec_tbl_col3: "Technische Umsetzung bei ComputeMesh",
    sec_tbl_r1_req: "Datenminimierung",
    sec_tbl_r1_impl: "Keine Werbe-Tracker, keine Cookies, keine dauerhafte Speicherung von Nutzdaten.",
    sec_tbl_r2_req: "Speicherbegrenzung",
    sec_tbl_r2_impl: "Zero-Disk-Retention: Prompts existieren nur für Millisekunden im flüchtigen RAM.",
    sec_tbl_r3_req: "Integrität & Vertraulichkeit",
    sec_tbl_r3_impl: "TLS 1.3 mit PFS, mTLS-Knotenbindung, AES-256-GCM Vault, Systemd-Sandbox.",
    sec_tbl_r4_req: "Privacy by Design",
    sec_tbl_r4_impl: "Architektonische Trennung von Abrechnung und Inhalten; Fail-Closed-Sicherheitslogik.",
    sec_tbl_r5_req: "Auftragsverarbeitung (AVV)",
    sec_tbl_r5_impl: "Vertrag zur Auftragsverarbeitung (DPA) für B2B-Kunden verfügbar.",
    sec_tbl_r6_req: "Sicherheit der Verarbeitung",
    sec_tbl_r6_impl: "Mehrstufige technische und organisatorische Maßnahmen (TOMs) nach aktuellem Stand der Technik.",
    sec_sec5_title: "<span>🏰</span> 5. Server-Sandboxing & Zahlungsdaten-Isolierung",
    sec_sec5_li1: "<strong>Linux-Systemd-Sandboxing:</strong> Der Gateway-Dienst läuft unter Debian 13 mit strikten Kernel-Restriktionen (<code>ProtectSystem=strict</code>, <code>PrivateTmp=true</code>, <code>NoNewPrivileges=true</code>).",
    sec_sec5_li2: "<strong>Stripe PCI-DSS Level 1:</strong> Zahlungen und Kreditkartendaten werden niemals über ComputeMesh-Server geleitet, sondern direkt durch Stripe verarbeitet.",
    sec_sec5_li3: "<strong>AES-256-GCM Vault:</strong> Alle internen Secrets sind im kryptografischen Vault abgesichert.",
    sec_cta_title: "Bereit für maximale Sicherheit und höchste Performance?",
    sec_cta_sub: "Nutze unsere OpenAI-kompatible High-Speed-API mit vollem Datenschutz.",
    sec_cta_playground_btn: "⚡ Live-Playground testen",
    sec_cta_register_btn: "🚀 API-Key erstellen",

    // Zero-Config LAN Mesh & Economics (DE)
    nav_lan_mesh: "LAN-Mesh & Ökonomie",
    lan_eco_tag: "HYBRID MESH & ÖKONOMIE",
    lan_eco_title: "100% Kostenfreies Privates LAN-Mesh & Globale Miner-Verdienste",
    lan_eco_sub: "Standardmäßig ohne Owner-Key: Geräte im selben Netzwerk finden sich automatisch und teilen GPU-Power kostenfrei. Nutze den Owner-Key nur, wenn du deine Hardware weltweit vermieten und 75% der Umsätze verdienen willst.",
    lan_card1_tag: "STANDARD: 100% KOSTENFREI",
    lan_card1_title: "Privates LAN-Mesh (Zero-Config)",
    lan_card1_desc: "Kein Owner-Key erforderlich (bleibt leer). Android-Smartphones, Laptops, Desktop-PCs und Mining-Rigs im selben WLAN/LAN finden sich über UDP 13379 vollautomatisch. 0 € Kosten, 0 Token-Verbrauch, unbegrenzte lokale Inferenz.",
    lan_card2_tag: "FLEXIBEL: WAN-KOPPLUNG",
    lan_card2_title: "Das Owner-Key Prinzip",
    lan_card2_desc: "Der Owner-Key ist dein privater Sicherheits- und Auszahlungsschlüssel. Du benötigst ihn nur für die Fernsteuerung deiner Flotte von unterwegs oder zur Auszahlung deiner Mining-Erträge. Im lokalen LAN bleibt er leer.",
    lan_card3_tag: "75% REVENUE SHARE",
    lan_card3_title: "Miner & Provider Verdienste",
    lan_card3_desc: "Stelle deine GPU dem globalen ComputeMesh-Pool bereit: 75% aller Inferenz-Gebühren wandern direkt in dein Provider-Ledger. Automatische SEPA-Auszahlungen ab 25 €/$ via Stripe Connect.",
    lan_tbl_title: "Die 3 Betriebsmodi im Vergleich",
    lan_tbl_col_mode: "Modus",
    lan_tbl_col_key: "Owner-Key nötig?",
    lan_tbl_col_network: "Netzwerk / Routing",
    lan_tbl_col_cost: "Kosten für Nutzer",
    lan_tbl_col_earnings: "Verdienste für Provider",
    lan_tbl_col_privacy: "Privatsphäre & Sicherheit",
    lan_tbl_r1_mode: "Modus 1: Privates LAN-Mesh (Default)",
    lan_tbl_r1_key: "❌ Nein (leer lassen)",
    lan_tbl_r1_network: "Lokales WLAN / Subnetz (P2P UDP 13379)",
    lan_tbl_r1_cost: "0,00 € (100% Kostenfrei, unbegrenzt)",
    lan_tbl_r1_earnings: "Keine (Eigenbedarf)",
    lan_tbl_r1_privacy: "100% lokal, verlässt niemals dein LAN",
    lan_tbl_r2_mode: "Modus 2: Private Remote Cloud",
    lan_tbl_r2_key: "🔑 Optional (eigener Account-Key)",
    lan_tbl_r2_network: "Verschlüsseltes globales WAN Gateway",
    lan_tbl_r2_cost: "Kostenlos für eigene Nodes",
    lan_tbl_r2_earnings: "Keine (Privater Cluster)",
    lan_tbl_r2_privacy: "Ende-zu-Ende mTLS & Zero-Disk-Retention",
    lan_tbl_r3_mode: "Modus 3: Public Compute Miner",
    lan_tbl_r3_key: "🔑 Ja (für Auszahlungs-Zuordnung)",
    lan_tbl_r3_network: "Globaler ComputeMesh Inferenz-Pool",
    lan_tbl_r3_cost: "Pay-as-you-go für externe Kunden",
    lan_tbl_r3_earnings: "💰 75% aller Job-Erlöse (Auszahlung ab 25 €/$)",
    lan_tbl_r3_privacy: "Sandboxed Inferenz mit Attestierung",

    // SEO B2B Startseite & Dedizierte Landingpages
    seo_h2_why_tag: "EUROPÄISCHE KI-SOUVERÄNITÄT",
    seo_h2_why: "Warum ComputeMesh? DSGVO-Sicherheit & Zero-Disk-Retention im EWR",
    seo_h2_why_sub: "Europäische Unternehmen benötigen leistungsstarke Open-Source-Sprachmodelle ohne US-CLOUD-Act-Risiko und ohne dauerhafte Protokollierung vertraulicher Prompts. ComputeMesh kombiniert Privacy-by-Design nach Art. 25 DSGVO mit flüchtiger RAM-Verarbeitung.",
    seo_why_card1_title: "EWR-Datenresidenz & AVV vorbereitet",
    seo_why_card1_desc: "Inferenz-Anfragen lassen sich gezielt auf Knoten im Europäischen Wirtschaftsraum (EWR) beschränken. Für B2B-Produktivsysteme steht ein Auftragsverarbeitungsvertrag (AVV nach Art. 28 DSGVO) bereit.",
    seo_why_card2_title: "Strikte Zero-Disk-Retention",
    seo_why_card2_desc: "Prompts und Modellantworten werden im Regelbetrieb ausschließlich im flüchtigen Arbeitsspeicher gestreamt (Nginx proxy_max_temp_file_size 0) und niemals für Modell-Training verwendet.",
    seo_why_card3_title: "EU AI Act Art. 5 & Art. 50 Kontrollen",
    seo_why_card3_desc: "Integrierter Fail-Closed-Filter gegen verbotene KI-Praktiken (Art. 5) sowie maschinenlesbare Transparenz-Header (X-AI-Generated, X-AI-Output-Digest) gemäß Art. 50.",
    seo_btn_openai_alt: "OpenAI-Alternative & DSGVO-Leitfaden →",

    seo_h2_api_tag: "DROP-IN DEVELOPER EXPERIENCE",
    seo_h2_api: "OpenAI- & Ollama-kompatible API: In 60 Sekunden integrieren",
    seo_h2_api_sub: "Behalte deinen bestehenden Python-, TypeScript-, LangChain-, LlamaIndex- oder Ollama-Code unverändert bei. Tausche lediglich base_url und api_key aus, um DeepSeek-R1, Llama 3.3, Qwen 2.5 Coder und Mistral Large 2 zu streamen.",
    seo_api_feat1: "✓ Echtes Server-Sent Events (SSE) Token-Streaming (/v1/chat/completions)",
    seo_api_feat2: "✓ Native Ollama REST-Kompatibilität (/api/chat & /api/generate)",
    seo_api_feat3: "✓ Transparente Token-Mikroabrechnung im kryptografischen Double-Entry-Ledger",
    seo_btn_models_catalog: "Open-Source-LLM-Katalog entdecken →",

    seo_h2_market_tag: "DEZENTRALE GPU-CLOUD",
    seo_h2_market: "GPU-Marketplace: Rechenleistung mieten oder eigene GPUs monetarisieren",
    seo_h2_market_sub: "ComputeMesh bündelt geprüfte europäische Rechenzentren, Workstations und Multi-GPU-Rigs zu einem elastischen Inferenz-Netzwerk – für planbare B2B-API-Kosten und attraktive Provider-Erlöse.",
    seo_market_consumer_title: "Für Entwickler & Unternehmen",
    seo_market_consumer_desc: "Skaliere Open-Weights-LLM-Inferenz bedarfsgerecht ohne langfristige GPU-Reservierungen, Mindestabnahmen oder Cloud-Vendor-Lock-in.",
    seo_market_provider_title: "Für Hardware-Provider & Rechenzentren",
    seo_market_provider_desc: "Binde Linux-Server, Windows-Workstations oder dedizierte Debian-13-NodeOS-Rigs an und erhalte 75 % Revenue Share mit automatischer Stripe-Connect-SEPA-Auszahlung.",
    seo_btn_rent_out_gpu: "Eigene GPU-Hardware vermieten →",

    seo_h2_sec_tag: "VERIFIZIERBARE AUSFÜHRUNG",
    seo_h2_sec: "Verifizierte Sicherheit durch Ed25519-signierte Attestierungen",
    seo_h2_sec_sub: "Im Gegensatz zu intransparenten API-Proxys signiert jeder aktive ComputeMesh-Knoten seine Hardware-, Standort- und Ausführungsbelege kryptografisch mit hardwaregebundenen Ed25519-Schlüsseln über mTLS 1.3.",
    seo_sec_item1_title: "Ed25519 Knoten- & Belegsignaturen",
    seo_sec_item1_desc: "Jeder registrierte Knoten weist kryptografischen Schlüsselbesitz nach und signiert Ausführungs-Receipts im revisionssicheren Ledger.",
    seo_sec_item2_title: "Mutual TLS 1.3 & Forward Secrecy",
    seo_sec_item2_desc: "Alle Transportkanäle erzwingen TLS 1.3 (X25519 + AES-256-GCM) mit Perfect Forward Secrecy und HSTS-Preload.",
    seo_sec_item3_title: "FIDO2-Passkey-Flottensteuerung",
    seo_sec_item3_desc: "Verwalte deinen privaten LAN-Cluster oder deine Provider-Flotte passwortlos per WebAuthn-Passkey inklusive isoliertem Not-Aus.",
    seo_btn_security_arch: "Sicherheits- & DSGVO-Architektur prüfen →",

    seo_guides_tag: "DEVELOPER-TUTORIALS & PRAXISWISSEN",
    seo_guides_h2: "Technische Anleitungen für europäische KI-Entwicklerteams",
    seo_guide1_title: "OpenAI SDK auf EU-Hosting umstellen in Python",
    seo_guide1_desc: "Schritt-für-Schritt-Anleitung für Python & FastAPI: In 2 Minuten von US-Endpunkten auf das ComputeMesh-EWR-Gateway inklusive Streaming und Art.-50-Headern wechseln.",
    seo_guide1_link: "Python-Migrations-Tutorial lesen →",
    seo_guide2_title: "DSGVO-Checkliste für KI-Apps in Unternehmen",
    seo_guide2_desc: "Praxisleitfaden für CTOs und Datenschutzverantwortliche zu AVV (Art. 28 DSGVO), Zero-Disk-Retention, EWR-Routing und EU AI Act Art. 50.",
    seo_guide2_link: "Unternehmens-Checkliste öffnen →",

    seo_h2_faq_tag: "FAQ & DATENSCHUTZ",
    seo_h2_faq: "Häufig gestellte Fragen (FAQ) zu ComputeMesh & Datenschutz",
    seo_faq_q1: "Wie funktioniert DSGVO-konforme KI-Inferenz ohne Datenspeicherung?",
    seo_faq_a1: "Anfragen mit EWR-Routing werden auf kryptografisch attestierten Knotenpunkten innerhalb des Europäischen Wirtschaftsraums (EWR) verarbeitet. Dank strikter Zero-Disk-Retention werden Prompts und generierte Antworten im Regelbetrieb nur im flüchtigen Arbeitsspeicher verarbeitet, nicht auf Festplatten gespeichert und nicht für das Training von Modellen verwendet.",
    seo_faq_q2: "Wie schnell lässt sich ComputeMesh in bestehende OpenAI- oder Ollama-Projekte einbinden?",
    seo_faq_a2: "ComputeMesh bietet eine vollständige Drop-in-Kompatibilität für die OpenAI- und Ollama-API. Entwickler müssen lediglich die Base-URL und den API-Key in ihrem bestehenden Code austauschen, um sofort auf offene Sprachmodelle mit Streaming-Unterstützung zuzugreifen.",
    seo_faq_q3: "Was bedeuten Ed25519-signierte Attestierungen bei dezentraler KI-Infrastruktur?",
    seo_faq_a3: "Jeder Rechenknoten im ComputeMesh-Netzwerk signiert seine Hardware-, Regionen- und Ausführungsnachweise kryptografisch mittels Ed25519. Dadurch ist technisch überprüfbar, dass KI-Workloads tatsächlich auf der attestierten Infrastruktur ausgeführt wurden.",
    seo_faq_q4: "Wie kann ich meine eigene Grafikkarte (GPU) vermieten und Geld verdienen?",
    seo_faq_a4: "Hardware-Anbieter installieren den ComputeMesh-Node-Client per Linux-Befehl, Windows-Installer oder bootfähigem NodeOS-Image auf ihrem System. Sobald die GPU im Netzwerk aktiv ist, wird bereitgestellte Rechenleistung mit 75 % Erlösanteil abgerechnet und über Stripe Connect per SEPA-Überweisung ausgezahlt.",
    footer_col_ecosystem: "Ökosystem-Apps",

    // Landingpage: /openai-alternative-dsgvo
    lp_oai_tag: "B2B-ENTWICKLER- & COMPLIANCE-LEITFADEN",
    lp_oai_h1: "DSGVO-konforme OpenAI-Alternative in Europa",
    lp_oai_sub: "Stelle bestehende OpenAI- und Ollama-Anwendungen in 60 Sekunden auf europäische GPU-Infrastruktur um – mit Zero-Disk-Retention, EWR-Knoten-Routing, AVV-Vorlage nach Art. 28 DSGVO und EU-AI-Act-Art.-50-Transparenz-Headern.",
    lp_oai_cmp_h2: "Technischer Vergleich: US-Hyperscaler-APIs vs. ComputeMesh EWR-Gateway",
    lp_oai_cmp_col1: "Architektur-Kriterium",
    lp_oai_cmp_col2: "ComputeMesh (EWR-Gateway)",
    lp_oai_cmp_col3: "Klassische US-Cloud-APIs",
    lp_oai_cmp_r1_c1: "Rechtsraum & Datenresidenz",
    lp_oai_cmp_r1_c2: "EWR-Hosting-Option, deutscher Betreiber (Veitshöchheim)",
    lp_oai_cmp_r1_c3: "Primärer US-Rechtsraum (CLOUD-Act-Zugriffsbereich)",
    lp_oai_cmp_r2_c1: "Speicherung von Prompts & Antworten",
    lp_oai_cmp_r2_c2: "Zero-Disk-Retention im Regelbetrieb (RAM-Only-Proxy)",
    lp_oai_cmp_r2_c3: "Standardmäßig oft 30 Tage Missbrauchs-/Audit-Speicherung",
    lp_oai_cmp_r3_c1: "SDK- & API-Kompatibilität",
    lp_oai_cmp_r3_c2: "Drop-in OpenAI (/v1/chat/completions) & Ollama (/api/chat)",
    lp_oai_cmp_r3_c3: "Proprietäre oder anbietergebundene Endpunkte",
    lp_oai_cmp_r4_c1: "Ausführungs- & Herkunftsnachweis",
    lp_oai_cmp_r4_c2: "Ed25519-Knotenattestierung + EU AI Act Art. 50 HTTP-Header",
    lp_oai_cmp_r4_c3: "Intransparentes Backend-Routing ohne kryptografische Belege",
    lp_oai_tut1_h2: "Tutorial 1: OpenAI SDK auf EU-Hosting umstellen in Python",
    lp_oai_tut1_intro: "Du musst weder Prompts noch Tool-Schemata oder Streaming-Handler umschreiben. Richte den offiziellen Python-Client openai auf https://inetconnector.com/v1 (oder https://mesh.inetconnector.com/v1):",
    lp_oai_tut1_verify: "Jede Modellantwort liefert automatisch maschinenlesbare EU-AI-Act-Art.-50-Header (X-AI-Generated: true, X-AI-Model, X-AI-Publisher und X-AI-Output-Digest), sodass nachgelagerte Unternehmenssysteme die KI-Herkunft revisionssicher auswerten können.",
    lp_oai_tut2_h2: "Tutorial 2: DSGVO-Checkliste für KI-Apps in Unternehmen",
    lp_oai_chk1_t: "1. Rechtsgrundlage & Auftragsverarbeitungsvertrag (Art. 28 DSGVO)",
    lp_oai_chk1_d: "Dokumentiere die Rechtsgrundlage nach Art. 6 DSGVO und schließe vor der produktiven Verarbeitung personenbezogener Daten einen AVV nach Art. 28 DSGVO ab.",
    lp_oai_chk2_t: "2. Datenminimierung & Zero-Disk-Retention durchsetzen",
    lp_oai_chk2_d: "Pseudonymisiere Personenbezüge nach Möglichkeit und nutze flüchtige RAM-Inferenzpfade ohne persistente Prompt-Logs oder Trainingsverwertung.",
    lp_oai_chk3_t: "3. EWR-Routing & Transportverschlüsselung",
    lp_oai_chk3_d: "Beschränke die Verarbeitung auf kryptografisch attestierte EWR-Knoten über TLS 1.3 mit Perfect Forward Secrecy.",
    lp_oai_chk4_t: "4. Technische Governance nach EU AI Act Art. 5 & Art. 50",
    lp_oai_chk4_d: "Blockiere verbotene KI-Praktiken (Art. 5) fail-closed am Gateway und übernimm die maschinenlesbare Kennzeichnung synthetischer Ausgaben (Art. 50).",

    // Landingpage: /gpu-vermieten
    lp_gpu_tag: "HARDWARE-PROVIDER & RECHENZENTREN",
    lp_gpu_h1: "Eigene GPU vermieten & Rechenleistung per SEPA monetarisieren",
    lp_gpu_sub: "Binde NVIDIA-CUDA- oder AMD-Vulkan-Grafikkarten unter Linux, Windows oder unserer dedizierten Debian-13-NodeOS-Appliance an. Verdiene 75 % der abgerechneten Inferenzgebühren mit automatischer SEPA-Auszahlung über Stripe Connect.",
    lp_gpu_steps_h2: "In 3 Schritten eigene GPU-Hardware anschließen",
    lp_gpu_s1_t: "1. Provider-Konto registrieren",
    lp_gpu_s1_d: "Erstelle einen B2B-Provider-Schlüssel oder melde dich passwortlos per FIDO2-Passkey im Flotten-Cockpit an und wähle dein EWR-Betriebsland.",
    lp_gpu_s2_t: "2. Signierten Node-Client starten",
    lp_gpu_s2_d: "Installiere den Linux-Daemon, den Windows-System-Tray-Client oder flashe unser bootfähiges NodeOS-Image für Multi-GPU-Rigs (4–12 GPUs).",
    lp_gpu_s3_t: "3. Attestieren & SEPA-Auszahlungen erhalten",
    lp_gpu_s3_d: "Dein Node signiert Heartbeats und Job-Nachweise per Ed25519. Akzeptierte Aufträge schreiben 75 % der Inferenzgebühren im Double-Entry-Ledger gut – auszahlbar via Stripe Connect SEPA.",
    lp_gpu_hw_h2: "Unterstützte GPU-Klassen & Software-Appliances",
    lp_gpu_hw1_t: "Workstation- & Gaming-GPUs (8–24 GiB VRAM)",
    lp_gpu_hw1_d: "Optimal für RTX 3080, RTX 4070/4080/4090 und Radeon RX 7900 XTX zur schnellen Ausführung von 7B–32B Coding- und Reasoning-Modellen.",
    lp_gpu_hw2_t: "Multi-GPU-Mining-Rigs (NodeOS Bare-Metal)",
    lp_gpu_hw2_d: "Verwandle bestehende GPU-Rigs mit unserem kryptografisch signierten Debian-13-NodeOS-ISO- und USB-Flash-Image in schlüsselfertige KI-Inferenz-Appliances.",
    lp_gpu_hw3_t: "Rechenzentrums-Beschleuniger (48–128+ GiB VRAM)",
    lp_gpu_hw3_d: "Betreibe 70B+ Flaggschiff-Modelle auf RTX A6000, L40S, A100 und H100 Servern mit mTLS 1.3 und atomarer Quota-Reservierung.",

    // Landingpage: /modelle
    lp_mod_tag: "EUROPÄISCHES OPEN-WEIGHTS-LLM-VERZEICHNIS",
    lp_mod_h1: "Open-Source-KI-Modelle über DSGVO-orientierte EU-API",
    lp_mod_sub: "Vergleiche Architekturprofile, VRAM-Klassen, Kontextlängen und fertige Python-OpenAI-SDK-Beispiele führender offener Sprachmodelle in der ComputeMesh-Architektur.",
    lp_mod_live_btn: "Live-Modellkatalog des Gateways öffnen →",
    lp_mod_card_deepseek_d: "Mixture-of-Experts-Reasoning-Modell für mehrstufige Mathematik, formale Logik und anspruchsvolle Software-Architektur.",
    lp_mod_card_llama_d: "Durchsatzstarkes 70B-Instruktionsmodell für Unternehmens-Assistenten, strukturierte RAG-Pipelines und mehrsprachige Analysen.",
    lp_mod_card_qwen_d: "Spezialisiertes 32B-Software-Engineering-Modell für Code-Generierung, automatisierte Unit-Tests und Tool-Calling-Agenten.",
    lp_mod_card_mistral_d: "Europäisches Flaggschiff-Sprachmodell mit exzellenter Deutsch-, Französisch- und Englisch-Qualität für regulierte Fachprozesse.",
    lp_mod_card_minicpm_d: "Kompaktes Niedriglatenz-Modell für schnelle Klassifikation, Extraktion und lokale LAN-Mesh-Assistenten.",
    lp_mod_detail_btn: "Modellspezifikationen & Python-Code →",
    model_spec_vram: "Empfohlene VRAM-Klasse",
    model_spec_ctx: "Kontextfenster",
    model_spec_api: "API-Kompatibilität",
    model_spec_privacy: "Datenverarbeitung",
    model_code_h2: "Drop-in Python OpenAI SDK Integration",
    model_arch_h2: "Technisches Profil & Enterprise-Einsatzgebiete",
    model_live_note: "Aktuelle Echtzeit-Verfügbarkeit und Token-Preise richten sich nach den verbundenen Provider-Knoten und sind jederzeit im Live-Katalog abrufbar.",

    // EU CRA, BFSG Barrierefreiheit, § 312k Kündigung, Art. 50 AI Act & Rechtliches (2026-12)
    nav_cra_sbom: "EU CRA & SBOMs",
    nav_sec_advisories: "Security Advisories",
    nav_accessibility: "Barrierefreiheit (BFSG)",
    nav_cancellation: "Kündigung",
    ai_act_art50_banner: "Hinweis gemäß <strong>Art. 50 EU AI Act (VO (EU) 2024/1689)</strong>: Sie interagieren mit einem KI-System. Generierte Ausgaben sind maschinell erzeugt und müssen eigenständig geprüft werden. · <a href=\"/cra/\" style=\"color:#38bdf8;\">EU CRA &amp; Compliance</a>",
    dl_cra_title: "EU CRA (VO (EU) 2024/2847), CycloneDX 1.6 SBOMs & Support-Zeitraum",
    dl_cra_desc: "<strong>Sicherheits-Support-Ende (Art. 13 Abs. 8 S. 2 CRA):</strong> <strong>2027-12</strong> (12 Monate für ComputeMesh 1.2.x Desktop/Linux/Android Clients). <strong>ComputeMesh NodeOS (ISO/IMG.XZ)</strong> wird als kostenloses, nicht-kommerzielles Open-Source-Community-Image bereitgestellt (GPL-Quellcode unter <a href=\"https://github.com/inetconnector/ComputeMesh\" target=\"_blank\" rel=\"noopener\">github.com/inetconnector/ComputeMesh</a>).",
    dl_cra_links: "<a href=\"/cra/\">EU CRA Hub (Anhang II &amp; V)</a> · <a href=\"/sbom/computemesh-suite.cdx.json\">Suite SBOM (CycloneDX 1.6)</a> · <a href=\"/security/advisories/\">Security Advisories (Art. 14)</a> · <a href=\"/security/vex.json\">OpenVEX 0.2.0</a> · <a href=\"/.well-known/security.txt\">security.txt</a>",
    impr_vat_h3: "Umsatzsteuer-Identifikationsnummer, Kleinunternehmerregelung & D-U-N-S®",
    impr_vat_p: "Umsatzsteuer-Identifikationsnummer gemäß § 27a UStG: <strong>DE234497343</strong><br>D-U-N-S® Nummer: <strong>314063263</strong><br>Hinweis zur Kleinunternehmerregelung (§ 19 UStG): Bei eigenen Direktleistungen wird gemäß § 19 UStG keine Umsatzsteuer erhoben und ausgewiesen.",
    impr_dsa_h3: "Zentrale Kontaktstelle gemäß Digital Services Act (DSA)",
    impr_dsa_p: "Gemäß Art. 11 und 12 der Verordnung (EU) 2022/2065 (DSA) erreichen Sie unsere zentrale elektronische Kontaktstelle für Behörden und Nutzer unter <a href=\"mailto:dsa@inetconnector.com\">dsa@inetconnector.com</a> (Sprachen: Deutsch, Englisch).",
    impr_vsbg_h3: "Verbraucherstreitbeilegung (§ 36 VSBG)",
    impr_vsbg_p: "Wir sind weder bereit noch verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.",
    priv_baylda_h2: "Aufsichtsbehörde (BayLDA), Aufbewahrungsfristen & B2B-AVV (Art. 28 DSGVO)",
    priv_baylda_p1: "<strong>Zuständige Datenschutz-Aufsichtsbehörde (Art. 77 DSGVO):</strong> Bayerisches Landesamt für Datenschutzaufsicht (BayLDA), Promenade 18, 91522 Ansbach (<a href=\"https://www.lda.bayern.de\" target=\"_blank\" rel=\"noopener\">www.lda.bayern.de</a>).",
    priv_baylda_p2: "<strong>Aufbewahrungsfristen:</strong> Handels- und steuerrechtliche Abrechnungsdaten werden gemäß § 257 HGB / § 147 AO 6 bzw. 10 Jahre aufbewahrt; flüchtige KI-Inferenz-Payloads werden ausschließlich im RAM verarbeitet und nicht dauerhaft protokolliert; Sicherheits-/Rate-Limit-Logs werden spätestens nach 7 Tagen gelöscht.",
    priv_baylda_p3: "<strong>Auftragsverarbeitungsvertrag (AVV / DPA):</strong> Für Geschäftskunden der ComputeMesh Inferenz-API stellen wir einen AVV gemäß Art. 28 DSGVO auf Anfrage über <a href=\"mailto:privacy@inetconnector.com\">privacy@inetconnector.com</a> bereit.",
    terms_cra_h2: "18. EU Cyber Resilience Act (VO (EU) 2024/2847), EU Produkthaftungsrichtlinie (RL (EU) 2024/2853) & EU AI Act (VO (EU) 2024/1689)",
    terms_cra_p1: "<strong>Sicherheits-Support-Zeiträume (Art. 13 Abs. 8 S. 2 CRA):</strong> Für ComputeMesh Desktop-, Linux- und Android-Client-Releases (v1.2.x) beträgt der Sicherheits-Support-Zeitraum entsprechend dem Rapid-Release-Zyklus <strong>12 Monate (bis 2027-12)</strong>; für die gehostete ComputeMesh Inferenz-API gilt die aktive Vertragslaufzeit. Das ComputeMesh NodeOS Image wird ausdrücklich als kostenloses, nicht-kommerzielles Open-Source-Community-Image bereitgestellt. Details, CycloneDX-1.6-SBOMs und Art.-14-Advisories: <a href=\"/cra/\">/cra/</a> und <a href=\"/security/advisories/\">/security/advisories/</a>.",
    terms_cra_p2: "<strong>Produkthaftung (PLD 2024/2853):</strong> Zwingende gesetzliche Ansprüche nach dem Produkthaftungsgesetz (ProdHaftG) in Umsetzung der Richtlinie (EU) 2024/2853 sowie zwingende gesetzliche Sicherheitsupdate-Pflichten bleiben von den vorstehenden Haftungs- und Gewährleistungsbeschränkungen stets unberührt.",
    terms_cra_p3: "<strong>EU AI Act Art. 50 Transparenz:</strong> Nutzer interagieren bei Nutzung von AI-Chat, Playground, Agent-Workspace und Inferenz-API mit KI-Systemen; generierte Ausgaben sind maschinell erzeugt. Der Einsatz für verbotene Praktiken (Art. 5 AI Act) oder nicht freigegebene Hochrisiko-Anwendungen (Art. 6 AI Act) ist untersagt. Vertragskündigung jederzeit möglich über <a href=\"/kuendigung.html\">/kuendigung.html</a>.",

    // Eigenständige Compliance-Seiten: barrierefreiheit.html, kuendigung.html, cra/index.html, security/advisories/index.html
    legal_back_home: "← Zurück zu InetConnector.com / ComputeMesh",
    bfsg_h1: "Erklärung zur Barrierefreiheit (BFSG / EAA)",
    bfsg_intro: "Stand: 25. Dezember 2026 · Gilt für <strong>https://inetconnector.com/</strong> sowie die zugehörigen Subdomains (<code>apps</code>, <code>aegis</code>, <code>ancesora</code>, <code>smartx</code>, <code>today</code>, <code>momentum</code>).",
    bfsg_s1_h2: "1. Anbieter & Maßstab",
    bfsg_s1_p: "<strong>InetConnector.com — Herbert Daniel Frede</strong>, Bismarckstraße 6, 97209 Veitshöchheim, Deutschland. Wir richten unsere Webangebote und digitalen Dienste an den Anforderungen des <strong>Barrierefreiheitsstärkungsgesetzes (BFSG)</strong>, der <strong>BFSGV</strong>, der <strong>Richtlinie (EU) 2019/882 (European Accessibility Act)</strong>, der <strong>ETSI EN 301 549</strong> sowie der <strong>WCAG 2.2 (Stufe AA)</strong> aus.",
    bfsg_s2_h2: "2. Stand der Vereinbarkeit",
    bfsg_s2_p: "Die Webangebote sind mit den Anforderungen der WCAG 2.2 AA und EN 301 549 <strong>weitgehend vereinbar</strong> (semantische Struktur, Tastaturbedienbarkeit, hohe Kontraste, skalierbare Schriftgrößen, Textalternativen). Komplexe interaktive Visualisierungen (z. B. Live-Charts, Netzwerk-/Flotten-Topologien) stellen zugrundeliegende Kennzahlen zusätzlich tabellarisch oder per API/Text bereit.",
    bfsg_s3_h2: "3. Barriere melden (Feedback-Mechanismus)",
    bfsg_s3_p: "<strong>E-Mail:</strong> <a href=\"mailto:accessibility@inetconnector.com\">accessibility@inetconnector.com</a> · <a href=\"mailto:kontakt@inetconnector.com\">kontakt@inetconnector.com</a><br /><strong>Telefon:</strong> +49 (0) 931 2078432<br /><strong>Postanschrift:</strong> InetConnector.com — Herbert Daniel Frede, Bismarckstraße 6, 97209 Veitshöchheim",
    bfsg_s4_h2: "4. Zuständige Marktüberwachungsbehörde & Schlichtungsstelle",
    bfsg_s4_p1: "<strong>Marktüberwachungsstelle (BFSG):</strong> Marktüberwachungsstelle der Länder für die Barrierefreiheit von Produkten und Dienstleistungen (MLBF), c/o Ministerium für Arbeit, Soziales, Gesundheit und Gleichstellung Sachsen-Anhalt, Postfach 39 11 55, 39135 Magdeburg · Telefon: +49 391 567 4530 · <a href=\"mailto:MLBF@ms.sachsen-anhalt.de\">MLBF@ms.sachsen-anhalt.de</a>.",
    bfsg_s4_p2: "<strong>Schlichtungsstelle BGG (§ 16 BGG):</strong> Mauerstraße 53, 10117 Berlin · <a href=\"https://www.schlichtungsstelle-bgg.de\" target=\"_blank\" rel=\"noopener\">www.schlichtungsstelle-bgg.de</a>.",

    cancel_h1: "Verträge & Abonnements kündigen",
    cancel_intro: "Bei <strong>InetConnector.com / ComputeMesh</strong> genutzte Konten, API-Tarife oder wiederkehrende Abonnements (soweit vorhanden) können jederzeit ohne Kündigungsfrist beendet werden:",
    cancel_li1: "<strong>Direkt im Kunden-/Stripe-Portal:</strong> Nach Anmeldung im <a href=\"/fleet.html\">Dashboard / Billing-Bereich</a> lässt sich jedes aktive Abonnement mit einem Klick kündigen.",
    cancel_li2: "<strong>Direkte Kündigung per E-Mail (sofort wirksam zum Laufzeitende):</strong> Senden Sie einfach Ihre Konto-E-Mail-Adresse mit dem Betreff „Kündigung“:",
    cancel_btn: "Jetzt Vertrag / Konto kündigen",
    cancel_note: "Sie erhalten eine elektronische Kündigungsbestätigung per E-Mail mit Eingangsdatum und Beendigungszeitpunkt. Anbieter: InetConnector.com — Herbert Daniel Frede, Bismarckstraße 6, 97209 Veitshöchheim (<a href=\"/impressum.html\">Impressum</a>).",

    cra_pill: "EU CRA (VO (EU) 2024/2847) · Art. 14 aktiv · EU AI Act Art. 50 · CycloneDX 1.6",
    cra_h1: "EU Cyber Resilience Act (CRA) — Konformitäts-Hub & Anhang-II-Informationen",
    cra_operator: "<strong>Hersteller / Anbieter:</strong> InetConnector.com — Herbert Daniel Frede, Bismarckstraße 6, 97209 Veitshöchheim, Deutschland · Sicherheitskontakt (RFC 9116): <a href=\"mailto:security@inetconnector.com\">security@inetconnector.com</a> (<a href=\"/.well-known/security.txt\">/.well-known/security.txt</a>).",
    cra_s1_h2: "1. Produktklassifizierung, Support-Enddaten (Art. 13 Abs. 8 S. 2 CRA) & CycloneDX 1.6 SBOMs",
    cra_s1_p: "Gemäß <strong>Art. 13 Abs. 8 Satz 2 CRA</strong> entspricht der Sicherheits-Support-Zeitraum der objektiv begründeten, erwarteten Nutzungsdauer des jeweiligen Rapid-Release-Zweigs (<strong>12 Monate → 2027-12</strong> für ComputeMesh 1.2.x Clients; <strong>aktive Vertragslaufzeit</strong> für die gehostete ComputeMesh Inferenz-API). Das <strong>ComputeMesh NodeOS Image (ISO/IMG)</strong> wird ausdrücklich als <strong>kostenloses, nicht-kommerzielles Open-Source-Community-Image</strong> bereitgestellt (Erwägungsgrund 18 / Art. 2 Abs. 5 CRA; Best-Effort-Community-Updates bis <code>2027-12</code>).",
    cra_th_pkg: "Paket / Dienst",
    cra_th_cls: "CRA-Einordnung",
    cra_th_sup: "Sicherheits-Support bis",
    cra_th_sbom: "CycloneDX 1.6 SBOM",
    cra_r1_c1: "<strong>ComputeMesh Desktop (Windows x64)</strong> <code>v1.2.193</code>",
    cra_r1_c2: "Standard-Produkt mit digitalen Elementen (Art. 32 Abs. 1 Modul A)",
    cra_r1_c3: "<strong>2027-12</strong> (12 Monate)",
    cra_r2_c1: "<strong>ComputeMesh Linux Runtime</strong> <code>v1.2.193</code>",
    cra_r2_c2: "Standard-Produkt (Modul A)",
    cra_r2_c3: "<strong>2027-12</strong> (12 Monate)",
    cra_r3_c1: "<strong>ComputeMesh Android (APK/AAB)</strong> <code>v1.2.193</code>",
    cra_r3_c2: "Standard-Produkt (Modul A)",
    cra_r3_c3: "<strong>2027-12</strong> (12 Monate)",
    cra_r4_c1: "<strong>ComputeMesh NodeOS (ISO / IMG.XZ)</strong> <code>v1.2.195</code>",
    cra_r4_c2: "Kostenloses, nicht-kommerzielles Open-Source-Community-Image (ErwGr. 18 CRA; GPL-Source-Angebot s. u.)",
    cra_r4_c3: "<strong>2027-12</strong> (Community Best-Effort)",
    cra_r5_c1: "<strong>ComputeMesh Cloud Inferenz-API & Marketplace</strong>",
    cra_r5_c2: "Gehosteter Dienst / Remote Data Processing (Art. 3 Nr. 2 CRA, Art. 32 DSGVO, Art. 50 EU AI Act)",
    cra_r5_c3: "<strong>Aktive Vertragslaufzeit</strong>",
    cra_s2_h2: "2. Anhang II — Sicherheits- & Nutzerhinweise sowie GPL-Quellcode-Angebot (NodeOS)",
    cra_s2_li1: "<strong>Integritätsprüfung:</strong> Alle Downloads sind über SHA-256 in <a href=\"/downloads/version.json\">/downloads/version.json</a> und <a href=\"/downloads/computemesh-nodeos-x86_64.provenance.json\">provenance.json</a> verifizierbar.",
    cra_s2_li2: "<strong>Secure-by-Default:</strong> TLS 1.2+/1.3 Transportverschlüsselung, flüchtige RAM-Inferenz ohne persistente Prompt-Logs, gehärtete Nginx-Header (HSTS/CSP).",
    cra_s2_li3: "<strong>GPL/LGPL Written Offer (ComputeMesh NodeOS):</strong> Soweit das kostenlose Community-Image <code>computemesh-nodeos-x86_64.iso/.img.xz</code> Linux-Kernel- oder GNU/Linux-Pakete unter GPLv2/GPLv3/LGPL enthält, stellen wir den korrespondierenden Quellcode samt Build-Skripten über <a href=\"https://github.com/inetconnector/ComputeMesh\" target=\"_blank\" rel=\"noopener\">github.com/inetconnector/ComputeMesh</a> sowie auf schriftliche Anfrage an <a href=\"mailto:kontakt@inetconnector.com\">kontakt@inetconnector.com</a> für mindestens 3 Jahre kostenfrei bereit.",
    cra_s2_li4: "<strong>EU AI Act Transparenz (VO (EU) 2024/1689 Art. 50):</strong> KI-Chat, Playground, Agent-Workspace und Inferenz-API kennzeichnen maschinell erzeugte Ausgaben transparent. Keine Hochrisiko-Anwendung i. S. d. Art. 6 EU AI Act; Nutzer prüfen KI-Ausgaben eigenverantwortlich.",
    cra_s3_h2: "3. Anhang V — CRA-Readiness-Erklärung & Art. 14 Meldekanal",
    cra_s3_p1: "Die ab <strong>11.09.2026</strong> verbindlichen Meldepflichten nach Art. 14 CRA (24h Frühwarnung, 72h Meldung, 14d Abschlussbericht über die BSI/ENISA Single Reporting Platform) sind vollständig etabliert. Formale EU-Konformitätserklärungen (Anhang V) und CE-Kennzeichnung für kommerzielle Produkte werden fristgerecht vor dem 11.12.2027 finalisiert.",
    cra_s3_p2: "<a href=\"/security/advisories/\">Security Advisories (Art. 14 CRA)</a> · <a href=\"/security/vex.json\">OpenVEX 0.2.0</a> · <a href=\"/.well-known/csaf/provider-metadata.json\">CSAF 2.0</a> · <a href=\"/security.html\">Sicherheits- &amp; DSGVO-Architektur</a>",

    adv_nav: "<a href=\"/\">← Zurück zu InetConnector.com</a> · <a href=\"/cra/\">EU CRA Hub</a>",
    adv_h1: "Sicherheitsmeldungen (Advisories) & EU CRA Art. 14",
    adv_s1_h2: "Aktueller Status (31.12.2026)",
    adv_s1_p: "Aktuell liegen <strong>0 bekannte aktiv ausgenutzte oder unbehobene kritische Schwachstellen</strong> in den ausgelieferten ComputeMesh-Paketen (v1.2.193 / NodeOS v1.2.195) und den InetConnector.com-Diensten vor.",
    adv_s2_h2: "Schwachstelle melden (CVD & Art. 14 CRA Fristen)",
    adv_s2_p: "Bitte melden Sie Sicherheitslücken vertraulich an <a href=\"mailto:security@inetconnector.com\">security@inetconnector.com</a> (Deutsch / Englisch). Gemäß <strong>Art. 14 VO (EU) 2024/2847 (CRA)</strong> erfolgt bei aktiv ausgenutzten Schwachstellen oder schwerwiegenden Vorfällen eine Frühwarnung an BSI/ENISA binnen <strong>24 Stunden</strong>, die formelle Meldung binnen <strong>72 Stunden</strong> sowie der Abschlussbericht binnen <strong>14 Tagen</strong> nach Patch-Verfügbarkeit samt unverzüglicher Nutzerbenachrichtigung."
  }
};
window.portalTranslations = translations;

let currentLang = 'de';

function detectInitialLanguage() {
  try {
    const urlLang = new URLSearchParams(window.location.search).get('lang');
    if (urlLang === 'de' || urlLang === 'en') {
      localStorage.setItem('cm_portal_lang', urlLang);
      return urlLang;
    }
    const path = window.location.pathname || '';
    if (path === '/en' || path.startsWith('/en/')) {
      return 'en';
    }
    if (path === '/de' || path.startsWith('/de/')) {
      return 'de';
    }
    const saved = localStorage.getItem('cm_portal_lang');
    if (saved === 'de' || saved === 'en') {
      return saved;
    }
  } catch (e) {}

  const browserLangs = [
    ...(Array.isArray(navigator.languages) ? navigator.languages : []),
    navigator.language,
    navigator.userLanguage
  ].filter(Boolean).map(lang => String(lang).toLowerCase());

  let timeZone = '';
  try {
    timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
  } catch (e) {}

  if (browserLangs.some(lang => lang.startsWith('de')) || timeZone === 'Europe/Berlin' || location.hostname.endsWith('.de')) {
    return 'de';
  }

  if (document.documentElement && document.documentElement.lang === 'en') {
    return 'en';
  }

  return browserLangs.some(lang => lang.startsWith('en')) ? 'en' : 'de';
}

function switchLanguage(lang) {
  if (!lang || (lang !== 'de' && lang !== 'en')) {
    lang = 'de';
  }
  currentLang = lang;
  window.currentLang = lang;
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (translations[lang] && translations[lang][key] !== undefined) {
      if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
        if (el.getAttribute('placeholder')) {
          el.setAttribute('placeholder', translations[lang][key]);
        } else {
          el.value = translations[lang][key];
        }
      } else if (el.tagName === 'OPTION') {
        el.textContent = translations[lang][key];
      } else {
        el.innerHTML = translations[lang][key];
      }
    }
  });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => {
    const key = el.getAttribute('data-i18n-ph');
    if (translations[lang] && translations[lang][key] !== undefined) {
      el.setAttribute('placeholder', translations[lang][key]);
    }
  });
  document.querySelectorAll('[data-i18n-title]').forEach(el => {
    const key = el.getAttribute('data-i18n-title');
    if (translations[lang] && translations[lang][key] !== undefined) {
      el.setAttribute('title', translations[lang][key]);
    }
  });
  const btn = document.getElementById('lang-toggle-btn');
  if (btn) {
    btn.textContent = lang === 'en' ? '🇩🇪 Deutsch' : '🇬🇧 English';
  }
  const btnDe = document.getElementById('lang-de');
  const btnEn = document.getElementById('lang-en');
  if (btnDe) btnDe.classList.toggle('active', lang === 'de');
  if (btnEn) btnEn.classList.toggle('active', lang === 'en');
  try {
    localStorage.setItem('cm_portal_lang', lang);
  } catch (e) {}
  loadLivePricing();
  updateAuthNavBtn();
  if (typeof renderRealMarketplaceCards === 'function' && typeof _lastFetchedNodes !== 'undefined') {
    renderRealMarketplaceCards(_lastFetchedNodes, lang === 'de');
  }
  if (typeof renderLiveModelCards === 'function' && typeof _lastFetchedModels !== 'undefined') {
    renderLiveModelCards(_lastFetchedModels, lang === 'de');
    renderLivePlaygroundModels(_lastFetchedModels, lang === 'de');
  }
  if (typeof window.syncComplianceLanguage === 'function') {
    window.syncComplianceLanguage(lang);
  }
  if (typeof window.syncPortalStaticLanguage === 'function') {
    window.syncPortalStaticLanguage(lang);
  }
  if (typeof window.onLanguageChanged === 'function') {
    try { window.onLanguageChanged(lang); } catch (e) { console.error(e); }
  }
  if (typeof window.syncMobilePortalNavLabels === 'function') {
    window.syncMobilePortalNavLabels(lang);
  }
  plainPortalChrome();
}

function plainPortalChrome() {
  document.querySelectorAll('header.site-header, .hero, footer').forEach(root => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      if (!node.parentElement.closest('script, style, svg')) {
        node.textContent = node.textContent.replace(
          /\s*[\p{Extended_Pictographic}\u{1F1E6}-\u{1F1FF}\uFE0F\u200D]+\s*/gu,
          function(match, offset, full) {
            return (offset > 0 && offset + match.length < full.length) ? ' ' : '';
          }
        );
      }
    }
  });
}

function toggleLanguage() {
  const nextLang = currentLang === 'en' ? 'de' : 'en';
  const path = window.location.pathname || '';
  if (nextLang === 'en' && (path === '/de' || path === '/de/')) {
    try { localStorage.setItem('cm_portal_lang', 'en'); } catch (e) {}
    window.location.href = '/en/';
    return;
  }
  if (nextLang === 'de' && (path === '/en' || path === '/en/')) {
    try { localStorage.setItem('cm_portal_lang', 'de'); } catch (e) {}
    window.location.href = '/de/';
    return;
  }
  switchLanguage(nextLang);
}

function getActiveComputeMeshApiKey() {
  try {
    const raw = localStorage.getItem('cm_fleet_owner_key') ||
                localStorage.getItem('cm_owner_key') ||
                localStorage.getItem('cm_api_key') ||
                localStorage.getItem('cm_token') ||
                localStorage.getItem('apiKey');
    if (raw) {
      return String(raw).trim().replace(/^["'`]|["'`]$/g, '').replace(/^Bearer\s+/i, '').split(/[\r\n]/)[0].trim();
    }
  } catch (e) {}
  return '';
}

function hasActiveSession() {
  try {
    return Boolean(
      (typeof window.isLoggedIn !== 'undefined' && window.isLoggedIn) ||
      (document.cookie && document.cookie.includes('cm_session=')) ||
      (typeof localStorage !== 'undefined' && (
        Boolean(localStorage.getItem('cm_fleet_owner_key')) ||
        Boolean(localStorage.getItem('cm_owner_key')) ||
        Boolean(localStorage.getItem('cm_api_key')) ||
        Boolean(localStorage.getItem('cm_token')) ||
        Boolean(localStorage.getItem('apiKey')) ||
        Boolean(localStorage.getItem('cm_fleet_email'))
      ))
    );
  } catch (e) {
    return false;
  }
}

function handleAiSubdomainRouting() {
  try {
    if (window.location.hostname === 'ai.inetconnector.com') {
      var urlParams = new URLSearchParams(window.location.search);
      var rawQKey = urlParams.get('key') || urlParams.get('api_key') || urlParams.get('token');
      if (rawQKey) {
        var qKey = String(rawQKey).trim().replace(/^["'`]|["'`]$/g, '').replace(/^Bearer\s+/i, '').split(/[\r\n]/)[0].trim();
        if (qKey) {
          localStorage.setItem('cm_fleet_owner_key', qKey);
          localStorage.setItem('cm_owner_key', qKey);
          localStorage.setItem('cm_api_key', qKey);
          localStorage.setItem('cm_token', qKey);
          localStorage.setItem('apiKey', qKey);

          var configKeys = ["LlamaUi.config", "LlamaCppWebui.config", "LlamacppWebui.config", "settings", "config"];
          configKeys.forEach(function(k) {
            try {
              var cfgRaw = localStorage.getItem(k) || "{}";
              var cfg = JSON.parse(cfgRaw);
              cfg.apiKey = qKey;
              localStorage.setItem(k, JSON.stringify(cfg));
            } catch(e) {}
          });
          try {
            var ovRaw = localStorage.getItem("LlamaUi.userOverrides") || "[]";
            var ov = JSON.parse(ovRaw);
            if (!Array.isArray(ov)) ov = [];
            if (!ov.includes("apiKey")) ov.push("apiKey");
            localStorage.setItem("LlamaUi.userOverrides", JSON.stringify(ov));
          } catch(e) {}

          try {
            var isSecure = window.location.protocol === 'https:';
            var cookieStr = 'cm_session=' + encodeURIComponent(qKey) + '; Path=/; Max-Age=31536000; SameSite=Lax; Domain=.inetconnector.com';
            if (isSecure) cookieStr += '; Secure';
            document.cookie = cookieStr;
          } catch(e) {}

          // Accept legacy links once, but never forward the credential in the URL.
          window.history.replaceState({}, document.title, '/webui/');
          window.location.replace('/webui/');
          return;
        }
      }
      const pathname = window.location.pathname;
      const isRoot = pathname === '/' || pathname === '/index.html' || pathname === '';
      if (isRoot) {
        if (hasActiveSession()) {
          window.location.replace('/webui/');
        } else {
          window.location.replace('/ai-auth.html');
        }
      }
    }
  } catch (e) {
    console.warn('AI subdomain routing check:', e);
  }
}

// Trigger early routing check immediately
handleAiSubdomainRouting();

function openWebUI(event) {
  if (event && event.preventDefault) event.preventDefault();
  const targetUrl = 'https://ai.inetconnector.com/';
  window.open(targetUrl, '_blank', 'noopener,noreferrer');
}

function updateAuthStateUI() {
  const lang = window.getLang ? window.getLang() : (window.currentLang || 'de');
  const t = (translations && translations[lang]) ? translations[lang] : {};
  const isAuth = hasActiveSession();
  const aiChatUrl = 'https://ai.inetconnector.com/';

  // 1. Auth button in top navbar
  const btn = document.getElementById('auth-nav-btn');
  const icon = document.getElementById('auth-nav-btn-icon');
  const text = document.getElementById('auth-nav-btn-text');
  if (btn) {
    if (isAuth) {
      if (icon) icon.textContent = '🚪';
      if (text) {
        text.textContent = t.fleet_btn_logout || (lang === 'de' ? 'Abmelden' : 'Sign out');
        text.setAttribute('data-i18n', 'fleet_btn_logout');
      }
    } else {
      if (icon) icon.textContent = '🔑';
      if (text) {
        text.textContent = t.fleet_btn_login_nav || (lang === 'de' ? 'Anmelden' : 'Sign in');
        text.setAttribute('data-i18n', 'fleet_btn_login_nav');
      }
    }
  }

  // 2. Navigation items: AI-Chat (Always opens https://ai.inetconnector.com/ in a new tab)
  const playgroundLinks = document.querySelectorAll('header.site-header .nav-links a[href*="playground"], header.site-header .nav-links a[href*="ai.inetconnector.com"], header.site-header a[data-i18n="nav_playground"], header.site-header a[data-i18n="nav_aichat"], header.site-header a[data-i18n="nav_webui_auth"]');
  playgroundLinks.forEach(link => {
    if (link.closest('.dropdown-menu')) return;
    link.href = aiChatUrl;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = t.nav_aichat || '💬 AI-Chat ↗';
    link.setAttribute('data-i18n', 'nav_aichat');
    link.title = lang === 'de' ? 'ComputeMesh AI-Chat in neuem Fenster öffnen' : 'Open ComputeMesh AI-Chat in a new window';
    link.onclick = function(e) {
      e.preventDefault();
      openWebUI(e);
    };
  });

  // 3. Products Dropdown Item for Inference / AI-Chat
  const dropdownInferenceLinks = document.querySelectorAll('.dropdown-menu a[href*="playground"], .dropdown-menu a[href*="/webui/"], .dropdown-menu a[href*="ai.inetconnector.com"]');
  dropdownInferenceLinks.forEach(link => {
    const titleEl = link.querySelector('[data-i18n^="nav_prod_inference"]');
    const subEl = link.querySelector('[data-i18n^="nav_prod_inference_sub"]');
    const iconEl = link.querySelector('.item-icon');
    link.href = aiChatUrl;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.onclick = function(e) {
      e.preventDefault();
      openWebUI(e);
    };
    if (iconEl) iconEl.textContent = '💬';
    if (titleEl) {
      titleEl.textContent = isAuth ? (t.nav_prod_inference_auth || '💬 WebUI Studio ↗') : (t.nav_prod_inference || 'WebUI Studio ↗');
      titleEl.setAttribute('data-i18n', isAuth ? 'nav_prod_inference_auth' : 'nav_prod_inference');
    }
    if (subEl) {
      subEl.textContent = isAuth ? (t.nav_prod_inference_sub_auth || 'Vollwertige Chat-UI mit Multi-Modell, PDF/Bilder & Branching') : (t.nav_prod_inference_sub || 'Vollwertige Chat-UI mit Multi-Modell, PDF/Bilder & Branching');
      subEl.setAttribute('data-i18n', isAuth ? 'nav_prod_inference_sub_auth' : 'nav_prod_inference_sub');
    }
  });

  // 4. In-page Playground Auth Banner
  const pgStudio = document.querySelector('.playground-studio');
  let pgBanner = document.getElementById('pg-auth-banner');
  if (pgStudio) {
    if (isAuth) {
      if (!pgBanner) {
        pgBanner = document.createElement('div');
        pgBanner.id = 'pg-auth-banner';
        pgBanner.className = 'pg-auth-banner';
        pgStudio.insertBefore(pgBanner, pgStudio.firstChild);
      }
      pgBanner.style.display = 'flex';
      pgBanner.innerHTML = `
        <div class="pg-auth-banner-content">
          <div class="pg-auth-banner-icon">🚀</div>
          <div class="pg-auth-banner-text">
            <h4 data-i18n="pg_auth_banner_title">${t.pg_auth_banner_title || (lang === 'de' ? 'Angemeldet: Vollwertiges WebUI Studio verfügbar' : 'Signed In: Full WebUI Studio Workspace Available')}</h4>
            <p data-i18n="pg_auth_banner_desc">${t.pg_auth_banner_desc || (lang === 'de' ? 'Nutze die integrierte llama-server WebUI mit Multi-Modellen, PDF/Bilder-Upload, Branching und unbegrenzter Chat-Historie.' : 'Use the built-in llama-server WebUI with multi-model switching, PDF/image uploads, branching, and local chat history.')}</p>
          </div>
        </div>
        <a href="${aiChatUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-primary btn-sm pg-auth-banner-btn" onclick="openWebUI(event)" data-i18n="pg_auth_banner_btn">
          ${t.pg_auth_banner_btn || (lang === 'de' ? '🚀 WebUI Studio öffnen ↗' : '🚀 Open WebUI Studio ↗')}
        </a>
      `;
    } else if (pgBanner) {
      pgBanner.style.display = 'none';
    }
  }
}

function updateAuthNavBtn() {
  updateAuthStateUI();
}

function handleAuthNavClick() {
  if (typeof window.doLogout === 'function' && window.isLoggedIn) {
    window.doLogout();
    return;
  }
  const hasSession = hasActiveSession();

  if (hasSession) {
    try {
      localStorage.removeItem('cm_owner_key');
      localStorage.removeItem('cm_api_key');
      localStorage.removeItem('cm_fleet_email');
      document.cookie = 'cm_session=; Path=/; Expires=Thu, 01 Jan 1970 00:00:01 GMT;';
    } catch (e) {}
    if (typeof window.isLoggedIn !== 'undefined') {
      window.isLoggedIn = false;
    }
    updateAuthStateUI();
    if (window.location.pathname.startsWith('/fleet')) {
      window.location.reload();
    }
  } else {
    if (window.location.pathname.startsWith('/fleet')) {
      const authSec = document.getElementById('auth-section');
      if (authSec) {
        authSec.hidden = false;
        authSec.scrollIntoView({ behavior: 'smooth' });
        const emailInput = document.getElementById('auth-email');
        if (emailInput) emailInput.focus();
      }
    } else {
      window.location.href = '/fleet';
    }
  }
}

function ensureCausaMindMenuItem(header) {
  if (!header || header.querySelector('.dropdown-menu a[href*="trade.inetconnector.com"]')) return;
  const appsItem = header.querySelector('.nav-item.has-dropdown a[href="/projects"]');
  const menu = (appsItem && appsItem.closest('.nav-item.has-dropdown')?.querySelector('.dropdown-menu')) || header.querySelector('.dropdown-menu');
  if (!menu) return;
  const item = document.createElement('a');
  item.href = 'https://trade.inetconnector.com/';
  item.target = '_blank';
  item.rel = 'noopener';
  item.className = 'dropdown-item';
  item.innerHTML = '<span class="item-icon">📉</span><div><strong data-i18n="nav_app_causamind"></strong><p data-i18n="nav_app_causamind_sub"></p></div>';
  const today = [...menu.querySelectorAll('a')].find(link => link.href.includes('today.inetconnector.com'));
  if (today) today.after(item); else menu.appendChild(item);
  const dictionary = translations[currentLang] || translations.de;
  item.querySelector('[data-i18n="nav_app_causamind"]').textContent = dictionary.nav_app_causamind;
  item.querySelector('[data-i18n="nav_app_causamind_sub"]').textContent = dictionary.nav_app_causamind_sub;
}

function syncMobilePortalNavLabels(lang) {
  const l = (lang === 'de' || lang === 'en') ? lang : (currentLang || 'de');
  const dict = (translations && translations[l]) ? translations[l] : {};
  const menuBtn = document.getElementById('cm-mobile-menu-btn');
  if (menuBtn) {
    const isOpen = menuBtn.getAttribute('aria-expanded') === 'true';
    menuBtn.setAttribute(
      'aria-label',
      isOpen
        ? (dict.nav_menu_close || (l === 'de' ? 'Navigationsmenü schließen' : 'Close navigation menu'))
        : (dict.nav_menu_open || (l === 'de' ? 'Navigationsmenü öffnen' : 'Open navigation menu'))
    );
    const labelSpan = menuBtn.querySelector('.cm-mobile-menu-text');
    if (labelSpan) {
      labelSpan.textContent = dict.nav_menu_label || (l === 'de' ? 'Menü' : 'Menu');
    }
  }
  document.querySelectorAll('.cm-submenu-toggle').forEach(toggle => {
    const parentLink = toggle.previousElementSibling;
    const parentText = parentLink ? parentLink.textContent.replace(/▾/g, '').trim() : '';
    const base = dict.nav_submenu_toggle || (l === 'de' ? 'Untermenü umschalten' : 'Toggle submenu');
    toggle.setAttribute('aria-label', parentText ? `${parentText}: ${base}` : base);
  });
}

function setupMobilePortalNavigation(header) {
  const topRow = header.querySelector('.nav-top-row');
  const actions = header.querySelector('.nav-actions');
  const subRow = header.querySelector('.nav-sub-row');
  const subContainer = header.querySelector('.nav-sub-container');
  const navLinks = header.querySelector('.nav-sub-row .nav-links');
  if (!topRow || !actions || !subRow || !subContainer || !navLinks) return;
  if (header.dataset.cmMobileNavInit === '1') {
    syncMobilePortalNavLabels(currentLang);
    return;
  }
  header.dataset.cmMobileNavInit = '1';
  header.classList.add('cm-mobile-nav-ready');

  if (!subRow.id) {
    subRow.id = 'cm-mobile-nav-panel';
  }

  let menuBtn = document.getElementById('cm-mobile-menu-btn');
  if (!menuBtn) {
    menuBtn = document.createElement('button');
    menuBtn.type = 'button';
    menuBtn.id = 'cm-mobile-menu-btn';
    menuBtn.className = 'cm-mobile-menu-btn';
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.setAttribute('aria-controls', subRow.id);
    menuBtn.innerHTML =
      '<span class="cm-burger-lines" aria-hidden="true"><span></span><span></span><span></span></span>' +
      '<span class="cm-mobile-menu-text" data-i18n="nav_menu_label">Menü</span>';
    topRow.appendChild(menuBtn);
  }

  let backdrop = document.getElementById('cm-mobile-nav-backdrop');
  if (!backdrop) {
    backdrop = document.createElement('div');
    backdrop.id = 'cm-mobile-nav-backdrop';
    backdrop.className = 'cm-mobile-nav-backdrop';
    backdrop.hidden = true;
    header.insertAdjacentElement('afterend', backdrop);
  }

  let drawerActions = subContainer.querySelector('.cm-drawer-actions');
  if (!drawerActions) {
    drawerActions = document.createElement('div');
    drawerActions.className = 'cm-drawer-actions';
    subContainer.insertBefore(drawerActions, navLinks);
  }

  const movableActions = Array.from(actions.children).filter(el => el.id !== 'lang-toggle-btn');

  function setMenuOpen(open) {
    const isOpen = Boolean(open);
    header.classList.toggle('cm-mobile-menu-open', isOpen);
    document.body.classList.toggle('cm-mobile-menu-open', isOpen);
    menuBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    backdrop.hidden = !isOpen;
    if (!isOpen) {
      header.querySelectorAll('.nav-item.has-dropdown.cm-dropdown-open').forEach(item => {
        item.classList.remove('cm-dropdown-open');
        const tgl = item.querySelector('.cm-submenu-toggle');
        if (tgl) tgl.setAttribute('aria-expanded', 'false');
      });
    }
    syncMobilePortalNavLabels(currentLang);
  }

  const mq = window.matchMedia('(max-width: 900px)');
  function syncActionPlacement() {
    if (mq.matches) {
      movableActions.forEach(el => {
        if (el.parentElement !== drawerActions) drawerActions.appendChild(el);
      });
    } else {
      movableActions.forEach(el => {
        if (el.parentElement !== actions) actions.appendChild(el);
      });
      if (header.classList.contains('cm-mobile-menu-open')) {
        setMenuOpen(false);
      }
    }
  }
  syncActionPlacement();
  if (typeof mq.addEventListener === 'function') {
    mq.addEventListener('change', syncActionPlacement);
  } else if (typeof mq.addListener === 'function') {
    mq.addListener(syncActionPlacement);
  }

  menuBtn.addEventListener('click', function() {
    setMenuOpen(!header.classList.contains('cm-mobile-menu-open'));
  });

  backdrop.addEventListener('click', function() {
    setMenuOpen(false);
  });

  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && header.classList.contains('cm-mobile-menu-open')) {
      setMenuOpen(false);
      menuBtn.focus();
    }
  });

  header.querySelectorAll('.nav-item.has-dropdown').forEach(item => {
    const link = item.querySelector(':scope > a.nav-link');
    const submenu = item.querySelector(':scope > .dropdown-menu');
    if (!link || !submenu || item.querySelector(':scope > .cm-submenu-toggle')) return;

    const toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.className = 'cm-submenu-toggle';
    toggle.setAttribute('aria-expanded', 'false');
    toggle.innerHTML =
      '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<polyline points="5 8 10 13 15 8"></polyline></svg>';
    link.insertAdjacentElement('afterend', toggle);

    toggle.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      const willOpen = !item.classList.contains('cm-dropdown-open');
      header.querySelectorAll('.nav-item.has-dropdown.cm-dropdown-open').forEach(other => {
        if (other !== item) {
          other.classList.remove('cm-dropdown-open');
          const otherToggle = other.querySelector('.cm-submenu-toggle');
          if (otherToggle) otherToggle.setAttribute('aria-expanded', 'false');
        }
      });
      item.classList.toggle('cm-dropdown-open', willOpen);
      toggle.setAttribute('aria-expanded', willOpen ? 'true' : 'false');
    });
  });

  drawerActions.addEventListener('click', function(e) {
    if (e.target.closest('button, a')) {
      setMenuOpen(false);
    }
  });

  navLinks.addEventListener('click', function(e) {
    if (e.target.closest('a')) {
      setMenuOpen(false);
    }
  });

  syncMobilePortalNavLabels(currentLang);
}

function initUnifiedPortalHeader() {
  const header = document.querySelector('header.site-header');
  if (!header) return;

  ensureCausaMindMenuItem(header);

  const currentPath = window.location.pathname.replace(/\/$/, '') || '/';
  const navLinks = header.querySelectorAll('.nav-links a');
  navLinks.forEach(link => {
    const href = link.getAttribute('href');
    if (!href) return;
    const cleanHref = href.split('#')[0].replace(/\/$/, '') || '/';
    if (cleanHref === currentPath && currentPath !== '/') {
      link.classList.add('active');
    } else if (cleanHref === '/' && currentPath === '/' && !href.includes('#')) {
      link.classList.add('active');
    } else {
      link.classList.remove('active');
    }
  });

  setupMobilePortalNavigation(header);
  updateAuthStateUI();
}

window.syncMobilePortalNavLabels = syncMobilePortalNavLabels;

window.detectInitialLanguage = detectInitialLanguage;
window.switchLanguage = switchLanguage;
window.toggleLanguage = toggleLanguage;
window.setLang = switchLanguage;
window.getLang = function() { return currentLang || 'de'; };
window.updateAuthNavBtn = updateAuthNavBtn;
window.updateAuthStateUI = updateAuthStateUI;
window.openWebUI = openWebUI;
window.getActiveComputeMeshApiKey = getActiveComputeMeshApiKey;
window.hasActiveSession = hasActiveSession;
window.handleAuthNavClick = handleAuthNavClick;
window.initUnifiedPortalHeader = initUnifiedPortalHeader;
window.ensureCausaMindMenuItem = ensureCausaMindMenuItem;
window.handleAiSubdomainRouting = handleAiSubdomainRouting;
window.translations = translations;
window.currentLang = currentLang;

// Show prices only when the active gateway model ID has an exact published tier.
async function loadLivePricing() {
  const target = document.getElementById('live-pricing');
  if (!target) return;
  const german = currentLang === 'de';
  try {
    const [modelsResponse, pricesResponse] = await Promise.all([
      fetch('/v1/models'), fetch('/api/v1/pricing')
    ]);
    if (!modelsResponse.ok || !pricesResponse.ok) throw new Error('catalog_unavailable');
    const models = await modelsResponse.json();
    const prices = await pricesResponse.json();
    const tiers = prices && prices.tiers && typeof prices.tiers === 'object' ? prices.tiers : {};
    const entries = Array.isArray(models.data) ? models.data : [];
    const published = entries.filter(model => model && typeof model.id === 'string' &&
      model.available !== false && !String(model.availability || '').startsWith('unavailable') &&
      Object.prototype.hasOwnProperty.call(tiers, model.id) && tiers[model.id] &&
      Number.isFinite(tiers[model.id].prompt_usd_per_million) &&
      Number.isFinite(tiers[model.id].completion_usd_per_million));
    target.replaceChildren();
    if (!published.length) {
      target.textContent = german
        ? 'Für die aktuell verfügbaren Modelle ist noch kein passender öffentlicher Preistier veröffentlicht. Bitte vor Nutzung die Abrechnung prüfen.'
        : 'No matching public price tier is published for the currently available models. Check billing before use.';
      return;
    }
    const table = document.createElement('table');
    const header = document.createElement('tr');
    for (const title of (german
      ? ['Modell', 'Eingabe / 1 Mio. Tokens', 'Ausgabe / 1 Mio. Tokens']
      : ['Model', 'Input / 1M tokens', 'Output / 1M tokens'])) {
      const cell = document.createElement('th');
      cell.textContent = title;
      header.appendChild(cell);
    }
    table.appendChild(header);
    for (const model of published) {
      const row = document.createElement('tr');
      const tier = tiers[model.id];
      for (const value of [model.id, `$${Number(tier.prompt_usd_per_million).toFixed(4)}`,
        `$${Number(tier.completion_usd_per_million).toFixed(4)}`]) {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.appendChild(cell);
      }
      table.appendChild(row);
    }
    target.appendChild(table);
  } catch (error) {
    target.textContent = german
      ? 'Live-Preise sind derzeit nicht abrufbar. Bitte vor Nutzung die Abrechnung prüfen.'
      : 'Live pricing is unavailable. Check billing before use.';
  }
}

// Modal Registration
function openModal(role = 'consumer') {
  const modal = document.getElementById('register-modal');
  if (modal) {
    modal.classList.add('active');
    const select = document.getElementById('modal-role');
    if (select) select.value = role;
  } else {
    window.location.href = '/?action=register&role=' + encodeURIComponent(role);
  }
}

function closeModal() {
  const modal = document.getElementById('register-modal');
  if (modal) modal.classList.remove('active');
  const resBox = document.getElementById('modal-result-box');
  if (resBox) resBox.style.display = 'none';
}

window.openModal = openModal;
window.closeModal = closeModal;

function extractApiErrorMessage(data, fallback) {
  if (data && typeof data.error === 'string' && data.error.trim()) {
    return data.error.trim();
  }
  if (data && data.error && typeof data.error === 'object' && typeof data.error.message === 'string' && data.error.message.trim()) {
    return data.error.message.trim();
  }
  if (data && typeof data.message === 'string' && data.message.trim()) {
    return data.message.trim();
  }
  return fallback;
}

async function handleRegistration(e) {
  e.preventDefault();
  const form = e.currentTarget;
  const role = document.getElementById('modal-role').value;
  const email = form.querySelector('input[type="email"]')?.value || '';
  const wallet = form.querySelector('input[data-i18n="modal_wallet_placeholder"]')?.value || '';
  const keyInput = document.getElementById('generated-key-val');
  const resBox = document.getElementById('modal-result-box');
  if (keyInput) keyInput.value = currentLang === 'de' ? 'Registrierung läuft...' : 'Registering...';
  if (resBox) resBox.style.display = 'block';

  try {
    const resp = await fetch('/api/v1/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, role, wallet })
    });
    const data = await resp.json();
    if (!resp.ok || !data.api_key) {
      throw new Error(extractApiErrorMessage(data, 'registration_failed'));
    }
    if (keyInput) keyInput.value = data.api_key;
  } catch (err) {
    if (keyInput) {
      keyInput.value = currentLang === 'de'
        ? 'Registrierung fehlgeschlagen. Bitte später erneut versuchen.'
        : 'Registration failed. Please try again later.';
    }
  }
}

let currentPlaygroundTab = 'curl_bash';

function renderPlaygroundSnippet() {
  const apiKey = localStorage.getItem('cm_api_key') || 'cm_live_your_key';
  const ollamaCode = document.getElementById('pg-ollama-code-content');
  if (!ollamaCode) return;

  if (currentPlaygroundTab === 'curl_bash') {
    ollamaCode.textContent = `# Linux / macOS (cURL / Bash)
export OLLAMA_HOST=https://mesh.inetconnector.com
curl https://mesh.inetconnector.com/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer ${apiKey}" \\
  -d '{"model":"qwen2.5:7b","messages":[{"role":"user","content":"What is ComputeMesh?"}],"stream":true}'`;
  } else if (currentPlaygroundTab === 'curl_win') {
    ollamaCode.textContent = `REM Windows Eingabeaufforderung (CMD - Einzeiler)
curl -X POST "https://mesh.inetconnector.com/v1/chat/completions" -H "Content-Type: application/json" -H "Authorization: Bearer ${apiKey}" -d "{\\"model\\":\\"qwen2.5:7b\\",\\"messages\\":[{\\"role\\":\\"user\\",\\"content\\":\\"What is ComputeMesh?\\"}],\\"stream\\":false}"`;
  } else if (currentPlaygroundTab === 'powershell') {
    ollamaCode.textContent = `# Windows PowerShell (Native REST-Abfrage)
$headers = @{ "Content-Type" = "application/json"; "Authorization" = "Bearer ${apiKey}" }
$body = @{ model = "qwen2.5:7b"; messages = @(@{ role = "user"; content = "What is ComputeMesh?" }); stream = $false } | ConvertTo-Json
Invoke-RestMethod -Uri "https://mesh.inetconnector.com/v1/chat/completions" -Method Post -Headers $headers -Body $body`;
  } else if (currentPlaygroundTab === 'python') {
    ollamaCode.textContent = `# Python 3 (OpenAI SDK oder urllib mit SSE Streaming)
import urllib.request, json

req = urllib.request.Request(
    "https://mesh.inetconnector.com/v1/chat/completions",
    data=json.dumps({"model": "qwen2.5:7b", "messages": [{"role": "user", "content": "What is ComputeMesh?"}], "stream": True}).encode("utf-8"),
    headers={"Content-Type": "application/json", "Authorization": "Bearer ${apiKey}"}
)
with urllib.request.urlopen(req) as resp:
    for line in resp:
        txt = line.decode("utf-8").strip()
        if txt.startswith("data: ") and not txt.endswith("[DONE]"):
            print(json.loads(txt[6:])["choices"][0]["delta"].get("content", ""), end="", flush=True)
print()`;
  } else if (currentPlaygroundTab === 'ollama') {
    ollamaCode.textContent = `# Offizielle Ollama CLI (Linux/macOS: export, Windows CMD: set, PowerShell: $env:OLLAMA_HOST)
export OLLAMA_HOST=https://mesh.inetconnector.com
ollama run qwen2.5:7b "What is ComputeMesh?"`;
  }
}
window.renderPlaygroundSnippet = renderPlaygroundSnippet;

function switchPlaygroundCodeTab(tab) {
  currentPlaygroundTab = tab;
  document.querySelectorAll('.pg-tab-btn').forEach(b => b.classList.remove('active'));
  const activeBtn = document.getElementById(`tab-btn-${tab.replace('_', '-')}`);
  if (activeBtn) activeBtn.classList.add('active');
  renderPlaygroundSnippet();
}
window.switchPlaygroundCodeTab = switchPlaygroundCodeTab;

function updateCodeSnippetsWithKey(apiKey) {
  if (!apiKey || apiKey.startsWith('Bitte') || apiKey.startsWith('Please') || apiKey.startsWith('Reg')) return;
  try {
    localStorage.setItem('cm_api_key', apiKey);
  } catch (e) {}

  renderPlaygroundSnippet();

  const pythonCode = document.getElementById('python-sdk-code-content');
  if (pythonCode) {
    pythonCode.textContent = `from openai import OpenAI

# 100% drop-in replacement for OpenAI SDK
client = OpenAI(
    base_url="https://mesh.inetconnector.com/v1",
    api_key="${apiKey}"
)

response = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[{"role": "user", "content": "Explain decentralized AI in 3 sentences."}],
    stream=True
)

for chunk in response:
    print(chunk.choices[0].delta.content or "", end="")`;
  }
}
window.updateCodeSnippetsWithKey = updateCodeSnippetsWithKey;

function copyKey() {
  const keyInput = document.getElementById('generated-key-val');
  const copyBtn = document.querySelector('button[onclick="copyKey()"]');
  if (keyInput && keyInput.value) {
    const key = keyInput.value;
    navigator.clipboard.writeText(key).catch(() => {});
    updateCodeSnippetsWithKey(key);
    if (copyBtn) {
      const orig = copyBtn.textContent;
      copyBtn.textContent = (window.currentLang === 'de' ? '✓ Kopiert!' : '✓ Copied!');
      copyBtn.style.borderColor = 'var(--accent-emerald)';
      copyBtn.style.color = 'var(--accent-emerald)';
      setTimeout(() => {
        copyBtn.textContent = orig;
        copyBtn.style.borderColor = '';
        copyBtn.style.color = '';
      }, 2000);
    }
  }
}
window.copyKey = copyKey;

function copyPlaygroundCommand() {
  const codeEl = document.getElementById('pg-ollama-code-content');
  const btn = document.getElementById('copy-playground-cmd-btn');
  if (!codeEl) return;
  const text = codeEl.textContent || codeEl.innerText;
  navigator.clipboard.writeText(text).catch(() => {
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  });
  if (btn) {
    const orig = btn.textContent;
    btn.textContent = (window.currentLang === 'de' ? '✓ Befehl kopiert!' : '✓ Command copied!');
    btn.style.color = 'var(--accent-emerald)';
    btn.style.borderColor = 'var(--accent-emerald)';
    setTimeout(() => {
      btn.textContent = orig;
      btn.style.color = '';
      btn.style.borderColor = '';
    }, 2000);
  }
}
window.copyPlaygroundCommand = copyPlaygroundCommand;

function copyPythonCode() {
  const codeEl = document.getElementById('python-sdk-code-content');
  const btn = document.getElementById('copy-python-code-btn');
  if (!codeEl) return;
  const text = codeEl.textContent || codeEl.innerText;
  navigator.clipboard.writeText(text).catch(() => {
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  });
  if (btn) {
    const orig = btn.textContent;
    btn.textContent = (window.currentLang === 'de' ? '✓ Code kopiert!' : '✓ Code copied!');
    btn.style.color = 'var(--accent-emerald)';
    btn.style.borderColor = 'var(--accent-emerald)';
    setTimeout(() => {
      btn.textContent = orig;
      btn.style.color = '';
      btn.style.borderColor = '';
    }, 2000);
  }
}
window.copyPythonCode = copyPythonCode;

function copyLinuxCommand() {
  const cmd = "curl -fsSL https://mesh.inetconnector.com/downloads/install.sh | sudo bash";
  navigator.clipboard.writeText(cmd);
  const btn = document.querySelector('button[onclick="copyLinuxCommand()"]');
  if (btn) {
    const orig = btn.textContent;
    btn.textContent = (window.currentLang === 'de' ? '✓ Kopiert!' : '✓ Copied!');
    setTimeout(() => { btn.textContent = orig; }, 2000);
  }
}

function openDepositModal() {
  const modal = document.getElementById('deposit-modal');
  if (modal) {
    modal.classList.add('active');
    const btn = document.getElementById('deposit-submit-btn');
    if (btn) {
      delete btn.dataset.checkoutBusy;
      delete btn.dataset.checkoutCompleted;
      delete btn.dataset.checkoutIdempotencyKey;
      btn.disabled = false;
    }
    const msgBox = document.getElementById('deposit-msg-box');
    if (msgBox) msgBox.style.display = 'none';
  } else {
    window.location.href = '/?action=deposit';
  }
}

function closeDepositModal() {
  const modal = document.getElementById('deposit-modal');
  if (modal) modal.classList.remove('active');
}

window.openDepositModal = openDepositModal;
window.closeDepositModal = closeDepositModal;
window.handleDepositSubmit = handleDepositSubmit;

async function handleDepositSubmit(e) {
  e.preventDefault();
  const keyInput = document.getElementById('deposit-key-input');
  const amountSelect = document.getElementById('deposit-amount-select');
  const msgBox = document.getElementById('deposit-msg-box');
  const btn = document.getElementById('deposit-submit-btn');

  if (!keyInput || !amountSelect || !msgBox || !btn) return;
  if (btn?.dataset.checkoutBusy === '1' || btn?.dataset.checkoutCompleted === '1') return;

  const apiKey = keyInput.value.trim();
  const amountUsd = parseFloat(amountSelect.value);

  if (!apiKey) {
    alert(currentLang === 'de' ? 'Bitte gib deinen API-Schlüssel ein.' : 'Please enter your API key.');
    return;
  }

  btn.dataset.checkoutBusy = '1';
  if (!btn.dataset.checkoutIdempotencyKey) {
    btn.dataset.checkoutIdempotencyKey = (window.crypto?.randomUUID?.() || `cm_checkout_${Date.now()}_${Math.random().toString(36).slice(2)}`);
  }
  btn.disabled = true;
  btn.textContent = currentLang === 'de' ? 'Erstelle Checkout-Session...' : 'Creating checkout session...';
  msgBox.style.display = 'block';
  msgBox.style.background = 'rgba(0, 242, 254, 0.1)';
  msgBox.style.color = 'var(--primary)';
  msgBox.textContent = currentLang === 'de' ? 'Verbinde mit Stripe...' : 'Connecting to Stripe...';

  try {
    const res = await fetch('/v1/billing/checkout', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiKey}`,
        'Idempotency-Key': btn.dataset.checkoutIdempotencyKey
      },
      body: JSON.stringify({ amount_usd: amountUsd })
    });

    if (!res.ok) {
      const err = await res.text();
      msgBox.style.background = 'rgba(239, 68, 68, 0.15)';
      msgBox.style.color = 'var(--accent-red)';
      msgBox.textContent = `Error: ${err}`;
      btn.disabled = false;
      btn.textContent = currentLang === 'de' ? 'Weiter zu Stripe Checkout →' : 'Proceed to Stripe Checkout →';
      return;
    }

    const data = await res.json();
    msgBox.style.background = 'rgba(16, 185, 129, 0.15)';
    msgBox.style.color = 'var(--accent-emerald)';
    msgBox.innerHTML = `✓ Checkout Session created! <a href="${data.checkout_url}" target="_blank" style="color: #00f2fe; text-decoration: underline; font-weight: bold;">Click here to complete payment on Stripe →</a>`;
    btn.dataset.checkoutCompleted = '1';
    btn.textContent = currentLang === 'de' ? 'Checkout geöffnet' : 'Checkout opened';

    // Automatically open Stripe checkout in a new window/tab
    window.open(data.checkout_url, '_blank');
  } catch (err) {
    msgBox.style.background = 'rgba(239, 68, 68, 0.15)';
    msgBox.style.color = 'var(--accent-red)';
    msgBox.textContent = `Network Error: ${err.message}`;
  } finally {
    delete btn.dataset.checkoutBusy;
    if (btn.dataset.checkoutCompleted !== '1') {
      btn.disabled = false;
      btn.textContent = currentLang === 'de' ? 'Weiter zu Stripe Checkout →' : 'Proceed to Stripe Checkout →';
    }
  }
}

async function handleContactSubmit(e) {
  e.preventDefault();
  const form = e.target;
  const nameEl = document.getElementById('contact-name');
  const emailEl = document.getElementById('contact-email');
  const topicEl = document.getElementById('contact-topic');
  const messageEl = document.getElementById('contact-message');
  const btn = document.getElementById('contact-submit-btn') || form.querySelector('button[type="submit"]');
  const successEl = document.getElementById('contact-success-msg');
  const errorEl = document.getElementById('contact-error-msg');

  if (successEl) successEl.style.display = 'none';
  if (errorEl) errorEl.style.display = 'none';

  const name = nameEl ? nameEl.value.trim() : '';
  const email = emailEl ? emailEl.value.trim() : '';
  const topic = topicEl ? topicEl.value.trim() : 'developer';
  const message = messageEl ? messageEl.value.trim() : '';

  if (!name || !email || !message) {
    return;
  }

  // Anti-double-click protection & in-flight state
  if (btn) {
    btn.disabled = true;
    btn.dataset.originalText = btn.textContent;
    btn.textContent = currentLang === 'de' ? '⏳ Nachricht wird gesendet...' : '⏳ Sending message...';
  }

  try {
    const res = await fetch('/api/v1/contact', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name,
        email,
        topic,
        message,
      }),
    });

    const data = await res.json().catch(() => ({}));

    if (res.ok && data.status === 'ok') {
      if (successEl) {
        successEl.style.color = 'var(--accent-emerald)';
        successEl.style.display = 'block';
      }
      form.reset();
      if (btn) {
        btn.textContent = currentLang === 'de' ? '✓ Nachricht gesendet' : '✓ Message sent';
      }
    } else {
      const fallbackMsg = currentLang === 'de'
        ? 'Fehler beim Absenden. Bitte versuche es später erneut oder schreibe direkt an mesh@inetconnector.com.'
        : 'Failed to send message. Please try again later or email mesh@inetconnector.com directly.';
      const errMsg = extractApiErrorMessage(data, fallbackMsg);
      if (errorEl) {
        errorEl.textContent = errMsg;
        errorEl.style.display = 'block';
      } else if (successEl) {
        successEl.textContent = errMsg;
        successEl.style.color = '#ef4444';
        successEl.style.display = 'block';
      }
      if (btn) {
        btn.disabled = false;
        btn.textContent = btn.dataset.originalText || (currentLang === 'de' ? 'Nachricht absenden' : 'Send Message');
      }
    }
  } catch (err) {
    const errMsg = currentLang === 'de'
      ? `Netzwerkfehler: ${err.message}. Bitte schreibe direkt an mesh@inetconnector.com.`
      : `Network error: ${err.message}. Please contact mesh@inetconnector.com directly.`;
    if (errorEl) {
      errorEl.textContent = errMsg;
      errorEl.style.display = 'block';
    } else if (successEl) {
      successEl.textContent = errMsg;
      successEl.style.color = '#ef4444';
      successEl.style.display = 'block';
    }
    if (btn) {
      btn.disabled = false;
      btn.textContent = btn.dataset.originalText || (currentLang === 'de' ? 'Nachricht absenden' : 'Send Message');
    }
  }
}

/* ==============================================================================
   Interactive AI Playground & Live Teaser Studio Controller
   ============================================================================== */

let playgroundChatHistory = [];
let teaserRequestsRemaining = 20;
let teaserResetAtMs = 0;
let isPlaygroundInferencing = false;

function formatInlineMarkdown(text) {
  if (!text) return "";
  // Escape HTML entities
  let escaped = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Inline code `...`
  escaped = escaped.replace(/`([^`]+)`/g, '<code>$1</code>');

  // Markdown Images ![alt](url)
  escaped = escaped.replace(/!\[(.*?)\]\((https?:\/\/[^\s\)]+|data:image\/[^\s\)]+)\)/g, (match, alt, url) => {
    const cleanUrl = url.replace(/&amp;/g, '&');
    return `<div class="chat-image-wrap" style="margin: 0.9rem 0; text-align: center;">
      <a href="${cleanUrl}" target="_blank" rel="noopener" title="Klicken für Vollbild">
        <img src="${cleanUrl}" alt="${alt}" style="max-width: 100%; max-height: 480px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.2); box-shadow: 0 10px 30px rgba(0,0,0,0.5); display: inline-block; cursor: pointer; transition: transform 0.25s ease;" loading="lazy" onmouseover="this.style.transform='scale(1.01)'" onmouseout="this.style.transform='scale(1)'" />
      </a>
      <div style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.4rem; font-style: italic;">🖼️ ${alt}</div>
    </div>`;
  });

  // Markdown Links [title](url)
  escaped = escaped.replace(/\[([^\]]+)\]\((https?:\/\/[^\s\)]+)\)/g, (match, txt, url) => {
    const cleanUrl = url.replace(/&amp;/g, '&');
    return `<a href="${cleanUrl}" target="_blank" rel="noopener noreferrer" class="chat-link">${txt}</a>`;
  });

  // Bold **...** or __...__
  escaped = escaped.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  escaped = escaped.replace(/__([^_]+)__/g, '<strong>$1</strong>');

  // Italic *...* or _..._ (avoid matching inside words or math)
  escaped = escaped.replace(/(^|[^\*])\*([^\*]+)\*([^\*]|$)/g, '$1<em>$2</em>$3');

  // Strikethrough ~~...~~
  escaped = escaped.replace(/~~([^~]+)~~/g, '<del>$1</del>');

  return escaped;
}

function formatChatMarkdown(text) {
  if (!text) return "";

  // 0. Extract <think>...</think> reasoning blocks
  const thinkBlocks = [];
  let processed = text.replace(/(?:&lt;think&gt;|<think>)([\s\S]*?)(?:&lt;\/think&gt;|<\/think>)/gi, (match, thought) => {
    const cleanThought = thought.trim();
    if (!cleanThought) return "";
    const label = currentLang === 'de' ? '🧠 Gedankengang anzeigen (Deep Reasoning & Planung)' : '🧠 Show Thinking Process (Deep Reasoning & Plan)';
    const placeholder = `___CM_THINK_BLOCK_${thinkBlocks.length}___`;
    const escapedThought = cleanThought.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    thinkBlocks.push(`<details class="cm-thinking-block" style="background: rgba(15,23,42,0.65); border: 1px solid rgba(99,102,241,0.35); border-radius: 10px; padding: 0.65rem 0.9rem; margin: 0.8rem 0; font-size: 0.85rem;">
      <summary style="cursor: pointer; color: #a5b4fc; font-weight: 600; outline: none; user-select: none;">${label}</summary>
      <div style="margin-top: 0.5rem; padding-top: 0.5rem; border-top: 1px solid rgba(255,255,255,0.08); white-space: pre-wrap; font-family: var(--font-mono, monospace); font-size: 0.82rem; color: #cbd5e1; line-height: 1.5;">${escapedThought}</div>
    </details>`);
    return placeholder;
  });

  // 1. Extract code blocks to avoid messing with formatting inside code
  const codeBlocks = [];
  processed = processed.replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (match, lang, code) => {
    const placeholder = `___CM_CODE_BLOCK_${codeBlocks.length}___`;
    const escapedCode = code
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
    const langLabel = lang ? `<div style="font-size:0.7rem; color:var(--accent-cyan); text-transform:uppercase; margin-bottom:0.25rem;">${lang}</div>` : '';
    codeBlocks.push(`<pre>${langLabel}<code>${escapedCode.trim()}</code></pre>`);
    return placeholder;
  });

  // Split into lines for block-level parsing
  const rawLines = processed.split('\n');
  const resultBlocks = [];
  let inTable = false;
  let tableHeader = [];
  let tableAlignments = [];
  let tableRows = [];
  let inList = false;
  let listType = 'ul';
  let listItems = [];
  let inBlockquote = false;
  let blockquoteLines = [];

  function flushTable() {
    if (!inTable) return;
    if (tableHeader.length > 0 || tableRows.length > 0) {
      let html = '<div class="table-responsive"><table class="chat-table">';
      if (tableHeader.length > 0) {
        html += '<thead><tr>';
        tableHeader.forEach((th, idx) => {
          const align = tableAlignments[idx] ? ` style="text-align:${tableAlignments[idx]}"` : '';
          html += `<th${align}>${formatInlineMarkdown(th)}</th>`;
        });
        html += '</tr></thead>';
      }
      if (tableRows.length > 0) {
        html += '<tbody>';
        tableRows.forEach(row => {
          html += '<tr>';
          row.forEach((td, idx) => {
            const align = tableAlignments[idx] ? ` style="text-align:${tableAlignments[idx]}"` : '';
            html += `<td${align}>${formatInlineMarkdown(td)}</td>`;
          });
          html += '</tr>';
        });
        html += '</tbody>';
      }
      html += '</table></div>';
      resultBlocks.push(html);
    }
    inTable = false;
    tableHeader = [];
    tableAlignments = [];
    tableRows = [];
  }

  function flushList() {
    if (!inList) return;
    if (listItems.length > 0) {
      let html = `<${listType} class="chat-list">`;
      listItems.forEach(item => {
        html += `<li>${formatInlineMarkdown(item)}</li>`;
      });
      html += `</${listType}>`;
      resultBlocks.push(html);
    }
    inList = false;
    listItems = [];
  }

  function flushBlockquote() {
    if (!inBlockquote) return;
    if (blockquoteLines.length > 0) {
      const content = blockquoteLines.map(l => formatInlineMarkdown(l)).join('<br>');
      resultBlocks.push(`<blockquote class="chat-blockquote">${content}</blockquote>`);
    }
    inBlockquote = false;
    blockquoteLines = [];
  }

  function isTableLine(line) {
    const trimmed = line.trim();
    return trimmed.startsWith('|') && (trimmed.endsWith('|') || trimmed.includes('|'));
  }

  function isTableSeparator(line) {
    const trimmed = line.trim();
    return trimmed.startsWith('|') && /^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?$/.test(trimmed);
  }

  function parseTableCells(line) {
    let trimmed = line.trim();
    if (trimmed.startsWith('|')) trimmed = trimmed.substring(1);
    if (trimmed.endsWith('|')) trimmed = trimmed.substring(0, trimmed.length - 1);
    return trimmed.split('|').map(c => c.trim());
  }

  function parseAlignments(line) {
    const cells = parseTableCells(line);
    return cells.map(cell => {
      const left = cell.startsWith(':');
      const right = cell.endsWith(':');
      if (left && right) return 'center';
      if (right) return 'right';
      if (left) return 'left';
      return 'left';
    });
  }

  for (let i = 0; i < rawLines.length; i++) {
    const line = rawLines[i];
    const trimmed = line.trim();

    // 1. Table Detection
    if (isTableLine(line)) {
      flushList();
      flushBlockquote();

      if (!inTable) {
        // Start new table: first line is header
        inTable = true;
        tableHeader = parseTableCells(line);
        // Check if next line is separator
        if (i + 1 < rawLines.length && isTableSeparator(rawLines[i + 1])) {
          tableAlignments = parseAlignments(rawLines[i + 1]);
          i++; // skip separator line
        } else {
          tableAlignments = tableHeader.map(() => 'left');
        }
      } else {
        if (isTableSeparator(line)) {
          tableAlignments = parseAlignments(line);
        } else {
          tableRows.push(parseTableCells(line));
        }
      }
      continue;
    } else if (inTable) {
      flushTable();
    }

    // 2. Blockquotes
    if (trimmed.startsWith('>')) {
      flushList();
      inBlockquote = true;
      blockquoteLines.push(trimmed.replace(/^>\s?/, ''));
      continue;
    } else if (inBlockquote) {
      flushBlockquote();
    }

    // 3. Headings
    if (trimmed.startsWith('#### ')) {
      flushList();
      resultBlocks.push(`<h4 class="chat-h4">${formatInlineMarkdown(trimmed.substring(5))}</h4>`);
      continue;
    }
    if (trimmed.startsWith('### ')) {
      flushList();
      resultBlocks.push(`<h3 class="chat-h3">${formatInlineMarkdown(trimmed.substring(4))}</h3>`);
      continue;
    }
    if (trimmed.startsWith('## ')) {
      flushList();
      resultBlocks.push(`<h2 class="chat-h2">${formatInlineMarkdown(trimmed.substring(3))}</h2>`);
      continue;
    }
    if (trimmed.startsWith('# ')) {
      flushList();
      resultBlocks.push(`<h1 class="chat-h1">${formatInlineMarkdown(trimmed.substring(2))}</h1>`);
      continue;
    }

    // 4. Horizontal Rules
    if (/^(\-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      flushList();
      resultBlocks.push('<hr class="chat-hr">');
      continue;
    }

    // 5. Unordered Lists
    if (/^[-*+]\s+/.test(trimmed)) {
      if (inList && listType !== 'ul') flushList();
      inList = true;
      listType = 'ul';
      listItems.push(trimmed.replace(/^[-*+]\s+/, ''));
      continue;
    }

    // 6. Ordered Lists
    if (/^\d+\.\s+/.test(trimmed)) {
      if (inList && listType !== 'ol') flushList();
      inList = true;
      listType = 'ol';
      listItems.push(trimmed.replace(/^\d+\.\s+/, ''));
      continue;
    }

    if (inList) {
      flushList();
    }

    // 7. Normal paragraph line or spacer
    if (trimmed === '') {
      resultBlocks.push('<div class="chat-spacer"></div>');
    } else {
      resultBlocks.push(`<p class="chat-p">${formatInlineMarkdown(trimmed)}</p>`);
    }
  }

  flushTable();
  flushList();
  flushBlockquote();

  let finalHtml = resultBlocks.join('');

  // Restore code blocks
  codeBlocks.forEach((cb, idx) => {
    finalHtml = finalHtml.replace(`___CM_CODE_BLOCK_${idx}___`, cb);
  });

  // Restore think blocks
  thinkBlocks.forEach((tb, idx) => {
    finalHtml = finalHtml.replace(`___CM_THINK_BLOCK_${idx}___`, tb);
  });

  return finalHtml;
}

function formatResetDuration(ms) {
  const totalSeconds = Math.max(0, Math.ceil(ms / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.ceil((totalSeconds % 3600) / 60);
  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  }
  return currentLang === 'de' ? `${Math.max(1, minutes)} Min.` : `${Math.max(1, minutes)} min`;
}

function updateTeaserQuota(remaining, limit, resetSeconds = 0, resetAt = "") {
  if (typeof remaining === 'number' && !isNaN(remaining)) {
    teaserRequestsRemaining = remaining;
    const parsedResetSeconds = parseInt(resetSeconds || "0", 10);
    const parsedResetAt = resetAt ? Date.parse(resetAt) : 0;
    teaserResetAtMs = parsedResetAt || (parsedResetSeconds > 0 ? Date.now() + parsedResetSeconds * 1000 : 0);
    const quotaTextEl = document.getElementById('pg-quota-text');
    if (quotaTextEl) {
      if (remaining <= 0 && teaserResetAtMs > Date.now()) {
        quotaTextEl.textContent = currentLang === 'de'
          ? `Pause: ${formatResetDuration(teaserResetAtMs - Date.now())}`
          : `Paused: ${formatResetDuration(teaserResetAtMs - Date.now())}`;
      } else if (currentLang === 'de') {
        quotaTextEl.textContent = `${remaining} Gratis-Anfragen übrig`;
      } else {
        quotaTextEl.textContent = `${remaining} Free Requests Left`;
      }
    }
  }
}

function openTeaserConversionModal() {
  const modal = document.getElementById('teaser-conversion-modal');
  if (modal) {
    modal.style.display = 'flex';
    modal.classList.add('active');
  }
}

function closeTeaserConversionModal() {
  const modal = document.getElementById('teaser-conversion-modal');
  if (modal) {
    modal.style.display = 'none';
    modal.classList.remove('active');
  }
}

function copyCliCommand(btn, cmd) {
  navigator.clipboard.writeText(cmd).then(() => {
    const originalText = btn.textContent;
    btn.textContent = "✓";
    setTimeout(() => { btn.textContent = originalText; }, 2000);
  }).catch(() => {
    alert("Copied: " + cmd);
  });
}

function clearPlaygroundChat() {
  playgroundChatHistory = [];
  const streamEl = document.getElementById('playground-chat-stream');
  if (streamEl) {
    const welcomeMsg = currentLang === 'de'
      ? "Willkommen bei ComputeMesh! Du kannst das Live-Gateway direkt hier mit 20 kostenlosen Anfragen pro 4-Stunden-Fenster ausprobieren. Stelle Programmierfragen, fasse Texte zusammen oder teste den Token-Durchsatz."
      : "Welcome to ComputeMesh! You can test the live gateway directly here with 20 free requests per 4-hour window. Ask a coding question, summarize text, or benchmark token throughput.";

    streamEl.innerHTML = `
      <div class="chat-msg chat-msg-ai">
        <div class="chat-avatar">🤖</div>
        <div class="chat-bubble">
          <div class="chat-author">ComputeMesh AI <span class="chat-badge">${currentLang === 'de' ? 'LIVE MESH' : 'LIVE MESH'}</span></div>
          <div class="chat-body">${welcomeMsg}</div>
        </div>
      </div>
    `;
  }
  const statusEl = document.getElementById('pg-metric-status');
  const tpsEl = document.getElementById('pg-metric-tps');
  const latEl = document.getElementById('pg-metric-latency');
  const tokEl = document.getElementById('pg-metric-tokens');
  if (statusEl) statusEl.textContent = currentLang === 'de' ? 'Bereit' : 'Ready';
  if (tpsEl) tpsEl.textContent = '— tok/s';
  if (latEl) latEl.textContent = '— ms';
  if (tokEl) tokEl.textContent = '0';
}

const QUICK_PROMPTS = {
  de: {
    explain_mesh: "Was macht ComputeMesh einzigartig und wie funktioniert die dezentrale GPU-Inferenz?",
    mcp_product_price: "Führe einen Preisvergleich für das iPhone 16 Pro 256GB durch und zeige die besten Händler-Angebote mit Preisen und Ersparnis in einer Tabelle",
    mcp_image: "male ein bild aus den neuesten nachrichten",
    mcp_weather: "Wie ist das aktuelle Wetter und die Temperatur in Berlin, München und Zürich im Vergleich? bereite es in eine tabelle auf",
    mcp_nasdaq: "Zeige die 5 Top Gewinner und Verlierer an der NASDAQ in einer Tabelle",
    mcp_bitcoin: "Wie steht der Bitcoin (BTC) und Ethereum (ETH) Kurs aktuell und was ist der 24h Trend?",
    mcp_news: "Welche aktuellen Nachrichten und Schlagzeilen meldet die Tagesschau heute?",
    python_fastapi: "Schreibe einen performanten Python-FastAPI-Endpunkt, der Requests an das OpenAI-kompatible /v1/chat/completions Gateway mit Streaming weiterleitet.",
    mcp_math: "Berechne mit der Python-Sandbox: Wie viel Endkapital erhalte ich bei 10.000 € Startkapital nach 10 Jahren bei 7% jährlicher Rendite mit Zinseszins?",
    gpu_sharding: "Erkläre wie Pipeline-Layer-Sharding große KI-Modelle effizient über mehrere GPUs aufteilt.",
    compare_costs: "Wie viel Geld kann ich mit ComputeMesh im Vergleich zu AWS oder Azure sparen?"
  },
  en: {
    explain_mesh: "What makes ComputeMesh unique and how does decentralized GPU inference work?",
    mcp_product_price: "Perform a price comparison for the iPhone 16 Pro 256GB and display the best merchant offers with prices and savings in a table",
    mcp_image: "paint an image based on the latest breaking news",
    mcp_weather: "What is the current weather and temperature in Berlin, Munich, and Zurich in comparison? Prepare it in a table",
    mcp_nasdaq: "Show the top 5 gainers and losers on the NASDAQ in a table",
    mcp_bitcoin: "What is the current Bitcoin (BTC) and Ethereum (ETH) market quote and 24h price trend?",
    mcp_news: "What are the latest breaking news and top headlines reported today?",
    python_fastapi: "Write a high-performance Python FastAPI streaming endpoint using the OpenAI-compatible /v1/chat/completions gateway.",
    mcp_math: "Calculate with the Python sandbox: What is the final capital on a $10,000 investment after 10 years at 7% annual compound interest?",
    gpu_sharding: "Explain how pipeline layer sharding efficiently distributes large AI models across multiple GPUs.",
    compare_costs: "How much money can I save with ComputeMesh compared to AWS or Azure?"
  }
};

function applyQuickPrompt(promptKey) {
  const lang = (window.currentLang === 'de' || localStorage.getItem('cm_portal_lang') === 'de' || (!localStorage.getItem('cm_portal_lang') && (navigator.language || '').startsWith('de'))) ? 'de' : 'en';
  const prompt = (window.QUICK_PROMPTS && window.QUICK_PROMPTS[lang] && window.QUICK_PROMPTS[lang][promptKey])
    || (window.QUICK_PROMPTS && window.QUICK_PROMPTS.en && window.QUICK_PROMPTS.en[promptKey])
    || '';
  const inputEl = document.getElementById('playground-prompt-input');
  if (prompt && inputEl) {
    inputEl.value = prompt;
    inputEl.style.height = 'auto';
    inputEl.style.height = Math.min(Math.max(inputEl.scrollHeight, 60), 140) + 'px';
    inputEl.focus();
    inputEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
}
window.applyQuickPrompt = applyQuickPrompt;
window.QUICK_PROMPTS = QUICK_PROMPTS;

function handlePlaygroundKey(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendPlaygroundMessage();
  }
}

async function runPlaygroundPrompt() {
  const modelEl = document.getElementById('playground-model');
  const inputEl = document.getElementById('playground-input');
  const outputEl = document.getElementById('playground-output');
  const statsEl = document.getElementById('playground-stats');
  const btnEl = document.getElementById('playground-btn');

  if (!modelEl || !inputEl || !outputEl || modelEl.disabled || !modelEl.value) return;

  const promptText = inputEl.value.trim();
  if (!promptText) return;

  const lang = currentLang === 'de' ? 'de' : 'en';
  if (btnEl) btnEl.disabled = true;
  if (statsEl) statsEl.textContent = lang === 'de' ? 'Anfrage läuft...' : 'Running request...';
  outputEl.textContent = lang === 'de' ? 'Gateway wird angefragt...' : 'Contacting gateway...';

  try {
    const started = performance.now();
    const response = await fetch('/v1/chat/completions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        model: modelEl.value,
        messages: [{ role: 'user', content: promptText }],
        stream: false
      })
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error?.message || data.error || response.statusText);

    const answer = data.choices?.[0]?.message?.content || data.message?.content || '';
    const elapsedMs = Math.round(performance.now() - started);
    outputEl.textContent = answer || (lang === 'de' ? 'Keine Antwort erhalten.' : 'No response received.');
    if (statsEl) statsEl.textContent = `${elapsedMs} ms`;
  } catch (error) {
    outputEl.textContent = lang === 'de'
      ? `Gateway-Anfrage fehlgeschlagen: ${error.message || 'unbekannter Fehler'}`
      : `Gateway request failed: ${error.message || 'unknown error'}`;
    if (statsEl) statsEl.textContent = lang === 'de' ? 'Fehlgeschlagen' : 'Failed';
  } finally {
    if (btnEl) btnEl.disabled = false;
  }
}

window.runPlaygroundPrompt = runPlaygroundPrompt;

function resizePlaygroundComposer(inputEl) {
  if (!inputEl) return;
  inputEl.style.height = 'auto';
  inputEl.style.height = Math.min(Math.max(inputEl.scrollHeight, 82), 190) + 'px';
}
window.resizePlaygroundComposer = resizePlaygroundComposer;

async function sendPlaygroundMessage() {
  if (isPlaygroundInferencing) return;

  const inputEl = document.getElementById('playground-prompt-input');
  const modelEl = document.getElementById('playground-model-select');
  const streamEl = document.getElementById('playground-chat-stream');
  const sendBtn = document.getElementById('playground-send-btn');
  const sendBtnText = document.getElementById('pg-send-btn-text');
  const statusEl = document.getElementById('pg-metric-status');
  const tpsEl = document.getElementById('pg-metric-tps');
  const latEl = document.getElementById('pg-metric-latency');
  const tokEl = document.getElementById('pg-metric-tokens');

  if (!inputEl || !modelEl || !streamEl) return;

  const promptText = inputEl.value.trim();
  if (!promptText) return;
  if (modelEl.disabled || !modelEl.value) return;

  // Check quota limit
  if (teaserRequestsRemaining <= 0 && teaserResetAtMs > Date.now()) {
    openTeaserConversionModal();
    return;
  }

  // Clear input
  inputEl.value = "";
  resizePlaygroundComposer(inputEl);

  const welcomeEl = document.getElementById('pg-welcome');
  if (welcomeEl) welcomeEl.remove();
  const metricsEl = document.getElementById('playground-live-metrics');
  const resetBtn = document.getElementById('pg-clear-chat-btn');
  const quickPrompts = document.querySelector('.pg-quick-prompts');
  const studioMeta = document.querySelector('.pg-studio-meta');
  if (metricsEl) metricsEl.hidden = false;
  if (quickPrompts) quickPrompts.hidden = true;
  if (resetBtn) resetBtn.hidden = false;
  if (studioMeta) studioMeta.hidden = true;

  // Append user message to UI
  const userMsgHtml = `
    <div class="chat-msg chat-msg-user">
      <div class="chat-avatar">👤</div>
      <div class="chat-bubble">
        <div class="chat-author" style="color: #c7d2fe;">You</div>
        <div class="chat-body">${formatChatMarkdown(promptText)}</div>
      </div>
    </div>
  `;
  streamEl.insertAdjacentHTML('beforeend', userMsgHtml);

  // Append AI placeholder bubble
  const aiMsgId = 'ai-msg-' + Date.now();
  const aiMsgHtml = `
    <div class="chat-msg chat-msg-ai">
      <div class="chat-avatar">🤖</div>
      <div class="chat-bubble">
        <div class="chat-author">ComputeMesh AI <span class="chat-badge">LIVE MESH</span></div>
        <div class="chat-body" id="${aiMsgId}"><span class="chat-cursor"></span></div>
      </div>
    </div>
  `;
  streamEl.insertAdjacentHTML('beforeend', aiMsgHtml);
  streamEl.scrollTop = streamEl.scrollHeight;

  const aiBodyEl = document.getElementById(aiMsgId);

  // Lock UI state
  isPlaygroundInferencing = true;
  if (sendBtn) sendBtn.disabled = true;
  if (sendBtnText) sendBtnText.textContent = currentLang === 'de' ? 'Generiere...' : 'Inferencing...';
  if (statusEl) {
    statusEl.textContent = currentLang === 'de' ? 'Routing Mesh...' : 'Routing Mesh...';
    statusEl.className = 'pg-metric-val';
  }

  const model = modelEl.value;
  playgroundChatHistory.push({ role: 'user', content: promptText });

  const startTime = performance.now();
  let firstTokenTime = 0;
  let rawAiText = "";
  let tokenCount = 0;

  try {
    const response = await fetch('/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-ComputeMesh-Client': 'web-playground-v1.2.40'
      },
      body: JSON.stringify({
        model: model,
        messages: playgroundChatHistory.slice(-6),
        stream: true,
        temperature: 0.7
      })
    });

    // Extract teaser remaining headers
    const remainingHdr = response.headers.get('X-ComputeMesh-Teaser-Remaining');
    const limitHdr = response.headers.get('X-ComputeMesh-Teaser-Limit');
    const resetSecondsHdr = response.headers.get('X-ComputeMesh-Teaser-Reset-Seconds');
    const resetAtHdr = response.headers.get('X-ComputeMesh-Teaser-Reset-At');
    if (remainingHdr) {
      updateTeaserQuota(parseInt(remainingHdr, 10), parseInt(limitHdr || '20', 10), resetSecondsHdr || "0", resetAtHdr || "");
    } else {
      teaserRequestsRemaining = Math.max(0, teaserRequestsRemaining - 1);
      updateTeaserQuota(teaserRequestsRemaining, 20);
    }

    if (response.status === 402 || response.status === 429) {
      const errJson = await response.json().catch(() => ({}));
      const retryAfter = parseInt(response.headers.get('Retry-After') || errJson.teaser?.retry_after_seconds || "0", 10);
      if (retryAfter > 0) {
        teaserResetAtMs = Date.now() + retryAfter * 1000;
      }
      const fallbackMsg = currentLang === 'de'
        ? `Kostenloses Demo-Limit erreicht. Deine Anfragen werden in ${formatResetDuration((retryAfter || 3600) * 1000)} automatisch freigeschaltet.`
        : `Free demo limit reached. Your requests refresh automatically in ${formatResetDuration((retryAfter || 3600) * 1000)}.`;
      const errMsg = errJson.message || errJson.error?.message || fallbackMsg;
      if (aiBodyEl) {
        aiBodyEl.innerHTML = `<span style="color: #f87171;">${errMsg}</span>`;
      }
      openTeaserConversionModal();
      return;
    }

    if (!response.ok) {
      const errText = await response.text();
      if (aiBodyEl) {
        aiBodyEl.innerHTML = `<span style="color: #f87171;">Inference error (${response.status}): ${errText}</span>`;
      }
      return;
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();

      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.startsWith("data: ")) {
          const dataStr = trimmed.slice(6);
          if (dataStr === "[DONE]") break;
          try {
            const parsed = JSON.parse(dataStr);
            const delta = parsed.choices?.[0]?.delta?.content || "";
            if (delta) {
              if (!firstTokenTime) {
                firstTokenTime = performance.now();
                const latencyMs = Math.round(firstTokenTime - startTime);
                if (latEl) latEl.textContent = `${latencyMs} ms`;
              }
              rawAiText += delta;
              tokenCount++;
              if (aiBodyEl) {
                aiBodyEl.innerHTML = formatChatMarkdown(rawAiText) + '<span class="chat-cursor"></span>';
              }
              streamEl.scrollTop = streamEl.scrollHeight;

              const elapsedSec = (performance.now() - (firstTokenTime || startTime)) / 1000;
              const tps = (tokenCount / Math.max(elapsedSec, 0.05)).toFixed(1);
              if (tpsEl) tpsEl.textContent = `${tps} tok/s`;
              if (tokEl) tokEl.textContent = `${tokenCount}`;
            }
          } catch (e) {
            // Ignore SSE json chunk split
          }
        }
      }
    }

    // Finalize message rendering
    if (aiBodyEl) {
      aiBodyEl.innerHTML = formatChatMarkdown(rawAiText);
    }
    playgroundChatHistory.push({ role: 'assistant', content: rawAiText });

    const totalElapsedSec = ((performance.now() - startTime) / 1000).toFixed(2);
    const finalTps = (tokenCount / Math.max(parseFloat(totalElapsedSec), 0.05)).toFixed(1);
    if (statusEl) {
      statusEl.textContent = currentLang === 'de' ? 'Abgeschlossen' : 'Completed';
      statusEl.className = 'pg-metric-val emerald';
    }
    if (tpsEl) tpsEl.textContent = `${finalTps} tok/s`;
    if (tokEl) tokEl.textContent = `${tokenCount}`;

  } catch (err) {
    if (aiBodyEl) {
      aiBodyEl.innerHTML = `<span style="color: #f87171;">Connection error: ${err.message}</span>`;
    }
    if (statusEl) {
      statusEl.textContent = currentLang === 'de' ? 'Fehler' : 'Error';
      statusEl.className = 'pg-metric-val';
    }
  } finally {
    isPlaygroundInferencing = false;
    if (sendBtn) sendBtn.disabled = false;
    if (sendBtnText) sendBtnText.textContent = currentLang === 'de' ? 'Prompt senden' : 'Send Prompt';
    streamEl.scrollTop = streamEl.scrollHeight;
  }
}

function parseMeshTelemetryPayload(data) {
  if (!data || typeof data !== 'object') return null;

  if (data.global_mesh && typeof data.global_mesh === 'object') {
    const gm = data.global_mesh;
    return {
      source: gm.source || data.source || 'authenticated_registry',
      totalVramGb: Number(gm.total_vram_gb !== undefined ? gm.total_vram_gb : 0),
      activeGpus: Number(gm.total_gpus_active !== undefined ? gm.total_gpus_active : (gm.active_gpus !== undefined ? gm.active_gpus : 0)),
      totalNodes: Number(gm.total_nodes_online !== undefined ? gm.total_nodes_online : (gm.total_nodes !== undefined ? gm.total_nodes : 0)),
      totalTflops: Number(gm.total_compute_tflops !== undefined ? gm.total_compute_tflops : (gm.total_tflops !== undefined ? gm.total_tflops : 0))
    };
  }

  return {
    source: data.source || 'authenticated_cluster',
    totalVramGb: Number(data.total_vram_gb !== undefined ? data.total_vram_gb : 0),
    activeGpus: Number(data.active_gpus !== undefined ? data.active_gpus : (data.total_gpus_active !== undefined ? data.total_gpus_active : 0)),
    totalNodes: Number(data.total_nodes !== undefined ? data.total_nodes : (data.total_nodes_online !== undefined ? data.total_nodes_online : 0)),
    totalTflops: Number(data.total_tflops !== undefined ? data.total_tflops : (data.total_compute_tflops !== undefined ? data.total_compute_tflops : 0))
  };
}

function updateMeshTelemetryTicker(stats) {
  if (!stats) return;

  const vramEl = document.getElementById('portal-ticker-vram');
  const gpusEl = document.getElementById('portal-ticker-gpus');
  const tflopsEl = document.getElementById('portal-ticker-tflops');
  const nodesEl = document.getElementById('portal-ticker-nodes');

  const locale = (window.currentLang === 'de' || localStorage.getItem('cm_portal_lang') === 'de') ? 'de-DE' : 'en-US';
  const isDe = (window.currentLang === 'de' || localStorage.getItem('cm_portal_lang') === 'de' || (!localStorage.getItem('cm_portal_lang') && (navigator.language || '').startsWith('de')));

  const vramVal = typeof stats.totalVramGb === 'number' ? stats.totalVramGb : 0;
  const gpusVal = typeof stats.activeGpus === 'number' ? stats.activeGpus : 0;
  const tflopsVal = typeof stats.totalTflops === 'number' ? stats.totalTflops : 0;
  const nodesVal = typeof stats.totalNodes === 'number' ? stats.totalNodes : 0;

  const gpuWord = gpusVal === 1 ? 'GPU' : 'GPUs';
  const nodeWord = nodesVal === 1 ? 'Node' : 'Nodes';
  const activeWord = isDe ? 'aktiv' : 'active';
  const onlineWord = isDe ? 'online' : 'online';

  if (vramEl) {
    vramEl.textContent = `${vramVal.toLocaleString(locale, { maximumFractionDigits: 1, minimumFractionDigits: 1 })} GB`;
  }
  if (gpusEl) {
    gpusEl.textContent = `${gpusVal} ${gpuWord} ${onlineWord}`;
  }
  if (tflopsEl) {
    tflopsEl.textContent = Number.isFinite(tflopsVal) && tflopsVal > 0
      ? `${tflopsVal.toLocaleString(locale, { maximumFractionDigits: 1, minimumFractionDigits: 1 })} TFLOPS`
      : (isDe ? 'Nicht gemessen' : 'Not measured');
  }
  if (nodesEl) {
    nodesEl.textContent = `${nodesVal} ${nodeWord} ${activeWord}`;
  }
}

async function fetchMeshTelemetry() {
  const endpoints = ['/api/v1/mesh/stats', '/mesh/stats', '/api/status'];
  for (const endpoint of endpoints) {
    try {
      const res = await fetch(endpoint, { cache: 'no-store' });
      if (!res.ok) continue;
      const json = await res.json();
      const stats = parseMeshTelemetryPayload(json);
      if (stats) {
        updateMeshTelemetryTicker(stats);
        return;
      }
    } catch (e) {
      // try next endpoint
    }
  }
}

// Initialize on DOM load or immediately if already loaded
let _portalInitialized = false;
function initPortal() {
  if (_portalInitialized) return;
  _portalInitialized = true;

  const initialLang = detectInitialLanguage();
  switchLanguage(initialLang);
  initUnifiedPortalHeader();
  plainPortalChrome();
  const action = new URLSearchParams(window.location.search);
  if (action.get('action') === 'deposit') openDepositModal();
  if (action.get('action') === 'register') openModal(action.get('role') === 'provider' ? 'provider' : 'consumer');
  
  loadLivePricing();
  fetchMeshTelemetry();
  loadLiveModelCatalog();
  loadRealMarketplaceData();
  setInterval(loadRealMarketplaceData, 20000);
  setInterval(fetchMeshTelemetry, 15000);

  try {
    const savedKey = localStorage.getItem('cm_api_key');
    if (savedKey) updateCodeSnippetsWithKey(savedKey);
    else renderPlaygroundSnippet();
  } catch (e) {
    renderPlaygroundSnippet();
  }
}

window.initPortal = initPortal;


/* ==============================================================================
   ComputeMesh Marketplace, Model Library, DX & Calculator Extensions
   ============================================================================== */

let currentMarketFilters = {
  gpu: 'all',
  vram: 'all',
  status: 'all',
  search: ''
};

let _lastFetchedNodes = [];
let _marketplaceFetchState = 'loading';
let _lastFetchedModels = null;
let _modelCatalogLoaded = false;
let _currentModelCategory = 'all';

async function loadLiveModelCatalog() {
  if (!document.getElementById('models-cards-container') &&
      !document.getElementById('playground-model-select') &&
      !document.getElementById('playground-model')) return;
  try {
    const response = await fetch('/v1/models', { cache: 'no-store' });
    if (!response.ok) throw new Error(`Model catalog HTTP ${response.status}`);
    const payload = await response.json();
    if (!payload || !Array.isArray(payload.data)) throw new Error('Invalid model catalog');
    _lastFetchedModels = payload.data.filter(model => model && typeof model.id === 'string' && model.id.length <= 128);
  } catch (error) {
    console.warn('Model catalog fetch note:', error);
    _lastFetchedModels = null;
  }
  _modelCatalogLoaded = true;
  renderLiveModelCards(_lastFetchedModels, window.currentLang === 'de');
  renderLivePlaygroundModels(_lastFetchedModels, window.currentLang === 'de');
}

function renderLivePlaygroundModels(models, isDe) {
  for (const selectId of ['playground-model-select', 'playground-model']) {
  const select = document.getElementById(selectId);
  if (!select) continue;
  const previous = select.value;
  const availableModels = (models || []).filter(model =>
    model.available !== false && !String(model.availability || '').startsWith('unavailable')
  );
  select.replaceChildren();
  const sendButton = document.getElementById(selectId === 'playground-model' ? 'playground-btn' : 'playground-send-btn');
  if (availableModels.length === 0) {
    const placeholder = document.createElement('option');
    placeholder.value = '';
    placeholder.textContent = !_modelCatalogLoaded
      ? (isDe ? 'Live-Modelle werden geladen...' : 'Loading live models...')
      : (isDe ? 'Keine Modelle verfügbar' : 'No models available');
    select.appendChild(placeholder);
    select.disabled = true;
    if (sendButton) sendButton.disabled = true;
    continue;
  }
  for (const model of availableModels) {
    const option = document.createElement('option');
    option.value = model.id;
    option.textContent = model.id;
    select.appendChild(option);
  }
  select.value = availableModels.some(model => model.id === previous) ? previous : availableModels[0].id;
  select.disabled = false;
  if (sendButton) sendButton.disabled = false;
  if (selectId === 'playground-model-select') syncPlaygroundModel(select.value);
  }
}

function renderLiveModelCards(models, isDe) {
  const container = document.getElementById('models-cards-container');
  if (!container) return;
  container.replaceChildren();
  if (!models || models.length === 0) {
    const notice = document.createElement('p');
    notice.className = 'model-catalog-notice';
    notice.textContent = models === null
      ? (!_modelCatalogLoaded
          ? (isDe ? 'Der Live-Modellkatalog wird geladen...' : 'Loading the live model catalog...')
          : (isDe ? 'Der Live-Modellkatalog ist momentan nicht erreichbar.' : 'The live model catalog is currently unavailable.'))
      : (isDe ? 'Das Gateway meldet derzeit keine Modelle.' : 'The gateway currently lists no models.');
    container.appendChild(notice);
    return;
  }

  for (const model of models) {
    const capabilities = Array.isArray(model.capabilities) ? model.capabilities.filter(value => typeof value === 'string') : [];
    const lowerId = model.id.toLowerCase();
    const category = capabilities.includes('vision') || lowerId.includes('llava') ? 'vision'
      : lowerId.includes('coder') || lowerId.includes('code') ? 'code'
      : lowerId.includes('reason') || lowerId.includes('deepseek') ? 'reasoning' : 'fast';
    const available = model.available !== false && !String(model.availability || '').startsWith('unavailable');
    const card = document.createElement('div');
    card.className = 'model-card';
    card.dataset.category = category;
    card.innerHTML = '<div class="model-card-top"><span class="model-badge fast"></span><span class="model-context"></span></div>' +
      '<h3 class="model-name"></h3><p class="model-desc"></p><div class="model-card-footer"></div>';
    card.querySelector('.model-badge').textContent = available
      ? (isDe ? 'Im Gateway verfügbar' : 'Available in gateway')
      : (isDe ? 'Derzeit nicht verfügbar' : 'Currently unavailable');
    card.querySelector('.model-context').textContent = category === 'vision'
      ? (isDe ? 'Bild + Text' : 'Image + text') : (isDe ? 'Text' : 'Text');
    card.querySelector('.model-name').textContent = model.id;
    card.querySelector('.model-desc').textContent = isDe
      ? `Live-Katalogeintrag · Fähigkeiten: ${capabilities.join(', ') || 'Text'}`
      : `Live catalog entry · Capabilities: ${capabilities.join(', ') || 'text'}`;
    if (available) {
      const actions = card.querySelector('.model-card-footer');
      const chatLink = document.createElement('a');
      chatLink.href = 'https://ai.inetconnector.com/webui/';
      chatLink.className = 'btn btn-primary btn-sm';
      chatLink.textContent = isDe ? 'Im Chat öffnen' : 'Open chat';
      const copyButton = document.createElement('button');
      copyButton.type = 'button';
      copyButton.className = 'btn btn-secondary btn-sm';
      copyButton.textContent = isDe ? 'API-Code kopieren' : 'Copy API code';
      copyButton.addEventListener('click', () => copyModelApiSnippet(model.id));
      actions.append(chatLink, copyButton);
    }
    container.appendChild(card);
  }
  filterModelCategory(_currentModelCategory);
}

async function loadRealMarketplaceData() {
  const container = document.getElementById('marketplace-cards-container');
  if (!container) return;

  const isDe = (window.currentLang === 'de' || localStorage.getItem('cm_portal_lang') === 'de' || (!localStorage.getItem('cm_portal_lang') && (navigator.language || '').startsWith('de')));

  try {
    const res = await fetch('/api/v1/mesh/fleet', { cache: 'no-store' });
    if (res.status === 401 || res.status === 403) {
      _marketplaceFetchState = 'auth';
      _lastFetchedNodes = [];
      renderRealMarketplaceCards([], isDe);
      return;
    }
    if (!res.ok) throw new Error('Fleet status HTTP ' + res.status);
    const data = await res.json();
    _lastFetchedNodes = (data && Array.isArray(data.nodes)) ? data.nodes : [];
    _marketplaceFetchState = 'ready';

    renderRealMarketplaceCards(_lastFetchedNodes, isDe);
  } catch (err) {
    console.warn('Real marketplace fetch note:', err);
    if (_marketplaceFetchState !== 'ready') _marketplaceFetchState = 'error';
    renderRealMarketplaceCards(_lastFetchedNodes, isDe);
  }
}

function renderRealMarketplaceCards(nodes, isDe) {
  const container = document.getElementById('marketplace-cards-container');
  if (!container) return;

  container.innerHTML = '';

  if (!nodes || nodes.length === 0) {
    if (_marketplaceFetchState !== 'ready') {
      const notice = document.createElement('div');
      notice.className = 'market-card highlight';
      notice.style.gridColumn = '1 / -1';
      notice.style.textAlign = 'center';
      notice.style.padding = '3rem 2rem';
      const heading = document.createElement('h3');
      const body = document.createElement('p');
      const link = document.createElement('a');
      heading.textContent = _marketplaceFetchState === 'auth'
        ? (isDe ? 'Knotendetails erfordern eine Anmeldung' : 'Sign in to view node details')
        : (_marketplaceFetchState === 'loading'
            ? (isDe ? 'Knotendaten werden geladen' : 'Loading node data')
            : (isDe ? 'Knotendaten sind momentan nicht verfügbar' : 'Node data is currently unavailable'));
      body.textContent = isDe
        ? 'Öffentliche GPU- und Knotenzahlen stehen in der Live-Übersicht. Persönliche Flottendetails sind geschützt.'
        : 'Public GPU and node counts appear in the live overview. Personal fleet details are protected.';
      link.href = '/fleet';
      link.className = 'btn btn-primary';
      link.textContent = isDe ? 'Zur Flottenanmeldung' : 'Open fleet sign-in';
      notice.append(heading, body, link);
      container.appendChild(notice);
      return;
    }
    container.innerHTML = `
      <div class="market-card highlight" style="grid-column: 1 / -1; text-align: center; padding: 3rem 2rem; background: linear-gradient(145deg, rgba(15, 23, 42, 0.9), rgba(56, 189, 248, 0.08)); border: 1px dashed rgba(56, 189, 248, 0.35);">
        <div style="font-size: 2.5rem; margin-bottom: 0.75rem;">🌐</div>
        <h3 style="font-size: 1.5rem; margin-bottom: 0.5rem;">${isDe ? 'Keine Knoten in dieser Flottenansicht' : 'No nodes in this fleet view'}</h3>
        <p style="color: var(--text-muted); max-width: 620px; margin: 0 auto 1.5rem auto; font-size: 0.95rem; line-height: 1.6;">
          ${isDe ? 'Das Gateway hat für diese Anmeldung derzeit keine sichtbaren Knoten gemeldet.' : 'The gateway currently reports no visible nodes for this sign-in.'}
        </p>
        <div style="display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">
          <button class="btn btn-primary" onclick="openModal('consumer')">${isDe ? '🚀 API-Key holen' : '🚀 Get API Key'}</button>
          <a href="/downloads" class="btn btn-emerald">${isDe ? '⚡ Provider-Software laden (.exe / Linux / NodeOS)' : '⚡ Download Provider Agent'}</a>
        </div>
      </div>
    `;
    return;
  }

  // Render each REAL live node
  nodes.forEach(node => {
    if (!node || typeof node !== 'object') return;
    const escapeHtml = value => String(value).replace(/[&<>"']/g, character => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[character]);
    const gpusList = Array.isArray(node.gpus) && node.gpus.length > 0
      ? node.gpus.filter(value => typeof value === 'string').slice(0, 16)
      : ['ComputeMesh Hardware Worker'];
    const gpusStr = escapeHtml(gpusList.join(' • '));
    const isOnline = Boolean(node.is_online || node.status === 'online');
    const vramNumber = Number(node.vram_gb);
    const tflopsNumber = Number(node.tflops);
    const vram = Number.isFinite(vramNumber) && vramNumber > 0 ? `${vramNumber.toFixed(1)} GB` : (isDe ? 'Nicht gemessen' : 'Not measured');
    const tflops = Number.isFinite(tflopsNumber) && tflopsNumber > 0 ? `${tflopsNumber.toFixed(1)} TFLOPS` : (isDe ? 'Nicht gemessen' : 'Not measured');
    const nodeId = escapeHtml(node.node_id || 'Node');

    let gpuCategory = 'nvidia';
    let badgeClass = 'nvidia';
    let badgeText = 'NVIDIA (CUDA)';
    const gpusLower = gpusStr.toLowerCase();

    if (gpusLower.includes('amd') || gpusLower.includes('radeon') || gpusLower.includes('rocm') || gpusLower.includes('mi25')) {
      gpuCategory = 'amd';
      badgeClass = 'amd';
      badgeText = 'AMD ROCm / Vulkan';
    } else if (gpusLower.includes('apple') || gpusLower.includes('metal') || gpusLower.includes('m1') || gpusLower.includes('m2') || gpusLower.includes('m3')) {
      gpuCategory = 'apple';
      badgeClass = 'enterprise';
      badgeText = 'Apple Silicon';
    } else if (gpusList.length > 1) {
      gpuCategory = 'rig';
      badgeClass = 'rig';
      badgeText = `${gpusList.length}x Multi-GPU Cluster`;
    }

    let remoteUrl = '';
    try {
      const parsedUrl = new URL(String(node.remote_url || ''));
      if (parsedUrl.protocol === 'https:' || parsedUrl.protocol === 'http:') remoteUrl = escapeHtml(parsedUrl.href);
    } catch (error) {
      // No dashboard link without a valid HTTP(S) URL.
    }

    const card = document.createElement('div');
    card.className = 'market-card';
    card.setAttribute('data-gpu', gpuCategory);
    card.setAttribute('data-vram', Number.isFinite(vramNumber) && vramNumber > 0 ? Math.round(vramNumber) : 0);
    card.setAttribute('data-status', isOnline ? 'online' : 'standby');

    card.innerHTML = `
      <div class="market-card-head">
        <div class="gpu-badge ${badgeClass}">${badgeText}</div>
        <span class="status-pill ${isOnline ? 'online' : 'offline'}">
          ${isOnline ? '<span class="pulse-dot"></span> Online' : (isDe ? 'Standby' : 'Standby')}
        </span>
      </div>
      <h3 class="market-gpu-name" style="font-family: var(--font-mono); font-size: 1.15rem; color: #ffffff;">${nodeId}</h3>
      <p class="market-gpu-sub">${gpusStr}</p>
      <div class="market-specs-row">
        <div class="spec-box"><span class="spec-lbl">VRAM</span><span class="spec-val">${vram}</span></div>
        <div class="spec-box"><span class="spec-lbl">AI Power</span><span class="spec-val">${tflops}</span></div>
        <div class="spec-box"><span class="spec-lbl">${isDe ? 'Status' : 'Status'}</span><span class="spec-val">${isOnline ? 'Online' : 'Standby'}</span></div>
      </div>
      <div class="market-price-row">
        <div>
          <span class="price-val">${isDe ? 'Tarif nach Modell' : 'Price by model'}</span>
          <div class="hourly-est">${isDe ? 'Preis vor Auftrag prüfen' : 'Check price before request'}</div>
        </div>
        <span class="verified-tag">${isDe ? '✓ Echter Mesh-Knoten' : '✓ Real Mesh Node'}</span>
      </div>
      <div class="market-card-actions">
        <a class="btn btn-primary btn-sm" href="/models">${isDe ? 'Modelle ansehen' : 'View models'}</a>
        ${remoteUrl ? `<a href="${remoteUrl}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm">🖥️ Node Dashboard</a>` : ''}
      </div>
    `;
    container.appendChild(card);
  });

  // Persistent Real Provider Connection Card
  const addCard = document.createElement('div');
  addCard.className = 'market-card highlight';
  addCard.style.border = '1px dashed rgba(16, 185, 129, 0.4)';
  addCard.style.background = 'linear-gradient(145deg, rgba(15, 23, 42, 0.9), rgba(6, 78, 59, 0.2))';
  addCard.style.display = 'flex';
  addCard.style.flexDirection = 'column';
  addCard.style.justifyContent = 'space-between';
  addCard.innerHTML = `
    <div>
      <div class="market-card-head">
        <div class="gpu-badge rig" style="background: rgba(16, 185, 129, 0.15); color: var(--accent-emerald); border-color: rgba(16, 185, 129, 0.3);">75% REVENUE SHARE</div>
        <span class="status-pill online" style="color: var(--accent-emerald);"><span class="pulse-dot"></span> ${isDe ? 'Live-Kopplung' : 'Live Pairing'}</span>
      </div>
      <h3 class="market-gpu-name" style="font-size: 1.25rem;">+ ${isDe ? 'Eigenen GPU-Node verbinden' : 'Connect Your GPU Node'}</h3>
      <p class="market-gpu-sub">${isDe ? 'Windows Agent, Linux Headless Daemon oder Mining Rig OS (NodeOS).' : 'Windows Agent, Linux Headless Daemon or Mining Rig OS (NodeOS).'}</p>
      <div style="font-size: 0.88rem; color: var(--text-muted); line-height: 1.5; margin-top: 0.75rem; margin-bottom: 1.25rem;">
        ${isDe ? 'Schließe deine Gaming-GPU, Workstation oder dein Mining-Rig an und erhalte automatische Auszahlungen ab 25 €/$ über Stripe Connect.' : 'Connect your gaming GPU, workstation or mining rig and receive automatic payouts from 25 €/$ via Stripe Connect.'}
      </div>
    </div>
    <div class="market-card-actions">
      <a href="/downloads" class="btn btn-emerald btn-sm" style="width: 100%; text-align: center; text-decoration: none; font-weight: 700;">${isDe ? 'Provider-Software herunterladen ➔' : 'Download Provider Software ➔'}</a>
    </div>
  `;
  container.appendChild(addCard);

  filterMarketplace();
}

function filterMarketplace() {
  const searchInput = document.getElementById('market-search');
  currentMarketFilters.search = searchInput ? searchInput.value.toLowerCase().trim() : '';

  const cards = document.querySelectorAll('.marketplace-grid .market-card');
  cards.forEach(card => {
    // If it is the add-node onboarding card, always show it unless specific search excludes it
    if (card.classList.contains('highlight') && card.textContent.includes('75% REVENUE SHARE')) {
      card.style.display = 'flex';
      return;
    }

    const gpu = card.getAttribute('data-gpu') || '';
    const vram = parseInt(card.getAttribute('data-vram') || '0', 10);
    const status = card.getAttribute('data-status') || '';
    const textContent = card.textContent.toLowerCase();

    let matchGpu = (currentMarketFilters.gpu === 'all') || (gpu === currentMarketFilters.gpu);
    let matchVram = (currentMarketFilters.vram === 'all') || (vram >= parseInt(currentMarketFilters.vram, 10));
    let matchStatus = (currentMarketFilters.status === 'all') || (status === currentMarketFilters.status);
    let matchSearch = (!currentMarketFilters.search) || textContent.includes(currentMarketFilters.search);

    if (matchGpu && matchVram && matchStatus && matchSearch) {
      card.style.display = 'flex';
    } else {
      card.style.display = 'none';
    }
  });
}

function setMarketFilter(type, val, btn) {
  if (type === 'gpu') currentMarketFilters.gpu = val;
  else if (type === 'vram') currentMarketFilters.vram = val;
  else if (type === 'status') currentMarketFilters.status = val;

  if (btn && btn.parentElement) {
    btn.parentElement.querySelectorAll(`[data-filter-type="${type}"]`).forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
  }
  filterMarketplace();
}

function deployMarketplaceOffer(modelId) {
  selectModelInPlayground(modelId);
}

function copyMarketCommand(modelId) {
  copyModelApiSnippet(modelId);
}

function filterModelCategory(cat, btn) {
  _currentModelCategory = cat;
  if (btn) {
    document.querySelectorAll('.category-pill').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
  }
  
  const cards = document.querySelectorAll('.model-card');
  cards.forEach(card => {
    const cardCat = card.getAttribute('data-category') || '';
    if (cat === 'all' || cardCat === cat) {
      card.style.display = 'flex';
    } else {
      card.style.display = 'none';
    }
  });
}

function selectModelInPlayground(modelId) {
  const select = document.getElementById('playground-model-select');
  if (select) {
    select.value = modelId;
    if (typeof syncPlaygroundModel === 'function') syncPlaygroundModel(modelId);
  }
  const pgSec = document.getElementById('playground');
  if (pgSec) {
    pgSec.scrollIntoView({ behavior: 'smooth' });
    const promptInput = document.getElementById('playground-prompt-input');
    if (promptInput) promptInput.focus();
  }
}

function copyModelApiSnippet(modelId) {
  const apiKey = localStorage.getItem('cm_api_key') || 'cm_live_your_key';
  const snippet = `from openai import OpenAI

client = OpenAI(
    base_url="https://mesh.inetconnector.com/v1",
    api_key="${apiKey}"
)

response = client.chat.completions.create(
    model="${modelId}",
    messages=[{"role": "user", "content": "Hello from ComputeMesh!"}],
    stream=True
)

for chunk in response:
    print(chunk.choices[0].delta.content or "", end="", flush=True)`;

  navigator.clipboard.writeText(snippet).then(() => {
    alert(currentLang === 'de' ? `API-Snippet für ${modelId} kopiert!` : `API snippet for ${modelId} copied!`);
  }).catch(() => {});
}

function syncPlaygroundModel(modelId) {
  const statusEl = document.getElementById('pg-cluster-status');
  if (statusEl) {
    statusEl.textContent = (currentLang === 'de' ? `Modell ausgewählt (${modelId})` : `Model selected (${modelId})`);
  }
}

// DX Code Window Tab Switching
const DX_CODE_TEMPLATES = {
  python: {
    filename: 'inference_client.py',
    code: (key) => `from openai import OpenAI

# 100% drop-in replacement for OpenAI SDK
client = OpenAI(
    base_url="https://mesh.inetconnector.com/v1",
    api_key="${key}"
)

response = client.chat.completions.create(
    model="qwen2.5:7b",
    messages=[{"role": "user", "content": "Explain distributed AI inference in simple terms."}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)`
  },
  nodejs: {
    filename: 'inference.ts',
    code: (key) => `import OpenAI from "openai";

const openai = new OpenAI({
  baseURL: "https://mesh.inetconnector.com/v1",
  apiKey: "${key}",
});

async function main() {
  const stream = await openai.chat.completions.create({
    model: "qwen2.5:7b",
    messages: [{ role: "user", content: "Write a quick TypeScript helper." }],
    stream: true,
  });

  for await (const chunk of stream) {
    process.stdout.write(chunk.choices[0]?.delta?.content || "");
  }
}

main();`
  },
  curl: {
    filename: 'curl_request.sh',
    code: (key) => `curl https://mesh.inetconnector.com/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer ${key}" \\
  -d '{
    "model": "qwen2.5:7b",
    "messages": [{"role": "user", "content": "What is ComputeMesh?"}],
    "stream": true
  }'`
  },
  ollama: {
    filename: 'ollama_cli.sh',
    code: (key) => `# Point Ollama CLI to the ComputeMesh distributed pool
export OLLAMA_HOST=https://mesh.inetconnector.com

# Run any open-source model instantly
ollama run qwen2.5:7b "Explain pipeline layer sharding."`
  },
  langchain: {
    filename: 'langchain_mesh.py',
    code: (key) => `from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    base_url="https://mesh.inetconnector.com/v1",
    api_key="${key}",
    model="qwen2.5:7b",
    temperature=0.7
)

for chunk in llm.stream("Summarize the benefits of decentralized GPUs:"):
    print(chunk.content, end="", flush=True)`
  }
};

let currentDxTab = 'python';

function switchDxTab(lang, btn) {
  currentDxTab = lang;
  document.querySelectorAll('.dx-tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  
  const apiKey = localStorage.getItem('cm_api_key') || 'cm_live_your_key';
  const tpl = DX_CODE_TEMPLATES[lang] || DX_CODE_TEMPLATES.python;
  
  const fileTitle = document.getElementById('dx-filename');
  const codeContent = document.getElementById('dx-code-content');
  
  if (fileTitle) fileTitle.textContent = tpl.filename;
  if (codeContent) codeContent.textContent = tpl.code(apiKey);
}

function copyDxCode() {
  const codeEl = document.getElementById('dx-code-content');
  const btn = document.getElementById('copy-dx-btn');
  if (!codeEl) return;
  const text = codeEl.textContent;
  navigator.clipboard.writeText(text).then(() => {
    if (btn) {
      const orig = btn.textContent;
      btn.textContent = currentLang === 'de' ? '✓ Kopiert!' : '✓ Copied!';
      btn.style.color = 'var(--accent-emerald)';
      setTimeout(() => {
        btn.textContent = orig;
        btn.style.color = '';
      }, 2000);
    }
  }).catch(() => {});
}

// Window Global Exports
window.filterMarketplace = filterMarketplace;
window.loadRealMarketplaceData = loadRealMarketplaceData;
window.setMarketFilter = setMarketFilter;
window.filterModelCategory = filterModelCategory;
window.selectModelInPlayground = selectModelInPlayground;
window.copyModelApiSnippet = copyModelApiSnippet;
window.syncPlaygroundModel = syncPlaygroundModel;
window.deployMarketplaceOffer = deployMarketplaceOffer;
window.copyMarketCommand = copyMarketCommand;
window.switchDxTab = switchDxTab;
window.copyDxCode = copyDxCode;

// Dynamic script loading can occur after DOMContentLoaded. Initialize only
// after the marketplace state and all other module bindings are available.
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initPortal);
} else {
  initPortal();
}
