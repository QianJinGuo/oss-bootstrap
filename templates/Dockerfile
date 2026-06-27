FROM openresty/openresty:alpine

RUN apk add --no-cache curl lua-resty-http

# Copy static site
COPY {{STATIC_DIR}}/ /usr/share/nginx/html/{{STATIC_DIR}}/

# Copy samples (if applicable)
COPY sample_styles/ /usr/share/nginx/html/sample_styles/ 2>/dev/null || true

# Root index: redirect to main site
RUN echo '<!DOCTYPE html><html><head><meta http-equiv="refresh" content="0;url=/{{STATIC_DIR}}/"></head></html>' \
    > /usr/share/nginx/html/index.html

# nginx + Lua config
RUN cat > /usr/local/openresty/nginx/conf/nginx.conf <<'NGINX'
worker_processes 1;
events { worker_connections 1024; }
http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile      on;
    keepalive_timeout 65;
    resolver 127.0.0.11 ipv6=off;

    server {
        listen 80;
        server_name _;
        root /usr/share/nginx/html;
        index index.html;

        add_header Access-Control-Allow-Origin *;

        location /{{STATIC_DIR}}/ {
            try_files $uri $uri/ /{{STATIC_DIR}}/index.html;
        }

        location /sample_styles/ {
            autoindex on;
        }

        # Optional: URL proxy for fetching external resources
        location = /proxy {
            default_type text/html;
            charset utf-8;
            content_by_lua_block {
                local url = ngx.var.arg_url
                if not url or url == "" then
                    ngx.status = 400
                    ngx.say("Missing ?url= parameter")
                    return
                end
                local httpc = require("resty.http").new()
                httpc:set_timeout(10000)
                local res, err = httpc:request_uri(url, {
                    method = "GET",
                    ssl_verify = false,
                    headers = {
                        ["User-Agent"] = "Mozilla/5.0 (compatible; {{PROJECT_NAME}}/1.0)"
                    }
                })
                if not res then
                    ngx.status = 502
                    ngx.say("Fetch failed: " .. (err or "unknown error"))
                    return
                end
                ngx.say(res.body)
            }
        }

        location /health {
            return 200 'ok';
            add_header Content-Type text/plain;
        }
    }
}
NGINX

EXPOSE 80
