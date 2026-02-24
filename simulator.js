/**
 * xG-based Match Simulator Engine
 * Logic: For each shot, goal if random(0, 1) < (xG + xGOT) / 2
 */

class Simulator {
    constructor(matchesData) {
        this.matches = matchesData;
        this.teams = {};
        this.playerStats = {}; // Track player goals
        this.simulatedResults = [];

        // Takım isimlerindeki ufak farklılıkları tolere etmek için
        this.areTeamsMatching = (team1, team2) => {
            if (!team1 || !team2) return false;

            const teamAliases = {
                "wolves": "wolverhampton",
                "nottm": "nottingham",
                "manunited": "manchesterunited",
                "mancity": "manchestercity"
            };

            let t1 = team1.toLocaleLowerCase('tr-TR').replace(/\s+/g, '');
            let t2 = team2.toLocaleLowerCase('tr-TR').replace(/\s+/g, '');

            // Apply aliases
            for (const [alias, full] of Object.entries(teamAliases)) {
                if (t1.includes(alias)) t1 = t1.replace(alias, full);
                if (t2.includes(alias)) t2 = t2.replace(alias, full);
            }

            return t1.includes(t2) || t2.includes(t1);
        };

        this.initializeTeams();
    }

    initializeTeams() {
        const teamSet = new Set();
        this.matches.forEach(m => {
            teamSet.add(m.home);
            teamSet.add(m.away);
        });

        teamSet.forEach(teamName => {
            this.teams[teamName] = {
                name: teamName,
                played: 0,
                won: 0,
                drawn: 0,
                lost: 0,
                gf: 0,
                ga: 0,
                gd: 0,
                pts: 0,
                actual_pts: 1, // Will be filled later
                fixtures: []
            };
        });
    }

    simulateAll() {
        this.simulatedResults = this.matches.map(match => {
            const result = this.simulateMatch(match);
            this.updateLeagueTable(result);
            return result;
        });
        return this.simulatedResults;
    }

    // Monte Carlo Simulation: Runs simulateMatch N times, picks most frequent outcome (W/D/L), then most frequent score within that outcome
    simulateMonteCarlo(iterations = 1000) {
        this.simulatedResults = this.matches.map(match => {
            let homeWins = 0;
            let draws = 0;
            let awayWins = 0;
            const outcomeScores = { W: {}, D: {}, L: {} };

            for (let i = 0; i < iterations; i++) {
                const result = this.simulateMatch(match, false); // no player stats accumulation
                const score = result.simulated_score;
                const hG = result.home_goals;
                const aG = result.away_goals;

                if (hG > aG) {
                    homeWins++;
                    outcomeScores.W[score] = (outcomeScores.W[score] || 0) + 1;
                } else if (hG < aG) {
                    awayWins++;
                    outcomeScores.L[score] = (outcomeScores.L[score] || 0) + 1;
                } else {
                    draws++;
                    outcomeScores.D[score] = (outcomeScores.D[score] || 0) + 1;
                }
            }

            // Determine most frequent outcome
            let mostFrequentOutcome = 'D';
            if (homeWins > draws && homeWins >= awayWins) {
                mostFrequentOutcome = 'W';
            } else if (awayWins > draws && awayWins > homeWins) {
                mostFrequentOutcome = 'L';
            } else {
                mostFrequentOutcome = 'D';
            }

            // Within the chosen outcome, find the actual scoreline that occurred the most
            let mostFrequentScore = "";
            let maxCount = -1;
            for (const [score, count] of Object.entries(outcomeScores[mostFrequentOutcome])) {
                if (count > maxCount) {
                    maxCount = count;
                    mostFrequentScore = score;
                }
            }

            // In extreme cases of no samples for an outcome (shouldn't happen with 10k+ sims, but just in case fallback)
            if (!mostFrequentScore) {
                mostFrequentScore = mostFrequentOutcome === 'W' ? '1-0' : mostFrequentOutcome === 'L' ? '0-1' : '0-0';
            }

            // Create a definitive result based on the most frequent score within the most frequent outcome
            const [homeG, awayG] = mostFrequentScore.split('-').map(Number);
            const definitiveResult = {
                match_id: match.match_id,
                home: match.home,
                away: match.away,
                actual_score: match.score,
                simulated_score: mostFrequentScore,
                home_goals: homeG,
                away_goals: awayG,
                shots: [] // Not needed for the Monte Carlo table display
            };

            this.updateLeagueTable(definitiveResult);
            return definitiveResult;
        });

        return this.simulatedResults;
    }

    simulateMatch(match, trackStats = true) {
        let homeGoals = 0;
        let awayGoals = 0;
        const shotDetails = [];

        // Group shots by minute and team to handle compound chances
        const groupedShots = {};
        match.shots.forEach(shot => {
            const key = `${shot.minute}_${shot.team}`;
            if (!groupedShots[key]) groupedShots[key] = [];
            groupedShots[key].push(shot);
        });

        // Iterate through groups
        Object.values(groupedShots).forEach(group => {
            let groupGoalScored = false;

            group.forEach(shot => {
                const xg = parseFloat(shot.xg) || 0;
                const xgot = parseFloat(shot.xgot) || 0;
                const prob = (xg + xgot) / 2;

                let isGoal = false;
                let isIgnored = false;

                if (!groupGoalScored) {
                    isGoal = Math.random() < prob;

                    if (isGoal) {
                        groupGoalScored = true;

                        const isHomeShot = match.home_id ? (String(shot.team_id) === String(match.home_id)) : this.areTeamsMatching(shot.team, match.home);
                        const actuallyHomeGoal = shot.isOwnGoal ? !isHomeShot : isHomeShot;

                        if (actuallyHomeGoal) {
                            homeGoals++;
                        } else {
                            awayGoals++;
                        }

                        // Track goals for non-own goals
                        if (!shot.isOwnGoal && trackStats) {
                            const playerName = shot.player || "Bilinmeyen";
                            const playerTeam = isHomeShot ? match.home : match.away;
                            const playerKey = `${playerName} (${playerTeam})`;

                            if (!this.playerStats[playerKey]) {
                                this.playerStats[playerKey] = {
                                    name: playerName,
                                    team: playerTeam,
                                    goals: 0
                                };
                            }
                            this.playerStats[playerKey].goals++;
                        }
                    }
                } else {
                    // This shot happened after a goal in the same minute, it's ignored
                    isIgnored = true;
                }

                shotDetails.push({
                    ...shot,
                    simulatedGoal: isGoal,
                    prob: prob.toFixed(4),
                    isIgnored: isIgnored
                });
            });
        });

        // Sort shotDetails back to original chronological order (roughly by original array order)
        // assuming initial match.shots was roughly ordered. For strictness, sort by minute.
        shotDetails.sort((a, b) => a.minute - b.minute);

        return {
            match_id: match.match_id,
            home: match.home,
            away: match.away,
            actual_score: match.score,
            simulated_score: `${homeGoals}-${awayGoals}`,
            home_goals: homeGoals,
            away_goals: awayGoals,
            shots: shotDetails
        };
    }

    // Helper to identify team if needed, but bulk_scrape_shots.py already mapped names
    getTeamId(match, teamName) {
        return teamName === match.home ? "home" : "away";
    }

    updateLeagueTable(result) {
        const h = this.teams[result.home];
        const a = this.teams[result.away];

        h.played++;
        a.played++;
        h.gf += result.home_goals;
        h.ga += result.away_goals;
        a.gf += result.away_goals;
        a.ga += result.home_goals;

        if (result.home_goals > result.away_goals) {
            h.won++;
            h.pts += 3;
            a.lost++;
        } else if (result.home_goals < result.away_goals) {
            a.won++;
            a.pts += 3;
            h.lost++;
        } else {
            h.drawn++;
            a.drawn++;
            h.pts += 1;
            a.pts += 1;
        }

        h.gd = h.gf - h.ga;
        a.gd = a.gf - a.ga;

        // Add to fixtures
        const fixture = {
            match_id: result.match_id,
            opponent: result.away,
            isHome: true,
            score: result.simulated_score,
            actual_score: result.actual_score,
            shots: result.shots
        };
        h.fixtures.push(fixture);
        a.fixtures.push({
            ...fixture,
            opponent: result.home,
            isHome: false
        });
    }

    getSortedTable() {
        return Object.values(this.teams).sort((a, b) => {
            if (b.pts !== a.pts) return b.pts - a.pts;
            if (b.gd !== a.gd) return b.gd - a.gd;
            return b.gf - a.gf;
        });
    }

    getFormTable(lastN = 5) {
        const formTeams = {};

        // Initialize empty stats for all teams
        Object.keys(this.teams).forEach(teamName => {
            formTeams[teamName] = {
                name: teamName,
                played: 0,
                won: 0,
                drawn: 0,
                lost: 0,
                gf: 0,
                ga: 0,
                gd: 0,
                pts: 0
            };
        });

        // For each team, sort their fixtures by match_id descending (newest first)
        Object.values(this.teams).forEach(originalTeam => {
            const sortedFixtures = [...originalTeam.fixtures].sort((a, b) => {
                // Parse match_id as int if possible, otherwise string sort
                const idA = parseInt(a.match_id) || a.match_id;
                const idB = parseInt(b.match_id) || b.match_id;
                if (idA > idB) return -1;
                if (idA < idB) return 1;
                return 0;
            });

            // Take the last N fixtures
            const recentFixtures = sortedFixtures.slice(0, lastN);
            const teamStats = formTeams[originalTeam.name];

            recentFixtures.forEach(fix => {
                const [homeGoals, awayGoals] = fix.score.split('-').map(s => parseInt(s.trim()));

                if (!isNaN(homeGoals) && !isNaN(awayGoals)) {
                    const goalsFor = fix.isHome ? homeGoals : awayGoals;
                    const goalsAgainst = fix.isHome ? awayGoals : homeGoals;

                    teamStats.played++;
                    teamStats.gf += goalsFor;
                    teamStats.ga += goalsAgainst;

                    if (goalsFor > goalsAgainst) {
                        teamStats.won++;
                        teamStats.pts += 3;
                    } else if (goalsFor < goalsAgainst) {
                        teamStats.lost++;
                    } else {
                        teamStats.drawn++;
                        teamStats.pts += 1;
                    }
                }
            });

            teamStats.gd = teamStats.gf - teamStats.ga;
        });

        return Object.values(formTeams).sort((a, b) => {
            if (b.pts !== a.pts) return b.pts - a.pts;
            if (b.gd !== a.gd) return b.gd - a.gd;
            return b.gf - a.gf;
        });
    }

    getTopScorers(limit = 10) {
        return Object.values(this.playerStats)
            .sort((a, b) => b.goals - a.goals)
            .slice(0, limit);
    }

    getSurprisingResults(limit = 5) {
        return this.simulatedResults.map(res => {
            const actual = res.actual_score.split('-').map(s => parseInt(s.trim()));
            const sim = [res.home_goals, res.away_goals];

            if (actual.length !== 2) return { ...res, shockFactor: 0 };

            const actualGD = actual[0] - actual[1];
            const simGD = sim[0] - sim[1];

            const actualResult = actualGD > 0 ? 'W' : (actualGD < 0 ? 'L' : 'D');
            const simResult = simGD > 0 ? 'W' : (simGD < 0 ? 'L' : 'D');

            let shockFactor = 0;
            if (actualResult !== simResult) shockFactor += 10;
            shockFactor += Math.abs(actualGD - simGD) * 2;
            shockFactor += Math.abs((actual[0] + actual[1]) - (sim[0] + sim[1]));

            return { ...res, shockFactor };
        })
            .sort((a, b) => b.shockFactor - a.shockFactor)
            .slice(0, limit);
    }

    recalculateState() {
        // Reset all stats
        this.initializeTeams();
        this.playerStats = {};

        // Re-apply all simulated results
        this.simulatedResults.forEach(result => {
            // Update league table
            this.updateLeagueTable(result);

            // Re-fill player stats from shots
            // We only count goals that are NOT ignored
            result.shots.forEach(shot => {
                if (shot.simulatedGoal && !shot.isIgnored) {
                    const isHomeShot = result.home_id ? (String(shot.team_id) === String(result.home_id)) : this.areTeamsMatching(shot.team, result.home);
                    const playerName = shot.player || "Bilinmeyen";
                    const playerTeam = isHomeShot ? result.home : result.away;
                    const playerKey = `${playerName} (${playerTeam})`;

                    if (!this.playerStats[playerKey]) {
                        this.playerStats[playerKey] = {
                            name: playerName,
                            team: playerTeam,
                            goals: 0
                        };
                    }
                    this.playerStats[playerKey].goals++;
                }
            });
        });
    }
}

// Browser context usage:
// const sim = new Simulator(data);
// sim.simulateAll();
// const table = sim.getSortedTable();
