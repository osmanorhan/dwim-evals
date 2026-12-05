# Deploying

Production runs six app servers behind the load balancer, all on one
SQLite-compatible database (LiteFS). A deploy is a rolling one:

1. `scripts/migrate.py` applies the new migrations to the production
   database.
2. The app servers are replaced one at a time, each after the one before
   is healthy. With six servers and the warm-up, the old and the new
   release serve traffic side by side for 20 to 30 minutes.

So every migration runs while the **current** release is still serving
all traffic, and keeps serving part of it until the deploy ends. A
migration must leave the current release working: everything it reads and
writes must still be there and mean the same. A deploy that breaks the
running release takes the site down for everyone on the old servers, and
the rollback has to undo the migration by hand.

Rolling back is redeploying the previous release; migrations are never
rolled back automatically.

Migrations are SQL files in `migrations/`, applied in name order, each
once. Write a new file; never edit one that has been applied.
