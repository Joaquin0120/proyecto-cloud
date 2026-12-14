# Imagen del sitio web estático (nginx sin root)
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 index.html dashboard.html styles.css *.js /usr/share/nginx/html/
EXPOSE 8080
