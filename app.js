let leagueData = null;
let currentSimulator = null;

const teamLogoMap = {
    "Başakşehir": "Basaksehir.png",
    "Fenerbahçe": "Fenerbahce.png",
    "Trabzonspor": "Trabzon.png",
    "Karagümrük": "Fatih Karagümrük.png"
};

function getLogoPath(teamName) {
    const filename = teamLogoMap[teamName] || `${teamName}.png`;
    return `logos/${filename}`;
}

async function init() {
    setupLeagueSelector();
    await loadLeagueData(document.getElementById('leagueSelector').value);

    const simBtn = document.getElementById('runSimBtn');
    simBtn.innerText = "Simülasyona Başla";
    simBtn.addEventListener('click', runSimulation);
}
// Sorting configuration
let sortConfig = {
    col: null, // column key
    asc: true // ascending flag
};

function initTableSorting() {
    const headers = document.querySelectorAll('#leagueTable th[data-col]');
    headers.forEach(th => {
        th.style.cursor = 'pointer';
        th.addEventListener('click', () => {
            const col = th.dataset.col;
            if (sortConfig.col === col) {
                sortConfig.asc = !sortConfig.asc;
            } else {
                sortConfig.col = col;
                sortConfig.asc = true;
            }
            renderTable();
        });
    });
}

document.addEventListener('DOMContentLoaded', initTableSorting);
function setupLeagueSelector() {
    const selector = document.getElementById('leagueSelector');
    selector.addEventListener('change', async (e) => {
        const filename = e.target.value;
        await loadLeagueData(filename);

        // Reset simulation button
        const simBtn = document.getElementById('runSimBtn');
        simBtn.innerText = "Simülasyona Başla";
    });
}

async function loadLeagueData(filename) {
    try {
        console.log(`Loading ${filename}...`);
        const response = await fetch(filename);
        leagueData = await response.json();

        // Initialize simulator without running matches
        currentSimulator = new Simulator(leagueData);
        renderTable();
        renderTopScorers();
        renderSurpriseResults();
        renderFormTable();
        document.querySelector('#mcLeagueTable tbody').innerHTML = '<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--text-dim);">Simülasyon yapılması bekleniyor...</td></tr>';
        document.querySelector('#mcFormTable tbody').innerHTML = '<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--text-dim);">Simülasyon yapılması bekleniyor...</td></tr>';
        console.log("Data loaded and UI reset.");
    } catch (err) {
        console.error("Data load error:", err);
        alert("Ligi yüklerken hata oluştu!");
    }
}

function runSimulation() {
    if (!leagueData) return;

    // Run simulation
    currentSimulator = new Simulator(leagueData);
    currentSimulator.simulateAll();

    renderTable();
    renderTopScorers();
    renderSurpriseResults();
    renderFormTable();

    document.getElementById('runSimBtn').innerText = "Yeniden Simüle Et";
}

// Monte Carlo Logic Hook
document.addEventListener('DOMContentLoaded', () => {
    const mcBtn = document.getElementById('runMonteCarloBtn');
    if (mcBtn) {
        mcBtn.addEventListener('click', () => {
            if (!leagueData) return;

            const iterSelect = document.getElementById('mcIterationsSelect');
            const iterations = iterSelect ? parseInt(iterSelect.value) : 1000;
            const formattedIters = iterations.toLocaleString('tr-TR');

            // Show loading state
            mcBtn.innerText = "Yükleniyor...";
            mcBtn.disabled = true;
            document.querySelector('#mcLeagueTable tbody').innerHTML = `<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--accent-primary); font-weight: bold; font-size: 1.1rem;">${formattedIters} ihtimal hesaplanıyor, lütfen bekleyin...</td></tr>`;
            document.querySelector('#mcFormTable tbody').innerHTML = `<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--accent-primary); font-weight: bold; font-size: 1.1rem;">${formattedIters} ihtimal hesaplanıyor, lütfen bekleyin...</td></tr>`;

            // Use timeout to allow UI to update to "Hesaplanıyor..." before blocking main thread
            setTimeout(() => {
                // We create a fresh simulator strictly for Monte Carlo to avoid cross-pollution
                const mcSimulator = new Simulator(leagueData);
                mcSimulator.simulateMonteCarlo(iterations);

                renderMonteCarloTable(mcSimulator);
                renderMcFormTable(mcSimulator);

                mcBtn.innerText = "Simüle Et";
                mcBtn.disabled = false;
            }, 50);
        });
    }
});

function renderMonteCarloTable(mcSim) {
    const tableBody = document.querySelector('#mcLeagueTable tbody');
    const tableData = mcSim.getSortedTable();

    tableBody.innerHTML = '';

    tableData.forEach((team, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${index + 1}</td>
            <td class="team-cell">
                <img src="${getLogoPath(team.name)}" class="team-logo" onerror="this.style.display='none'">
                <span class="team-name">${team.name}</span>
            </td>
            <td>${team.played}</td>
            <td>${team.won}</td>
            <td>${team.drawn}</td>
            <td>${team.lost}</td>
            <td>${team.gf}</td>
            <td>${team.ga}</td>
            <td>${team.gd}</td>
            <td class="pts">${team.pts}</td>
        `;
        // No click interaction on Monte Carlo rows, just display
        tableBody.appendChild(tr);
    });
}

function renderMcFormTable(mcSim) {
    const tableBody = document.querySelector('#mcFormTable tbody');
    if (!mcSim || mcSim.simulatedResults.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--text-dim); font-size: 0.9rem;">Simülasyon yapılması bekleniyor...</td></tr>';
        return;
    }

    const tableData = mcSim.getFormTable(5);
    tableBody.innerHTML = '';

    tableData.forEach((team, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${index + 1}</td>
            <td class="team-cell">
                <img src="${getLogoPath(team.name)}" class="team-logo" onerror="this.style.display='none'">
                <span class="team-name">${team.name}</span>
            </td>
            <td>${team.played}</td>
            <td>${team.won}</td>
            <td>${team.drawn}</td>
            <td>${team.lost}</td>
            <td>${team.gf}</td>
            <td>${team.ga}</td>
            <td>${team.gd}</td>
            <td class="pts">${team.pts}</td>
        `;

        // Interactive fixture display restricted to MC's generated fixtures
        const teamDataRef = mcSim.teams[team.name];
        if (teamDataRef) {
            tr.addEventListener('click', () => showTeamFixtures(teamDataRef, 5));
        }

        tableBody.appendChild(tr);
    });
}

function renderTopScorers() {
    const scorerList = document.getElementById('topScorerList');
    const topScorers = currentSimulator.getTopScorers(15);

    scorerList.innerHTML = '';

    if (topScorers.length === 0) {
        scorerList.innerHTML = '<div style="padding: 2rem; text-align: center; color: var(--text-dim); font-size: 0.9rem;">Simülasyon yapılması bekleniyor...</div>';
        return;
    }

    topScorers.forEach((scorer, index) => {
        const item = document.createElement('div');
        item.className = 'scorer-item';

        item.innerHTML = `
            <div class="scorer-rank">${index + 1}</div>
            <div class="scorer-info">
                <span class="scorer-name">${scorer.name}</span>
                <span class="scorer-team">
                    <img src="${getLogoPath(scorer.team)}" class="tiny-logo" onerror="this.style.display='none'">
                    ${scorer.team}
                </span>
            </div>
            <div class="scorer-goals">${scorer.goals}</div>
        `;
        scorerList.appendChild(item);
    });
}

function renderSurpriseResults() {
    const list = document.getElementById('surpriseList');
    const surprises = currentSimulator.getSurprisingResults(10);

    list.innerHTML = '';

    if (!currentSimulator.simulatedResults.length) {
        list.innerHTML = '<div style="padding: 2rem; text-align: center; color: var(--text-dim); font-size: 0.9rem;">Simülasyon yapılması bekleniyor...</div>';
        return;
    }

    surprises.forEach(res => {
        const item = document.createElement('div');
        item.className = 'surprise-item';

        item.innerHTML = `
            <div class="surprise-match">
                <div class="surprise-teams">
                    ${res.home} vs ${res.away}
                </div>
                <div class="surprise-score">${res.simulated_score}</div>
            </div>
            <div class="surprise-details">
                <div class="surprise-actual text-dim">Gerçek: ${res.actual_score}</div>
                <div class="shock-badge">Şok: ${res.shockFactor}</div>
            </div>
        `;

        item.addEventListener('click', () => showMatchDetail(res, res.home));
        list.appendChild(item);
    });
}

function renderTable() {
    const tableBody = document.querySelector('#leagueTable tbody');
    const tableData = currentSimulator.getSortedTable();

    tableBody.innerHTML = '';

    tableData.forEach((team, index) => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${index + 1}</td>
            <td class="team-cell">
                <img src="${getLogoPath(team.name)}" class="team-logo" onerror="this.style.display='none'">
                <span class="team-name">${team.name}</span>
            </td>
            <td>${team.played}</td>
            <td>${team.won}</td>
            <td>${team.drawn}</td>
            <td>${team.lost}</td>
            <td>${team.gf}</td>
            <td>${team.ga}</td>
            <td>${team.gd}</td>
            <td class="pts">${team.pts}</td>
        `;
        tr.addEventListener('click', () => showTeamFixtures(team));
        tableBody.appendChild(tr);
    });
}

function renderFormTable() {
    const tableBody = document.querySelector('#formTable tbody');
    if (!currentSimulator || currentSimulator.simulatedResults.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="10" style="text-align: center; padding: 2rem; color: var(--text-dim); font-size: 0.9rem;">Simülasyon yapılması bekleniyor...</td></tr>';
        return;
    }

    const tableData = currentSimulator.getFormTable(5);
    tableBody.innerHTML = '';

    tableData.forEach((team, index) => {
        const tr = document.createElement('tr');

        // Add a subtle class for top and bottom teams for visual flair if needed later, but keeping basic for now:
        tr.innerHTML = `
            <td>${index + 1}</td>
            <td class="team-cell">
                <img src="${getLogoPath(team.name)}" class="team-logo" onerror="this.style.display='none'">
                <span class="team-name">${team.name}</span>
            </td>
            <td>${team.played}</td>
            <td>${team.won}</td>
            <td>${team.drawn}</td>
            <td>${team.lost}</td>
            <td>${team.gf}</td>
            <td>${team.ga}</td>
            <td>${team.gd}</td>
            <td class="pts">${team.pts}</td>
        `;

        // Let's also make them clickable to view fixtures just like the main table
        const teamDataRef = currentSimulator.teams[team.name];
        if (teamDataRef) {
            tr.addEventListener('click', () => showTeamFixtures(teamDataRef, 5));
        }

        tableBody.appendChild(tr);
    });
}

function showTeamFixtures(team, limit = null) {
    const fixtureList = document.getElementById('fixtureList');
    const title = document.getElementById('teamFixtureTitle');

    if (limit) {
        title.innerText = `${team.name} - Son ${limit} Maç`;
    } else {
        title.innerText = `${team.name} - Simüle Sonuçlar`;
    }

    fixtureList.innerHTML = '';

    let fixturesToShow = team.fixtures;

    if (limit) {
        // Sort by match_id descending
        const sorted = [...team.fixtures].sort((a, b) => {
            const idA = parseInt(a.match_id) || a.match_id;
            const idB = parseInt(b.match_id) || b.match_id;
            if (idA > idB) return -1;
            if (idA < idB) return 1;
            return 0;
        });
        fixturesToShow = sorted.slice(0, limit);
        // Reverse back to show them in chronological order
        fixturesToShow.reverse();
    }

    fixturesToShow.forEach((fix, index) => {
        const item = document.createElement('div');
        item.className = 'fixture-item clickable';

        const opponentDisp = fix.isHome ? `vs ${fix.opponent}` : `@ ${fix.opponent}`;

        // Determine result-based color
        const scores = fix.score.split('-').map(s => parseInt(s.trim()));
        let resultClass = '';
        if (scores.length === 2) {
            const homeScore = scores[0];
            const awayScore = scores[1];
            const teamScore = fix.isHome ? homeScore : awayScore;
            const oppScore = fix.isHome ? awayScore : homeScore;

            if (teamScore > oppScore) resultClass = 'win-score';
            else if (teamScore < oppScore) resultClass = 'loss-score';
            else resultClass = 'draw-score';
        }

        item.innerHTML = `
            <div class="fix-info">
                <div class="opp-row">
                    <img src="${getLogoPath(fix.opponent)}" class="tiny-logo" onerror="this.style.display='none'">
                    <div class="opp-name">${opponentDisp}</div>
                </div>
                <div class="actual-score">Orijinal: ${fix.actual_score}</div>
            </div>
            <div class="fixture-score ${resultClass}">
                ${fix.score}
            </div>
            <div style="width: 40px;"></div> <!-- Space for the arrow -->
        `;

        item.addEventListener('click', () => showMatchDetail(fix, team.name));
        fixtureList.appendChild(item);
    });

    toggleFixture(true);
}

function showMatchDetail(fixture, teamName) {
    const mdWindow = document.getElementById('matchDetailWindow');
    const shotList = document.getElementById('shotList');

    // Handle both fixture objects (from team stats) and raw match results
    const isHome = fixture.isHome !== undefined ? fixture.isHome : (fixture.home === teamName);
    const homeName = isHome ? teamName : (fixture.home || fixture.opponent);
    const awayName = isHome ? (fixture.away || fixture.opponent) : teamName;
    const scoreText = fixture.score || fixture.simulated_score;

    // Set score banner
    document.getElementById('mdHomeTeam').innerHTML = `
        <img src="${getLogoPath(homeName)}" class="banner-logo" onerror="this.style.display='none'">
        <div>${homeName}</div>
    `;
    document.getElementById('mdAwayTeam').innerHTML = `
        <img src="${getLogoPath(awayName)}" class="banner-logo" onerror="this.style.display='none'">
        <div>${awayName}</div>
    `;
    document.getElementById('mdScore').innerText = scoreText;

    shotList.innerHTML = '';

    fixture.shots.forEach((shot, index) => {
        const item = document.createElement('div');
        item.className = 'shot-item';

        const isSimGoal = shot.simulatedGoal;
        let resultClass = isSimGoal ? 'result-goal' : 'result-miss';
        let resultText = isSimGoal ? '⚽ GOL' : '❌ Kaçtı';

        if (shot.isIgnored) {
            resultClass = 'result-ignored';
            resultText = '➖ Geçersiz';
        }

        // Check if it was a goal in actual match
        const isActualGoal = shot.result === 'Goal';
        const actualTag = isActualGoal ? '<span class="actual-tag">Gerçek Gol</span>' : '';

        item.innerHTML = `
            <div class="shot-min">${shot.minute_str}'</div>
            <div class="shot-player">
                ${shot.player} ${actualTag}
                <div style="font-size: 0.7rem; color: var(--text-dim)">${shot.team} - ${shot.situation}</div>
            </div>
            <div class="shot-prob">Olasılık: %${(shot.prob * 100).toFixed(1)}</div>
            <div class="shot-result ${resultClass}">
                ${resultText}
                <button class="retry-shot-btn" onclick="retryShot('${fixture.match_id}', ${index}, '${teamName}')" title="Pozisyonu Tekrar Dene">🔄</button>
            </div>
        `;
        shotList.appendChild(item);
    });

    toggleMatchDetail(true);
}

function toggleFixture(show) {
    const fw = document.getElementById('fixtureWindow');
    const backdrop = document.getElementById('modalBackdrop');
    if (show) {
        fw.classList.remove('hidden');
        backdrop.classList.remove('hidden');
    } else {
        fw.classList.add('hidden');
        // Only hide backdrop if match detail is also hidden
        if (document.getElementById('matchDetailWindow').classList.contains('hidden')) {
            backdrop.classList.add('hidden');
        }
    }
}

function toggleMatchDetail(show) {
    const md = document.getElementById('matchDetailWindow');
    const backdrop = document.getElementById('modalBackdrop');
    if (show) {
        md.classList.remove('hidden');
        backdrop.classList.remove('hidden');
    } else {
        md.classList.add('hidden');
        // If we close match detail but fixture is still open, keep backdrop
        if (document.getElementById('fixtureWindow').classList.contains('hidden')) {
            backdrop.classList.add('hidden');
        }
    }
}

function closeAllModals() {
    toggleFixture(false);
    toggleMatchDetail(false);
    document.getElementById('modalBackdrop').classList.add('hidden');
}

function retryShot(matchId, shotIndex, activeTeamName) {
    const match = currentSimulator.simulatedResults.find(m => m.match_id === matchId);
    if (!match) return;

    const shot = match.shots[shotIndex];
    if (!shot) return;

    // Re-simulate this single shot
    const isGoal = Math.random() < shot.prob;
    shot.simulatedGoal = isGoal;

    // Re-evaluate 'isIgnored' based on chronological 'simulatedGoal' within minute-groups
    const groupedShots = {};
    match.shots.forEach(s => {
        const key = `${s.minute}_${s.team}`;
        if (!groupedShots[key]) groupedShots[key] = [];
        groupedShots[key].push(s);
    });

    Object.values(groupedShots).forEach(group => {
        let groupGoalScored = false;
        group.forEach(s => {
            if (!groupGoalScored) {
                if (s.simulatedGoal) {
                    groupGoalScored = true;
                }
                s.isIgnored = false;
            } else {
                s.isIgnored = true;
            }
        });
    });

    // Recalculate match score based only on non-ignored goals
    let hGoals = 0;
    let aGoals = 0;
    match.shots.forEach(s => {
        if (s.simulatedGoal && !s.isIgnored) {
            const isHomeShot = match.home_id ? (String(s.team_id) === String(match.home_id)) : currentSimulator.areTeamsMatching(s.team, match.home);
            const actuallyHomeGoal = s.isOwnGoal ? !isHomeShot : isHomeShot;
            if (actuallyHomeGoal) hGoals++; else aGoals++;
        }
    });

    match.home_goals = hGoals;
    match.away_goals = aGoals;
    match.simulated_score = `${hGoals}-${aGoals}`;

    // Recalculate entire league state
    currentSimulator.recalculateState();

    // Refresh UI components
    renderTable();
    renderTopScorers();
    renderSurpriseResults();
    renderFormTable();

    // Refresh fixture list if open
    const team = currentSimulator.teams[activeTeamName];
    if (team) {
        showTeamFixtures(team);
    }

    // Refresh current match detail
    showMatchDetail(match, activeTeamName);
}

// Global functions for simplicity in HTML
window.toggleFixture = toggleFixture;
window.toggleMatchDetail = toggleMatchDetail;
window.closeAllModals = closeAllModals;

// Start the app
window.onload = init;
