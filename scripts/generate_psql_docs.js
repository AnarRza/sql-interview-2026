const { execSync } = require('child_process');
const fs = require('fs');

function runSql(cmd) {
    try {
        return execSync(`docker exec sqledu-pg16 psql -U sqledu -d shopdb -c "${cmd}"`, {encoding: 'utf-8'}).trim();
    } catch(e) {
        return e.stdout ? e.stdout.toString().trim() : e.message;
    }
}

function runMeta(meta) {
    try {
        let cmd = `echo ${meta} | docker exec -i sqledu-pg16 psql -U sqledu -d shopdb`;
        let out = execSync(cmd, {encoding: 'utf-8'}).trim();
        // Remove trailing prompts or extra newlines if needed
        return out;
    } catch(e) {
        return e.stdout ? e.stdout.toString().trim() : e.message;
    }
}

let doc = `# psql Komanda Sətri Aləti və Meta-Əmrlər\n\n`;
doc += `\`psql\` PostgreSQL-in rəsmi komanda sətri (CLI) interfeysidir. Bu faylda ən çox istifadə olunan meta-əmrlər (backslash commands) və komanda sətri bayraqları (flags) göstərilmişdir.\n\n`;
doc += `Bütün nümunələr \`shopdb\` verilənlər bazası üzərində real icra edilmişdir.\n\n`;

const metas = [
    {cmd: '\\l', desc: 'Serverdəki bütün verilənlər bazalarını (databases) siyahıya alır.'},
    {cmd: '\\c shopdb', desc: 'Başqa verilənlər bazasına qoşulur (məsələn, shopdb).'},
    {cmd: '\\dt', desc: 'Mövcud verilənlər bazasındakı bütün cədvəlləri siyahıya alır.'},
    {cmd: '\\dt+', desc: 'Cədvəlləri əlavə məlumatlarla (ölçü və təsvir) birlikdə göstərir.'},
    {cmd: '\\d customers', desc: 'Xüsusi bir cədvəlin (customers) strukturunu, sütunlarını və tiplərini göstərir.'},
    {cmd: '\\d+ customers', desc: 'Cədvəlin strukturunu əlavə detallarla (storage, stats target, description) göstərir.'},
    {cmd: '\\di', desc: 'Verilənlər bazasındakı bütün indeksləri siyahıya alır.'},
    {cmd: '\\dv', desc: 'Verilənlər bazasındakı bütün view-ları siyahıya alır.'},
    {cmd: '\\df', desc: 'Bütün funksiyaları siyahıya alır.'},
    {cmd: '\\du', desc: 'Bütün rolları (istifadəçiləri) siyahıya alır.'},
    {cmd: '\\dn', desc: 'Bütün sxemləri (schemas) siyahıya alır.'},
    {cmd: '\\x', desc: 'Nəticə cədvəllərinin sətir/sütun göstərilmə formatını genişləndirilmiş formata (expanded mode) çevirir (On/Off).'},
    {cmd: '\\timing', desc: 'Sorğuların icra müddətini göstərməyi aktivləşdirir/deaktivləşdirir (On/Off).'},
    {cmd: '\\conninfo', desc: 'Hazırkı bağlantı haqqında məlumat verir (istifadəçi, baza, port).'},
    {cmd: '\\encoding', desc: 'Müştəri tərəfinin kodlaşdırmasını (encoding) göstərir və ya dəyişir.'}
];

doc += `## 1. Meta-Əmrlər\n\n`;

for(let m of metas) {
    doc += `### \`${m.cmd}\`\n`;
    doc += `${m.desc}\n\n`;
    doc += `\`\`\`text\n`;
    let out = runMeta(m.cmd);
    if(m.cmd === '\\l' || m.cmd === '\\df') {
        // Truncate long outputs
        let lines = out.split('\n');
        if(lines.length > 15) {
            out = lines.slice(0, 15).join('\n') + '\n... (çıxış çox uzun olduğu üçün kəsildi)';
        }
    }
    doc += out + `\n\`\`\`\n\n`;
}

// Special ones requiring descriptions without easy terminal captures
doc += `### Digər Faydalı Meta-Əmrlər\n\n`;

const manual_metas = [
    {cmd: '\\?', desc: 'Bütün psql meta-əmrlərinin siyahısını və qısa izahını göstərir.'},
    {cmd: '\\h SELECT', desc: 'Müəyyən bir SQL əmri (məsələn, SELECT) haqqında sintaksis köməyi göstərir.'},
    {cmd: '\\i script.sql', desc: 'Fayldan SQL sorğularını oxuyur və icra edir.'},
    {cmd: '\\o output.txt', desc: 'Nəticələri ekrana yox, göstərilən fayla yazır.'},
    {cmd: '\\e', desc: 'Sonuncu sorğunu və ya göstərilən faylı xarici mətn redaktorunda (vim, nano və s.) açır.'},
    {cmd: '\\copy', desc: 'Kliyent maşınındakı fayllarla verilənlər bazası arasında məlumat (məsələn, CSV) transferini həyata keçirir (server maşınındakı COPY-dən fərqli olaraq psql üzərindən işləyir).'},
    {cmd: '\\g', desc: 'Sonuncu icra edilmiş sorğunu təkrar icra edir.'},
    {cmd: '\\s', desc: 'Komanda tarixçəsini göstərir (və ya fayla yazır).'},
    {cmd: '\\q', desc: 'psql-dən çıxır.'},
    {cmd: '\\set', desc: 'psql daxili dəyişənlərini təyin edir və ya göstərir.'},
    {cmd: '\\pset', desc: 'Çıxışın (cədvəllərin) formatlanma seçimlərini dəyişir (border, format, null nümayişi və s.).'},
    {cmd: '\\watch 2', desc: 'Sonuncu sorğunu hər 2 saniyədən bir təkrar icra edərək nəticəni yeniləyir.'}
];

for(let m of manual_metas) {
    doc += `#### \`${m.cmd}\`\n${m.desc}\n\n`;
}

doc += `## 2. Komanda Sətri Bayraqları (Flags)\n\n`;
doc += `Aşağıdakı flag-lar ` + '`psql`' + ` əmrini terminaldan çağırarkən istifadə olunur.\n\n`;

const flags = [
    {
        flag: '-c "SELECT COUNT(*) FROM customers"',
        desc: 'psql-ə daxil olmadan yalnız bir sorğunu icra edib çıxır.',
        cmd: 'docker exec sqledu-pg16 psql -U sqledu -d shopdb -c "SELECT COUNT(*) FROM customers"'
    },
    {
        flag: '-f init/03-verify.sql',
        desc: 'Göstərilən fayldakı bütün sorğuları ardıcıl icra edir.',
        cmd: 'docker exec sqledu-pg16 bash -c "echo \\"SELECT 1 AS test;\\" > /test.sql && psql -U sqledu -d shopdb -f /test.sql"'
    },
    {
        flag: '-A (və ya --no-align)',
        desc: 'Cədvəl formatını silir və unaligned rejimdə çap edir (data extraction üçün faydalıdır).',
        cmd: 'docker exec sqledu-pg16 bash -c "psql -U sqledu -d shopdb -A -c \\"SELECT id, name FROM categories LIMIT 3\\""'
    },
    {
        flag: '-t (və ya --tuples-only)',
        desc: 'Sütun başlıqlarını və sətir sayını (məs. (3 rows)) gizlədir, yalnız məlumatı çap edir.',
        cmd: 'docker exec sqledu-pg16 bash -c "psql -U sqledu -d shopdb -t -c \\"SELECT name FROM categories LIMIT 3\\""'
    },
    {
        flag: '-F ","',
        desc: 'Sütunları ayırmaq üçün istifadə ediləcək simvolu (field separator) təyin edir (-A ilə birlikdə istifadə olunur).',
        cmd: 'docker exec sqledu-pg16 bash -c "psql -U sqledu -d shopdb -A -F \\",\\" -c \\"SELECT id, name FROM categories LIMIT 3\\""'
    },
    {
        flag: '--csv',
        desc: 'Nəticəni standart CSV formatında (başlıqlarla birlikdə) çap edir (PostgreSQL 12-dən bəri mövcuddur).',
        cmd: 'docker exec sqledu-pg16 bash -c "psql -U sqledu -d shopdb --csv -c \\"SELECT id, name FROM categories LIMIT 3\\""'
    },
    {
        flag: '-q (və ya --quiet)',
        desc: 'Gərəksiz məlumatları və qarşılama mesajlarını gizlədir, səssiz rejimdə çalışır.',
        cmd: 'docker exec sqledu-pg16 bash -c "psql -U sqledu -d shopdb -q -c \\"SELECT 1 AS test\\""'
    },
    {
        flag: '-v ON_ERROR_STOP=1',
        desc: 'Skript icrası zamanı hər hansı xəta baş verərsə, icranı dərhal dayandırır (default olaraq xəta çap olunur və növbəti sətirə keçilir). Audit skriptlərində çox vacibdir.',
        cmd: 'docker exec sqledu-pg16 bash -c "echo -e \\"SELECT x;\\nSELECT 1;\\" | psql -U sqledu -d shopdb -v ON_ERROR_STOP=1 || echo \\"Xəta baş verdi və dayandı.\\""'
    },
    {
        flag: '--single-transaction',
        desc: 'Bütün skripti tək bir transaction içərisində (BEGIN ... COMMIT) icra edir. Xəta olsa heç nə yadda saxlanılmır (-f ilə bərabər istifadəsi məsləhətdir).',
        cmd: 'docker exec sqledu-pg16 bash -c "echo \\"SELECT 1 AS test;\\" | psql -U sqledu -d shopdb --single-transaction"'
    }
];

for(let f of flags) {
    doc += `### \`${f.flag}\`\n`;
    doc += `${f.desc}\n\n`;
    doc += `\`\`\`text\n`;
    
    let out = "";
    try {
        out = execSync(f.cmd, {encoding: 'utf-8'}).trim();
    } catch(e) {
        out = e.stdout ? e.stdout.toString().trim() : e.message;
    }
    
    doc += out + `\n\`\`\`\n\n`;
}

fs.writeFileSync('00-qurasdirma/02-psql-emrleri.md', doc, 'utf-8');
