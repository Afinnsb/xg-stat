const fs = require('fs');

const areTeamsMatching = (team1, team2) => {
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

const data = JSON.parse(fs.readFileSync('shots_premier.json', 'utf8'));

let matchFails = 0;

data.forEach(m => {
    if (!m.shots || m.shots.length === 0) return;

    // Find all unique teams in shots
    const shotTeams = [...new Set(m.shots.map(s => s.team))];

    // Check if both home and away match something
    let homeMatched = false;
    let awayMatched = false;

    shotTeams.forEach(t => {
        if (areTeamsMatching(t, m.home)) homeMatched = true;
        if (areTeamsMatching(t, m.away)) awayMatched = true;
    });

    if (!homeMatched && shotTeams.length > 0) {
        console.log(`Mismatch HOME: ${m.home} not found in [${shotTeams.join(', ')}]`);
        matchFails++;
    }
    if (!awayMatched && shotTeams.length > 0) {
        console.log(`Mismatch AWAY: ${m.away} not found in [${shotTeams.join(', ')}]`);
        matchFails++;
    }
});

console.log(`Total mismatch instances: ${matchFails}`);
