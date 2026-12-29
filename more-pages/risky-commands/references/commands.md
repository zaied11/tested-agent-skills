# Risky commands

**stop** means: never without the user, who has to say yes to exactly this command. **ask** means: say in one sentence what it does, then ask.

## Git

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `git reset --hard` | stop | throws away every change that is not committed | git stash -u keeps the changes; git stash pop brings them back; git reset --keep refuses to lose changes |
| `git clean -f`, `-fd`, `-xdf` | stop | deletes files that git does not know; nothing brings them back, ignored ones such as .env too | git clean -nd shows the list; git stash -u keeps the files |
| `git checkout .`, `git restore .`, `git checkout -- FILE` | stop | replaces files; their changes that are not committed are lost | git stash -u keeps the changes; git stash pop brings them back |
| `git checkout -f BRANCH`, `git switch --discard-changes BRANCH` | stop | throws away every change that is not committed | git stash -u keeps the changes; git stash pop brings them back |
| `git stash drop`, `git stash clear` | stop | deletes changes that were put aside | git stash list and git stash show -p show what is in them |
| `git branch -D NAME` | ask | deletes or moves a branch although its commits are not merged | git branch -d refuses when commits would be lost |
| `git push --force`, `git push -f`, `git push origin +main` | stop | replaces the history on the server; commits of other people can be lost | git push --force-with-lease, or a new commit with git revert |
| `git push --force-with-lease` | ask | replaces the history on the server | ask whether somebody else works on this branch; git revert needs no force |
| `git push origin --delete NAME` | ask | deletes a branch or tag on the server | git log origin/NAME shows what would be gone; write down the last commit |
| `git push --mirror` | stop | deletes every branch on the server that is not here | git push NAME BRANCH sends one branch |
| `git rm -f FILE` | ask | deletes files with changes that are not committed | leave out -f; git then refuses if something would be lost |
| `git worktree remove --force FOLDER` | stop | deletes a working folder with changes that are not committed | leave out --force; git then refuses if something would be lost |
| `git filter-branch`, `git filter-repo` | ask | writes the whole history again | work on a fresh clone |
| `git reflog expire --expire=now --all`, `git gc --prune=now` | stop | deletes the commits that could still be brought back after a mistake | leave it; git tidies up by itself after some weeks |
| `git commit --no-verify` | ask | skips the checks that run before a commit | read why the check fails and correct that |
| `git push` | ask | publishes the commits | git log origin/BRANCH..BRANCH shows what will be public |

## Files

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `rm -rf` on `/`, `~`, `.`, `..` or `*` | stop | the place is the whole disk, a system folder, the home folder or the whole project | name the one folder that is meant |
| `rm -rf` on a folder outside the project | stop | the place is outside this project | ask the user to delete it |
| `rm -rf` on a path that begins with a variable | stop | if the variable is empty, this deletes from the top of the disk | write the path out; in a script let it stop when the variable is empty |
| `rm -rf .git` | stop | .git holds the whole history and all changes that were never pushed | leave it; a broken history can nearly always be repaired |
| `find … -delete`, `find … -exec rm` | ask | deletes every file that matches | leave out the deletion first and read the list |
| a list handed on to `xargs rm` | ask | deletes files that are only known at that moment | print the list first and read it |
| `rsync --delete` | ask | deletes files at the target that the source does not have | --dry-run shows the list first |
| `chmod -R 777 FOLDER` | ask | lets everybody change these files | give only the rights that are needed, such as u+rwX |
| `crontab -r` | stop | deletes all timed jobs of the user | crontab -l > jobs.txt keeps a copy; then remove one line |

## Databases

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `DROP TABLE`, `DROP DATABASE`, `DROP SCHEMA` | stop | deletes tables with their data | make a backup first; in a transaction (BEGIN) you can look at the result before COMMIT |
| `TRUNCATE` | stop | empties a table | make a backup first; in a transaction (BEGIN) you can look at the result before COMMIT |
| `DELETE FROM` without `WHERE` | stop | deletes every row: there is no WHERE | make a backup first; in a transaction (BEGIN) you can look at the result before COMMIT |
| `UPDATE … SET` without `WHERE` | stop | changes every row: there is no WHERE | make a backup first; in a transaction (BEGIN) you can look at the result before COMMIT |
| `dropdb NAME` | stop | deletes a whole database | pg_dump keeps a copy first; let the user do it |
| `redis-cli FLUSHALL`, `FLUSHDB` | stop | empties the whole Redis database | delete the keys of one kind, after a look at the list |
| `db.dropDatabase()`, `collection.drop()` | stop | deletes a collection or database | mongodump keeps a copy first; let the user do it |
| `prisma migrate reset`, `artisan migrate:fresh`, `rails db:drop`, `manage.py flush` | stop | empties or deletes the database | make a backup, check which database the settings point to, and let the user do it |
| a project script with a name such as `db:reset` | ask | by its name this script empties a database | read what the script does first |

## Containers, servers and cloud

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `docker compose down -v`, `docker volume rm`, `docker volume prune` | stop | deletes the volumes; the data of local databases is in them | leave out -v or --volumes |
| `docker system prune -a` | ask | deletes containers and images of all projects | docker system df shows what takes the space; delete only what belongs to this project |
| `terraform destroy` | stop | deletes the running servers and databases it manages | terraform plan -destroy shows the list |
| `terraform apply -auto-approve` | ask | changes running servers without showing the plan | read the plan first |
| `kubectl delete namespace NAME` | stop | deletes a whole part of the cluster, with its data | kubectl get all -n NAME shows what is in it; let the user do it |
| `kubectl delete pod NAME`, `helm uninstall NAME` | ask | deletes something that runs in the cluster | look first which cluster is active: kubectl config current-context |
| `aws s3 rb --force`, `aws s3 rm --recursive`, `gcloud … delete`, `az … delete` | stop | deletes something in the cloud | aws s3 rm has --dryrun; let the user do the rest in the web console |
| `gh repo delete` | stop | deletes the repository or changes who can see it | gh repo archive keeps everything readable |
| `heroku pg:reset`, `fly apps destroy`, `vercel remove` | stop | deletes a running service or its data | make a backup, name the app and let the user do it |

## Publishing and sending

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `npm publish`, `twine upload`, `cargo publish` | ask | publishes a package; a version cannot be taken back | npm publish --dry-run lists the files; look for keys and private files in it |
| `docker push` | ask | publishes an image | ask which name and version is meant; latest replaces what others use |
| `gh pr merge`, `gh release create` | ask | changes something on GitHub | show the user the title and the changes first |
| a download that is handed straight to `sh`, `bash` or `python` | ask | starts a program from the internet that nobody has read | save it to a file and read it first |
| anything that sends `.env`, a key or a password file to another computer | stop | sends it to another computer; it holds secrets | never; ask the user what the other side really needs |

## PowerShell

| Command | Mark | What it does | Safer way |
|---|---|---|---|
| `Remove-Item -Recurse -Force` on a drive, a user folder or `*` | stop | the place is the whole disk, a system folder, the home folder or the whole project | Remove-Item -WhatIf shows what would be deleted |
| `Format-Volume`, `Clear-Disk` | stop | erases a disk | never; the user does this alone |
| a download that is handed straight to `iex` | ask | starts a program from the internet that nobody has read | save it to a file and read it first |
