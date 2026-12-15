CREATE TABLE IF NOT EXISTS channels(
    channel_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    handle text NOT NULL UNIQUE,
    email text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS videos(
    video_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title text NOT NULL,
    description text,
    duration_sec INTEGER CHECK ( duration_sec > 0),
    slug text NOT NULL UNIQUE CHECK (length(slug) BETWEEN 1 AND 50),
    channel_id INTEGER NOT NULL REFERENCES channels(channel_id)
        ON DELETE CASCADE
);
DROP TABLE comments;
CREATE TABLE IF NOT EXISTS comments(
    comment_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    channel_id INTEGER REFERENCES channels(channel_id)
        ON DELETE SET NULL,
    video_id INTEGER NOT NULL REFERENCES videos(video_id)
        ON DELETE CASCADE,
    reply_to INTEGER REFERENCES comments(comment_id)
        ON DELETE CASCADE,
    body TEXT NOT NULL,
    created_at timestamptz NOT NULL DEFAULT NOW(),
    UNIQUE (channel_id, video_id, created_at)
);
    


