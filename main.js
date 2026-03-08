// ====== MAIN.JS — Navigation, scrolling, animations ======

// === Particle Network Background ===
(function() {
    const canvas = document.getElementById('particleCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let w, h, particles, shootingStars = [];
    const PARTICLE_COUNT = 120;
    const MAX_DIST = 130;
    const MOUSE_RADIUS = 200;
    let mouse = { x: -999, y: -999 };
    let frame = 0;

    const COLORS = [
        { r: 0, g: 229, b: 255 },   // cyan
        { r: 124, g: 77, b: 255 },   // purple
        { r: 105, g: 240, b: 174 },  // green
        { r: 0, g: 176, b: 255 },    // blue
    ];

    function resize() {
        w = canvas.width = window.innerWidth;
        h = canvas.height = window.innerHeight;
    }

    function createParticles() {
        particles = [];
        for (let i = 0; i < PARTICLE_COUNT; i++) {
            const c = COLORS[Math.floor(Math.random() * COLORS.length)];
            particles.push({
                x: Math.random() * w,
                y: Math.random() * h,
                vx: (Math.random() - 0.5) * 0.3,
                vy: (Math.random() - 0.5) * 0.3,
                r: Math.random() * 2 + 0.3,
                color: c,
                baseAlpha: Math.random() * 0.3 + 0.2,
                twinkleSpeed: Math.random() * 0.02 + 0.005,
                twinkleOffset: Math.random() * Math.PI * 2,
            });
        }
    }

    function spawnShootingStar() {
        if (shootingStars.length > 2) return;
        const c = COLORS[Math.floor(Math.random() * COLORS.length)];
        shootingStars.push({
            x: Math.random() * w * 0.8,
            y: Math.random() * h * 0.3,
            vx: 3 + Math.random() * 3,
            vy: 1 + Math.random() * 2,
            life: 1,
            decay: 0.015 + Math.random() * 0.01,
            len: 40 + Math.random() * 60,
            color: c,
        });
    }

    function draw() {
        ctx.clearRect(0, 0, w, h);
        frame++;

        // --- Particles ---
        for (let i = 0; i < particles.length; i++) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            if (p.x < 0) p.x = w;
            if (p.x > w) p.x = 0;
            if (p.y < 0) p.y = h;
            if (p.y > h) p.y = 0;

            // Twinkle
            const twinkle = 0.5 + 0.5 * Math.sin(frame * p.twinkleSpeed + p.twinkleOffset);
            const dm = Math.hypot(p.x - mouse.x, p.y - mouse.y);
            const mouseBoost = dm < MOUSE_RADIUS ? (1 - dm / MOUSE_RADIUS) * 0.6 : 0;
            const alpha = p.baseAlpha * twinkle + mouseBoost;

            // Glow for larger particles
            if (p.r > 1.2) {
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.r * 4, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(${p.color.r}, ${p.color.g}, ${p.color.b}, ${alpha * 0.08})`;
                ctx.fill();
            }

            // Dot
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(${p.color.r}, ${p.color.g}, ${p.color.b}, ${alpha})`;
            ctx.fill();

            // Connect nearby particles
            for (let j = i + 1; j < particles.length; j++) {
                const q = particles[j];
                const d = Math.hypot(p.x - q.x, p.y - q.y);
                if (d < MAX_DIST) {
                    const la = (1 - d / MAX_DIST) * 0.1 * twinkle;
                    ctx.beginPath();
                    ctx.moveTo(p.x, p.y);
                    ctx.lineTo(q.x, q.y);
                    ctx.strokeStyle = `rgba(0, 229, 255, ${la})`;
                    ctx.lineWidth = 0.4;
                    ctx.stroke();
                }
            }

            // Mouse attraction lines
            if (dm < MOUSE_RADIUS) {
                const la = (1 - dm / MOUSE_RADIUS) * 0.12;
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(mouse.x, mouse.y);
                ctx.strokeStyle = `rgba(${p.color.r}, ${p.color.g}, ${p.color.b}, ${la})`;
                ctx.lineWidth = 0.3;
                ctx.stroke();
            }
        }

        // --- Shooting Stars ---
        if (frame % 300 === 0) spawnShootingStar();
        for (let i = shootingStars.length - 1; i >= 0; i--) {
            const s = shootingStars[i];
            s.x += s.vx;
            s.y += s.vy;
            s.life -= s.decay;
            if (s.life <= 0) { shootingStars.splice(i, 1); continue; }
            const grad = ctx.createLinearGradient(
                s.x, s.y, s.x - s.vx * s.len / 3, s.y - s.vy * s.len / 3
            );
            grad.addColorStop(0, `rgba(${s.color.r}, ${s.color.g}, ${s.color.b}, ${s.life * 0.7})`);
            grad.addColorStop(1, `rgba(${s.color.r}, ${s.color.g}, ${s.color.b}, 0)`);
            ctx.beginPath();
            ctx.moveTo(s.x, s.y);
            ctx.lineTo(s.x - s.vx * s.len / 3, s.y - s.vy * s.len / 3);
            ctx.strokeStyle = grad;
            ctx.lineWidth = 1.5 * s.life;
            ctx.stroke();
            // Head glow
            ctx.beginPath();
            ctx.arc(s.x, s.y, 2 * s.life, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(${s.color.r}, ${s.color.g}, ${s.color.b}, ${s.life * 0.5})`;
            ctx.fill();
        }

        requestAnimationFrame(draw);
    }

    window.addEventListener('resize', () => { resize(); createParticles(); });
    document.addEventListener('mousemove', e => { mouse.x = e.clientX; mouse.y = e.clientY; });
    resize();
    createParticles();
    draw();
})();

document.addEventListener('DOMContentLoaded', () => {
    // === Reading Progress Bar ===
    const progressBar = document.getElementById('readingProgress');
    window.addEventListener('scroll', () => {
        const scrollTop = window.scrollY;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const progress = (scrollTop / docHeight) * 100;
        progressBar.style.width = progress + '%';
    });

    // === Navbar scroll effect ===
    const navbar = document.getElementById('navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // === Mobile nav toggle ===
    const navToggle = document.getElementById('navToggle');
    const navLinks = document.getElementById('navLinks');
    navToggle.addEventListener('click', () => {
        navLinks.classList.toggle('open');
    });

    // Close mobile nav on link click
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            navLinks.classList.remove('open');
        });
    });

    // === Active nav link on scroll ===
    const sections = document.querySelectorAll('.slide');
    const navLinksAll = document.querySelectorAll('.nav-link');

    const observerNav = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const id = entry.target.id;
                navLinksAll.forEach(link => {
                    link.classList.remove('active');
                    if (link.getAttribute('href') === '#' + id) {
                        link.classList.add('active');
                    }
                });
            }
        });
    }, { threshold: 0.3 });

    sections.forEach(section => observerNav.observe(section));

    // === Scroll-in animations ===
    const containers = document.querySelectorAll('.slide-container');

    // Set up animation class after a brief delay so content is visible by default
    // if IntersectionObserver fails
    setTimeout(() => {
        containers.forEach(c => {
            // Only add animate-ready to sections not already in view
            const rect = c.getBoundingClientRect();
            if (rect.top > window.innerHeight) {
                c.classList.add('animate-ready');
            } else {
                // Already visible on load, keep visible
                c.classList.add('visible');
            }
        });
    }, 100);

    const observerAnim = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

    containers.forEach(c => observerAnim.observe(c));

    // === Theme Toggle (minimal) ===
    const themeToggle = document.getElementById('themeToggle');
    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('light-theme');
        const icon = themeToggle.querySelector('.theme-icon');
        if (document.body.classList.contains('light-theme')) {
            icon.innerHTML = '&#9728;';
            document.documentElement.style.setProperty('--bg-primary', '#f0f4f8');
            document.documentElement.style.setProperty('--bg-secondary', '#e2e8f0');
            document.documentElement.style.setProperty('--bg-card', 'rgba(255,255,255,0.85)');
            document.documentElement.style.setProperty('--bg-card-hover', 'rgba(255,255,255,0.95)');
            document.documentElement.style.setProperty('--text-primary', '#0a1628');
            document.documentElement.style.setProperty('--text-secondary', '#334155');
            document.documentElement.style.setProperty('--text-muted', '#64748b');
            document.documentElement.style.setProperty('--border', 'rgba(0,100,150,0.1)');
            document.documentElement.style.setProperty('--border-hover', 'rgba(0,100,150,0.2)');
        } else {
            icon.innerHTML = '&#9789;';
            document.documentElement.style.setProperty('--bg-primary', '#000000');
            document.documentElement.style.setProperty('--bg-secondary', '#030510');
            document.documentElement.style.setProperty('--bg-card', 'rgba(3,5,15,0.6)');
            document.documentElement.style.setProperty('--bg-card-hover', 'rgba(5,8,22,0.7)');
            document.documentElement.style.setProperty('--text-primary', '#e0e6ed');
            document.documentElement.style.setProperty('--text-secondary', '#8892a4');
            document.documentElement.style.setProperty('--text-muted', '#4a5568');
            document.documentElement.style.setProperty('--border', 'rgba(0,229,255,0.06)');
            document.documentElement.style.setProperty('--border-hover', 'rgba(0,229,255,0.12)');
        }
    });

    // === LIVE MODEL PREDICTOR ===
    const predictBtn = document.getElementById('predictBtn');
    if (predictBtn) {
        predictBtn.addEventListener('click', runPrediction);
    }

    // Feature means and standard deviations (from dataset)
    const featureStats = {
        'NumStorePurchases':   { mean: 5.79, std: 3.25 },
        'NumWebVisitsMonth':   { mean: 5.32, std: 2.43 },
        'Recency':             { mean: 49.11, std: 28.96 },
        'Teenhome':            { mean: 0.51, std: 0.54 },
        'Income':              { mean: 52247, std: 25173 },
        'NumCatalogPurchases': { mean: 2.66, std: 2.92 },
        'MntMeatProducts':     { mean: 166.95, std: 225.72 },
        'NumDealsPurchases':   { mean: 2.33, std: 1.93 },
        'MntTotal':            { mean: 607.08, std: 602.16 },
        'MntWines':            { mean: 303.89, std: 336.60 }
    };

    const lrCoeffs = {
        'NumStorePurchases':   -0.816,
        'NumWebVisitsMonth':    0.773,
        'Recency':             -0.688,
        'Teenhome':            -0.638,
        'Income':               0.464,
        'NumCatalogPurchases':  0.445,
        'MntMeatProducts':      0.379,
        'NumDealsPurchases':    0.315,
        'MntTotal':             0.295,
        'MntWines':             0.283
    };

    const lrIntercept = -1.735; // log-odds for 15% base rate

    function runPrediction() {
        const vals = {
            'Income':              parseFloat(document.getElementById('pred-income').value) || 0,
            'Recency':             parseFloat(document.getElementById('pred-recency').value) || 0,
            'MntWines':            parseFloat(document.getElementById('pred-wines').value) || 0,
            'MntMeatProducts':     parseFloat(document.getElementById('pred-meat').value) || 0,
            'MntTotal':            parseFloat(document.getElementById('pred-total').value) || 0,
            'NumCatalogPurchases': parseFloat(document.getElementById('pred-catalog').value) || 0,
            'NumStorePurchases':   parseFloat(document.getElementById('pred-store').value) || 0,
            'NumWebVisitsMonth':   parseFloat(document.getElementById('pred-web-visits').value) || 0,
            'NumDealsPurchases':   parseFloat(document.getElementById('pred-deals').value) || 0,
            'Teenhome':            parseFloat(document.getElementById('pred-teen').value) || 0
        };

        // Standardize and compute log-odds
        let logOdds = lrIntercept;
        const contributions = [];

        for (const feat of Object.keys(lrCoeffs)) {
            const z = (vals[feat] - featureStats[feat].mean) / featureStats[feat].std;
            const contrib = lrCoeffs[feat] * z;
            logOdds += contrib;
            contributions.push({ feature: feat, contribution: contrib, value: vals[feat] });
        }

        const probability = 1 / (1 + Math.exp(-logOdds));
        const pct = (probability * 100).toFixed(1);
        const isPositive = probability >= 0.5;

        // Top contributing factors
        contributions.sort((a, b) => Math.abs(b.contribution) - Math.abs(a.contribution));
        const topFactors = contributions.slice(0, 4);

        const resultDiv = document.getElementById('predictorResult');
        const factorItems = topFactors.map(f => {
            const dir = f.contribution > 0 ? '↑ Increases' : '↓ Decreases';
            const label = f.feature.replace(/([A-Z])/g, ' $1').replace('Mnt ', 'Spending: ').replace('Num ', '# ');
            return '<li>' + dir + ' chance &mdash; <strong>' + label + '</strong> = ' + f.value + '</li>';
        }).join('');

        resultDiv.innerHTML =
            '<div class="result-output">' +
                '<div class="result-probability ' + (isPositive ? 'positive' : 'negative') + '">' + pct + '%</div>' +
                '<div class="result-verdict ' + (isPositive ? 'positive' : 'negative') + '">' +
                    (isPositive ? '&#9989; LIKELY TO RESPOND' : '&#10060; UNLIKELY TO RESPOND') +
                '</div>' +
                '<div class="result-bar"><div class="result-bar-fill" style="width: ' + pct + '%"></div></div>' +
                '<div class="result-bar-labels"><span>0% (No Response)</span><span>100% (Will Respond)</span></div>' +
                '<div class="result-factors">' +
                    '<h4>Top Influencing Factors</h4>' +
                    '<ul>' + factorItems + '</ul>' +
                '</div>' +
            '</div>';
    }
});

// === PRESET PROFILES (outside DOMContentLoaded for onclick access) ===
function applyPreset(type) {
    const presets = {
        premium: { income: 85000, recency: 10, wines: 900, meat: 500, total: 1800, catalog: 8, store: 7, webVisits: 3, deals: 1, teen: 0 },
        budget:  { income: 25000, recency: 60, wines: 30, meat: 15, total: 70, catalog: 0, store: 3, webVisits: 7, deals: 4, teen: 1 },
        lapsed:  { income: 55000, recency: 90, wines: 200, meat: 80, total: 400, catalog: 2, store: 4, webVisits: 8, deals: 3, teen: 0 },
        web:     { income: 65000, recency: 15, wines: 500, meat: 200, total: 900, catalog: 6, store: 2, webVisits: 9, deals: 2, teen: 0 }
    };
    const p = presets[type];
    if (!p) return;
    document.getElementById('pred-income').value = p.income;
    document.getElementById('pred-recency').value = p.recency;
    document.getElementById('pred-wines').value = p.wines;
    document.getElementById('pred-meat').value = p.meat;
    document.getElementById('pred-total').value = p.total;
    document.getElementById('pred-catalog').value = p.catalog;
    document.getElementById('pred-store').value = p.store;
    document.getElementById('pred-web-visits').value = p.webVisits;
    document.getElementById('pred-deals').value = p.deals;
    document.getElementById('pred-teen').value = p.teen;
    // Auto-run prediction
    document.getElementById('predictBtn').click();
}

// === ROI CALCULATOR ===
function calculateROI() {
    const costPerContact = parseFloat(document.getElementById('roi-cost').value) || 15;
    const revenuePerConversion = parseFloat(document.getElementById('roi-revenue').value) || 200;
    const totalCustomers = parseInt(document.getElementById('roi-customers').value) || 2205;
    const model = document.getElementById('roi-model').value;

    // Model confusion matrices (from actual results, scaled to user's customer base)
    const models = {
        lr: { tp: 54, fp: 20, fn: 13, tn: 354, precision: 0.730, recall: 0.806, name: 'Logistic Regression' },
        dt: { tp: 47, fp: 98, fn: 20, tn: 276, precision: 0.324, recall: 0.701, name: 'Decision Tree' },
        rf: { tp: 40, fp: 41, fn: 27, tn: 333, precision: 0.494, recall: 0.597, name: 'Random Forest' }
    };

    const m = models[model];
    const testSize = m.tp + m.fp + m.fn + m.tn;
    const actualResponseRate = (m.tp + m.fn) / testSize;
    const scaleFactor = totalCustomers / testSize;

    // Mass marketing: contact everyone
    const massContacted = totalCustomers;
    const massCost = massContacted * costPerContact;
    const massConversions = Math.round(totalCustomers * actualResponseRate);
    const massRevenue = massConversions * revenuePerConversion;
    const massProfit = massRevenue - massCost;

    // ML-targeted: contact only predicted positives
    const mlContacted = Math.round((m.tp + m.fp) * scaleFactor);
    const mlCost = mlContacted * costPerContact;
    const mlConversions = Math.round(m.tp * scaleFactor);
    const mlRevenue = mlConversions * revenuePerConversion;
    const mlProfit = mlRevenue - mlCost;

    const savings = mlProfit - massProfit;

    const fmt = (n) => {
        if (Math.abs(n) >= 1000) return '$' + n.toLocaleString();
        return '$' + n;
    };

    document.getElementById('mass-contacted').textContent = massContacted.toLocaleString();
    document.getElementById('mass-cost').textContent = fmt(massCost);
    document.getElementById('mass-conversions').textContent = massConversions.toLocaleString();
    document.getElementById('mass-revenue').textContent = fmt(massRevenue);
    document.getElementById('mass-profit').textContent = fmt(massProfit);
    document.getElementById('mass-profit').style.color = massProfit >= 0 ? '#10b981' : '#ef4444';

    document.getElementById('ml-contacted').textContent = mlContacted.toLocaleString();
    document.getElementById('ml-cost').textContent = fmt(mlCost);
    document.getElementById('ml-conversions').textContent = mlConversions.toLocaleString();
    document.getElementById('ml-revenue').textContent = fmt(mlRevenue);
    document.getElementById('ml-profit').textContent = fmt(mlProfit);
    document.getElementById('ml-profit').style.color = mlProfit >= 0 ? '#10b981' : '#ef4444';

    document.getElementById('savings-amount').textContent = (savings >= 0 ? '+' : '') + fmt(savings);
    document.getElementById('savings-amount').style.color = savings >= 0 ? '#10b981' : '#ef4444';

    const pctSaved = massCost > 0 ? (((massCost - mlCost) / massCost) * 100).toFixed(0) : 0;
    document.getElementById('savings-percent').textContent =
        'Campaign cost reduced by ' + pctSaved + '% (' + fmt(massCost - mlCost) + ' saved) while retaining ' +
        (m.recall * 100).toFixed(0) + '% of responders';
}

// === FLOATING CHATBOT WIDGET ===
function toggleChatWidget() {
    const widget = document.getElementById('chatWidget');
    widget.classList.toggle('open');
    const icon = document.getElementById('chatWidgetIcon');
    icon.innerHTML = widget.classList.contains('open') ? '&times;' : '&#129302;';
}

const chatAnswers = [
    {
        question: "Which customer segment has the highest ROI?",
        answer: '<p><strong>Segment 0 — Premium Buyers</strong> has the highest ROI by far:</p>' +
            '<p>&#8226; <span class="chat-stat">453 customers</span> with average income of <span class="chat-stat">$76,848</span></p>' +
            '<p>&#8226; Average total spend: <span class="chat-stat">$1,369</span> — the highest of all segments</p>' +
            '<p>&#8226; Campaign response rate: <span class="chat-stat">28.0%</span> — more than 3&times; the Budget Shoppers (8.5%)</p>' +
            '<p>&#8226; They love wine (<span class="chat-stat">$603 avg</span>) and meat (<span class="chat-stat">$497 avg</span>)</p>' +
            '<p><strong>Recommendation:</strong> Allocate 40-50% of campaign budget to Premium Buyers. For every 100 contacted, expect 28 conversions. Use exclusive offers, catalog campaigns, and wine tasting events to maximize engagement. These 453 customers represent only 20% of the base but drive the majority of revenue.</p>'
    },
    {
        question: "Which model should we use for the next campaign?",
        answer: '<p>It depends on your goal. Here\'s my analysis:</p>' +
            '<p><strong>For maximum accuracy</strong> → <span class="chat-stat">Logistic Regression (92.5%)</span></p>' +
            '<p>&#8226; Correctly predicts 9 out of 10 customers. Only 20 false positives (wasted contacts).</p>' +
            '<p>&#8226; Best for: Final campaign targeting, production deployment</p>' +
            '<p><strong>For understanding customer behavior</strong> → <span class="chat-stat">Random Forest (84.6%)</span></p>' +
            '<p>&#8226; Shows that <strong>Recency</strong> (15.1%) and <strong>Total Spending</strong> (10.4%) are the top drivers.</p>' +
            '<p>&#8226; Halves false positives vs Decision Tree (41 vs 98). OOB validation: 84.4%.</p>' +
            '<p><strong>Avoid for targeting</strong> → <span class="chat-stat">Decision Tree (73.2%)</span></p>' +
            '<p>&#8226; 98 false positives = too many wasted contacts. Use only for visualization and explainability.</p>' +
            '<p><strong>My verdict:</strong> Use <strong>Logistic Regression</strong> for the actual campaign targeting, and use <strong>Random Forest feature importances</strong> to tell your team <em>why</em> certain customers respond. Best of both worlds! &#128161;</p>'
    },
    {
        question: "How much can we save using ML-based targeting?",
        answer: '<p>Let me run the numbers with typical campaign costs (contact cost: $15, revenue per conversion: $200):</p>' +
            '<p><strong>Mass Marketing (no ML):</strong></p>' +
            '<p>&#8226; Contact all <span class="chat-stat">2,205 customers</span> → Cost: <span class="chat-stat">$33,075</span></p>' +
            '<p>&#8226; ~15% response rate → <span class="chat-stat">333 conversions</span> → Revenue: <span class="chat-stat">$66,600</span></p>' +
            '<p>&#8226; Net Profit: <span class="chat-stat">$33,525</span></p>' +
            '<p><strong>ML-Targeted (Logistic Regression):</strong></p>' +
            '<p>&#8226; Contact only <span class="chat-stat">466 predicted responders</span> → Cost: <span class="chat-stat">$6,990</span></p>' +
            '<p>&#8226; 73% precision → <span class="chat-stat">340 true conversions</span> → Revenue: <span class="chat-stat">$68,000</span></p>' +
            '<p>&#8226; Net Profit: <span class="chat-stat">$61,010</span></p>' +
            '<p><strong>&#127881; Result: ML targeting saves <span class="chat-stat">$26,085</span> in campaign costs while capturing the same (or more) revenue.</strong> That\'s a <span class="chat-stat">79% reduction</span> in wasted contacts and <span class="chat-stat">82% ROI improvement</span>!</p>' +
            '<p>Try the ROI Calculator on the previous slide with your own numbers! &#128200;</p>'
    }
];

function askBot(qIndex) {
    const chatWindow = document.getElementById('chatWindow');
    const qa = chatAnswers[qIndex];

    // Add user message
    const userMsg = document.createElement('div');
    userMsg.className = 'chat-message user-message';
    userMsg.innerHTML = '<div class="chat-avatar">&#128100;</div>' +
        '<div class="chat-bubble"><p>' + qa.question + '</p></div>';
    chatWindow.appendChild(userMsg);

    // Disable the clicked button
    const buttons = document.querySelectorAll('.chat-suggest-btn');
    buttons[qIndex].disabled = true;
    buttons[qIndex].style.opacity = '0.4';

    // Add typing indicator
    const typingMsg = document.createElement('div');
    typingMsg.className = 'chat-message bot-message';
    typingMsg.id = 'typing-' + qIndex;
    typingMsg.innerHTML = '<div class="chat-avatar">&#129302;</div>' +
        '<div class="chat-bubble"><div class="typing-indicator"><span></span><span></span><span></span></div></div>';
    chatWindow.appendChild(typingMsg);
    chatWindow.scrollTop = chatWindow.scrollHeight;

    // Show bot response after typing delay
    setTimeout(function() {
        typingMsg.remove();
        const botMsg = document.createElement('div');
        botMsg.className = 'chat-message bot-message';
        botMsg.innerHTML = '<div class="chat-avatar">&#129302;</div>' +
            '<div class="chat-bubble">' + qa.answer + '</div>';
        chatWindow.appendChild(botMsg);
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }, 1500);
}
