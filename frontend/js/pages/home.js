import { renderNavbar } from "../components/navbar.js";
import { renderFooter } from "../components/footer.js";
import { apiRequest } from "../core/api.js";
import { t } from "../localization/i18n.js";

async function initHome() {
    await renderNavbar("home");
    renderFooter();

    document.getElementById("hero-search-form")?.addEventListener("submit", (e) => {
        e.preventDefault();
        const q = document.getElementById("hero-search-input").value.trim();
        window.location.href = `/frontend/pages/tractors.html?search=${encodeURIComponent(q)}`;
    });

    loadBrands();
    loadFeaturedTractors();
    loadLatestListings();
}

async function loadBrands() {
    const el = document.getElementById("brands-grid");
    try {
        const res = await apiRequest("/tractors/brands?popular_only=true");
        if (!res.items.length) {
            el.innerHTML = `<div class="empty-state">${t("empty_no_data")}</div>`;
            return;
        }
        el.innerHTML = res.items
            .map(
                (b) => `
            <a href="/frontend/pages/tractors.html?brand_id=${b.id}" class="card" style="text-decoration:none; color:inherit;">
                <strong>${b.name}</strong>
                <p style="font-size:0.85rem; color:var(--text-muted); margin-top:0.35rem;">${b.country || "India"}</p>
            </a>`
            )
            .join("");
    } catch {
        el.innerHTML = `<div class="error-state">${t("error_generic")}</div>`;
    }
}

async function loadFeaturedTractors() {
    const el = document.getElementById("featured-tractors-grid");
    try {
        const res = await apiRequest("/tractors/models?featured_only=true&page_size=6");
        if (!res.items.length) {
            el.innerHTML = `<div class="empty-state">${t("empty_no_data")}</div>`;
            return;
        }
        el.innerHTML = res.items
            .map(
                (m) => `
            <div class="card">
                <span class="badge">${m.horsepower} HP &bull; ${m.drive_type}</span>
                <h3 style="margin-top:0.6rem;">${m.name}</h3>
                <p style="font-size:0.9rem; color:var(--text-muted); margin:0.4rem 0;">${m.summary || ""}</p>
                <div style="font-weight:700; color:var(--primary); margin-bottom:0.75rem;">
                    ${m.price_min_inr ? `₹${Number(m.price_min_inr).toLocaleString("en-IN")}+` : "Price on request"}
                </div>
                <a href="/frontend/pages/tractor-detail.html?id=${m.id}" class="btn btn-outline btn-sm">View Details</a>
            </div>`
            )
            .join("");
    } catch {
        el.innerHTML = `<div class="error-state">${t("error_generic")}</div>`;
    }
}

async function loadLatestListings() {
    const el = document.getElementById("latest-listings-grid");
    try {
        const res = await apiRequest("/listings?page_size=6");
        if (!res.items.length) {
            el.innerHTML = `<div class="empty-state">${t("empty_no_data")}</div>`;
            return;
        }
        el.innerHTML = res.items
            .map(
                (l) => `
            <div class="card">
                <span class="badge">${l.listing_type.toUpperCase()} &bull; ${l.condition}</span>
                <h3 style="margin-top:0.6rem;">${l.title}</h3>
                <p style="font-size:0.88rem; color:var(--text-muted);">${l.district}, ${l.state}</p>
                <div style="font-weight:700; color:var(--primary); margin:0.5rem 0;">
                    ₹${Number(l.asking_price_inr).toLocaleString("en-IN")}
                </div>
                <a href="/frontend/pages/marketplace.html?id=${l.id}" class="btn btn-primary btn-sm">View Listing</a>
            </div>`
            )
            .join("");
    } catch {
        el.innerHTML = `<div class="error-state">${t("error_generic")}</div>`;
    }
}

initHome();
