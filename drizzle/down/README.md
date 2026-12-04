# Down migrations

`drizzle/` holds forward migrations, applied in order from `meta/_journal.json`. Each migration from V4 onwards has
a reverse script here with the same tag. `npm run db:rollback` reverses the latest applied migration: it runs the
reverse script and removes the migration's row from `drizzle.__drizzle_migrations` in one transaction, so a later
`npm run db:migrate` applies it again.

Before rolling back in production: take a backup, stop the web and worker processes (they migrate on start unless
`MODVERSE_AUTO_MIGRATE=false`), and deploy the previous application version afterwards. Migrations 0000–0015 predate
this convention; reversing them means restoring a backup.
