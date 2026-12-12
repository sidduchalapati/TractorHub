export function renderFooter() {
    const footer = document.getElementById("app-footer");
    if (!footer) return;
    footer.innerHTML = `
    <footer class="footer">
        <div class="container">
            <div class="grid grid-4">
                <div>
                    <h3 style="color:#fff; margin-bottom:0.5rem;">TractorHub</h3>
                    <p style="font-size:0.9rem;" data-i18n="brand_tagline">One Platform. Everything About Tractors.</p>
                </div>
                <div>
                    <h4 style="color:#fff; margin-bottom:0.5rem;">Explore</h4>
                    <ul style="list-style:none; font-size:0.9rem; display:grid; gap:0.35rem;">
                        <li><a href="/frontend/pages/tractors.html">Tractor Catalogue</a></li>
                        <li><a href="/frontend/pages/compare.html">Compare Tractors</a></li>
                        <li><a href="/frontend/pages/marketplace.html">Buy & Sell Tractors</a></li>
                        <li><a href="/frontend/pages/equipment.html">Equipment Marketplace</a></li>
                    </ul>
                </div>
                <div>
                    <h4 style="color:#fff; margin-bottom:0.5rem;">Services</h4>
                    <ul style="list-style:none; font-size:0.9rem; display:grid; gap:0.35rem;">
                        <li><a href="/frontend/pages/dealers.html">Dealers</a></li>
                        <li><a href="/frontend/pages/mechanics.html">Mechanics & Service Centres</a></li>
                        <li><a href="/frontend/pages/calculators.html">EMI & Cost Calculators</a></li>
                        <li><a href="/frontend/pages/community.html">Tractor Community</a></li>
                    </ul>
                </div>
                <div>
                    <h4 style="color:#fff; margin-bottom:0.5rem;">Account</h4>
                    <ul style="list-style:none; font-size:0.9rem; display:grid; gap:0.35rem;">
                        <li><a href="/frontend/pages/login.html">Login</a></li>
                        <li><a href="/frontend/pages/register.html">Register</a></li>
                        <li><a href="/frontend/dashboards/user/index.html">Owner Dashboard</a></li>
                        <li><a href="/frontend/dashboards/admin/index.html">Admin Dashboard</a></li>
                    </ul>
                </div>
            </div>
            <div style="border-top:1px solid #374151; margin-top:2rem; padding-top:1rem; font-size:0.85rem; text-align:center;">
                &copy; ${new Date().getFullYear()} TractorHub India. All rights reserved.
            </div>
        </div>
    </footer>`;
}
