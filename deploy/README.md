# Sync deployment pack: Self-hosted LiveSync

This folder gets a vault from this template syncing between your devices
with the Self-hosted LiveSync plugin, on infrastructure you control.
There are three routes, and one decision decides between them: whether
you need real-time sync.

The plugin itself is bundled with this template, in
`.obsidian/plugins/obsidian-livesync` at version 1.0.53, and already
enabled. It is by vrtmrz, under the MIT license, and its source lives in
the obsidian-livesync repository on GitHub. Updates arrive through the
community plugin browser in Obsidian as usual, so the bundled copy is a
starting point, not a fork. Nothing syncs until you configure a backend
below and set an encryption passphrase.

Real-time sync, where an edit appears on your other devices within
seconds, needs CouchDB. Object storage never supports real-time mode.
It syncs periodically and whenever a note is saved, which is enough for
most people and needs no server at all. Both CouchDB routes below give
real-time sync; they differ in who runs the machine.

Whichever route you pick, the shape is the same. LiveSync encrypts your
notes end to end with a vault passphrase on the device, before anything
leaves it. The server only ever stores encrypted blobs and cannot read
your vault.

| Route | Backend | Real-time | Syncs while other devices are offline | Monthly cost | Maintenance |
|---|---|---|---|---|---|
| 1. Cloudflare R2 | Object storage (S3-compatible) | No, periodic and on-save | Yes | $0 within the free allowances | Lowest, no server |
| 2. Fly.io | CouchDB, hosted for you | Yes | Yes | About $2.34 | Low, scripted setup |
| 3. Your own VPS | CouchDB in Docker behind Caddy | Yes | Yes | Free on hardware you already have | Highest, you run the machine |

## Route 1: Cloudflare R2 (no server)

Pick this route if periodic sync is fine and you want nothing to run or
patch. You need a Cloudflare account.

1. Create a bucket. In the Cloudflare dashboard, open R2, create a
   bucket, and give it a name you will recognize, such as
   `obsidian-vault`. Leave the location and storage class at their
   defaults.
2. Add the CORS policy the plugin needs. Open the bucket, go to its
   settings, and add a CORS policy that allows the Obsidian origins,
   the methods the plugin uses, and the `ETag` response header:

   ```json
   [
     {
       "AllowedOrigins": ["app://obsidian.md", "capacitor://localhost"],
       "AllowedMethods": ["GET", "PUT", "POST", "HEAD", "DELETE"],
       "ExposeHeaders": ["ETag"],
       "MaxAgeSeconds": 3600
     }
   ]
   ```

3. Create a bucket-scoped API token. In R2, open Manage API Tokens and
   create a token with Object Read and Write permission scoped to this
   bucket only. Copy the access key ID, the secret access key, and the
   S3 endpoint for your account. The secret is shown once.
4. The plugin is already bundled and enabled. If you turned it off,
   turn Self-hosted LiveSync back on in Settings, Community plugins.
5. Configure the first device. In the plugin settings, choose Object
   Storage as the remote type. Fill in the endpoint, the bucket name,
   the access key ID, and the secret access key. Set the vault
   encryption passphrase when the plugin asks for one, and write it down
   somewhere safe outside the vault.
6. Connect your other devices as described in Connecting devices
   below.

## Route 2: Fly.io (CouchDB, hosted)

Pick this route if you want real-time sync without running a server.
You need a Fly.io account and a payment method on it.

1. Install flyctl, the Fly.io command line tool, and sign in with
   `fly auth login`.
2. Run the official scripted setup from the LiveSync project. The
   project ships `deploy-server.sh` in its utils, alongside its setup
   documentation. The script deploys CouchDB to Fly.io, provisions the
   database with the settings LiveSync needs, and prints a Setup URI
   when it finishes.
3. Import the Setup URI on your first device, as described in
   Connecting devices below. The script's output is the starting point;
   the device generates fresh Setup URIs for the rest.

## Route 3: Your own VPS (CouchDB in Docker)

Pick this route if you already run a server and want full control.
This folder holds everything it needs: `docker-compose.yml`,
`couchdb/local.ini`, a `Caddyfile`, and `.env.example`. The server
needs Docker, a domain name you control, and ports 80 and 443 open.
CouchDB itself is never exposed; it listens only inside the Docker
network and Caddy proxies it over HTTPS.

1. Point DNS at the server. Create an A record for your sync domain,
   such as `sync.example.com`, pointing at the server's address. Wait
   for it to resolve before continuing, because Caddy needs it to issue
   the certificate.
2. Copy this `deploy` folder to the server.
3. Fill in the environment. Copy `.env.example` to `.env` and replace
   every value: your sync domain, a CouchDB user name, and a long
   random password.
4. Start the stack:

   ```sh
   docker compose up -d
   ```

5. Initialize the CouchDB system databases. CouchDB needs two of them
   before LiveSync can use it. Create both with the credentials from
   your `.env`:

   ```sh
   curl -X PUT https://COUCHDB_USER:COUCHDB_PASSWORD@sync.example.com/_users
   curl -X PUT https://COUCHDB_USER:COUCHDB_PASSWORD@sync.example.com/_replicator
   ```

6. Configure the first device. Install and enable the Self-hosted
   LiveSync plugin in Obsidian. In the plugin settings, choose CouchDB
   as the remote type and fill in your HTTPS domain, the CouchDB user
   and password from `.env`, and a database name such as
   `obsidiannotes`. Set the vault encryption passphrase when asked, and
   store it somewhere safe outside the vault.

## Connecting devices

The first configured device is the source of truth for the rest. You
never type server credentials into the other devices by hand.

1. On the first device, open the Self-hosted LiveSync settings and
   generate a Setup URI. The plugin may ask you to set a separate
   passphrase for the URI itself.
2. On each other device, make sure the bundled plugin is enabled, then import
   the Setup URI when the plugin offers it. The device picks up the
   server, the credentials, and the encryption settings from the URI.
3. Setup URIs are ephemeral by default. A URI works inside a seven-day
   window and then stops working. Connect your devices within that
   window, and generate a fresh URI from any already-connected device
   when one has expired or when you add a device later.
4. Verify the connection. Edit a note on one device and watch it
   appear on another. On the R2 route, give it a save and a sync cycle;
   on a CouchDB route it should arrive within seconds.

## Peer to peer, when a server is too much

LiveSync can also sync directly between devices over WebRTC, with no
storage server at all. Devices find each other through a public
signalling relay, and sync in real time while both are online. Nothing
syncs while the other device is off, so it suits two machines that are
awake together. It can run beside a central backend rather than
instead of one, which makes it a good companion to the R2 route.

## Safety and care

- Never expose CouchDB directly. Port 5984 stays inside the Docker
  network on the VPS route, and the Fly.io setup handles this for you.
  Everything public goes through HTTPS.
- The server stores encrypted blobs only. A stolen bucket or database
  does not expose your notes, but it does expose them to deletion, so
  keep a backup of the CouchDB volume or the bucket.
- The encryption passphrase is the one secret that matters. Lose it and
  the synced vault cannot be read by a new device. Store it in a
  password manager, not in the vault it protects.
- Never run LiveSync beside another sync tool on the same vault, such
  as iCloud or Obsidian Sync. Two sync engines writing the same files
  will corrupt each other's view of them. Pick one.
- Back up before you start. Copy the vault folder somewhere safe
  before enabling the plugin on the first device, so a wrong setting
  costs you minutes instead of notes.
