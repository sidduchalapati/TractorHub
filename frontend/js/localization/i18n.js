const translations = {
    en: {
        brand_tagline: "One Platform. Everything About Tractors.",
        nav_home: "Home",
        nav_tractors: "Tractors",
        nav_compare: "Compare",
        nav_marketplace: "Buy & Sell",
        nav_equipment: "Equipment",
        nav_dealers: "Dealers",
        nav_mechanics: "Mechanics",
        nav_community: "Community",
        nav_calculators: "Calculators",
        nav_chat: "Chat",
        nav_dashboard: "Dashboard",
        btn_login: "Login",
        btn_register: "Register",
        btn_logout: "Logout",
        hero_title: "One Platform. Everything About Tractors.",
        hero_subtitle: "Explore tractor models, compare specs, buy & sell tractors and implements, connect with verified dealers & mechanics across India.",
        search_placeholder: "Search tractor brand, model, or HP...",
        btn_search: "Search",
        section_popular_brands: "Popular Tractor Brands",
        section_featured_tractors: "Featured Tractor Models",
        section_latest_listings: "Latest Tractor Listings",
        section_equipment: "Agricultural Equipment Marketplace",
        section_dealers: "Dealers & Service Centres",
        section_why: "Why Choose TractorHub",
        empty_no_data: "No records found yet.",
        loading: "Loading...",
        error_generic: "Could not load data. Please check backend connection.",
        calc_emi_title: "Tractor EMI Calculator",
        calc_estimate_note: "Results are estimates only. Actual financing terms depend on the lender.",
    },
    te: {
        brand_tagline: "ఒకే వేదిక. ట్రాక్టర్ల గురించి సమస్త సమాచారం.",
        nav_home: "హోమ్",
        nav_tractors: "ట్రాక్టర్లు",
        nav_compare: "పోల్చండి",
        nav_marketplace: "కొనండి & అమ్మండి",
        nav_equipment: "పరికరాలు",
        nav_dealers: "డీలర్లు",
        nav_mechanics: "మెకానిక్లు",
        nav_community: "కమ్యూనిటీ",
        nav_calculators: "కాలిక్యులేటర్లు",
        nav_chat: "చాట్",
        nav_dashboard: "డ్యాష్‌బోర్డ్",
        btn_login: "లాగిన్",
        btn_register: "నమోదు",
        btn_logout: "లాగ్ అవుట్",
        hero_title: "ఒకే వేదిక. ట్రాక్టర్ల గురించి సమస్త సమాచారం.",
        hero_subtitle: "ట్రాక్టర్ మోడళ్లను అన్వేషించండి, స్పెసిఫికేషన్లను పోల్చండి, ట్రాక్టర్లు మరియు వ్యవసాయ పరికరాలను కొనండి & అమ్మండి.",
        search_placeholder: "ట్రాక్టర్ బ్రాండ్, మోడల్ లేదా HP వెతకండి...",
        btn_search: "వెతకండి",
        section_popular_brands: "ప్రముఖ ట్రాక్టర్ బ్రాండ్లు",
        section_featured_tractors: "ప్రత్యేక ట్రాక్టర్ మోడళ్లు",
        section_latest_listings: "తాజా ట్రాక్టర్ ప్రకటనలు",
        section_equipment: "వ్యవసాయ పరికరాల మార్కెట్",
        section_dealers: "డీలర్లు & సర్వీస్ కేంద్రాలు",
        section_why: "ట్రాక్టర్‌హబ్ ఎందుకు?",
        empty_no_data: "ఇంకా రికార్డులు లేవు.",
        loading: "లోడ్ అవుతోంది...",
        error_generic: "డేటా లోడ్ కాలేదు. దయచేసి బ్యాకెండ్ కనెక్షన్ తనిఖీ చేయండి.",
        calc_emi_title: "ట్రాక్టర్ EMI కాలిక్యులేటర్",
        calc_estimate_note: "ఇవి అంచనా ఫలితాలు మాత్రమే. అసలు రుణ నిబంధనలు బ్యాంకుపై ఆధారపడి ఉంటాయి.",
    },
};

export function getLanguage() {
    return localStorage.getItem("tractorhub_lang") || "en";
}

export function setLanguage(lang) {
    if (lang !== "en" && lang !== "te") lang = "en";
    localStorage.setItem("tractorhub_lang", lang);
    document.documentElement.lang = lang;
    applyTranslations();
}

export function t(key) {
    const lang = getLanguage();
    return translations[lang]?.[key] || translations.en[key] || key;
}

export function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.getAttribute("data-i18n");
        el.textContent = t(key);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        const key = el.getAttribute("data-i18n-placeholder");
        el.placeholder = t(key);
    });
}
