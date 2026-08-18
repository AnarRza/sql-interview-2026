const { execSync } = require('child_process');
const fs = require('fs');

function runSql(sql, opts = {}) {
    const skip = opts.skip ? '-- audit:skip\n' : '';
    let output = '';
    let isError = false;
    try {
        const cmd = `docker exec -i sqledu-pg16 psql -U sqledu -d shopdb -v ON_ERROR_STOP=1 ${opts.singleTx ? '--single-transaction' : ''}`;
        output = execSync(cmd, { input: sql, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] });
    } catch (err) {
        output = err.stderr || err.stdout || err.message;
        isError = true;
    }
    
    // limit lines if requested (pseudo-logic for 12 lines limit)
    let lines = output.trim().split('\n');
    let extra = '';
    if (lines.length > 12 && !opts.noLimit) {
        // Find the `(N rows)` line
        let rowsLine = lines.find(l => l.match(/^\(\d+ rows\)$/));
        let numRowsMatch = rowsLine ? rowsLine.match(/^\((\d+) rows\)$/) : null;
        if (numRowsMatch) {
            let total = parseInt(numRowsMatch[1], 10);
            if (total > 10) {
                // we should have added LIMIT 10 in the sql directly instead.
                // so we expect the SQL to already have LIMIT 10.
            }
        }
    }
    
    return `\`\`\`sql
${skip}${sql.trim()}
\`\`\`

**Nəticə:**
\`\`\`text
${output.trim()}
\`\`\`
`;
}

module.exports = { runSql };
