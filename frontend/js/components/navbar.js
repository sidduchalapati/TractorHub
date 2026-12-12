import { getLanguage, setLanguage, applyTranslations } from "../localization/i18n.js";
import { getSupabase } from "../core/supabase.js";

export async function renderNavbar(activePage = "home") {
    const header = document.getElementById("app-navbar");
    if (!header) return;

    const lang = getLanguage();
    const sb = getSupabase();
    let user = null;
    if (sb) {
        const { data } = await sb.auth.getUser();
        user = data?.user || null;
    }

    header.innerHTML = `
    <nav class="navbar">
        <div class="container navbar-inner">
            <a href="/frontend/index.html" class="brand-logo">
                <span>TractorHub</span>
            </a>
            <ul class="nav-links">
                <li><a href="/frontend/index.html" class="${activePage === 'home' ? 'active' : ''}" data-i18n="nav_home">Home</a></li>
                <li><a href="/frontend/pages/tractors.html" class="${activePage === 'tractors' ? 'active' : ''}" data-i18n="nav_tractors">Tractors</a></li>
                <li><a href="/frontend/pages/compare.html" class="${activePage === 'compare' ? 'active' : ''}" data-i18n="nav_compare">Compare</a></li>
                <li><a href="/frontend/pages/marketplace.html" class="${activePage === 'marketplace' ? 'active' : ''}" data-i18n="nav_marketplace">Buy & Sell</a></li>
                <li><a href="/frontend/pages/equipment.html" class="${activePage === 'equipment' ? 'active' : ''}" data-i18n="nav_equipment">Equipment</a></li>
                <li><a href="/frontend/pages/dealers.html" class="${activePage === 'dealers' ? 'active' : ''}" data-i18n="nav_dealers">Dealers</a></li>
                <li><a href="/frontend/pages/mechanics.html" class="${activePage === 'mechanics' ? 'active' : ''}" data-i18n="nav_mechanics">Mechanics</a></li>
                <li><a href="/frontend/pages/community.html" class="${activePage === 'community' ? 'active' : ''}" data-i18n="nav_community">Community</a></li>
                <li><a href="/frontend/pages/calculators.html" class="${activePage === 'calculators' ? 'active' : ''}" data-i18n="nav_calculators">Calculators</a></li>
            </ul>
            <div class="nav-actions">
                <select id="lang-switcher" class="form-control" style="width:auto; padding:0.35rem 0.6rem;">
                    <option value="en" ${lang === 'en' ? 'selected' : ''}>English</option>
                    <option value="te" ${lang === 'te' ? 'selected' : ''}>తెలుగు</option>
                </select>
                ${
                    user
                        ? `<a href="/frontend/pages/chat.html" class="btn btn-outline btn-sm" data-i18n="nav_chat">Chat</a>
                           <a href="/frontend/dashboards/user/index.html" class="btn btn-primary btn-sm" data-i18n="nav_dashboard">Dashboard</a>`
                        : `<a href="/frontend/pages/login.html" class="btn btn-outline btn-sm" data-i18n="btn_login">Login</a>
                           <a href="/frontend/pages/register.html" class="btn btn-primary btn-sm" data-i18n="btn_register">Register</a>`
                }
            </div>
        </div>
    </nav>`;

    document.getElementById("lang-switcher")?.addEventListener("change", (e) => {
        setLanguage(e.target.value);
    });

    applyTranslations();
}
