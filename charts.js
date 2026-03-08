// ====== CHARTS.JS — All Chart.js chart rendering ======

const chartDefaults = {
    color: '#9898ab',
    borderColor: 'rgba(255,255,255,0.06)',
    font: { family: "'Inter', sans-serif" },
};

Chart.defaults.color = chartDefaults.color;
Chart.defaults.borderColor = chartDefaults.borderColor;
Chart.defaults.font.family = chartDefaults.font.family;

// ===== SLIDE 2: Data Preview Table =====
function renderDataPreview() {
    const tbody = document.querySelector('#dataPreview tbody');
    if (!tbody || !DATA.sampleRows) return;
    tbody.innerHTML = '';
    DATA.sampleRows.forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>$${row.income.toLocaleString()}</td>
            <td>${row.education}</td>
            <td>${row.wines}</td>
            <td>${row.meat}</td>
            <td>${row.fish}</td>
            <td><strong>${row.total}</strong></td>
        `;
        tbody.appendChild(tr);
    });
}

// ===== SLIDE 3: Missing Values Chart =====
function renderMissingValuesChart() {
    const ctx = document.getElementById('missingValuesChart');
    if (!ctx) return;
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: DATA.missingValues.labels,
            datasets: [{
                label: 'Missing Count',
                data: DATA.missingValues.values,
                backgroundColor: DATA.missingValues.values.map(v =>
                    v > 0 ? 'rgba(255, 82, 82, 0.7)' : 'rgba(105, 240, 174, 0.7)'
                ),
                borderRadius: 6,
            }],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, title: { display: true, text: 'Count' } },
            },
        },
    });
}

function renderIncomeDistChart() {
    const ctx = document.getElementById('incomeDistChart');
    if (!ctx) return;
    // Placeholder income distribution
    const bins = ['0-20K', '20-40K', '40-60K', '60-80K', '80-100K', '100K+'];
    const counts = [89, 412, 678, 580, 340, 141];
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: bins,
            datasets: [{
                label: 'Customers',
                data: counts,
                backgroundColor: 'rgba(0, 229, 255, 0.6)',
                borderRadius: 6,
            }],
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, title: { display: true, text: 'Frequency' } },
                x: { title: { display: true, text: 'Income Range' } },
            },
        },
    });
}

// ===== SLIDE 6: Logistic Regression Results =====
function renderLRResults() {
    const lr = DATA.logisticRegression;
    if (!lr.accuracy) return;

    // Confusion Matrix (heatmap-style bar)
    if (lr.confusionMatrix) {
        const cm = lr.confusionMatrix;
        const ctx = document.getElementById('lrConfusionMatrix');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['True Neg', 'False Pos', 'False Neg', 'True Pos'],
                    datasets: [{
                        data: [cm[0][0], cm[0][1], cm[1][0], cm[1][1]],
                        backgroundColor: [
                            'rgba(105,240,174,0.7)', 'rgba(255,82,82,0.5)',
                            'rgba(255,82,82,0.5)', 'rgba(105,240,174,0.7)'
                        ],
                        borderRadius: 6,
                    }],
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true } },
                },
            });
        }
    }

    // Feature Importance
    if (lr.featureNames.length > 0) {
        const ctx = document.getElementById('lrFeatureImportance');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: lr.featureNames,
                    datasets: [{
                        label: 'Coefficient',
                        data: lr.featureCoefficients,
                        backgroundColor: lr.featureCoefficients.map(v =>
                            v >= 0 ? 'rgba(0,229,255,0.7)' : 'rgba(255,82,82,0.7)'
                        ),
                        borderRadius: 6,
                    }],
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    plugins: { legend: { display: false } },
                },
            });
        }
    }

    // Scatter: Income vs Recency colored by prediction
    if (lr.scatterData && lr.scatterData.length > 0) {
        const ctx = document.getElementById('lrScatter');
        if (ctx) {
            const groups = {
                tn: lr.scatterData.filter(d => d.a === 0 && d.p === 0),
                tp: lr.scatterData.filter(d => d.a === 1 && d.p === 1),
                fp: lr.scatterData.filter(d => d.a === 0 && d.p === 1),
                fn: lr.scatterData.filter(d => d.a === 1 && d.p === 0),
            };
            new Chart(ctx, {
                type: 'scatter',
                data: {
                    datasets: [
                        { label: 'True Negative', data: groups.tn.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(105,240,174,0.5)', pointRadius: 4 },
                        { label: 'True Positive', data: groups.tp.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(0,229,255,0.8)', pointRadius: 5 },
                        { label: 'False Positive', data: groups.fp.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(255,82,82,0.7)', pointRadius: 5, pointStyle: 'crossRot' },
                        { label: 'False Negative', data: groups.fn.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(255,171,64,0.7)', pointRadius: 5, pointStyle: 'crossRot' },
                    ],
                },
                options: {
                    responsive: true,
                    plugins: { legend: { position: 'top' } },
                    scales: {
                        x: { title: { display: true, text: 'Income ($)' } },
                        y: { title: { display: true, text: 'Recency (days)' } },
                    },
                },
            });
        }
    }
}

// ===== SLIDE 7: Decision Tree Results =====
function renderDTResults() {
    const dt = DATA.decisionTree;
    if (!dt.accuracy) return;

    document.getElementById('dtAccuracy').textContent = (dt.accuracy * 100).toFixed(1) + '%';
    document.getElementById('dtPrecision').textContent = (dt.precision * 100).toFixed(1) + '%';
    document.getElementById('dtRecall').textContent = (dt.recall * 100).toFixed(1) + '%';
    document.getElementById('dtF1').textContent = (dt.f1 * 100).toFixed(1) + '%';

    if (dt.confusionMatrix) {
        const cm = dt.confusionMatrix;
        const ctx = document.getElementById('dtConfusionMatrix');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: ['True Neg', 'False Pos', 'False Neg', 'True Pos'],
                    datasets: [{
                        data: [cm[0][0], cm[0][1], cm[1][0], cm[1][1]],
                        backgroundColor: [
                            'rgba(105,240,174,0.7)', 'rgba(255,82,82,0.5)',
                            'rgba(255,82,82,0.5)', 'rgba(105,240,174,0.7)'
                        ],
                        borderRadius: 6,
                    }],
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true } },
                },
            });
        }
    }

    if (dt.featureNames.length > 0) {
        const ctx = document.getElementById('dtFeatureImportance');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: dt.featureNames,
                    datasets: [{
                        label: 'Importance',
                        data: dt.featureImportances,
                        backgroundColor: 'rgba(0,229,255,0.7)',
                        borderRadius: 6,
                    }],
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    plugins: { legend: { display: false } },
                },
            });
        }
    }

    // Scatter: Income vs MntTotal colored by prediction
    if (dt.scatterData && dt.scatterData.length > 0) {
        const ctx = document.getElementById('dtScatter');
        if (ctx) {
            const groups = {
                tn: dt.scatterData.filter(d => d.a === 0 && d.p === 0),
                tp: dt.scatterData.filter(d => d.a === 1 && d.p === 1),
                fp: dt.scatterData.filter(d => d.a === 0 && d.p === 1),
                fn: dt.scatterData.filter(d => d.a === 1 && d.p === 0),
            };
            new Chart(ctx, {
                type: 'scatter',
                data: {
                    datasets: [
                        { label: 'True Negative', data: groups.tn.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(105,240,174,0.5)', pointRadius: 4 },
                        { label: 'True Positive', data: groups.tp.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(0,229,255,0.8)', pointRadius: 5 },
                        { label: 'False Positive', data: groups.fp.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(255,82,82,0.7)', pointRadius: 5, pointStyle: 'crossRot' },
                        { label: 'False Negative', data: groups.fn.map(d => ({x:d.x,y:d.y})), backgroundColor: 'rgba(255,171,64,0.7)', pointRadius: 5, pointStyle: 'crossRot' },
                    ],
                },
                options: {
                    responsive: true,
                    plugins: { legend: { position: 'top' } },
                    scales: {
                        x: { title: { display: true, text: 'Income ($)' } },
                        y: { title: { display: true, text: 'Total Spending (MntTotal)' } },
                    },
                },
            });
        }
    }
}

// ===== SLIDE 9: K-Means Results =====
function renderKMeansResults() {
    const km = DATA.kMeans;

    // Elbow Chart
    if (km.elbowK.length > 0) {
        const ctx = document.getElementById('elbowChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: km.elbowK,
                    datasets: [{
                        label: 'WCSS (Inertia)',
                        data: km.elbowInertia,
                        borderColor: '#ffab40',
                        backgroundColor: 'rgba(255,171,64,0.1)',
                        tension: 0.3,
                        fill: true,
                        pointRadius: 5,
                        pointBackgroundColor: km.elbowK.map(k =>
                            k === km.optimalK ? '#ff5252' : '#ffab40'
                        ),
                        pointBorderWidth: km.elbowK.map(k =>
                            k === km.optimalK ? 3 : 1
                        ),
                    }],
                },
                options: {
                    responsive: true,
                    scales: {
                        x: { title: { display: true, text: 'Number of Clusters (K)' } },
                        y: { title: { display: true, text: 'WCSS' } },
                    },
                },
            });
        }
    }

    // Silhouette Chart
    if (km.silhouetteScores.length > 0) {
        const ctx = document.getElementById('silhouetteChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: km.elbowK.slice(1), // K=2 onwards
                    datasets: [{
                        label: 'Silhouette Score',
                        data: km.silhouetteScores,
                        backgroundColor: 'rgba(255,171,64,0.6)',
                        borderRadius: 6,
                    }],
                },
                options: {
                    responsive: true,
                    scales: {
                        y: { beginAtZero: true, max: 1 },
                        x: { title: { display: true, text: 'K' } },
                    },
                },
            });
        }
    }

    // Cluster Scatter
    if (km.clusterData.length > 0) {
        const ctx = document.getElementById('clusterScatter');
        if (ctx) {
            const colors = ['#00e5ff', '#ffab40', '#69f0ae', '#ff5252', '#7c4dff'];
            const clusterNames = km.clusterProfiles ? km.clusterProfiles.map(p => p.name) : null;
            const clusters = [...new Set(km.clusterData.map(d => d.c))].sort();
            const datasets = clusters.map(c => ({
                label: clusterNames ? clusterNames[c] : `Cluster ${c}`,
                data: km.clusterData.filter(d => d.c === c).map(d => ({ x: d.x, y: d.y })),
                backgroundColor: colors[c % colors.length] + '80',
                borderColor: colors[c % colors.length],
                pointRadius: 3,
            }));

            new Chart(ctx, {
                type: 'scatter',
                data: { datasets },
                options: {
                    responsive: true,
                    scales: {
                        x: { title: { display: true, text: 'Income' } },
                        y: { title: { display: true, text: 'Total Spend' } },
                    },
                },
            });
        }
    }
}

// ===== SLIDE 12: Hierarchical Clustering Results =====
function renderHCResults() {
    const hc = DATA.hierarchical;
    if (!hc || !hc.clusterData || hc.clusterData.length === 0) return;

    // Dendrogram image
    const dendroDiv = document.getElementById('dendrogramPlot');
    if (dendroDiv && hc.dendrogramImage) {
        dendroDiv.innerHTML = `<img src="${hc.dendrogramImage}" alt="Dendrogram" style="width:100%;max-width:800px;border-radius:12px;">`;
    }

    // HC Scatter
    const ctx = document.getElementById('hcScatter');
    if (ctx) {
        const colors = ['#00e5ff', '#ffab40', '#69f0ae', '#ff5252'];
        const clusterNames = hc.clusterProfiles ? hc.clusterProfiles.map(p => p.name) : null;
        const clusters = [...new Set(hc.clusterData.map(d => d.c))].sort();
        const datasets = clusters.map(c => ({
            label: clusterNames ? clusterNames[c] : `Cluster ${c}`,
            data: hc.clusterData.filter(d => d.c === c).map(d => ({ x: d.x, y: d.y })),
            backgroundColor: colors[c % colors.length] + '80',
            borderColor: colors[c % colors.length],
            pointRadius: 3,
        }));
        new Chart(ctx, {
            type: 'scatter',
            data: { datasets },
            options: {
                responsive: true,
                scales: {
                    x: { title: { display: true, text: 'Income ($)' } },
                    y: { title: { display: true, text: 'Total Spending' } },
                },
            },
        });
    }

    // Comparison bar chart
    const compCtx = document.getElementById('clusterCompare');
    if (compCtx && hc.comparison) {
        new Chart(compCtx, {
            type: 'bar',
            data: {
                labels: ['K-Means', 'Hierarchical'],
                datasets: [{
                    label: 'Silhouette Score',
                    data: [hc.comparison.km_silhouette, hc.comparison.hc_silhouette],
                    backgroundColor: ['rgba(0,229,255,0.7)', 'rgba(255,171,64,0.7)'],
                    borderRadius: 8,
                }],
            },
            options: {
                responsive: true,
                scales: { y: { beginAtZero: true, max: 0.5 } },
            },
        });
    }
}

// ===== SLIDE 13: PCA Results =====
function renderPCAResults() {
    const pca = DATA.pca;

    if (pca.explainedVariance.length > 0) {
        const ctx = document.getElementById('pcaVarianceChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: pca.explainedVariance.map((_, i) => `PC${i + 1}`),
                    datasets: [{
                        label: 'Explained Variance Ratio',
                        data: pca.explainedVariance,
                        backgroundColor: pca.explainedVariance.map((_, i) => i < pca.nComponents95 ? 'rgba(105,240,174,0.7)' : 'rgba(100,100,120,0.3)'),
                        borderRadius: 6,
                    }],
                },
                options: {
                    responsive: true,
                    scales: { y: { beginAtZero: true, max: 0.6 } },
                },
            });
        }
    }

    if (pca.cumulativeVariance.length > 0) {
        const ctx = document.getElementById('pcaCumulativeChart');
        if (ctx) {
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: pca.cumulativeVariance.map((_, i) => `PC${i + 1}`),
                    datasets: [{
                        label: 'Cumulative Variance',
                        data: pca.cumulativeVariance,
                        borderColor: '#69f0ae',
                        backgroundColor: 'rgba(105,240,174,0.1)',
                        fill: true,
                        tension: 0.3,
                        pointRadius: 4,
                    }],
                },
                options: {
                    responsive: true,
                    scales: { y: { beginAtZero: true, max: 1.1 } },
                },
            });
        }
    }

    if (pca.pcaData.length > 0) {
        const ctx = document.getElementById('pcaScatter');
        if (ctx) {
            const colors = ['#00e5ff', '#ffab40', '#69f0ae', '#ff5252'];
            const clusters = [...new Set(pca.pcaData.map(d => d.c))].sort();
            const datasets = clusters.map(c => ({
                label: `Cluster ${c}`,
                data: pca.pcaData.filter(d => d.c === c).map(d => ({ x: d.x, y: d.y })),
                backgroundColor: colors[c % colors.length] + '80',
                borderColor: colors[c % colors.length],
                pointRadius: 3,
            }));
            new Chart(ctx, {
                type: 'scatter',
                data: { datasets },
                options: {
                    responsive: true,
                    scales: {
                        x: { title: { display: true, text: `PC1 (${pca.pc1Variance || 48.9}%)` } },
                        y: { title: { display: true, text: `PC2 (${pca.pc2Variance || 11.2}%)` } },
                    },
                },
            });
        }
    }
}

// ===== SLIDE 14: Model Comparison =====
// ===== Random Forest Results =====
function renderRFResults() {
    const rf = DATA.randomForest;
    if (!rf) return;

    // Feature Importance
    const fiCtx = document.getElementById('rfFeatureChart');
    if (fiCtx) {
        new Chart(fiCtx, {
            type: 'bar',
            data: {
                labels: rf.featureNames,
                datasets: [{
                    label: 'Importance',
                    data: rf.featureImportances,
                    backgroundColor: 'rgba(0, 229, 255, 0.7)',
                    borderRadius: 6,
                }],
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                plugins: { legend: { display: false } },
                scales: { x: { beginAtZero: true } },
            },
        });
    }

    // Scatter
    const scCtx = document.getElementById('rfScatter');
    if (scCtx && rf.scatterData) {
        const tp = rf.scatterData.filter(d => d.a === 1 && d.p === 1);
        const tn = rf.scatterData.filter(d => d.a === 0 && d.p === 0);
        const fp = rf.scatterData.filter(d => d.a === 0 && d.p === 1);
        const fn = rf.scatterData.filter(d => d.a === 1 && d.p === 0);
        new Chart(scCtx, {
            type: 'scatter',
            data: {
                datasets: [
                    { label: 'True Negative', data: tn.map(d => ({x:d.x, y:d.y})), backgroundColor: 'rgba(105,240,174,0.5)', pointRadius: 4 },
                    { label: 'True Positive', data: tp.map(d => ({x:d.x, y:d.y})), backgroundColor: 'rgba(0,229,255,0.8)', pointRadius: 6 },
                    { label: 'False Positive', data: fp.map(d => ({x:d.x, y:d.y})), backgroundColor: 'rgba(255,82,82,0.8)', pointRadius: 6, pointStyle: 'crossRot' },
                    { label: 'False Negative', data: fn.map(d => ({x:d.x, y:d.y})), backgroundColor: 'rgba(255,171,64,0.8)', pointRadius: 6, pointStyle: 'crossRot' },
                ],
            },
            options: {
                responsive: true,
                scales: {
                    x: { title: { display: true, text: 'Income' } },
                    y: { title: { display: true, text: 'Total Spending (MntTotal)' } },
                },
            },
        });
    }

    // DT vs RF Comparison bar
    const compCtx = document.getElementById('rfVsDtChart');
    if (compCtx) {
        new Chart(compCtx, {
            type: 'bar',
            data: {
                labels: ['Accuracy', 'Precision', 'Recall', 'F1-Score'],
                datasets: [
                    { label: 'Decision Tree', data: [73.2, 32.4, 70.1, 44.3], backgroundColor: 'rgba(255,171,64,0.7)', borderRadius: 6 },
                    { label: 'Random Forest', data: [84.6, 49.4, 59.7, 54.1], backgroundColor: 'rgba(105,240,174,0.7)', borderRadius: 6 },
                ],
            },
            options: {
                responsive: true,
                scales: { y: { beginAtZero: true, max: 100 } },
            },
        });
    }
}

function renderModelComparison() {
    const comp = DATA.comparison;
    if (comp.accuracies.length === 0) return;

    const ctx = document.getElementById('modelCompChart');
    if (ctx) {
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: comp.models,
                datasets: [{
                    label: 'Accuracy %',
                    data: comp.accuracies.map(a => a * 100),
                    backgroundColor: ['rgba(0,229,255,0.7)', 'rgba(124,77,255,0.7)', 'rgba(105,240,174,0.7)'],
                    borderRadius: 8,
                }],
            },
            options: {
                responsive: true,
                scales: { y: { beginAtZero: true, max: 100 } },
            },
        });
    }
}

// ===== Initialize All Charts =====
function initCharts() {
    renderDataPreview();
    renderMissingValuesChart();
    renderIncomeDistChart();
    renderLRResults();
    renderDTResults();
    renderKMeansResults();
    renderHCResults();
    renderPCAResults();
    renderRFResults();
    renderModelComparison();
}

document.addEventListener('DOMContentLoaded', initCharts);
