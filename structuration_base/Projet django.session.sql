DROP SCHEMA public CASCADE;
CREATE SCHEMA public;

CREATE TABLE collaborateur (
    id SERIAL PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    nom_prenom TEXT
);

CREATE TABLE dossier (
    id SERIAL PRIMARY KEY,
    level1 TEXT,
    level2 TEXT,
    level3 TEXT,
    level4 TEXT,
    level5 TEXT,
    level6 TEXT,
    UNIQUE(level1, level2, level3, level4, level5, level6)
);

CREATE TABLE mail (
    id TEXT PRIMARY KEY,
    contenu TEXT,
    date TIMESTAMP,
    id_dossier int not null,
    FOREIGN KEY (id_dossier) REFERENCES dossier(id) ON DELETE SET NULL,
    objet TEXT

);

CREATE TABLE echange (
    id SERIAL PRIMARY KEY,
    id_mail TEXT not null,
    id_envoyeur int not null,
    id_recepteur int not null,
    FOREIGN KEY (id_mail) REFERENCES mail(id) ON DELETE CASCADE,
    FOREIGN KEY (id_envoyeur) REFERENCES collaborateur(id),
    FOREIGN KEY (id_recepteur) REFERENCES collaborateur(id)
);

CREATE TABLE reponse (
    id SERIAL PRIMARY KEY,
    id_mail TEXT not null,
    id_reponse TEXT not null,
    FOREIGN KEY (id_mail) REFERENCES mail(id) ON DELETE CASCADE,
    FOREIGN KEY (id_reponse) REFERENCES mail(id) ON DELETE CASCADE
);

CREATE TABLE copie (
    id SERIAL PRIMARY KEY,
    id_email TEXT not null,
    id_cc int not null,
    id_bcc int not null,
    FOREIGN KEY (id_email) REFERENCES mail(id) ON DELETE CASCADE,
    FOREIGN KEY (id_cc) REFERENCES collaborateur(id),
    FOREIGN KEY (id_bcc) REFERENCES collaborateur(id)
    
);


ALTER TABLE copie
ALTER COLUMN id_cc DROP NOT NULL;

ALTER TABLE copie
ALTER COLUMN id_bcc DROP NOT NULL;

ALTER TABLE copie
ADD CONSTRAINT check_cc_bcc_not_both_null
CHECK (id_cc IS NOT NULL OR id_bcc IS NOT NULL);

CREATE INDEX idx_mail_id_thread ON mail(id);
CREATE INDEX idx_mail_date ON mail(date);

CREATE INDEX idx_collab_email ON collaborateur(email);
CREATE INDEX idx_collab_email ON collaborateur(id);


CREATE INDEX idx_echange_mail ON echange(id_mail);
CREATE INDEX idx_echange_envoyeur ON echange(id_envoyeur);
CREATE INDEX idx_echange_recepteur ON echange(id_recepteur);


CREATE INDEX idx_reponse_mail ON reponse(id_mail);
CREATE INDEX idx_reponse_reponse ON reponse(id_reponse);

CREATE INDEX idx_copie_echange ON copie(id_email);
CREATE INDEX idx_copie_cc ON copie(id_cc);
CREATE INDEX idx_copie_bcc ON copie(id_bcc);


SELECT * FROM mail LIMIT 10000;
SELECT * FROM collaborateur LIMIT 1000;
SELECT * FROM dossier LIMIT 1000;
SELECT * FROM echange LIMIT 10;
SELECT * FROM reponse LIMIT 10;
SELECT * FROM copie where id_bcc IS NOT NULL;





SELECT COUNT(*) FROM mail;
SELECT COUNT(*) FROM collaborateur;
SELECT COUNT(*) FROM dossier;
SELECT COUNT(*) FROM echange;
SELECT COUNT(*) FROM reponse;
SELECT COUNT(*) FROM copie;



SELECT id
FROM mail
WHERE date::date = '1900-01-01'
LIMIT 100;

UPDATE mail
SET date = '2000-10-25 08:23:00'
WHERE id IN (
    '<866202.1075857526005.JavaMail.evans@thyme>_1',
    '<14168358.1075857535658.JavaMail.evans@thyme>_1',
    '<2907245.1075857564415.JavaMail.evans@thyme>_1'
);

SELECT COUNT(*) 
FROM mail
WHERE date = '1900-01-01';




WITH RECURSIVE thread AS (

    -- point de départ (mail initial)
    SELECT 
        m.id,
        m.objet,
        m.date,
        0 AS niveau
    FROM mail m
    WHERE m.id = '<29300756.1075853024176.JavaMail.evans@thyme>_0'

    UNION ALL

    -- récupérer les réponses
    SELECT 
        m.id,
        m.objet,
        m.date,
        t.niveau + 1
    FROM reponse r
    JOIN mail m ON r.id_mail = m.id
    JOIN thread t ON r.id_reponse = t.id
)

SELECT *
FROM thread
ORDER BY niveau, date desc;



SELECT id, email
FROM collaborateur
WHERE email IN (
    'henry.emery@painewebber.com',
    '.taylor@enron.com'
);


UPDATE echange
SET id_envoyeur = (
    SELECT id FROM collaborateur WHERE email = '.taylor@enron.com'
)
WHERE id_mail = '<21300941.1075858608783.JavaMail.evans@thyme>_0';


INSERT INTO echange (id_mail, id_envoyeur, id_recepteur)
VALUES (
    '<21300941.1075858608783.JavaMail.evans@thyme>_0',
    (SELECT id FROM collaborateur WHERE email = '.taylor@enron.com'),
    (SELECT id FROM collaborateur WHERE email = 'holly.keiser@enron.com')
);


UPDATE echange
SET id_envoyeur = (
    SELECT id FROM collaborateur WHERE email = 'henry.emery@painewebber.com'
)
WHERE id_mail = '<24116923.1075859790784.JavaMail.evans@thyme>_0';

CREATE INDEX idx_mail_search ON mail USING GIN(search_vector);

/*

ALTER TABLE mail ADD COLUMN search_vector tsvector;

UPDATE mail
SET search_vector =
    setweight(
        to_tsvector('english', coalesce(objet,'')),
        'A'
    ) ||
    setweight(
        to_tsvector(
            'english',
            LEFT(
                regexp_replace(
                    coalesce(contenu,''),
                    '[^a-zA-Z0-9 ]',
                    ' ',
                    'g'
                ),
                50000
            )
        ),
        'B'
    );
*/


SELECT DISTINCT r.id_reponse
    FROM reponse r
    WHERE r.id_reponse IS NOT NULL
    AND r.id_reponse <> ''
    ORDER BY r.id_reponse
    LIMIT 50;