FROM nginx:1.27-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html
COPY assets/ /usr/share/nginx/html/assets/
COPY looty-island/img/ /usr/share/nginx/html/looty-island/img/
COPY jd-img/ /usr/share/nginx/html/jd-img/
COPY naim-img/ /usr/share/nginx/html/naim-img/
COPY main-game-img/ /usr/share/nginx/html/main-game-img/

EXPOSE 80
