/**
 * Goodreads Book Recommendation & Sentiment Engine Frontend Application Script
 */

document.addEventListener("DOMContentLoaded", () => {
    // App State
    let catalogBooks = [];
    let catalogGenres = new Set();
    let currentRecommendations = [];

    // Elements
    const seedSelect = document.getElementById("seed-book-select");
    const genreSelect = document.getElementById("genre-filter");
    const maxPagesInput = document.getElementById("max-pages-input");
    const sliderWeight = document.getElementById("sentiment-weight-slider");
    const weightValDisplay = document.getElementById("sentiment-weight-val");
    const btnGetRecs = document.getElementById("btn-get-recs");
    const recsGrid = document.getElementById("recommendations-grid");
    const resultsCountBadge = document.getElementById("results-count-badge");

    const queryInput = document.getElementById("query-input");
    const sentimentModeSelect = document.getElementById("sentiment-mode-select");
    const btnQueryRecs = document.getElementById("btn-query-recs");
    const queryResultsGrid = document.getElementById("query-results-grid");

    const reviewTextarea = document.getElementById("review-textarea");
    const btnAnalyzeReview = document.getElementById("btn-analyze-review");
    const sentimentResultCard = document.getElementById("sentiment-result-card");

    const breakdownModal = document.getElementById("breakdown-modal");
    const modalCloseBtn = document.getElementById("modal-close");

    // Initialize App
    init();

    async function init() {
        setupTabs();
        setupEventListeners();
        await loadCatalog();
        await loadAnalytics();
    }

    // Tab Switching
    function setupTabs() {
        const tabs = document.querySelectorAll(".nav-tab");
        tabs.forEach(tab => {
            tab.addEventListener("click", () => {
                tabs.forEach(t => t.classList.remove("active"));
                tab.classList.add("active");

                const targetTab = tab.getAttribute("data-tab");
                document.querySelectorAll(".tab-content").forEach(content => {
                    if (content.id === targetTab) {
                        content.classList.remove("hidden");
                        content.classList.add("active");
                    } else {
                        content.classList.add("hidden");
                        content.classList.remove("active");
                    }
                });
            });
        });
    }

    // Load Catalog Books
    async function loadCatalog() {
        try {
            const resp = await fetch("/api/books");
            const data = await resp.json();
            if (data.status === "success") {
                catalogBooks = data.books;
                populateSelects();
                if (catalogBooks.length > 0) {
                    fetchRecommendations(catalogBooks[0].book_id);
                }
            }
        } catch (err) {
            console.error("Error loading catalog:", err);
        }
    }

    function populateSelects() {
        seedSelect.innerHTML = "";
        catalogGenres.clear();

        catalogBooks.forEach(b => {
            const opt = document.createElement("option");
            opt.value = b.book_id;
            opt.textContent = `${b.title} by ${b.author} (Rating: ${b.average_rating})`;
            seedSelect.appendChild(opt);

            (b.genres || []).forEach(g => catalogGenres.add(g));
        });

        genreSelect.innerHTML = '<option value="all">All Genres</option>';
        Array.from(catalogGenres).sort().forEach(g => {
            const opt = document.createElement("option");
            opt.value = g;
            opt.textContent = g;
            genreSelect.appendChild(opt);
        });
    }

    // Event Listeners
    function setupEventListeners() {
        sliderWeight.addEventListener("input", (e) => {
            const sentW = parseFloat(e.target.value);
            const featW = 1.0 - sentW;
            weightValDisplay.textContent = `${Math.round(sentW * 100)}% Sentiment / ${Math.round(featW * 100)}% Features`;
        });

        btnGetRecs.addEventListener("click", () => {
            const seedId = seedSelect.value;
            if (seedId) fetchRecommendations(seedId);
        });

        btnQueryRecs.addEventListener("click", fetchQueryRecommendations);

        btnAnalyzeReview.addEventListener("click", analyzeReviewText);

        // Preset chips for live review analyzer
        document.querySelectorAll(".btn-chip").forEach(chip => {
            chip.addEventListener("click", () => {
                const preset = chip.getAttribute("data-preset");
                if (preset === "pos") {
                    reviewTextarea.value = "An absolute masterpiece! Dune completely captivated me from the very first page. Frank Herbert's writing is brilliant, deeply moving, and unforgettable.";
                } else if (preset === "neu") {
                    reviewTextarea.value = "An interesting read overall. The book has some great world building concepts, though the pacing slowed down significantly in the middle chapters.";
                } else if (preset === "neg") {
                    reviewTextarea.value = "Extremely disappointing. Failed to live up to the hype. The pacing was painfully slow, repetitive, and the characters were unlikable.";
                }
                analyzeReviewText();
            });
        });

        modalCloseBtn.addEventListener("click", () => breakdownModal.classList.add("hidden"));
    }

    // Fetch Seed Book Recommendations
    async function fetchRecommendations(seedId) {
        recsGrid.innerHTML = '<div class="glass-panel" style="grid-column: 1/-1; text-align: center;">Calculating explicit feature similarities & review sentiment weights...</div>';

        const payload = {
            seed_book_id: seedId,
            sentiment_weight: parseFloat(sliderWeight.value),
            genre_filter: genreSelect.value,
            max_pages: maxPagesInput.value ? parseInt(maxPagesInput.value) : null,
            top_n: 6
        };

        try {
            const resp = await fetch("/api/recommend", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await resp.json();
            if (data.status === "success") {
                currentRecommendations = data.recommendations;
                resultsCountBadge.textContent = `${data.count} Match Results`;
                renderRecommendations(data.recommendations);
            } else {
                recsGrid.innerHTML = `<div class="glass-panel" style="grid-column: 1/-1;">Error: ${data.error}</div>`;
            }
        } catch (err) {
            console.error("Failed to fetch recommendations:", err);
        }
    }

    function renderRecommendations(recs) {
        recsGrid.innerHTML = "";
        if (recs.length === 0) {
            recsGrid.innerHTML = '<div class="glass-panel" style="grid-column: 1/-1; text-align: center;">No books matched the specified filters. Try adjusting max pages or genre filter.</div>';
            return;
        }

        recs.forEach((rec, idx) => {
            const b = rec.book;
            const s = rec.sentiment_metrics;
            const card = document.createElement("div");
            card.className = "book-card";

            const genresHtml = (b.genres || []).map(g => `<span class="genre-chip">${g}</span>`).join("");

            card.innerHTML = `
                <div>
                    <div class="card-top">
                        <div>
                            <div class="book-title">${b.title}</div>
                            <div class="book-author">by ${b.author}</div>
                        </div>
                        <div class="match-badge">${rec.match_score}% Match</div>
                    </div>
                    <div class="genre-tags">${genresHtml}</div>
                    <p class="book-synopsis">${b.synopsis}</p>
                </div>
                <div>
                    <div class="card-stats">
                        <div class="stat-box">
                            <small>Goodreads</small>
                            <strong>${b.average_rating} ★</strong>
                        </div>
                        <div class="stat-box">
                            <small>SentWeighted</small>
                            <strong>${s.sentiment_weighted_rating} ★</strong>
                        </div>
                        <div class="stat-box">
                            <small>Review Pos</small>
                            <strong>${s.positivity_rate}%</strong>
                        </div>
                    </div>
                    <button class="btn-secondary btn-breakdown" data-index="${idx}">
                        <i class="fa-solid fa-chart-line"></i> View Feature Breakdown
                    </button>
                </div>
            `;
            recsGrid.appendChild(card);
        });

        // Add breakdown click handlers
        document.querySelectorAll(".btn-breakdown").forEach(btn => {
            btn.addEventListener("click", (e) => {
                const idx = parseInt(e.currentTarget.getAttribute("data-index"));
                openBreakdownModal(currentRecommendations[idx]);
            });
        });
    }

    // Modal Breakdown
    function openBreakdownModal(rec) {
        const b = rec.book;
        const sim = rec.similarity_breakdown;
        const s = rec.sentiment_metrics;

        document.getElementById("modal-book-title").textContent = `Similarity Breakdown: ${b.title}`;

        const modalBody = document.getElementById("modal-body");
        modalBody.innerHTML = `
            <div style="margin-bottom: 1rem;">
                <strong>Explicit Feature Similarity Breakdown:</strong>
            </div>
            <div class="sentiment-bars-container">
                <div class="sentiment-bar-group">
                    <div class="bar-header"><span>Genre Multi-Hot Similarity</span> <strong>${Math.round(sim.genre_similarity * 100)}%</strong></div>
                    <div class="progress-track"><div class="progress-fill pos-fill" style="width: ${sim.genre_similarity * 100}%"></div></div>
                </div>
                <div class="sentiment-bar-group">
                    <div class="bar-header"><span>Synopsis & Tags TF-IDF Match</span> <strong>${Math.round(sim.text_similarity * 100)}%</strong></div>
                    <div class="progress-track"><div class="progress-fill pos-fill" style="width: ${sim.text_similarity * 100}%"></div></div>
                </div>
                <div class="sentiment-bar-group">
                    <div class="bar-header"><span>Author Exact Alignment</span> <strong>${Math.round(sim.author_similarity * 100)}%</strong></div>
                    <div class="progress-track"><div class="progress-fill pos-fill" style="width: ${sim.author_similarity * 100}%"></div></div>
                </div>
                <div class="sentiment-bar-group">
                    <div class="bar-header"><span>Page & Publication Era Similarity</span> <strong>${Math.round(sim.numerical_similarity * 100)}%</strong></div>
                    <div class="progress-track"><div class="progress-fill pos-fill" style="width: ${sim.numerical_similarity * 100}%"></div></div>
                </div>
            </div>

            <div style="margin-top: 1.5rem; border-top: 1px solid var(--border-color); padding-top: 1rem;">
                <strong>Reader Review Sentiment Profile:</strong>
                <p style="color: var(--text-muted); font-size: 0.88rem; margin-top: 6px;">
                    Average Review Compound Score: <strong style="color: #ffffff">${s.avg_compound > 0 ? '+' : ''}${s.avg_compound}</strong><br>
                    User Passion Intensity: <strong style="color: #ffffff">${s.passion_index}</strong> | Controversy Score: <strong style="color: #ffffff">${s.controversy_index}</strong>
                </p>
            </div>
        `;

        breakdownModal.classList.remove("hidden");
    }

    // Query Matcher
    async function fetchQueryRecommendations() {
        const query = queryInput.value;
        const sentimentPref = sentimentModeSelect.value;

        queryResultsGrid.innerHTML = '<div class="glass-panel" style="grid-column: 1/-1; text-align: center;">Searching preference matches...</div>';

        try {
            const resp = await fetch("/api/query-recommend", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: query,
                    sentiment_preference: sentimentPref,
                    top_n: 6
                })
            });
            const data = await resp.json();
            if (data.status === "success") {
                renderQueryResults(data.recommendations);
            }
        } catch (err) {
            console.error(err);
        }
    }

    function renderQueryResults(recs) {
        queryResultsGrid.innerHTML = "";
        recs.forEach(rec => {
            const b = rec.book;
            const card = document.createElement("div");
            card.className = "book-card";
            card.innerHTML = `
                <div class="card-top">
                    <div>
                        <div class="book-title">${b.title}</div>
                        <div class="book-author">by ${b.author}</div>
                    </div>
                    <div class="match-badge">${rec.match_score}% Match</div>
                </div>
                <div class="genre-tags">${(b.genres || []).map(g => `<span class="genre-chip">${g}</span>`).join("")}</div>
                <p class="book-synopsis">${b.synopsis}</p>
                <div class="card-stats">
                    <div class="stat-box"><small>Goodreads</small><strong>${b.average_rating} ★</strong></div>
                    <div class="stat-box"><small>SentWeighted</small><strong>${b.sentiment_weighted_rating} ★</strong></div>
                    <div class="stat-box"><small>Sentiment Pos</small><strong>${Math.round(b.sentiment_pos_rate * 100)}%</strong></div>
                </div>
            `;
            queryResultsGrid.appendChild(card);
        });
    }

    // Live Sentiment Analysis
    async function analyzeReviewText() {
        const text = reviewTextarea.value.trim();
        if (!text) return;

        try {
            const resp = await fetch("/api/analyze-review", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ review_text: text })
            });
            const data = await resp.json();
            if (data.status === "success") {
                const res = data.result;
                sentimentResultCard.classList.remove("hidden");

                const labelBadge = document.getElementById("sentiment-label-badge");
                labelBadge.textContent = res.sentiment_label.toUpperCase();
                labelBadge.className = "badge-large " + (res.compound >= 0.25 ? "pos" : (res.compound <= -0.25 ? "neg" : "neu"));

                document.getElementById("compound-score-val").textContent = (res.compound >= 0 ? "+" : "") + res.compound.toFixed(4);

                const posPct = Math.round(res.pos * 100);
                const neuPct = Math.round(res.neu * 100);
                const negPct = Math.round(res.neg * 100);

                document.getElementById("val-pos").textContent = posPct + "%";
                document.getElementById("bar-pos").style.width = posPct + "%";

                document.getElementById("val-neu").textContent = neuPct + "%";
                document.getElementById("bar-neu").style.width = neuPct + "%";

                document.getElementById("val-neg").textContent = negPct + "%";
                document.getElementById("bar-neg").style.width = negPct + "%";
            }
        } catch (err) {
            console.error("Failed to analyze sentiment:", err);
        }
    }

    // Analytics Data
    async function loadAnalytics() {
        try {
            const resp = await fetch("/api/analytics");
            const data = await resp.json();
            if (data.status === "success") {
                document.getElementById("stat-total-books").textContent = data.total_books;
                document.getElementById("stat-total-reviews").textContent = data.total_reviews;
                document.getElementById("stat-total-genres").textContent = Object.keys(data.genre_distribution).length;

                const topList = document.getElementById("top-sentiment-list");
                topList.innerHTML = "";
                data.top_sentiment_books.forEach((b, i) => {
                    const item = document.createElement("div");
                    item.style.padding = "10px 0";
                    item.style.borderBottom = "1px solid var(--border-color)";
                    item.style.display = "flex";
                    item.style.justifySpaceBetween = "space-between";
                    item.innerHTML = `
                        <div>
                            <strong>#${i+1} ${b.title}</strong> by ${b.author}
                            <div style="font-size: 0.82rem; color: var(--text-muted);">${(b.genres || []).join(", ")}</div>
                        </div>
                        <div style="text-align: right">
                            <strong style="color: #34d399">${b.sentiment_weighted_rating} ★</strong>
                            <div style="font-size: 0.78rem; color: var(--text-muted)">Goodreads: ${b.average_rating} ★</div>
                        </div>
                    `;
                    topList.appendChild(item);
                });
            }
        } catch (err) {
            console.error("Failed to load analytics:", err);
        }
    }
});
