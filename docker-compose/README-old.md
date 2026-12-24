# MySQL and MongoDB on Ubuntu

Run the Docker commands from the directory containing `compose.yaml` and `.env`. The default password for all accounts below is `team1234`. Enter it when prompted. Use these defaults only for local practice.

## Stop native Ubuntu services

Skip this section if you only use Docker. If you have databases installed directly on Ubuntu, stopping them disconnects their clients and frees their ports.

```bash
sudo systemctl stop mysql
sudo systemctl stop mongod
sudo systemctl status mysql mongod
```

To keep those services from starting automatically after reboot, run

```bash
sudo systemctl disable mysql
sudo systemctl disable mongod
```

If your MongoDB package uses `mongodb.service`, substitute `mongodb` for `mongod` in the systemctl commands.

## Get started

```bash
cd ~/training

mkdir -p docker-compose

cd docker-compose
```

the password, port configuration, it must be .env, must not be uploaded into github in your project

```
wget -O .env https://raw.githubusercontent.com/training-sh/chubb-python/main/docker-compose/dot.env
```

bring up mongo db and mysql from docker compose..

```
wget -O compose.yaml https://raw.githubusercontent.com/training-sh/chubb-python/main/docker-compose/compose.yaml
```

## Start the containers

now mysql and mongodb runs in terminal, you can use -d to run as background process once all python testing done.

```bash
docker compose up 
docker compose ps
```

MySQL listens on `127.0.0.1:3306` and MongoDB on `127.0.0.1:27017`. On first startup, allow time for initialization.

## Open the MySQL client

As root, run

```bash
docker compose exec mysql mysql -u root -p
```

As team, connect directly to teamdb

```bash
docker compose exec mysql mysql -u team -p teamdb
```

At either MySQL prompt, check your login and exit

```sql
SELECT CURRENT_USER();
SHOW DATABASES;
exit
```

To enter the container shell first, run

```bash
docker compose exec mysql bash
```

Inside the container, run `mysql -u root -p` or `mysql -u team -p teamdb`. Type `exit` once to leave MySQL and again to leave Bash.

## Open the MongoDB shell

The team account is the MongoDB administrator. It authenticates against admin.

```bash
docker compose exec mongodb mongosh -u team --authenticationDatabase admin -p
```

At the mongosh prompt, check your login and exit

```javascript
db.runCommand({ connectionStatus: 1 }).authInfo.authenticatedUsers
show dbs
exit
```

To enter the container shell first, run

```bash
docker compose exec mongodb bash
```

Inside the container, run `mongosh -u team --authenticationDatabase admin -p`. Type `exit` twice to leave both shells.

## Manage the containers

Choose the command you need.

```bash
docker compose logs --tail=50 mysql mongodb  # Inspect startup logs
docker compose stop mysql mongodb           # Stop both databases
docker compose stop                         # Stop all project services
docker compose start                        # Start stopped containers
docker compose restart                      # Restart services
docker compose down                         # Remove containers and keep named volumes
```

After `down`, use `docker compose up -d` to recreate the containers. Avoid `down -v` unless you intend to delete the database volumes.

## Configure the databases

Edit `.env` to configure DB_USER, DB_PASSWORD, MYSQL_ROOT_PASSWORD, MYSQL_DATABASE, MYSQL_PORT and MONGO_PORT. Run `docker compose up -d` to apply port changes. Database accounts and the initial MySQL database are created only when the volumes are empty. Changing credentials in `.env` alone will not update existing accounts.