-- Reverses 0016_v4_jobs. Queued and dead jobs are lost: drain the queue first (Admin → Jobs).
DROP TABLE IF EXISTS "jobs";
