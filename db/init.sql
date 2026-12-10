-- The Wall, day 0. Every confession here is invented. No real names, ever.
CREATE TABLE confessions (
    id        SERIAL PRIMARY KEY,
    body      TEXT NOT NULL,
    hearts    INTEGER NOT NULL DEFAULT 0,
    posted_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO confessions (body, hearts, posted_at) VALUES
    ('Four months in Paris. I still order my baguette by pointing at it.', 41, now() - interval '5 hours'),
    ('I told my mother that I cook every day. I eat at the canteen every day.', 67, now() - interval '4 hours'),
    ('To the person in row 3: your notes are beautiful. I am too shy to say it.', 23, now() - interval '3 hours'),
    ('My password was my birthday. After class 4, it is not.', 12, now() - interval '2 hours'),
    ('I like someone in this class. I will never say who.', 88, now() - interval '1 hour');
