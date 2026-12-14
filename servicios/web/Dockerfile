# Imagen del sitio web estático (nginx sin root)
FROM nginxinc/nginx-unprivileged:stable-alpine
USER root
RUN apk upgrade --no-cache
USER 101
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 index.html dashboard.html styles.css *.js /usr/share/nginx/html/
EXPOSE 8080
