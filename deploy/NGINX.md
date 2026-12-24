# Serving the site with nginx or Apache

Use `deploy/Caddyfile` if the server is free to choose its web server: Caddy gets and
renews HTTPS certificates by itself. If the server keeps nginx or Apache, use the
configuration below with **certbot and its standard automatic renewal** (the systemd
timer or cron job the certbot package installs). Do not schedule renewals by hand:
Let's Encrypt is shortening certificate lifetimes to 45 days.

Both configurations aim to match the Caddyfile; the differences are noted below
(Caddy also compresses with zstd and hides its `Server` header, which these do not):

- serve the web root `/var/www/vader.vejdemo.se`, which `deploy/deploy.sh` keeps an
  exact copy of `site/`;
- serve a saying's IRI, `https://vader.vejdemo.se/saying/<id>`, straight from
  `saying/<id>/index.html` with no redirect, so the IRI itself opens the page;
- send the security headers (no scripts, no third-party resources) and `404.html` for
  missing pages. HSTS (`Strict-Transport-Security`) belongs on the HTTPS (443) block
  only, which certbot creates: add the line shown after running certbot;
- add no access logging beyond the server's default (NFR-PRIV-01).

## nginx

`/etc/nginx/sites-available/vader.vejdemo.se`, linked from `sites-enabled/`:

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name vader.vejdemo.se;

    root /var/www/vader.vejdemo.se;
    index index.html;

    location / {
        try_files $uri $uri/index.html =404;
    }
    location = /.vaderlore-site { return 404; }

    error_page 404 /404.html;

    add_header Content-Security-Policy "default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'" always;
    add_header Referrer-Policy no-referrer always;
    add_header X-Content-Type-Options nosniff always;

    gzip on;
    gzip_types text/css;
}
```

Then:

```sh
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d vader.vejdemo.se   # adds the 443 server block and the redirect
sudo certbot renew --dry-run               # checks that automatic renewal works
```

In the `listen 443 ssl` server block certbot wrote, add HSTS next to the other headers,
then `sudo nginx -t && sudo systemctl reload nginx`:

```nginx
    add_header Strict-Transport-Security "max-age=31536000" always;
```

nginx does not inherit `add_header` lines into a block that has its own, so if certbot
put the 443 block in a separate `server { }`, copy the other three `add_header` lines
there too.

## Apache

`/etc/apache2/sites-available/vader.vejdemo.se.conf` (needs `mod_rewrite` and
`mod_headers`: `sudo a2enmod rewrite headers`):

```apache
<VirtualHost *:80>
    ServerName vader.vejdemo.se
    DocumentRoot /var/www/vader.vejdemo.se

    <Directory /var/www/vader.vejdemo.se>
        Options -Indexes
        AllowOverride None
        Require all granted
        DirectoryIndex index.html
        # Serve /saying/<id> from saying/<id>/index.html without a redirect.
        DirectorySlash Off
        RewriteEngine On
        RewriteCond %{REQUEST_FILENAME} -d
        RewriteCond %{REQUEST_FILENAME}/index.html -f
        RewriteRule ^(.*?)/?$ $1/index.html [L]
    </Directory>
    <Files ".vaderlore-site">
        Require all denied
    </Files>

    ErrorDocument 404 /404.html
    Header always set Content-Security-Policy "default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    Header always set Referrer-Policy no-referrer
    Header always set X-Content-Type-Options nosniff
</VirtualHost>
```

Then:

```sh
sudo a2ensite vader.vejdemo.se && sudo apachectl configtest && sudo systemctl reload apache2
sudo certbot --apache -d vader.vejdemo.se
sudo certbot renew --dry-run
```

certbot copies the vhost into `vader.vejdemo.se-le-ssl.conf` (`<VirtualHost *:443>`).
Add HSTS there, then `sudo apachectl configtest && sudo systemctl reload apache2`:

```apache
    Header always set Strict-Transport-Security "max-age=31536000"
```
