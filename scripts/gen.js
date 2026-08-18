const fs = require('fs');
const { runSql } = require('./sql_runner');
const path = require('path');

const files = process.argv.slice(2);

for (const file of files) {
    const content = fs.readFileSync(file, 'utf8');
    
    // Replace {{{RUN_SQL: ... }}} with the output of runSql
    // Also handle options like {{{RUN_SQL_SKIP: ... }}} and {{{RUN_SQL_NOTX: ... }}}
    const newContent = content.replace(/\{\{\{RUN_SQL_SKIP:(.*?)\}\}\}/gs, (match, sql) => {
        return runSql(sql, { skip: true });
    }).replace(/\{\{\{RUN_SQL_NOTX:(.*?)\}\}\}/gs, (match, sql) => {
        return runSql(sql, { skip: true, singleTx: false });
    }).replace(/\{\{\{RUN_SQL:(.*?)\}\}\}/gs, (match, sql) => {
        return runSql(sql);
    });

    const basename = path.basename(file, '.txt');
    const outPath = `./01-esaslar/${basename}.md`;
    fs.writeFileSync(outPath, newContent);
    console.log(`${outPath} generated.`);
}
